#!/usr/bin/env python3
"""
Helper script to upload climate data to GeoServer.
Provides instructions and prepares data for manual upload via GeoServer web interface.
"""

import os
import json
import pandas as pd
import geopandas as gpd
from pathlib import Path

def prepare_geoserver_upload():
    """Prepare data files for GeoServer upload."""
    print("🗺️ Preparing climate data for GeoServer upload...")
    
    # Check if sample data exists
    data_dir = Path("data/sample_climate")
    if not data_dir.exists():
        print("❌ Sample climate data not found. Run generate_sample_data.py first.")
        return
    
    print("✅ Sample climate data found!")
    
    # List available files
    files = list(data_dir.glob("*.csv")) + list(data_dir.glob("*.geojson"))
    print(f"\n📁 Available files for upload:")
    for file in files:
        size_mb = file.stat().st_size / (1024 * 1024)
        print(f"  - {file.name} ({size_mb:.1f} MB)")
    
    return files

def create_upload_instructions():
    """Create detailed instructions for GeoServer upload."""
    instructions = """
🌐 GEOSERVER UPLOAD INSTRUCTIONS
================================

1. ACCESS GEOSERVER:
   - URL: http://localhost:8081/geoserver/web/
   - Login: admin / geoserver

2. CREATE WORKSPACE (if not exists):
   - Go to: Data → Workspaces
   - Click: "Add new workspace"
   - Name: climaris
   - URI: http://climaris.localhost/geoserver/climaris
   - Click: Save

3. UPLOAD GEOSPATIAL DATA (GeoJSON files):
   - Go to: Data → Stores
   - Click: "Add new store"
   - Choose: "Directory of spatial files (shapefiles)"
   - Workspace: climaris
   - Connection: Browse to data/sample_climate/
   - Click: Save
   - Click: "Publish" for each layer

4. UPLOAD CSV DATA:
   - Go to: Data → Stores
   - Click: "Add new store"
   - Choose: "CSV"
   - Workspace: climaris
   - Connection: Browse to data/sample_climate/
   - Click: Save
   - Configure geometry columns (latitude, longitude)
   - Click: "Publish"

5. CONFIGURE LAYERS:
   - Set appropriate CRS: EPSG:4326 (WGS84)
   - Configure styling and symbology
   - Set up time dimensions for temporal data

6. ACCESS SERVICES:
   - WMS: http://localhost:8081/geoserver/climaris/wms
   - WFS: http://localhost:8081/geoserver/climaris/wfs
   - WCS: http://localhost:8081/geoserver/climaris/wcs
"""
    
    print(instructions)
    
    # Save instructions to file
    with open("data/sample_climate/GEOSERVER_UPLOAD_INSTRUCTIONS.txt", "w") as f:
        f.write(instructions)
    
    print("📝 Instructions saved to: data/sample_climate/GEOSERVER_UPLOAD_INSTRUCTIONS.txt")

def create_data_summary():
    """Create a summary of the generated data."""
    print("\n📊 CLIMATE DATA SUMMARY")
    print("=" * 50)
    
    # Load and analyze data
    try:
        # Temperature data
        temp_df = pd.read_csv("data/sample_climate/temperature_data.csv")
        print(f"🌡️ Temperature Data:")
        print(f"   - Records: {len(temp_df):,}")
        print(f"   - Locations: {temp_df['location'].nunique()}")
        print(f"   - Date range: {temp_df['date'].min()} to {temp_df['date'].max()}")
        print(f"   - Temp range: {temp_df['temperature_c'].min():.1f}°C to {temp_df['temperature_c'].max():.1f}°C")
        
        # Precipitation data
        precip_df = pd.read_csv("data/sample_climate/precipitation_data.csv")
        print(f"\n🌧️ Precipitation Data:")
        print(f"   - Records: {len(precip_df):,}")
        print(f"   - Locations: {precip_df['location'].nunique()}")
        print(f"   - Date range: {precip_df['date'].min()} to {precip_df['date'].max()}")
        print(f"   - Rainfall range: {precip_df['precipitation_mm'].min():.1f} to {precip_df['precipitation_mm'].max():.1f} mm")
        
        # Climate risk data
        risk_df = pd.read_csv("data/sample_climate/climate_risk_data.csv")
        print(f"\n⚠️ Climate Risk Data:")
        print(f"   - Records: {len(risk_df):,}")
        print(f"   - Locations: {risk_df['location'].nunique()}")
        print(f"   - Risk levels: {risk_df['risk_level'].value_counts().to_dict()}")
        print(f"   - High risk days: {len(risk_df[risk_df['risk_level'] == 'High']):,}")
        
        # Geospatial data
        gdf = gpd.read_file("data/sample_climate/climate_summary_locations.geojson")
        print(f"\n🗺️ Geospatial Data:")
        print(f"   - Locations: {len(gdf)}")
        print(f"   - Bounds: {gdf.total_bounds}")
        print(f"   - CRS: {gdf.crs}")
        
    except Exception as e:
        print(f"❌ Error analyzing data: {e}")

def main():
    """Main function to prepare GeoServer upload."""
    print("🚀 CLIMARIS - GeoServer Upload Preparation")
    print("=" * 60)
    
    # Prepare data
    files = prepare_geoserver_upload()
    if not files:
        return
    
    # Create instructions
    create_upload_instructions()
    
    # Create data summary
    create_data_summary()
    
    print("\n🎯 NEXT STEPS:")
    print("1. Follow the upload instructions above")
    print("2. Upload the GeoJSON files first (easier)")
    print("3. Then upload CSV files with geometry configuration")
    print("4. Configure styling and publish layers")
    print("5. Test the WMS/WFS services")
    
    print("\n💡 TIP: Start with climate_summary_locations.geojson - it's smaller and easier to upload!")

if __name__ == "__main__":
    main()
