#!/usr/bin/env python3
"""
Train custom ML models with climate data for climate risk analysis.
Uses the generated sample climate data to train and evaluate models.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, r2_score, classification_report, confusion_matrix
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam
import torch
import torch.nn as nn
import torch.optim as optim
from torch_geometric.nn import GCNConv, global_mean_pool
from torch_geometric.data import Data, DataLoader
import mlflow
import mlflow.sklearn
import mlflow.tensorflow
import mlflow.pytorch
import warnings
warnings.filterwarnings('ignore')

class ClimateRiskPredictor:
    """Climate risk prediction using multiple ML approaches."""
    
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
        
        # Store indices for later use
        self.train_indices = np.arange(len(self.X_train))
        self.test_indices = np.arange(len(self.X_train), len(self.X))
        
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
                self.y_risk_level[self.train_indices]
            )
            y_test_class = self.label_encoder.transform(
                self.y_risk_level[self.test_indices]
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
    
    def train_lstm_model(self):
        """Train LSTM for time series climate prediction."""
        print("🧠 Training LSTM Model...")
        
        with mlflow.start_run(run_name="LSTM_ClimatePrediction"):
            # Prepare time series data
            locations = self.df['location'].unique()
            sequences = []
            targets = []
            
            for location in locations:
                loc_data = self.df[self.df['location'] == location].sort_values('date')
                if len(loc_data) < 30:  # Need at least 30 days for sequence
                    continue
                
                # Create sequences
                for i in range(29, len(loc_data)):
                    seq = loc_data.iloc[i-29:i][['temperature_c', 'precipitation_mm']].values
                    target = loc_data.iloc[i]['climate_risk_score']
                    sequences.append(seq)
                    targets.append(target)
            
            if len(sequences) == 0:
                print("   ⚠️ Not enough data for LSTM training")
                return
            
            X_seq = np.array(sequences)
            y_seq = np.array(targets)
            
            # Split data
            X_train_seq, X_test_seq, y_train_seq, y_test_seq = train_test_split(
                X_seq, y_seq, test_size=0.2, random_state=42
            )
            
            # Build LSTM model
            model = Sequential([
                LSTM(50, return_sequences=True, input_shape=(29, 2)),
                Dropout(0.2),
                LSTM(50, return_sequences=False),
                Dropout(0.2),
                Dense(25),
                Dense(1)
            ])
            
            model.compile(optimizer=Adam(learning_rate=0.001), loss='mse', metrics=['mae'])
            
            # Train model
            history = model.fit(
                X_train_seq, y_train_seq,
                epochs=50,
                batch_size=32,
                validation_data=(X_test_seq, y_test_seq),
                verbose=0
            )
            
            # Evaluate
            test_loss, test_mae = model.evaluate(X_test_seq, y_test_seq, verbose=0)
            y_pred = model.predict(X_test_seq, verbose=0)
            mse = mean_squared_error(y_test_seq, y_pred)
            r2 = r2_score(y_test_seq, y_pred)
            
            print(f"   Test Loss: {test_loss:.4f}")
            print(f"   Test MAE: {test_mae:.4f}")
            print(f"   MSE: {mse:.4f}")
            print(f"   R²: {r2:.4f}")
            
            # Log to MLflow
            mlflow.tensorflow.log_model(model, "model")
            mlflow.log_metric("test_loss", test_loss)
            mlflow.log_metric("test_mae", test_mae)
            mlflow.log_metric("mse", mse)
            mlflow.log_metric("r2", r2)
            
            self.models['lstm'] = model
            self.results['lstm'] = {
                'test_loss': test_loss,
                'test_mae': test_mae,
                'mse': mse,
                'r2': r2
            }
    
    def train_gnn_model(self):
        """Train Graph Neural Network for spatial climate analysis."""
        print("🕸️ Training GNN Model...")
        
        with mlflow.start_run(run_name="GNN_SpatialClimate"):
            # Create graph data
            locations = self.df['location'].unique()
            location_data = self.df.groupby('location').agg({
                'latitude': 'first',
                'longitude': 'first',
                'temperature_c': 'mean',
                'precipitation_mm': 'mean',
                'climate_risk_score': 'mean'
            }).reset_index()
            
            # Create node features
            node_features = location_data[['latitude', 'longitude', 'temperature_c', 'precipitation_mm']].values
            node_features = torch.FloatTensor(node_features)
            
            # Create edges (connect nearby locations)
            edge_list = []
            for i in range(len(locations)):
                for j in range(i+1, len(locations)):
                    # Calculate distance
                    lat1, lon1 = location_data.iloc[i]['latitude'], location_data.iloc[i]['longitude']
                    lat2, lon2 = location_data.iloc[j]['latitude'], location_data.iloc[j]['longitude']
                    distance = np.sqrt((lat1-lat2)**2 + (lon1-lon2)**2)
                    
                    # Connect if within reasonable distance
                    if distance < 50:  # degrees
                        edge_list.append([i, j])
                        edge_list.append([j, i])  # undirected
            
            edge_index = torch.LongTensor(edge_list).t().contiguous() if edge_list else torch.LongTensor([[0], [0]])
            
            # Create targets
            targets = torch.FloatTensor(location_data['climate_risk_score'].values)
            
            # Create PyTorch Geometric data
            data = Data(x=node_features, edge_index=edge_index, y=targets)
            
            if edge_index.size(1) == 0:
                print("   ⚠️ No spatial connections found for GNN")
                return
            
            # Build GNN model
            class ClimateGNN(nn.Module):
                def __init__(self):
                    super(ClimateGNN, self).__init__()
                    self.conv1 = GCNConv(4, 16)
                    self.conv2 = GCNConv(16, 32)
                    self.fc = nn.Linear(32, 1)
                    
                def forward(self, x, edge_index):
                    x = torch.relu(self.conv1(x, edge_index))
                    x = torch.relu(self.conv2(x, edge_index))
                    x = global_mean_pool(x, torch.zeros(x.size(0), dtype=torch.long))
                    return self.fc(x)
            
            model = ClimateGNN()
            optimizer = optim.Adam(model.parameters(), lr=0.01)
            criterion = nn.MSELoss()
            
            # Train model
            model.train()
            for epoch in range(100):
                optimizer.zero_grad()
                out = model(data.x, data.edge_index)
                loss = criterion(out.squeeze(), data.y)
                loss.backward()
                optimizer.step()
                
                if epoch % 20 == 0:
                    print(f"   Epoch {epoch}, Loss: {loss.item():.4f}")
            
            # Evaluate
            model.eval()
            with torch.no_grad():
                pred = model(data.x, data.edge_index)
                mse = criterion(pred.squeeze(), data.y).item()
                r2 = r2_score(data.y.numpy(), pred.squeeze().numpy())
            
            print(f"   Final MSE: {mse:.4f}")
            print(f"   R²: {r2:.4f}")
            
            # Log to MLflow
            mlflow.pytorch.log_model(model, "model")
            mlflow.log_metric("mse", mse)
            mlflow.log_metric("r2", r2)
            
            self.models['gnn'] = model
            self.results['gnn'] = {'mse': mse, 'r2': r2}
    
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
    
    def run_training(self):
        """Run complete training pipeline."""
        print("🚀 CLIMARIS - Climate Risk ML Training")
        print("=" * 60)
        
        # Set MLflow experiment
        mlflow.set_experiment("climaris_climate_risk")
        
        # Load and prepare data
        self.load_data()
        self.prepare_features()
        
        # Train models
        self.train_random_forest_regressor()
        self.train_random_forest_classifier()
        self.train_lstm_model()
        self.train_gnn_model()
        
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
    predictor = ClimateRiskPredictor()
    predictor.run_training()

if __name__ == "__main__":
    main()
