#!/usr/bin/env python3
"""
Comprehensive climate risk analysis and insights generation.
Analyzes patterns, trends, and generates actionable insights from climate data.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import warnings
warnings.filterwarnings('ignore')

class ClimateRiskAnalyzer:
    """Comprehensive climate risk analysis."""
    
    def __init__(self):
        self.df = None
        self.insights = {}
        
    def load_data(self):
        """Load climate data."""
        print("📊 Loading climate data for analysis...")
        self.df = pd.read_csv("data/sample_climate/climate_risk_data.csv")
        self.df['date'] = pd.to_datetime(self.df['date'])
        
        # Add temporal features
        self.df['year'] = self.df['date'].dt.year
        self.df['month'] = self.df['date'].dt.month
        self.df['day_of_year'] = self.df['date'].dt.dayofyear
        
        print(f"✅ Loaded {len(self.df)} records from {self.df['location'].nunique()} locations")
    
    def analyze_risk_distribution(self):
        """Analyze overall risk distribution."""
        print("\n📊 RISK DISTRIBUTION ANALYSIS")
        print("=" * 50)
        
        # Overall risk distribution
        risk_dist = self.df['risk_level'].value_counts()
        total_records = len(self.df)
        
        print("🌍 Global Risk Distribution:")
        for level, count in risk_dist.items():
            percentage = (count / total_records) * 100
            print(f"   {level}: {count:,} days ({percentage:.1f}%)")
        
        # Risk score statistics
        risk_stats = self.df['climate_risk_score'].describe()
        print(f"\n📈 Risk Score Statistics:")
        print(f"   Mean: {risk_stats['mean']:.2f}")
        print(f"   Median: {risk_stats['50%']:.2f}")
        print(f"   Max: {risk_stats['max']:.2f}")
        print(f"   Min: {risk_stats['min']:.2f}")
        
        self.insights['risk_distribution'] = {
            'total_records': total_records,
            'risk_levels': risk_dist.to_dict(),
            'risk_stats': risk_stats.to_dict()
        }
    
    def analyze_location_risks(self):
        """Analyze risks by location."""
        print("\n🌍 LOCATION RISK ANALYSIS")
        print("=" * 50)
        
        location_analysis = self.df.groupby('location').agg({
            'climate_risk_score': ['mean', 'max', 'std'],
            'temperature_c': ['mean', 'max', 'min'],
            'precipitation_mm': ['mean', 'max', 'sum'],
            'heat_risk': 'sum',
            'drought_risk': 'sum',
            'flood_risk': 'sum'
        }).round(2)
        
        # Flatten column names
        location_analysis.columns = ['_'.join(col).strip() for col in location_analysis.columns]
        location_analysis = location_analysis.reset_index()
        
        # Sort by average risk
        location_analysis = location_analysis.sort_values('climate_risk_score_mean', ascending=False)
        
        print("🏙️ Location Risk Ranking (by average risk score):")
        for _, row in location_analysis.iterrows():
            location = row['location']
            avg_risk = row['climate_risk_score_mean']
            max_risk = row['climate_risk_score_max']
            avg_temp = row['temperature_c_mean']
            max_temp = row['temperature_c_max']
            total_rain = row['precipitation_mm_sum']
            
            print(f"   {location}:")
            print(f"     Avg Risk: {avg_risk:.1f}, Max Risk: {max_risk:.1f}")
            print(f"     Avg Temp: {avg_temp:.1f}°C, Max Temp: {max_temp:.1f}°C")
            print(f"     Total Rainfall: {total_rain:.0f}mm")
        
        # High risk locations
        high_risk_locations = self.df[self.df['risk_level'] == 'High']['location'].value_counts()
        if len(high_risk_locations) > 0:
            print(f"\n🔥 High Risk Days by Location:")
            for location, count in high_risk_locations.items():
                print(f"   {location}: {count} high-risk days")
        
        self.insights['location_risks'] = location_analysis.to_dict('records')
    
    def analyze_temporal_patterns(self):
        """Analyze temporal patterns in climate risk."""
        print("\n📅 TEMPORAL PATTERN ANALYSIS")
        print("=" * 50)
        
        # Monthly patterns
        monthly_risk = self.df.groupby('month').agg({
            'climate_risk_score': ['mean', 'max'],
            'temperature_c': 'mean',
            'precipitation_mm': 'mean'
        }).round(2)
        
        monthly_risk.columns = ['_'.join(col).strip() for col in monthly_risk.columns]
        
        print("📆 Monthly Risk Patterns:")
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        for month in range(1, 13):
            month_data = monthly_risk.loc[month]
            avg_risk = month_data['climate_risk_score_mean']
            max_risk = month_data['climate_risk_score_max']
            avg_temp = month_data['temperature_c_mean']
            avg_rain = month_data['precipitation_mm_mean']
            
            print(f"   {month_names[month-1]}: Avg Risk {avg_risk:.1f}, Max Risk {max_risk:.1f}, "
                  f"Avg Temp {avg_temp:.1f}°C, Avg Rain {avg_rain:.1f}mm")
        
        # Seasonal patterns
        seasonal_risk = self.df.groupby('month').agg({
            'climate_risk_score': 'mean',
            'temperature_c': 'mean',
            'precipitation_mm': 'mean'
        }).round(2)
        
        # Define seasons
        seasons = {
            'Winter': [12, 1, 2],
            'Spring': [3, 4, 5],
            'Summer': [6, 7, 8],
            'Fall': [9, 10, 11]
        }
        
        print(f"\n🍂 Seasonal Risk Patterns:")
        for season, months in seasons.items():
            season_data = seasonal_risk.loc[months]
            avg_risk = season_data['climate_risk_score'].mean()
            avg_temp = season_data['temperature_c'].mean()
            avg_rain = season_data['precipitation_mm'].mean()
            
            print(f"   {season}: Avg Risk {avg_risk:.1f}, Avg Temp {avg_temp:.1f}°C, Avg Rain {avg_rain:.1f}mm")
        
        # Yearly trends
        yearly_risk = self.df.groupby('year').agg({
            'climate_risk_score': 'mean',
            'temperature_c': 'mean',
            'precipitation_mm': 'mean'
        }).round(2)
        
        print(f"\n📈 Yearly Trends:")
        for year, data in yearly_risk.iterrows():
            print(f"   {year}: Avg Risk {data['climate_risk_score']:.1f}, "
                  f"Avg Temp {data['temperature_c']:.1f}°C, Avg Rain {data['precipitation_mm']:.1f}mm")
        
        self.insights['temporal_patterns'] = {
            'monthly': monthly_risk.to_dict(),
            'seasonal': {season: seasonal_risk.loc[months].mean().to_dict() 
                        for season, months in seasons.items()},
            'yearly': yearly_risk.to_dict()
        }
    
    def analyze_extreme_events(self):
        """Analyze extreme climate events."""
        print("\n⚠️ EXTREME EVENT ANALYSIS")
        print("=" * 50)
        
        # Heat waves (consecutive high temperature days)
        heat_waves = self.df[self.df['heat_risk'] == 1]
        if len(heat_waves) > 0:
            print(f"🌡️ Heat Wave Events:")
            print(f"   Total heat risk days: {len(heat_waves):,}")
            print(f"   Most affected location: {heat_waves['location'].value_counts().index[0]}")
            print(f"   Highest temperature: {heat_waves['temperature_c'].max():.1f}°C")
        
        # Drought events
        drought_events = self.df[self.df['drought_risk'] == 1]
        if len(drought_events) > 0:
            print(f"\n🏜️ Drought Events:")
            print(f"   Total drought risk days: {len(drought_events):,}")
            print(f"   Most affected location: {drought_events['location'].value_counts().index[0]}")
        
        # Flood events
        flood_events = self.df[self.df['flood_risk'] == 1]
        if len(flood_events) > 0:
            print(f"\n🌊 Flood Events:")
            print(f"   Total flood risk days: {len(flood_events):,}")
            print(f"   Most affected location: {flood_events['location'].value_counts().index[0]}")
            print(f"   Highest precipitation: {flood_events['precipitation_mm'].max():.1f}mm")
        
        # High risk events
        high_risk_events = self.df[self.df['risk_level'] == 'High']
        if len(high_risk_events) > 0:
            print(f"\n🚨 High Risk Events:")
            print(f"   Total high risk days: {len(high_risk_events):,}")
            print(f"   Most affected location: {high_risk_events['location'].value_counts().index[0]}")
            
            # Analyze high risk patterns
            high_risk_by_month = high_risk_events['month'].value_counts().sort_index()
            print(f"   High risk by month: {high_risk_by_month.to_dict()}")
        
        self.insights['extreme_events'] = {
            'heat_waves': len(heat_waves),
            'drought_events': len(drought_events),
            'flood_events': len(flood_events),
            'high_risk_events': len(high_risk_events)
        }
    
    def generate_recommendations(self):
        """Generate actionable recommendations."""
        print("\n💡 CLIMATE RISK RECOMMENDATIONS")
        print("=" * 50)
        
        recommendations = []
        
        # Location-based recommendations
        location_risks = self.df.groupby('location')['climate_risk_score'].mean().sort_values(ascending=False)
        high_risk_locations = location_risks.head(3)
        
        print("🏙️ High Priority Locations:")
        for location, avg_risk in high_risk_locations.items():
            print(f"   {location} (Avg Risk: {avg_risk:.1f})")
            recommendations.append(f"Implement enhanced monitoring and early warning systems for {location}")
        
        # Seasonal recommendations
        monthly_risk = self.df.groupby('month')['climate_risk_score'].mean()
        high_risk_months = monthly_risk.nlargest(3)
        
        print(f"\n📅 High Risk Periods:")
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        for month, risk in high_risk_months.items():
            print(f"   {month_names[month-1]} (Avg Risk: {risk:.1f})")
            recommendations.append(f"Increase preparedness measures during {month_names[month-1]}")
        
        # Risk type recommendations
        risk_types = {
            'heat_risk': self.df['heat_risk'].sum(),
            'drought_risk': self.df['drought_risk'].sum(),
            'flood_risk': self.df['flood_risk'].sum()
        }
        
        dominant_risk = max(risk_types, key=risk_types.get)
        print(f"\n⚠️ Dominant Risk Type: {dominant_risk.replace('_', ' ').title()}")
        
        if dominant_risk == 'heat_risk':
            recommendations.append("Implement heat wave early warning systems and cooling centers")
        elif dominant_risk == 'drought_risk':
            recommendations.append("Develop water conservation strategies and drought monitoring")
        elif dominant_risk == 'flood_risk':
            recommendations.append("Enhance flood monitoring and emergency response systems")
        
        print(f"\n📋 Actionable Recommendations:")
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec}")
        
        self.insights['recommendations'] = recommendations
    
    def create_summary_report(self):
        """Create a comprehensive summary report."""
        print("\n📄 CLIMATE RISK SUMMARY REPORT")
        print("=" * 60)
        
        # Key statistics
        total_days = len(self.df)
        high_risk_days = len(self.df[self.df['risk_level'] == 'High'])
        avg_risk = self.df['climate_risk_score'].mean()
        
        print(f"📊 Key Statistics:")
        print(f"   Total days analyzed: {total_days:,}")
        print(f"   High risk days: {high_risk_days:,} ({high_risk_days/total_days*100:.1f}%)")
        print(f"   Average risk score: {avg_risk:.2f}")
        print(f"   Locations monitored: {self.df['location'].nunique()}")
        print(f"   Date range: {self.df['date'].min().date()} to {self.df['date'].max().date()}")
        
        # Top insights
        print(f"\n🔍 Top Insights:")
        print(f"   1. {self.df['location'].value_counts().index[0]} has the most high-risk days")
        print(f"   2. {self.df.groupby('month')['climate_risk_score'].mean().idxmax()} is the highest risk month")
        print(f"   3. {self.df['climate_risk_score'].max():.1f} is the maximum risk score recorded")
        print(f"   4. {self.df['temperature_c'].max():.1f}°C is the highest temperature recorded")
        print(f"   5. {self.df['precipitation_mm'].max():.1f}mm is the highest daily rainfall")
        
        # Save insights to file
        with open("data/sample_climate/climate_risk_insights.json", "w") as f:
            json.dump(self.insights, f, indent=2, default=str)
        
        print(f"\n💾 Insights saved to: data/sample_climate/climate_risk_insights.json")
    
    def run_analysis(self):
        """Run complete climate risk analysis."""
        print("🔍 CLIMARIS - Climate Risk Analysis")
        print("=" * 60)
        
        # Load data
        self.load_data()
        
        # Run analyses
        self.analyze_risk_distribution()
        self.analyze_location_risks()
        self.analyze_temporal_patterns()
        self.analyze_extreme_events()
        self.generate_recommendations()
        self.create_summary_report()
        
        print("\n🎉 ANALYSIS COMPLETE!")
        print("=" * 60)
        print("📁 Results saved to data/sample_climate/")
        print("🌐 Ready for GeoServer visualization and ML model deployment!")

def main():
    """Main analysis function."""
    analyzer = ClimateRiskAnalyzer()
    analyzer.run_analysis()

if __name__ == "__main__":
    main()
