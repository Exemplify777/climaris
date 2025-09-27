"""
Analytics API for Climaris

This module provides REST API endpoints for advanced analytics including
time series analysis, trend detection, anomaly detection, and forecasting.
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime, timedelta

from ..analytics.time_series import TimeSeriesAnalyzer
from ..data.database import DatabaseManager

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/analytics", tags=["analytics"])

def get_analytics_analyzer():
    """Get analytics analyzer instance"""
    db_manager = DatabaseManager(mock_mode=True)
    return TimeSeriesAnalyzer(db_manager)

@router.get("/trends")
async def get_trend_analysis(
    station_id: Optional[str] = Query(None, description="Weather station ID"),
    measurement_type: str = Query("temperature", description="Type of measurement"),
    days: int = Query(365, description="Number of days to analyze"),
    analyzer = Depends(get_analytics_analyzer)
):
    """Get trend analysis for climate data"""
    try:
        results = analyzer.detect_trends(
            data=analyzer.load_climate_data(station_id=station_id, days=days),
            measurement_type=measurement_type
        )
        
        if not results:
            raise HTTPException(status_code=404, detail="No data available for trend analysis")
        
        return {
            "success": True,
            "analysis_type": "trend_analysis",
            "parameters": {
                "station_id": station_id,
                "measurement_type": measurement_type,
                "days": days
            },
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error in trend analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Trend analysis failed: {str(e)}")

@router.get("/seasonality")
async def get_seasonality_analysis(
    station_id: Optional[str] = Query(None, description="Weather station ID"),
    measurement_type: str = Query("temperature", description="Type of measurement"),
    period: int = Query(365, description="Seasonal period in days"),
    analyzer = Depends(get_analytics_analyzer)
):
    """Get seasonality analysis for climate data"""
    try:
        data = analyzer.load_climate_data(station_id=station_id, days=period)
        results = analyzer.detect_seasonality(
            data=data,
            measurement_type=measurement_type,
            period=period
        )
        
        if not results:
            raise HTTPException(status_code=404, detail="No data available for seasonality analysis")
        
        return {
            "success": True,
            "analysis_type": "seasonality_analysis",
            "parameters": {
                "station_id": station_id,
                "measurement_type": measurement_type,
                "period": period
            },
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error in seasonality analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Seasonality analysis failed: {str(e)}")

@router.get("/anomalies")
async def get_anomaly_analysis(
    station_id: Optional[str] = Query(None, description="Weather station ID"),
    measurement_type: str = Query("temperature", description="Type of measurement"),
    contamination: float = Query(0.1, description="Expected proportion of anomalies"),
    analyzer = Depends(get_analytics_analyzer)
):
    """Get anomaly detection analysis for climate data"""
    try:
        data = analyzer.load_climate_data(station_id=station_id, days=365)
        results = analyzer.detect_anomalies(
            data=data,
            measurement_type=measurement_type,
            contamination=contamination
        )
        
        if not results:
            raise HTTPException(status_code=404, detail="No data available for anomaly analysis")
        
        return {
            "success": True,
            "analysis_type": "anomaly_analysis",
            "parameters": {
                "station_id": station_id,
                "measurement_type": measurement_type,
                "contamination": contamination
            },
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error in anomaly analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Anomaly analysis failed: {str(e)}")

@router.get("/forecast")
async def get_forecast(
    station_id: Optional[str] = Query(None, description="Weather station ID"),
    measurement_type: str = Query("temperature", description="Type of measurement"),
    forecast_days: int = Query(30, description="Number of days to forecast"),
    analyzer = Depends(get_analytics_analyzer)
):
    """Get forecast predictions for climate data"""
    try:
        data = analyzer.load_climate_data(station_id=station_id, days=365)
        results = analyzer.forecast_values(
            data=data,
            measurement_type=measurement_type,
            forecast_days=forecast_days
        )
        
        if not results:
            raise HTTPException(status_code=404, detail="No data available for forecasting")
        
        return {
            "success": True,
            "analysis_type": "forecast",
            "parameters": {
                "station_id": station_id,
                "measurement_type": measurement_type,
                "forecast_days": forecast_days
            },
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error in forecasting: {e}")
        raise HTTPException(status_code=500, detail=f"Forecasting failed: {str(e)}")

@router.get("/comprehensive")
async def get_comprehensive_analysis(
    station_id: Optional[str] = Query(None, description="Weather station ID"),
    measurement_types: Optional[List[str]] = Query(None, description="Types of measurements to analyze"),
    days: int = Query(365, description="Number of days to analyze"),
    analyzer = Depends(get_analytics_analyzer)
):
    """Get comprehensive time series analysis including trends, seasonality, anomalies, and forecasts"""
    try:
        if measurement_types is None:
            measurement_types = ['temperature', 'humidity', 'pressure', 'precipitation']
        
        results = analyzer.comprehensive_analysis(
            station_id=station_id,
            measurement_types=measurement_types,
            days=days
        )
        
        if 'error' in results:
            raise HTTPException(status_code=404, detail=results['error'])
        
        return {
            "success": True,
            "analysis_type": "comprehensive_analysis",
            "parameters": {
                "station_id": station_id,
                "measurement_types": measurement_types,
                "days": days
            },
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error in comprehensive analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Comprehensive analysis failed: {str(e)}")

@router.get("/summary")
async def get_climate_summary(
    station_id: Optional[str] = Query(None, description="Weather station ID"),
    days: int = Query(30, description="Number of days for summary"),
    analyzer = Depends(get_analytics_analyzer)
):
    """Get a summary of recent climate conditions"""
    try:
        results = analyzer.get_climate_summary(
            station_id=station_id,
            days=days
        )
        
        if 'error' in results:
            raise HTTPException(status_code=404, detail=results['error'])
        
        return {
            "success": True,
            "analysis_type": "climate_summary",
            "parameters": {
                "station_id": station_id,
                "days": days
            },
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error in climate summary: {e}")
        raise HTTPException(status_code=500, detail=f"Climate summary failed: {str(e)}")

@router.get("/available-measurements")
async def get_available_measurements(
    station_id: Optional[str] = Query(None, description="Weather station ID"),
    analyzer = Depends(get_analytics_analyzer)
):
    """Get available measurement types for a station"""
    try:
        data = analyzer.load_climate_data(station_id=station_id, days=30)
        
        if data.empty:
            return {
                "success": True,
                "available_measurements": [],
                "message": "No data available"
            }
        
        measurements = data['measurement_type'].unique().tolist()
        
        return {
            "success": True,
            "available_measurements": measurements,
            "station_id": station_id,
            "data_points": len(data)
        }
        
    except Exception as e:
        logger.error(f"Error getting available measurements: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get available measurements: {str(e)}")

@router.get("/health")
async def analytics_health_check():
    """Health check for analytics service"""
    return {
        "status": "healthy",
        "service": "analytics",
        "timestamp": datetime.now().isoformat(),
        "available_analyses": [
            "trends",
            "seasonality", 
            "anomalies",
            "forecast",
            "comprehensive",
            "summary"
        ]
    }
