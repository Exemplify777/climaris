#!/usr/bin/env python3
"""
Generate sample climate data for Climaris platform testing and demonstration.
Creates realistic climate datasets including temperature, precipitation, and risk indicators.
"""

import pandas as pd
import numpy as np
import geopandas as gpd
from shapely.geometry import Point
import json
from datetime import datetime, timedelta
import os

def generate_temperature_data():
    """Generate sample temperature data with seasonal patterns and climate change trends."""
    print("🌡️ Generating temperature data...")
    
    # Create sample locations (cities around the world)
    locations = [
        {"name": "New York", "lat": 40.7128, "lon": -74.0060, "base_temp": 12.0},
        {"name": "London", "lat": 51.5074, "lon": -0.1278, "base_temp": 10.0},
        {"name": "Tokyo", "lat": 35.6762, "lon": 139.6503, "base_temp": 15.0},
        {"name": "Sydney", "lat": -33.8688, "lon": 151.2093, "base_temp": 18.0},
        {"name": "São Paulo", "lat": -23.5505, "lon": -46.6333, "base_temp": 20.0},
        {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777, "base_temp": 27.0},
        {"name": "Cairo", "lat": 30.0444, "lon": 31.2357, "base_temp": 22.0},
        {"name": "Moscow", "lat": 55.7558, "lon": 37.6176, "base_temp": 5.0}
    ]
    
    # Generate 5 years of daily data
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2024, 12, 31)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    data = []
    for location in locations:
        for date in dates:
            # Seasonal variation (sine wave)
            day_of_year = date.timetuple().tm_yday
            seasonal_temp = 10 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
            
            # Climate change trend (warming)
            years_from_start = (date - start_date).days / 365.25
            warming_trend = 0.02 * years_from_start  # 0.02°C per year
            
            # Random variation
            random_variation = np.random.normal(0, 3)
            
            # Calculate final temperature
            temp = location["base_temp"] + seasonal_temp + warming_trend + random_variation
            
            data.append({
                "location": location["name"],
                "latitude": location["lat"],
                "longitude": location["lon"],
                "date": date,
                "temperature_c": round(temp, 2),
                "temperature_f": round(temp * 9/5 + 32, 2)
            })
    
    df = pd.DataFrame(data)
    df.to_csv("data/sample_climate/temperature_data.csv", index=False)
    print(f"✅ Generated {len(df)} temperature records")
    return df

def generate_precipitation_data():
    """Generate sample precipitation data with seasonal patterns."""
    print("🌧️ Generating precipitation data...")
    
    locations = [
        {"name": "New York", "lat": 40.7128, "lon": -74.0060, "annual_rainfall": 1200},
        {"name": "London", "lat": 51.5074, "lon": -0.1278, "annual_rainfall": 600},
        {"name": "Tokyo", "lat": 35.6762, "lon": 139.6503, "annual_rainfall": 1600},
        {"name": "Sydney", "lat": -33.8688, "lon": 151.2093, "annual_rainfall": 1200},
        {"name": "São Paulo", "lat": -23.5505, "lon": -46.6333, "annual_rainfall": 1400},
        {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777, "annual_rainfall": 2200},
        {"name": "Cairo", "lat": 30.0444, "lon": 31.2357, "annual_rainfall": 25},
        {"name": "Moscow", "lat": 55.7558, "lon": 37.6176, "annual_rainfall": 700}
    ]
    
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2024, 12, 31)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    data = []
    for location in locations:
        for date in dates:
            # Seasonal variation (higher in certain months)
            month = date.month
            if location["name"] in ["Mumbai", "Tokyo"]:  # Monsoon/rainy season
                seasonal_factor = 1.5 if month in [6, 7, 8, 9] else 0.3
            elif location["name"] in ["London", "Moscow"]:  # Winter precipitation
                seasonal_factor = 1.2 if month in [11, 12, 1, 2] else 0.8
            else:  # More uniform
                seasonal_factor = 1.0
            
            # Daily rainfall (Poisson distribution for rare events)
            daily_rainfall = np.random.poisson(location["annual_rainfall"] / 365 * seasonal_factor)
            
            data.append({
                "location": location["name"],
                "latitude": location["lat"],
                "longitude": location["lon"],
                "date": date,
                "precipitation_mm": daily_rainfall,
                "precipitation_inches": round(daily_rainfall * 0.0393701, 2)
            })
    
    df = pd.DataFrame(data)
    df.to_csv("data/sample_climate/precipitation_data.csv", index=False)
    print(f"✅ Generated {len(df)} precipitation records")
    return df

def generate_climate_risk_data():
    """Generate climate risk indicators based on temperature and precipitation."""
    print("⚠️ Generating climate risk data...")
    
    # Load temperature and precipitation data
    temp_df = pd.read_csv("data/sample_climate/temperature_data.csv")
    precip_df = pd.read_csv("data/sample_climate/precipitation_data.csv")
    
    # Merge data
    merged_df = temp_df.merge(precip_df, on=['location', 'date', 'latitude', 'longitude'])
    
    # Calculate risk indicators
    risk_data = []
    for _, row in merged_df.iterrows():
        # Heat wave risk (temperature > 35°C for 3+ consecutive days)
        heat_risk = 1 if row['temperature_c'] > 35 else 0
        
        # Drought risk (low precipitation)
        drought_risk = 1 if row['precipitation_mm'] < 1 else 0
        
        # Flood risk (high precipitation)
        flood_risk = 1 if row['precipitation_mm'] > 50 else 0
        
        # Overall climate risk score (0-100)
        risk_score = min(100, (heat_risk * 40 + drought_risk * 30 + flood_risk * 30))
        
        risk_data.append({
            "location": row['location'],
            "latitude": row['latitude'],
            "longitude": row['longitude'],
            "date": row['date'],
            "temperature_c": row['temperature_c'],
            "precipitation_mm": row['precipitation_mm'],
            "heat_risk": heat_risk,
            "drought_risk": drought_risk,
            "flood_risk": flood_risk,
            "climate_risk_score": risk_score,
            "risk_level": "Low" if risk_score < 30 else "Medium" if risk_score < 70 else "High"
        })
    
    df = pd.DataFrame(risk_data)
    df.to_csv("data/sample_climate/climate_risk_data.csv", index=False)
    print(f"✅ Generated {len(df)} climate risk records")
    return df

def create_geospatial_data():
    """Create GeoJSON files for geospatial visualization."""
    print("🗺️ Creating geospatial data...")
    
    # Load climate risk data
    df = pd.read_csv("data/sample_climate/climate_risk_data.csv")
    
    # Create GeoDataFrame
    geometry = [Point(xy) for xy in zip(df['longitude'], df['latitude'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
    
    # Save as GeoJSON
    gdf.to_file("data/sample_climate/climate_risk_locations.geojson", driver='GeoJSON')
    print("✅ Created climate_risk_locations.geojson")
    
    # Create summary by location
    summary = df.groupby(['location', 'latitude', 'longitude']).agg({
        'temperature_c': ['mean', 'max', 'min'],
        'precipitation_mm': ['mean', 'max', 'sum'],
        'climate_risk_score': ['mean', 'max'],
        'heat_risk': 'sum',
        'drought_risk': 'sum',
        'flood_risk': 'sum'
    }).round(2)
    
    summary.columns = ['_'.join(col).strip() for col in summary.columns]
    summary = summary.reset_index()
    
    # Create geometry for summary
    geometry = [Point(xy) for xy in zip(summary['longitude'], summary['latitude'])]
    summary_gdf = gpd.GeoDataFrame(summary, geometry=geometry, crs='EPSG:4326')
    
    summary_gdf.to_file("data/sample_climate/climate_summary_locations.geojson", driver='GeoJSON')
    print("✅ Created climate_summary_locations.geojson")
    
    return summary_gdf

def main():
    """Generate all sample climate data."""
    print("🌍 Generating sample climate data for Climaris platform...")
    print("=" * 60)
    
    # Create output directory
    os.makedirs("data/sample_climate", exist_ok=True)
    
    # Generate datasets
    temp_df = generate_temperature_data()
    precip_df = generate_precipitation_data()
    risk_df = generate_climate_risk_data()
    geospatial_data = create_geospatial_data()
    
    print("=" * 60)
    print("🎉 Sample climate data generation complete!")
    print("\n📁 Generated files:")
    print("  - data/sample_climate/temperature_data.csv")
    print("  - data/sample_climate/precipitation_data.csv") 
    print("  - data/sample_climate/climate_risk_data.csv")
    print("  - data/sample_climate/climate_risk_locations.geojson")
    print("  - data/sample_climate/climate_summary_locations.geojson")
    
    print(f"\n📊 Data summary:")
    print(f"  - {len(temp_df)} temperature records")
    print(f"  - {len(precip_df)} precipitation records")
    print(f"  - {len(risk_df)} climate risk records")
    print(f"  - {len(geospatial_data)} unique locations")
    
    print("\n🚀 Ready for GeoServer upload and ML analysis!")

if __name__ == "__main__":
    main()
