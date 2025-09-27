# Climaris Developer Guide

This guide covers development setup, architecture, API development, and contributing to the Climaris platform.

> **📚 Related Guides**: [Architecture Overview](../architecture/README.md) | [API Documentation](../api-reference/api-documentation.md) | [Examples](../examples/examples.md) | [Contributing Guide](../../CONTRIBUTING.md)

## 🔄 **Development Workflow**

```mermaid
graph TD
    A[Fork Repository] --> B[Clone Locally]
    B --> C[Setup Environment]
    C --> D[Create Feature Branch]
    D --> E[Develop Feature]
    E --> F[Write Tests]
    F --> G[Run Tests]
    G --> H{Tests Pass?}
    H -->|No| I[Fix Issues]
    I --> F
    H -->|Yes| J[Code Review]
    J --> K[Update Documentation]
    K --> L[Create Pull Request]
    L --> M[Review Process]
    M --> N{Approved?}
    N -->|No| O[Address Feedback]
    O --> J
    N -->|Yes| P[Merge to Main]
    P --> Q[Deploy]
    
    style A fill:#e1f5fe
    style B fill:#e8f5e8
    style C fill:#fff3e0
    style D fill:#f3e5f5
    style E fill:#e0f2f1
    style F fill:#fce4ec
    style G fill:#f1f8e9
    style H fill:#e8eaf6
    style J fill:#fce4ec
    style L fill:#e1f5fe
    style P fill:#e8f5e8
```

## 📋 **Table of Contents**

1. [Development Setup](#development-setup)
2. [Architecture Overview](#architecture-overview)
3. [API Development](#api-development)
4. [Machine Learning Development](#machine-learning-development)
5. [Testing](#testing)
6. [Contributing](#contributing)
7. [Code Standards](#code-standards)

---

## 🚀 **Development Setup**

### **Prerequisites**

- **Python**: 3.11+ (3.13+ recommended)
- **Git**: Version control
- **Docker**: For containerized development
- **PostgreSQL**: 13+ with PostGIS
- **Redis**: 6.0+

### **Quick Start**

```bash
# Clone repository
git clone https://github.com/Exemplify777/climaris.git
cd climaris

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements/dev.txt

# Set up environment
cp config/environment.example .env
# Edit .env with your configuration

# Initialize database
python scripts/setup_database.py

# Run tests
python -m pytest tests/ -v

# Start development server
python scripts/start_climaris_simple.py
```

### **Docker Development**

```bash
# Start development stack
docker-compose -f docker-compose.dev.yml up -d

# Access services
# API: http://localhost:5002
# Airflow: http://localhost:8080
# GeoServer: http://localhost:8081
# MLflow: http://localhost:5000
```

---

## 🏗️ **Architecture Overview**

### **Project Structure**

```
climaris/
├── src/                    # Source code
│   ├── api/               # API endpoints and WebSocket handlers
│   ├── analytics/         # Time series analysis and forecasting
│   ├── data/              # Data management and ingestion
│   ├── ml/                # Machine learning models
│   ├── security/          # Authentication and rate limiting
│   ├── tenant/            # Multi-tenant architecture
│   └── utils/             # Utility functions
├── tests/                 # Test suite
├── docs/                  # Documentation
├── scripts/               # Utility scripts
└── config/                # Configuration files
```

### **Core Components**

#### **API Layer**
- **FastAPI**: Modern, fast web framework
- **WebSocket**: Real-time data streaming
- **Authentication**: JWT-based auth with RBAC
- **Rate Limiting**: API protection and quotas

#### **Data Layer**
- **PostgreSQL**: Primary database with PostGIS
- **Redis**: Caching and message broker
- **Medallion Architecture**: Bronze → Silver → Gold

#### **ML Layer**
- **Random Forest**: Climate risk classification
- **LSTM**: Time series forecasting
- **GNN**: Spatial climate analysis
- **MLflow**: Model management

#### **Analytics Layer**
- **Time Series**: Trend and seasonality analysis
- **Anomaly Detection**: Isolation Forest
- **Forecasting**: Predictive modeling
- **Visualization**: Interactive charts and maps

---

## 🔌 **API Development**

### **Creating New Endpoints**

#### **Basic Endpoint**
```python
# src/api/example_api.py
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from ..data.database import DatabaseManager

router = APIRouter(prefix="/api/example", tags=["example"])

@router.get("/")
async def get_examples(
    limit: int = 100,
    offset: int = 0,
    db_manager = Depends(get_database_manager)
):
    """Get list of examples"""
    try:
        query = "SELECT * FROM examples LIMIT %s OFFSET %s"
        results = db_manager.execute_query(query, (limit, offset), fetch=True)
        return {"examples": results.to_dict('records')}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/")
async def create_example(
    example_data: dict,
    db_manager = Depends(get_database_manager)
):
    """Create new example"""
    try:
        # Validate data
        # Insert into database
        # Return created example
        pass
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
```

#### **WebSocket Endpoint**
```python
# src/api/websocket_routes.py
from fastapi import WebSocket, WebSocketDisconnect
import json

@router.websocket("/ws/example")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Process message
            response = process_message(message)
            
            # Send response
            await websocket.send_text(json.dumps(response))
    except WebSocketDisconnect:
        # Handle disconnection
        pass
```

### **Database Integration**

#### **Database Models**
```python
# src/models/database_models.py
from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class ClimateMeasurement(Base):
    __tablename__ = "climate_measurements"
    
    id = Column(Integer, primary_key=True)
    station_id = Column(String(50), nullable=False)
    measurement_type = Column(String(50), nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
```

#### **Database Operations**
```python
# src/data/database.py
class DatabaseManager:
    def execute_query(self, query: str, params: tuple = None, fetch: bool = False):
        """Execute SQL query with parameters"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(query), params or ())
                if fetch:
                    return pd.read_sql(query, conn, params=params)
                return result
        except Exception as e:
            logger.error(f"Database error: {e}")
            raise
```

### **Authentication & Authorization**

#### **JWT Authentication**
```python
# src/security/auth.py
from jose import JWTError, jwt
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
```

#### **Role-based Access Control**
```python
# src/security/rbac.py
from enum import Enum

class Role(Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"
    API_USER = "api_user"

def check_permission(user_role: Role, required_permission: str) -> bool:
    """Check if user role has required permission"""
    permissions = {
        Role.SUPER_ADMIN: ["*"],
        Role.ADMIN: ["users:manage", "data:manage", "analytics:all"],
        Role.ANALYST: ["data:read", "analytics:all", "reports:create"],
        Role.VIEWER: ["data:read", "analytics:read", "reports:read"],
        Role.API_USER: ["api:all", "data:read"]
    }
    
    user_permissions = permissions.get(user_role, [])
    return "*" in user_permissions or required_permission in user_permissions
```

---

## 🤖 **Machine Learning Development**

### **Creating ML Models**

#### **Model Base Class**
```python
# src/ml/models/base_model.py
from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, Any, Optional

class BaseModel(ABC):
    def __init__(self, model_name: str, **kwargs):
        self.model_name = model_name
        self.model = None
        self.is_trained = False
        self.metrics = {}
    
    @abstractmethod
    def train(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, Any]:
        """Train the model"""
        pass
    
    @abstractmethod
    def predict(self, X: pd.DataFrame) -> pd.Series:
        """Make predictions"""
        pass
    
    @abstractmethod
    def save_model(self, path: str) -> bool:
        """Save model to disk"""
        pass
    
    @abstractmethod
    def load_model(self, path: str) -> bool:
        """Load model from disk"""
        pass
```

#### **Random Forest Implementation**
```python
# src/ml/models/random_forest_model.py
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import joblib

class ClimateRiskRandomForest(BaseModel):
    def __init__(self, n_estimators: int = 100, **kwargs):
        super().__init__("random_forest", **kwargs)
        self.model = RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=42
        )
    
    def train(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, Any]:
        """Train Random Forest model"""
        self.model.fit(X, y)
        self.is_trained = True
        
        # Calculate metrics
        y_pred = self.model.predict(X)
        self.metrics = {
            "mse": mean_squared_error(y, y_pred),
            "r2": r2_score(y, y_pred)
        }
        
        return self.metrics
    
    def predict(self, X: pd.DataFrame) -> pd.Series:
        """Make predictions"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        return pd.Series(self.model.predict(X), index=X.index)
    
    def save_model(self, path: str) -> bool:
        """Save model to disk"""
        try:
            joblib.dump(self.model, path)
            return True
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            return False
    
    def load_model(self, path: str) -> bool:
        """Load model from disk"""
        try:
            self.model = joblib.load(path)
            self.is_trained = True
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
```

### **Model Training Pipeline**

#### **Training Script**
```python
# scripts/train_models.py
import pandas as pd
from src.ml.models.random_forest_model import ClimateRiskRandomForest
from src.data.database import DatabaseManager

def train_climate_models():
    """Train all climate risk models"""
    db_manager = DatabaseManager()
    
    # Load training data
    query = """
        SELECT station_id, temperature, humidity, precipitation, 
               wind_speed, pressure, risk_score
        FROM climate_measurements
        WHERE timestamp >= NOW() - INTERVAL '1 year'
    """
    data = db_manager.execute_query(query, fetch=True)
    
    # Prepare features and target
    feature_columns = ['temperature', 'humidity', 'precipitation', 'wind_speed', 'pressure']
    X = data[feature_columns]
    y = data['risk_score']
    
    # Train model
    model = ClimateRiskRandomForest(n_estimators=200)
    metrics = model.train(X, y)
    
    # Save model
    model.save_model('models/random_forest_model.pkl')
    
    print(f"Model trained successfully. Metrics: {metrics}")

if __name__ == "__main__":
    train_climate_models()
```

### **MLflow Integration**

#### **Experiment Tracking**
```python
# src/ml/mlflow_integration.py
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient

class MLflowManager:
    def __init__(self, experiment_name: str = "climaris-models"):
        self.experiment_name = experiment_name
        mlflow.set_experiment(experiment_name)
        self.client = MlflowClient()
    
    def log_model(self, model, model_name: str, metrics: Dict[str, float]):
        """Log model and metrics to MLflow"""
        with mlflow.start_run():
            # Log parameters
            mlflow.log_params(model.get_params())
            
            # Log metrics
            mlflow.log_metrics(metrics)
            
            # Log model
            mlflow.sklearn.log_model(model, "model")
            
            # Log model name
            mlflow.set_tag("model_name", model_name)
    
    def get_best_model(self, metric_name: str = "r2") -> str:
        """Get the best model based on metric"""
        experiment = mlflow.get_experiment_by_name(self.experiment_name)
        runs = mlflow.search_runs(experiment.experiment_id)
        
        if runs.empty:
            return None
        
        best_run = runs.loc[runs[f"metrics.{metric_name}"].idxmax()]
        return best_run["run_id"]
```

---

## 🧪 **Testing**

### **Test Structure**

```
tests/
├── unit/                  # Unit tests
│   ├── test_api.py
│   ├── test_models.py
│   └── test_database.py
├── integration/           # Integration tests
│   ├── test_api_integration.py
│   └── test_database_integration.py
├── e2e/                   # End-to-end tests
│   └── test_complete_workflow.py
└── fixtures/              # Test fixtures
    └── test_data.py
```

### **Unit Testing**

#### **API Testing**
```python
# tests/unit/test_api.py
import pytest
from fastapi.testclient import TestClient
from src.api.fastapi_main import app

client = TestClient(app)

def test_health_endpoint():
    """Test health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_climate_data_endpoint():
    """Test climate data endpoint"""
    response = client.get("/api/climate-data")
    assert response.status_code == 200
    assert "data" in response.json()

def test_authentication_required():
    """Test that protected endpoints require authentication"""
    response = client.get("/api/admin/users")
    assert response.status_code == 401
```

#### **Model Testing**
```python
# tests/unit/test_models.py
import pytest
import pandas as pd
import numpy as np
from src.ml.models.random_forest_model import ClimateRiskRandomForest

def test_random_forest_initialization():
    """Test Random Forest model initialization"""
    model = ClimateRiskRandomForest(n_estimators=50)
    assert model.model_name == "random_forest"
    assert not model.is_trained

def test_random_forest_training():
    """Test Random Forest model training"""
    model = ClimateRiskRandomForest(n_estimators=10)
    
    # Create sample data
    X = pd.DataFrame({
        'temperature': np.random.normal(20, 5, 100),
        'humidity': np.random.normal(60, 10, 100),
        'precipitation': np.random.exponential(2, 100)
    })
    y = pd.Series(np.random.normal(50, 10, 100))
    
    # Train model
    metrics = model.train(X, y)
    
    assert model.is_trained
    assert "mse" in metrics
    assert "r2" in metrics
    assert metrics["r2"] > 0

def test_random_forest_prediction():
    """Test Random Forest model prediction"""
    model = ClimateRiskRandomForest(n_estimators=10)
    
    # Train model
    X_train = pd.DataFrame({
        'temperature': np.random.normal(20, 5, 100),
        'humidity': np.random.normal(60, 10, 100)
    })
    y_train = pd.Series(np.random.normal(50, 10, 100))
    model.train(X_train, y_train)
    
    # Make predictions
    X_test = pd.DataFrame({
        'temperature': [25, 30, 15],
        'humidity': [70, 50, 80]
    })
    predictions = model.predict(X_test)
    
    assert len(predictions) == 3
    assert all(isinstance(p, (int, float)) for p in predictions)
```

### **Integration Testing**

#### **API Integration Tests**
```python
# tests/integration/test_api_integration.py
import pytest
from fastapi.testclient import TestClient
from src.api.fastapi_main import app
from src.data.database import DatabaseManager

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def db_manager():
    return DatabaseManager(mock_mode=True)

def test_climate_data_workflow(client, db_manager):
    """Test complete climate data workflow"""
    # Create test data
    test_data = {
        "station_id": "TEST001",
        "measurement_type": "temperature",
        "value": 25.5,
        "unit": "C",
        "latitude": 40.7128,
        "longitude": -74.0060
    }
    
    # Post data
    response = client.post("/api/climate-data", json=test_data)
    assert response.status_code == 201
    
    # Get data
    response = client.get("/api/climate-data")
    assert response.status_code == 200
    data = response.json()
    assert len(data["data"]) > 0
```

### **Running Tests**

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/unit/ -v
python -m pytest tests/integration/ -v
python -m pytest tests/e2e/ -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html

# Run specific test file
python -m pytest tests/unit/test_api.py -v
```

---

## 🤝 **Contributing**

### **Development Workflow**

1. **Fork Repository**
   ```bash
   git clone https://github.com/Exemplify777/climaris.git
   cd climaris
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **Make Changes**
   - Write code following style guidelines
   - Add tests for new functionality
   - Update documentation

4. **Run Tests**
   ```bash
   python -m pytest tests/ -v
   python -m black src/ tests/
   python -m isort src/ tests/
   ```

5. **Commit Changes**
   ```bash
   git add .
   git commit -m "Add amazing feature"
   git push origin feature/amazing-feature
   ```

6. **Create Pull Request**
   - Use the PR template
   - Provide clear description
   - Link related issues

### **Code Standards**

#### **Python Style**
- Follow PEP 8 guidelines
- Use type hints
- Write docstrings for all functions
- Keep functions small and focused

#### **Code Formatting**
```bash
# Format code with black
python -m black src/ tests/

# Sort imports with isort
python -m isort src/ tests/

# Check with flake8
python -m flake8 src/ tests/
```

#### **Documentation**
- Update README.md for user-facing changes
- Add docstrings for new functions
- Update API documentation
- Include examples in docstrings

---

## 📚 **Additional Resources**

### **Documentation**
- [API Documentation](API_DOCUMENTATION.md)
- [Architecture Overview](architecture/README.md)
- [ML Development](ml/README.md)
- [Testing Guide](TESTING_GUIDE.md)

### **Examples**
- [Code Examples](EXAMPLES.md)
- [API Examples](API_EXAMPLES.md)
- [ML Examples](ML_EXAMPLES.md)

### **Community**
- [Contributing Guide](../CONTRIBUTING.md)
- [GitHub Repository](https://github.com/Exemplify777/climaris)
- [GitHub Discussions](https://github.com/Exemplify777/climaris/discussions)

---

**Happy coding! 👨‍💻🚀📊**

*This developer guide provides comprehensive information for contributing to Climaris. For additional help, check the documentation or reach out to the community.*
