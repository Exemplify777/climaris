"""
FastAPI Main Application for Climaris

This module provides the main FastAPI application with REST API endpoints
and WebSocket support for real-time climate data streaming.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import logging
import sys
from pathlib import Path
from datetime import datetime

# Add src to Python path
src_path = str(Path(__file__).parent.parent)
sys.path.insert(0, src_path)

from data.database import DatabaseManager
from data.ingestion import ClimateDataIngestion
from export.data_exporter import DataExporter
from .websocket_routes import router as websocket_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Climaris Climate Risk Analysis API",
    description="A comprehensive API for climate data analysis and risk assessment",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include WebSocket routes
app.include_router(websocket_router)

# Global instances
db_manager = None
data_ingestion = None
data_exporter = None

def get_db_manager():
    """Get database manager instance"""
    global db_manager
    if db_manager is None:
        db_manager = DatabaseManager(mock_mode=True)
    return db_manager

def get_data_ingestion():
    """Get data ingestion instance"""
    global data_ingestion
    if data_ingestion is None:
        db_mgr = get_db_manager()
        data_ingestion = ClimateDataIngestion(mock_mode=True)
    return data_ingestion

def get_data_exporter():
    """Get data exporter instance"""
    global data_exporter
    if data_exporter is None:
        db_mgr = get_db_manager()
        data_exporter = DataExporter(db_mgr)
    return data_exporter

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Climaris Climate Risk Analysis API",
        "version": "1.0.0",
        "docs": "/docs",
        "websocket_test": "/ws/test-page",
        "endpoints": {
            "health": "/health",
            "climate_data": "/api/climate-data",
            "stations": "/api/stations",
            "risk_indicators": "/api/risk-indicators",
            "websockets": {
                "climate_data": "/ws/climate-data",
                "alerts": "/ws/alerts",
                "ml_predictions": "/ws/ml-predictions",
                "dashboard": "/ws/dashboard"
            }
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        db_mgr = get_db_manager()
        # Test database connection
        result = db_mgr.execute_query("SELECT 1 as test", fetch=True)
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "database": "connected",
            "services": {
                "database": "up",
                "websocket": "up",
                "api": "up"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unhealthy")

@app.get("/api/climate-data")
async def get_climate_data(
    station_id: str = None,
    measurement_type: str = None,
    limit: int = 100,
    db_mgr = Depends(get_db_manager)
):
    """Get climate data with optional filters"""
    try:
        # Build query
        query = "SELECT * FROM climate_measurements WHERE 1=1"
        params = {}
        
        if station_id:
            query += " AND station_id = %(station_id)s"
            params['station_id'] = station_id
            
        if measurement_type:
            query += " AND measurement_type = %(measurement_type)s"
            params['measurement_type'] = measurement_type
            
        query += " ORDER BY timestamp DESC LIMIT %(limit)s"
        params['limit'] = limit
        
        result = db_mgr.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            return {
                "data": result.to_dict('records'),
                "count": len(result),
                "filters": {
                    "station_id": station_id,
                    "measurement_type": measurement_type,
                    "limit": limit
                }
            }
        else:
            return {
                "data": [],
                "count": 0,
                "filters": {
                    "station_id": station_id,
                    "measurement_type": measurement_type,
                    "limit": limit
                }
            }
            
    except Exception as e:
        logger.error(f"Error getting climate data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/stations")
async def get_stations(db_mgr = Depends(get_db_manager)):
    """Get weather stations"""
    try:
        query = "SELECT * FROM weather_stations ORDER BY station_name"
        result = db_mgr.execute_query(query, fetch=True)
        
        if result is not None and not result.empty:
            return {
                "stations": result.to_dict('records'),
                "count": len(result)
            }
        else:
            return {
                "stations": [],
                "count": 0
            }
            
    except Exception as e:
        logger.error(f"Error getting stations: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/risk-indicators")
async def get_risk_indicators(
    station_id: str = None,
    limit: int = 100,
    db_mgr = Depends(get_db_manager)
):
    """Get climate risk indicators"""
    try:
        query = "SELECT * FROM gold_climate_risk_indicators WHERE 1=1"
        params = {}
        
        if station_id:
            query += " AND station_id = %(station_id)s"
            params['station_id'] = station_id
            
        query += " ORDER BY created_at DESC LIMIT %(limit)s"
        params['limit'] = limit
        
        result = db_mgr.execute_query(query, params=params, fetch=True)
        
        if result is not None and not result.empty:
            return {
                "indicators": result.to_dict('records'),
                "count": len(result)
            }
        else:
            return {
                "indicators": [],
                "count": 0
            }
            
    except Exception as e:
        logger.error(f"Error getting risk indicators: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/export/climate-data")
async def export_climate_data(
    format: str = "csv",
    station_id: str = None,
    exporter = Depends(get_data_exporter)
):
    """Export climate data in various formats"""
    try:
        filters = {}
        if station_id:
            filters['station_id'] = station_id
            
        if format == "csv":
            data = exporter.export_climate_measurements(filters=filters, format='csv')
            return HTMLResponse(content=data, media_type="text/csv")
        elif format == "json":
            data = exporter.export_climate_measurements(filters=filters, format='json')
            return {"data": data}
        else:
            raise HTTPException(status_code=400, detail="Unsupported format")
            
    except Exception as e:
        logger.error(f"Error exporting data: {e}")
        raise HTTPException(status_code=500, detail="Export failed")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5002)
