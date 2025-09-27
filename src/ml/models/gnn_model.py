"""
GNN Model for Climate Spatial Relationship Analysis

This module implements a Graph Neural Network model for analyzing
spatial relationships in climate data.
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple, List
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, GATConv, global_mean_pool, global_max_pool
from torch_geometric.data import Data, DataLoader
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import mlflow
import mlflow.pytorch
from datetime import datetime
import os
import networkx as nx
from scipy.spatial.distance import pdist, squareform

logger = logging.getLogger(__name__)


class ClimateGNN(nn.Module):
    """Graph Neural Network for climate spatial analysis"""
    
    def __init__(self, input_dim: int, hidden_dim: int = 64, output_dim: int = 1, 
                 num_layers: int = 3, dropout: float = 0.2, conv_type: str = 'gcn'):
        """
        Initialize the GNN model
        
        Args:
            input_dim: Input feature dimension
            hidden_dim: Hidden layer dimension
            output_dim: Output dimension
            num_layers: Number of GNN layers
            dropout: Dropout rate
            conv_type: Type of convolution ('gcn' or 'gat')
        """
        super(ClimateGNN, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        self.num_layers = num_layers
        self.dropout = dropout
        self.conv_type = conv_type
        
        # GNN layers
        self.convs = nn.ModuleList()
        
        # First layer
        if conv_type == 'gcn':
            self.convs.append(GCNConv(input_dim, hidden_dim))
        elif conv_type == 'gat':
            self.convs.append(GATConv(input_dim, hidden_dim, heads=4, dropout=dropout))
        else:
            raise ValueError(f"Unsupported conv_type: {conv_type}")
        
        # Hidden layers
        for _ in range(num_layers - 2):
            if conv_type == 'gcn':
                self.convs.append(GCNConv(hidden_dim, hidden_dim))
            elif conv_type == 'gat':
                self.convs.append(GATConv(hidden_dim, hidden_dim, heads=4, dropout=dropout))
        
        # Last layer
        if conv_type == 'gcn':
            self.convs.append(GCNConv(hidden_dim, hidden_dim))
        elif conv_type == 'gat':
            self.convs.append(GATConv(hidden_dim, hidden_dim, heads=1, concat=False, dropout=dropout))
        
        # Output layers
        self.fc1 = nn.Linear(hidden_dim, hidden_dim // 2)
        self.fc2 = nn.Linear(hidden_dim // 2, output_dim)
        
        # Batch normalization
        self.batch_norms = nn.ModuleList([
            nn.BatchNorm1d(hidden_dim) for _ in range(num_layers)
        ])
    
    def forward(self, data):
        """
        Forward pass
        
        Args:
            data: PyTorch Geometric Data object
            
        Returns:
            Model output
        """
        x, edge_index, batch = data.x, data.edge_index, data.batch
        
        # GNN layers
        for i, conv in enumerate(self.convs):
            x = conv(x, edge_index)
            x = self.batch_norms[i](x)
            x = F.relu(x)
            x = F.dropout(x, p=self.dropout, training=self.training)
        
        # Global pooling
        x = global_mean_pool(x, batch)
        
        # Output layers
        x = F.relu(self.fc1(x))
        x = F.dropout(x, p=self.dropout, training=self.training)
        x = self.fc2(x)
        
        return x


class ClimateRiskGNN:
    """GNN model for climate risk spatial analysis"""
    
    def __init__(self, **kwargs):
        """
        Initialize the GNN model
        
        Args:
            **kwargs: Model parameters
        """
        # Default parameters
        default_params = {
            'hidden_dim': 64,
            'num_layers': 3,
            'dropout': 0.2,
            'conv_type': 'gcn',
            'learning_rate': 0.001,
            'batch_size': 32,
            'epochs': 100,
            'patience': 10,
            'distance_threshold': 100.0,  # km
            'max_neighbors': 10
        }
        
        # Update with provided parameters
        default_params.update(kwargs)
        
        # Validate parameters
        if default_params['distance_threshold'] <= 0:
            raise ValueError("distance_threshold must be positive")
        if default_params['max_neighbors'] <= 0:
            raise ValueError("max_neighbors must be positive")
        if default_params['conv_type'] not in ['gcn', 'gat']:
            raise ValueError("conv_type must be 'gcn' or 'gat'")
        if not (0 <= default_params['dropout'] <= 1):
            raise ValueError("dropout must be between 0 and 1")
        if default_params['learning_rate'] <= 0:
            raise ValueError("learning_rate must be positive")
        
        self.params = default_params
        
        # Model components
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_names = None
        self.is_fitted = False
        
        # Device
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
    
    def create_spatial_graph(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create spatial graph from coordinates
        
        Args:
            df: DataFrame with latitude and longitude columns
            
        Returns:
            Tuple of (edge_index, edge_weights)
        """
        # Extract coordinates
        coords = df[['latitude', 'longitude']].values
        
        # Calculate pairwise distances
        distances = pdist(coords, metric='euclidean')
        distance_matrix = squareform(distances)
        
        # Create adjacency matrix based on distance threshold
        threshold = self.params['distance_threshold']
        adjacency = distance_matrix <= threshold
        
        # Limit number of neighbors
        max_neighbors = self.params['max_neighbors']
        for i in range(len(adjacency)):
            neighbors = np.where(adjacency[i])[0]
            if len(neighbors) > max_neighbors:
                # Keep closest neighbors
                neighbor_distances = distance_matrix[i, neighbors]
                closest_indices = np.argsort(neighbor_distances)[:max_neighbors]
                adjacency[i] = False
                adjacency[i, neighbors[closest_indices]] = True
        
        # Remove self-loops
        np.fill_diagonal(adjacency, False)
        
        # Convert to edge index format
        edge_index = np.array(np.where(adjacency)).T
        edge_weights = distance_matrix[edge_index[:, 0], edge_index[:, 1]]
        
        return edge_index, edge_weights
    
    def prepare_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Prepare features for the GNN model
        
        Args:
            df: Input DataFrame
            
        Returns:
            Feature array
        """
        # Select numerical features
        numerical_features = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Remove non-feature columns
        exclude_cols = ['id', 'location_id', 'timestamp', 'quality_score']
        feature_cols = [col for col in numerical_features if col not in exclude_cols]
        
        # Create temporal features if timestamp is available
        if 'timestamp' in df.columns:
            df = df.copy()
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.dayofweek
            df['month'] = df['timestamp'].dt.month
            df['day_of_year'] = df['timestamp'].dt.dayofyear
            df['season'] = df['timestamp'].dt.month % 12 // 3 + 1
            
            # Add to feature columns
            feature_cols.extend(['hour', 'day_of_week', 'month', 'day_of_year', 'season'])
        
        # Create spatial features (only if latitude/longitude exist)
        if 'latitude' in df.columns and 'longitude' in df.columns:
            df['distance_from_mean'] = np.sqrt(
                (df['latitude'] - df['latitude'].mean())**2 + 
                (df['longitude'] - df['longitude'].mean())**2
            )
            feature_cols.append('distance_from_mean')
        
        # Create interaction features (only if columns exist)
        if 'value' in df.columns and 'elevation' in df.columns:
            df['temp_elevation_interaction'] = df['value'] * df['elevation']
            feature_cols.append('temp_elevation_interaction')
        
        # Filter available features
        available_features = [col for col in feature_cols if col in df.columns]
        self.feature_names = available_features
        
        # Extract features
        features = df[available_features].fillna(0).values
        
        return features
    
    def create_graph_data(self, df: pd.DataFrame, target_col: str = None) -> List[Data]:
        """
        Create PyTorch Geometric Data objects for each sample
        
        Args:
            df: Input DataFrame or numpy array
            target_col: Target column name
            
        Returns:
            List of Data objects
        """
        # Convert numpy array to DataFrame if needed
        if isinstance(df, np.ndarray):
            # Create a DataFrame with generic column names
            columns = [f'feature_{i}' for i in range(df.shape[1])]
            df = pd.DataFrame(df, columns=columns)
        
        data_list = []
        
        for i in range(len(df)):
            # Create a single-node graph for each sample
            sample_df = df.iloc[[i]]
            sample_features = self.prepare_features(sample_df)
            
            # Scale features
            features_scaled = self.scaler.fit_transform(sample_features)
            
            # Create a simple self-loop for single sample
            edge_index = torch.tensor([[0], [0]], dtype=torch.long)
            edge_weights = torch.tensor([1.0], dtype=torch.float)
            
            # Convert to PyTorch tensors
            x = torch.FloatTensor(features_scaled)
            
            # Create target if provided
            y = None
            if target_col and target_col in df.columns:
                y = torch.FloatTensor([df.iloc[i][target_col]])
            
            # Create Data object
            data = Data(
                x=x,
                edge_index=edge_index,
                edge_attr=edge_weights.unsqueeze(1),
                y=y
            )
            data_list.append(data)
        
        return data_list
    
    def fit(self, df: pd.DataFrame, target_col: str = None) -> Dict[str, Any]:
        """
        Fit the GNN model
        
        Args:
            df: Training DataFrame
            target_col: Target column name
            
        Returns:
            Dictionary with training results
        """
        logger.info(f"Starting GNN training with {len(df)} samples")
        
        # Create graph data
        data_list = self.create_graph_data(df, target_col)
        
        # Create data loader
        loader = DataLoader(data_list, batch_size=self.params['batch_size'], shuffle=True)
        
        # Initialize model
        input_dim = data_list[0].x.shape[1]
        self.model = ClimateGNN(
            input_dim=input_dim,
            hidden_dim=self.params['hidden_dim'],
            output_dim=1,
            num_layers=self.params['num_layers'],
            dropout=self.params['dropout'],
            conv_type=self.params['conv_type']
        ).to(self.device)
        
        # Loss function and optimizer
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=self.params['learning_rate'])
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode='min', factor=0.5, patience=5, min_lr=1e-6
        )
        
        # Training loop
        best_loss = float('inf')
        patience_counter = 0
        train_losses = []
        
        for epoch in range(self.params['epochs']):
            self.model.train()
            total_loss = 0
            
            for batch in loader:
                batch = batch.to(self.device)
                
                # Forward pass
                optimizer.zero_grad()
                output = self.model(batch)
                loss = criterion(output.squeeze(), batch.y)
                
                # Backward pass
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
            
            avg_loss = total_loss / len(loader)
            train_losses.append(avg_loss)
            
            # Learning rate scheduling
            scheduler.step(avg_loss)
            
            # Early stopping
            if avg_loss < best_loss:
                best_loss = avg_loss
                patience_counter = 0
                # Save best model
                torch.save(self.model.state_dict(), 'best_gnn_model.pth')
            else:
                patience_counter += 1
                if patience_counter >= self.params['patience']:
                    logger.info(f"Early stopping at epoch {epoch}")
                    break
            
            if epoch % 10 == 0:
                logger.info(f"Epoch {epoch}: Loss = {avg_loss:.4f}")
        
        # Load best model
        self.model.load_state_dict(torch.load('best_gnn_model.pth'))
        
        # Calculate metrics
        self.model.eval()
        predictions = []
        targets = []
        
        with torch.no_grad():
            for batch in loader:
                batch = batch.to(self.device)
                output = self.model(batch)
                predictions.extend(output.squeeze().cpu().numpy())
                targets.extend(batch.y.cpu().numpy())
        
        predictions = np.array(predictions)
        targets = np.array(targets)
        
        metrics = {
            'train_mse': mean_squared_error(targets, predictions),
            'train_mae': mean_absolute_error(targets, predictions),
            'train_r2': r2_score(targets, predictions)
        }
        
        self.is_fitted = True
        
        logger.info(f"Training completed. Train MSE: {metrics['train_mse']:.4f}")
        
        return {
            'metrics': metrics,
            'train_losses': train_losses,
            'feature_names': self.feature_names,
            'n_samples': len(df),
            'n_features': len(self.feature_names),
            'n_edges': data_list[0].edge_index.shape[1]
        }
    
    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """
        Make predictions
        
        Args:
            df: Input DataFrame
            
        Returns:
            Predictions array
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before making predictions")
        
        # Create graph data
        data_list = self.create_graph_data(df)
        
        # Create data loader
        loader = DataLoader(data_list, batch_size=self.params['batch_size'], shuffle=False)
        
        # Make predictions
        self.model.eval()
        predictions = []
        
        with torch.no_grad():
            for batch in loader:
                batch = batch.to(self.device)
                output = self.model(batch)
                predictions.extend(output.squeeze().cpu().numpy())
        
        return np.array(predictions)
    
    def predict_spatial_risk(self, df: pd.DataFrame, risk_threshold: float = 0.5) -> Dict[str, Any]:
        """
        Predict spatial climate risk
        
        Args:
            df: Input DataFrame
            risk_threshold: Threshold for high risk classification
            
        Returns:
            Dictionary with risk predictions and analysis
        """
        predictions = self.predict(df)
        
        # Calculate risk scores
        risk_scores = predictions.flatten()
        high_risk_mask = risk_scores > risk_threshold
        
        # Spatial analysis
        coords = df[['latitude', 'longitude']].values
        high_risk_coords = coords[high_risk_mask]
        
        # Calculate risk clusters
        risk_clusters = []
        if len(high_risk_coords) > 0:
            # Simple clustering based on distance
            from sklearn.cluster import DBSCAN
            clustering = DBSCAN(eps=50, min_samples=3).fit(high_risk_coords)
            cluster_labels = clustering.labels_
            
            for label in set(cluster_labels):
                if label != -1:  # Skip noise points
                    cluster_points = high_risk_coords[cluster_labels == label]
                    cluster_center = cluster_points.mean(axis=0)
                    cluster_radius = np.max(np.linalg.norm(cluster_points - cluster_center, axis=1))
                    risk_clusters.append({
                        'center': cluster_center,
                        'radius': cluster_radius,
                        'size': len(cluster_points),
                        'avg_risk': risk_scores[high_risk_mask][cluster_labels == label].mean()
                    })
        
        return {
            'predictions': predictions,
            'risk_scores': risk_scores,
            'high_risk_locations': high_risk_coords,
            'risk_clusters': risk_clusters,
            'risk_statistics': {
                'mean_risk': risk_scores.mean(),
                'std_risk': risk_scores.std(),
                'max_risk': risk_scores.max(),
                'min_risk': risk_scores.min(),
                'high_risk_percentage': (high_risk_mask.sum() / len(risk_scores)) * 100
            }
        }
    
    def save_model(self, filepath: str) -> None:
        """
        Save the model to disk
        
        Args:
            filepath: Path to save the model
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before saving")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Save PyTorch model
        model_path = filepath.replace('.pkl', '_model.pth')
        torch.save(self.model.state_dict(), model_path)
        
        # Save other components
        model_data = {
            'scaler': self.scaler,
            'label_encoder': self.label_encoder,
            'feature_names': self.feature_names,
            'params': self.params,
            'is_fitted': self.is_fitted,
            'input_dim': self.model.input_dim,
            'hidden_dim': self.model.hidden_dim,
            'output_dim': self.model.output_dim,
            'num_layers': self.model.num_layers,
            'dropout': self.model.dropout,
            'conv_type': self.model.conv_type
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath} and {model_path}")
    
    @classmethod
    def load_model(cls, filepath: str) -> 'ClimateRiskGNN':
        """
        Load a model from disk
        
        Args:
            filepath: Path to the saved model
            
        Returns:
            Loaded model instance
        """
        # Load other components
        model_data = joblib.load(filepath)
        
        # Create instance
        instance = cls(**model_data['params'])
        
        # Load PyTorch model
        model_path = filepath.replace('.pkl', '_model.pth')
        instance.model = ClimateGNN(
            input_dim=model_data['input_dim'],
            hidden_dim=model_data['hidden_dim'],
            output_dim=model_data['output_dim'],
            num_layers=model_data['num_layers'],
            dropout=model_data['dropout'],
            conv_type=model_data['conv_type']
        )
        instance.model.load_state_dict(torch.load(model_path, map_location=instance.device))
        
        # Set other attributes
        instance.scaler = model_data['scaler']
        instance.label_encoder = model_data['label_encoder']
        instance.feature_names = model_data['feature_names']
        instance.is_fitted = model_data['is_fitted']
        
        logger.info(f"Model loaded from {filepath} and {model_path}")
        return instance
    
    def log_to_mlflow(self, experiment_name: str = "climaris-gnn", run_name: str = None) -> str:
        """
        Log model and metrics to MLflow
        
        Args:
            experiment_name: MLflow experiment name
            run_name: MLflow run name
            
        Returns:
            Run ID
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before logging to MLflow")
        
        # Set experiment
        mlflow.set_experiment(experiment_name)
        
        # Start run
        with mlflow.start_run(run_name=run_name or f"gnn-{datetime.now().strftime('%Y%m%d-%H%M%S')}", nested=True):
            # Log model parameters
            mlflow.log_params(self.params)
            mlflow.log_param("feature_names", str(self.feature_names))
            mlflow.log_param("n_features", len(self.feature_names))
            mlflow.log_param("device", str(self.device))
            
            # Log model
            mlflow.pytorch.log_model(self.model, "model")
            
            # Log scaler
            scaler_path = "scaler.pkl"
            joblib.dump(self.scaler, scaler_path)
            mlflow.log_artifact(scaler_path)
            
            # Log model summary
            model_summary = []
            model_summary.append(f"Model: ClimateGNN")
            model_summary.append(f"Input dim: {self.model.input_dim}")
            model_summary.append(f"Hidden dim: {self.model.hidden_dim}")
            model_summary.append(f"Output dim: {self.model.output_dim}")
            model_summary.append(f"Num layers: {self.model.num_layers}")
            model_summary.append(f"Conv type: {self.model.conv_type}")
            model_summary.append(f"Dropout: {self.model.dropout}")
            
            with open("model_summary.txt", "w") as f:
                f.write("\n".join(model_summary))
            mlflow.log_artifact("model_summary.txt")
            
            # Get run ID
            active_run = mlflow.active_run()
            if active_run is not None:
                run_id = active_run.info.run_id
            else:
                run_id = "unknown"
            
            logger.info(f"Model logged to MLflow with run ID: {run_id}")
            
            return run_id
