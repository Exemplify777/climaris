#!/usr/bin/env python3
"""
Simplified climate model training focusing on working models.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, r2_score, classification_report
import mlflow
import mlflow.sklearn
import warnings
warnings.filterwarnings('ignore')

class SimpleClimatePredictor:
    """Simplified climate risk prediction."""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.models = {}
        self.results = {}
        
    def load_data(self):
        """Load and prepare climate data."""
        print("📊 Loading climate data...")
        
        # Load climate risk data
        self.df = pd.read_csv("data/sample_climate/climate_risk_data.csv")
        self.df['date'] = pd.to_datetime(self.df['date'])
        
        # Create additional features
        self.df['year'] = self.df['date'].dt.year
        self.df['month'] = self.df['date'].dt.month
        self.df['day_of_year'] = self.df['date'].dt.dayofyear
        self.df['season'] = self.df['month'].map({12:0, 1:0, 2:0,  # Winter
                                                 3:1, 4:1, 5:1,   # Spring
                                                 6:2, 7:2, 8:2,   # Summer
                                                 9:3, 10:3, 11:3}) # Fall
        
        # Encode location
        self.df['location_encoded'] = self.label_encoder.fit_transform(self.df['location'])
        
        print(f"✅ Loaded {len(self.df)} records from {self.df['location'].nunique()} locations")
        return self.df
    
    def prepare_features(self):
        """Prepare features for ML models."""
        print("🔧 Preparing features...")
        
        # Feature columns
        feature_cols = [
            'latitude', 'longitude', 'temperature_c', 'precipitation_mm',
            'year', 'month', 'day_of_year', 'season', 'location_encoded'
        ]
        
        self.X = self.df[feature_cols].values
        self.y_risk_score = self.df['climate_risk_score'].values
        self.y_risk_level = self.df['risk_level'].values
        
        # Split data
        self.X_train, self.X_test, self.y_train_risk, self.y_test_risk = train_test_split(
            self.X, self.y_risk_score, test_size=0.2, random_state=42
        )
        
        # Scale features
        self.X_train_scaled = self.scaler.fit_transform(self.X_train)
        self.X_test_scaled = self.scaler.transform(self.X_test)
        
        print(f"✅ Features prepared: {self.X.shape[1]} features, {len(self.X)} samples")
        print(f"   Training: {len(self.X_train)}, Testing: {len(self.X_test)}")
    
    def train_random_forest_regressor(self):
        """Train Random Forest for risk score prediction."""
        print("🌲 Training Random Forest Regressor...")
        
        with mlflow.start_run(run_name="RandomForest_RiskScore"):
            # Train model
            rf_reg = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
            rf_reg.fit(self.X_train_scaled, self.y_train_risk)
            
            # Predictions
            y_pred = rf_reg.predict(self.X_test_scaled)
            
            # Metrics
            mse = mean_squared_error(self.y_test_risk, y_pred)
            r2 = r2_score(self.y_test_risk, y_pred)
            
            print(f"   MSE: {mse:.4f}")
            print(f"   R²: {r2:.4f}")
            
            # Log to MLflow
            mlflow.sklearn.log_model(rf_reg, "model")
            mlflow.log_metric("mse", mse)
            mlflow.log_metric("r2", r2)
            mlflow.log_param("n_estimators", 100)
            mlflow.log_param("max_depth", 10)
            
            self.models['rf_regressor'] = rf_reg
            self.results['rf_regressor'] = {'mse': mse, 'r2': r2}
    
    def train_random_forest_classifier(self):
        """Train Random Forest for risk level classification."""
        print("🌲 Training Random Forest Classifier...")
        
        with mlflow.start_run(run_name="RandomForest_RiskLevel"):
            # Prepare classification data
            y_train_class = self.label_encoder.fit_transform(
                self.y_risk_level[:len(self.X_train)]
            )
            y_test_class = self.label_encoder.transform(
                self.y_risk_level[len(self.X_train):]
            )
            
            # Train model
            rf_clf = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
            rf_clf.fit(self.X_train_scaled, y_train_class)
            
            # Predictions
            y_pred = rf_clf.predict(self.X_test_scaled)
            
            # Metrics
            accuracy = rf_clf.score(self.X_test_scaled, y_test_class)
            report = classification_report(y_test_class, y_pred, output_dict=True)
            
            print(f"   Accuracy: {accuracy:.4f}")
            print(f"   Precision: {report['weighted avg']['precision']:.4f}")
            print(f"   Recall: {report['weighted avg']['recall']:.4f}")
            
            # Log to MLflow
            mlflow.sklearn.log_model(rf_clf, "model")
            mlflow.log_metric("accuracy", accuracy)
            mlflow.log_metric("precision", report['weighted avg']['precision'])
            mlflow.log_metric("recall", report['weighted avg']['recall'])
            
            self.models['rf_classifier'] = rf_clf
            self.results['rf_classifier'] = {
                'accuracy': accuracy,
                'precision': report['weighted avg']['precision'],
                'recall': report['weighted avg']['recall']
            }
    
    def generate_insights(self):
        """Generate insights from trained models."""
        print("\n🔍 GENERATING CLIMATE RISK INSIGHTS")
        print("=" * 50)
        
        # Feature importance from Random Forest
        if 'rf_regressor' in self.models:
            rf = self.models['rf_regressor']
            feature_names = [
                'latitude', 'longitude', 'temperature_c', 'precipitation_mm',
                'year', 'month', 'day_of_year', 'season', 'location_encoded'
            ]
            importance = rf.feature_importances_
            
            print("🌲 Random Forest Feature Importance:")
            for name, imp in zip(feature_names, importance):
                print(f"   {name}: {imp:.4f}")
        
        # Risk level distribution
        risk_dist = self.df['risk_level'].value_counts()
        print(f"\n⚠️ Risk Level Distribution:")
        for level, count in risk_dist.items():
            percentage = (count / len(self.df)) * 100
            print(f"   {level}: {count:,} ({percentage:.1f}%)")
        
        # High risk locations
        high_risk = self.df[self.df['risk_level'] == 'High']
        if len(high_risk) > 0:
            high_risk_locations = high_risk['location'].value_counts()
            print(f"\n🔥 High Risk Locations:")
            for location, count in high_risk_locations.items():
                print(f"   {location}: {count} high-risk days")
        
        # Temperature trends
        temp_trends = self.df.groupby(['location', 'year'])['temperature_c'].mean().reset_index()
        print(f"\n🌡️ Temperature Trends by Location:")
        for location in temp_trends['location'].unique():
            loc_data = temp_trends[temp_trends['location'] == location]
            if len(loc_data) > 1:
                trend = loc_data['temperature_c'].iloc[-1] - loc_data['temperature_c'].iloc[0]
                print(f"   {location}: {trend:+.2f}°C change over time")
        
        # Climate risk patterns
        print(f"\n📊 Climate Risk Patterns:")
        monthly_risk = self.df.groupby('month')['climate_risk_score'].mean()
        print(f"   Highest risk months: {monthly_risk.nlargest(3).index.tolist()}")
        print(f"   Lowest risk months: {monthly_risk.nsmallest(3).index.tolist()}")
        
        # Location risk summary
        location_risk = self.df.groupby('location').agg({
            'climate_risk_score': ['mean', 'max'],
            'temperature_c': ['mean', 'max'],
            'precipitation_mm': ['mean', 'max']
        }).round(2)
        
        print(f"\n🌍 Location Risk Summary:")
        for location in location_risk.index:
            avg_risk = location_risk.loc[location, ('climate_risk_score', 'mean')]
            max_risk = location_risk.loc[location, ('climate_risk_score', 'max')]
            avg_temp = location_risk.loc[location, ('temperature_c', 'mean')]
            max_temp = location_risk.loc[location, ('temperature_c', 'max')]
            print(f"   {location}: Avg Risk {avg_risk:.1f}, Max Risk {max_risk:.1f}, Avg Temp {avg_temp:.1f}°C, Max Temp {max_temp:.1f}°C")
    
    def run_training(self):
        """Run complete training pipeline."""
        print("🚀 CLIMARIS - Simplified Climate Risk ML Training")
        print("=" * 60)
        
        # Set MLflow experiment
        mlflow.set_experiment("climaris_climate_risk_simple")
        
        # Load and prepare data
        self.load_data()
        self.prepare_features()
        
        # Train models
        self.train_random_forest_regressor()
        self.train_random_forest_classifier()
        
        # Generate insights
        self.generate_insights()
        
        print("\n🎉 TRAINING COMPLETE!")
        print("=" * 60)
        print("📊 Model Performance Summary:")
        for model_name, metrics in self.results.items():
            print(f"\n{model_name.upper()}:")
            for metric, value in metrics.items():
                print(f"   {metric}: {value:.4f}")
        
        print(f"\n🌐 View results in MLflow: http://localhost:5000/")
        print("📁 Models saved and ready for deployment!")

def main():
    """Main training function."""
    predictor = SimpleClimatePredictor()
    predictor.run_training()

if __name__ == "__main__":
    main()
