# Deployment Guide

## Table of Contents

1. [Overview](#overview)
2. [Local Development Setup](#local-development-setup)
3. [Staging Environment](#staging-environment)
4. [Production Deployment](#production-deployment)
5. [Kubernetes Configuration](#kubernetes-configuration)
6. [Monitoring and Observability](#monitoring-and-observability)
7. [Security Configuration](#security-configuration)
8. [Troubleshooting](#troubleshooting)

## Overview

This guide provides comprehensive instructions for deploying Climaris across different environments, from local development to production. The deployment strategy follows infrastructure-as-code principles with containerized applications and automated deployment pipelines.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Development"
        Dev[Local Docker Compose]
        DevDB[Local PostgreSQL]
        DevTools[Development Tools]
    end
    
    subgraph "Staging"
        Stage[Staging Kubernetes]
        StageDB[Staging Database]
        StageCI[CI/CD Pipeline]
    end
    
    subgraph "Production"
        Prod[Production Kubernetes]
        ProdDB[Production Database]
        ProdLB[Load Balancer]
        ProdCDN[CDN]
    end
    
    subgraph "External Services"
        Cloud[Cloud Provider]
        Registry[Container Registry]
        Secrets[Secrets Management]
    end
    
    Dev --> Stage
    Stage --> Prod
    
    Cloud --> Stage
    Cloud --> Prod
    
    Registry --> Stage
    Registry --> Prod
    
    Secrets --> Stage
    Secrets --> Prod
```

## Local Development Setup

### Prerequisites

- Docker and Docker Compose
- Python 3.9+
- Git
- IDE (VS Code, PyCharm, etc.)

### Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd Climaris

# Start the development environment
docker-compose -f docker-compose.dev.yml up -d

# Initialize the database
python scripts/init_database.py

# Run initial data ingestion
python scripts/run_initial_ingestion.py
```

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Local Machine"
        IDE[IDE/Editor]
        Git[Git Repository]
        Docker[Docker Engine]
    end
    
    subgraph "Docker Compose Services"
        AF[Airflow:8080]
        GS[GeoServer:8081]
        ML[MLflow:5000]
        DB[PostgreSQL:5432]
        Redis[Redis:6379]
    end
    
    subgraph "Development Tools"
        Lint[Linting Tools]
        Test[Testing Framework]
        Docs[Documentation]
    end
    
    IDE --> Git
    Git --> Docker
    
    Docker --> AF
    Docker --> GS
    Docker --> ML
    Docker --> DB
    Docker --> Redis
    
    AF --> DB
    GS --> DB
    ML --> DB
    AF --> Redis
```

### Docker Compose Configuration

```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  postgres:
    image: postgis/postgis:13-3.1
    environment:
      POSTGRES_DB: climaris
      POSTGRES_USER: climaris
      POSTGRES_PASSWORD: climaris
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init-scripts:/docker-entrypoint-initdb.d

  airflow:
    image: apache/airflow:2.7.1
    environment:
      AIRFLOW__CORE__SQL_ALCHEMY_CONN: postgresql+psycopg2://climaris:climaris@postgres/airflow
      AIRFLOW__CORE__EXECUTOR: LocalExecutor
    ports:
      - "8080:8080"
    volumes:
      - ./src/airflow:/opt/airflow/dags
      - ./logs:/opt/airflow/logs
    depends_on:
      - postgres

  geoserver:
    image: kartoza/geoserver:2.22.2
    environment:
      GEOSERVER_ADMIN_PASSWORD: geoserver
      GEOSERVER_ADMIN_USER: admin
    ports:
      - "8081:8080"
    volumes:
      - geoserver_data:/opt/geoserver/data_dir

  mlflow:
    image: ghcr.io/mlflow/mlflow:latest
    environment:
      MLFLOW_TRACKING_URI: sqlite:///mlflow.db
    ports:
      - "5000:5000"
    volumes:
      - mlflow_data:/mlflow

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
  geoserver_data:
  mlflow_data:
```

## Staging Environment

### Staging Infrastructure

```mermaid
graph TB
    subgraph "CI/CD Pipeline"
        GitHub[GitHub Repository]
        Actions[GitHub Actions]
        Registry[Container Registry]
    end
    
    subgraph "Staging Kubernetes"
        StageNS[Staging Namespace]
        StageAF[Airflow]
        StageGS[GeoServer]
        StageML[MLflow]
        StageDB[PostgreSQL]
        StageRedis[Redis]
    end
    
    subgraph "Staging Services"
        StageLB[Load Balancer]
        StageMonitor[Monitoring]
        StageLogs[Logging]
    end
    
    GitHub --> Actions
    Actions --> Registry
    Registry --> StageNS
    
    StageNS --> StageAF
    StageNS --> StageGS
    StageNS --> StageML
    StageNS --> StageDB
    StageNS --> StageRedis
    
    StageLB --> StageAF
    StageLB --> StageGS
    StageLB --> StageML
    
    StageMonitor --> StageAF
    StageMonitor --> StageGS
    StageMonitor --> StageML
```

### Staging Deployment Process

```mermaid
flowchart TD
    A[Code Push] --> B[GitHub Actions Trigger]
    B --> C[Run Tests]
    C --> D{Tests Pass?}
    D -->|No| E[Fail Build]
    D -->|Yes| F[Build Docker Images]
    F --> G[Push to Registry]
    G --> H[Deploy to Staging]
    H --> I[Run Integration Tests]
    I --> J{Tests Pass?}
    J -->|No| K[Rollback]
    J -->|Yes| L[Deploy to Production]
    
    E --> M[Notify Team]
    K --> M
```

### Staging Kubernetes Manifests

```yaml
# k8s/staging/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: climaris-staging
  labels:
    name: climaris-staging
    environment: staging

---
# k8s/staging/postgresql.yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: postgresql
  namespace: climaris-staging
spec:
  serviceName: postgresql
  replicas: 1
  selector:
    matchLabels:
      app: postgresql
  template:
    metadata:
      labels:
        app: postgresql
    spec:
      containers:
      - name: postgresql
        image: postgis/postgis:13-3.1
        env:
        - name: POSTGRES_DB
          value: climaris
        - name: POSTGRES_USER
          valueFrom:
            secretKeyRef:
              name: postgresql-secret
              key: username
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: postgresql-secret
              key: password
        ports:
        - containerPort: 5432
        volumeMounts:
        - name: postgresql-data
          mountPath: /var/lib/postgresql/data
  volumeClaimTemplates:
  - metadata:
      name: postgresql-data
    spec:
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 10Gi
```

## Production Deployment

### Production Architecture

```mermaid
graph TB
    subgraph "Load Balancer Layer"
        LB[NGINX Load Balancer]
        SSL[SSL/TLS Termination]
        WAF[Web Application Firewall]
    end
    
    subgraph "Kubernetes Cluster"
        subgraph "Application Layer"
            AF[Airflow Workers]
            GS[GeoServer Instances]
            ML[MLflow Server]
            API[API Gateway]
        end
        
        subgraph "Data Layer"
            DB[PostgreSQL Cluster]
            Redis[Redis Cluster]
            Storage[Object Storage]
        end
        
        subgraph "Monitoring Layer"
            Prom[Prometheus]
            Grafana[Grafana]
            Alert[Alert Manager]
        end
    end
    
    subgraph "External Services"
        CDN[Content Delivery Network]
        Backup[Backup Service]
        Logs[Centralized Logging]
    end
    
    LB --> SSL
    SSL --> WAF
    WAF --> AF
    WAF --> GS
    WAF --> ML
    WAF --> API
    
    AF --> DB
    GS --> DB
    ML --> DB
    API --> Redis
    
    Prom --> AF
    Prom --> GS
    Prom --> ML
    Prom --> API
    
    CDN --> Storage
    Backup --> DB
    Logs --> AF
    Logs --> GS
    Logs --> ML
```

### Production Deployment Strategy

```mermaid
flowchart TD
    A[Production Release] --> B[Blue-Green Deployment]
    B --> C[Deploy to Blue Environment]
    C --> D[Run Smoke Tests]
    D --> E{Tests Pass?}
    E -->|No| F[Rollback to Green]
    E -->|Yes| G[Switch Traffic to Blue]
    G --> H[Monitor Performance]
    H --> I{Performance OK?}
    I -->|No| F
    I -->|Yes| J[Decommission Green]
    J --> K[Update DNS/Load Balancer]
    
    F --> L[Investigate Issues]
    L --> M[Fix and Redeploy]
    M --> C
```

### Production Kubernetes Configuration

```yaml
# k8s/production/helm-values.yaml
global:
  environment: production
  domain: climaris.example.com

postgresql:
  enabled: true
  architecture: replication
  primary:
    persistence:
      size: 100Gi
  readReplicas:
    persistence:
      size: 100Gi
  postgresqlPassword: "{{ .Values.global.postgresqlPassword }}"

airflow:
  enabled: true
  replicas: 3
  executor: CeleryExecutor
  webserver:
    replicas: 2
  scheduler:
    replicas: 2
  workers:
    replicas: 5
  redis:
    enabled: true
  flower:
    enabled: true

geoserver:
  enabled: true
  replicas: 3
  resources:
    requests:
      memory: "2Gi"
      cpu: "1000m"
    limits:
      memory: "4Gi"
      cpu: "2000m"

mlflow:
  enabled: true
  replicas: 2
  backendStoreUri: "postgresql://user:pass@postgresql/mlflow"
  defaultArtifactRoot: "s3://climaris-mlflow"

monitoring:
  prometheus:
    enabled: true
  grafana:
    enabled: true
  alertmanager:
    enabled: true

ingress:
  enabled: true
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
  tls:
  - secretName: climaris-tls
    hosts:
    - climaris.example.com
```

## Kubernetes Configuration

### Namespace Structure

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        subgraph "climaris-system"
            System[System Components]
            Monitoring[Monitoring Stack]
            Logging[Logging Stack]
        end
        
        subgraph "climaris-data"
            Data[Data Layer]
            Postgres[PostgreSQL]
            Redis[Redis]
        end
        
        subgraph "climaris-apps"
            Apps[Application Layer]
            Airflow[Airflow]
            GeoServer[GeoServer]
            MLflow[MLflow]
        end
        
        subgraph "climaris-ingress"
            Ingress[Ingress Layer]
            LB[Load Balancer]
            SSL[SSL/TLS]
        end
    end
    
    Ingress --> Apps
    Apps --> Data
    System --> Apps
    System --> Data
```

### Resource Management

```mermaid
graph LR
    subgraph "Resource Quotas"
        CPU[CPU Limits]
        Memory[Memory Limits]
        Storage[Storage Limits]
        Network[Network Limits]
    end
    
    subgraph "Resource Requests"
        CPUReq[CPU Requests]
        MemReq[Memory Requests]
        StorageReq[Storage Requests]
    end
    
    subgraph "Horizontal Pod Autoscaler"
        HPA[HPA Rules]
        Metrics[Custom Metrics]
        Scaling[Scaling Policies]
    end
    
    CPU --> HPA
    Memory --> HPA
    CPUReq --> HPA
    MemReq --> HPA
    Metrics --> HPA
```

### Service Mesh Configuration

```yaml
# k8s/istio/gateway.yaml
apiVersion: networking.istio.io/v1beta1
kind: Gateway
metadata:
  name: climaris-gateway
  namespace: climaris-ingress
spec:
  selector:
    istio: ingressgateway
  servers:
  - port:
      number: 80
      name: http
      protocol: HTTP
    tls:
      httpsRedirect: true
  - port:
      number: 443
      name: https
      protocol: HTTPS
    tls:
      mode: SIMPLE
      credentialName: climaris-tls
    hosts:
    - climaris.example.com

---
# k8s/istio/virtualservice.yaml
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: climaris-vs
  namespace: climaris-ingress
spec:
  hosts:
  - climaris.example.com
  gateways:
  - climaris-gateway
  http:
  - match:
    - uri:
        prefix: /airflow
    route:
    - destination:
        host: airflow-webserver
        port:
          number: 8080
  - match:
    - uri:
        prefix: /geoserver
    route:
    - destination:
        host: geoserver
        port:
          number: 8080
  - match:
    - uri:
        prefix: /mlflow
    route:
    - destination:
        host: mlflow
        port:
          number: 5000
```

## Monitoring and Observability

### Monitoring Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        AF[Airflow]
        GS[GeoServer]
        ML[MLflow]
        API[API Gateway]
    end
    
    subgraph "Data Layer"
        DB[PostgreSQL]
        Redis[Redis]
        Storage[Object Storage]
    end
    
    subgraph "Monitoring Stack"
        Prom[Prometheus]
        Grafana[Grafana]
        Alert[Alert Manager]
        Push[Push Gateway]
    end
    
    subgraph "Logging Stack"
        Fluent[Fluentd]
        ES[Elasticsearch]
        Kibana[Kibana]
    end
    
    subgraph "Tracing"
        Jaeger[Jaeger]
        Zipkin[Zipkin]
    end
    
    AF --> Prom
    GS --> Prom
    ML --> Prom
    API --> Prom
    DB --> Prom
    Redis --> Prom
    
    AF --> Fluent
    GS --> Fluent
    ML --> Fluent
    API --> Fluent
    
    AF --> Jaeger
    GS --> Jaeger
    ML --> Jaeger
    API --> Jaeger
    
    Prom --> Alert
    Alert --> Grafana
    
    Fluent --> ES
    ES --> Kibana
```

### Prometheus Configuration

```yaml
# monitoring/prometheus-config.yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "alert_rules.yml"

scrape_configs:
  - job_name: 'kubernetes-pods'
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep
        regex: true
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_path]
        action: replace
        target_label: __metrics_path__
        regex: (.+)
      - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
        action: replace
        regex: ([^:]+)(?::\d+)?;(\d+)
        replacement: $1:$2
        target_label: __address__

  - job_name: 'airflow'
    static_configs:
      - targets: ['airflow-webserver:8080']
    metrics_path: /metrics

  - job_name: 'geoserver'
    static_configs:
      - targets: ['geoserver:8080']
    metrics_path: /geoserver/rest/metrics

  - job_name: 'postgresql'
    static_configs:
      - targets: ['postgresql-exporter:9187']
```

### Grafana Dashboards

```json
{
  "dashboard": {
    "title": "Climaris Overview",
    "panels": [
      {
        "title": "Data Pipeline Health",
        "type": "stat",
        "targets": [
          {
            "expr": "airflow_dag_success_total",
            "legendFormat": "Successful DAGs"
          }
        ]
      },
      {
        "title": "Database Performance",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(postgresql_connections_total[5m])",
            "legendFormat": "Connection Rate"
          }
        ]
      },
      {
        "title": "API Response Times",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))",
            "legendFormat": "95th Percentile"
          }
        ]
      }
    ]
  }
}
```

## Security Configuration

### Security Architecture

```mermaid
graph TB
    subgraph "Network Security"
        VPC[Virtual Private Cloud]
        Subnet[Private Subnets]
        NACL[Network ACLs]
        SG[Security Groups]
    end
    
    subgraph "Application Security"
        Auth[Authentication]
        Authz[Authorization]
        RBAC[Role-Based Access]
        Audit[Audit Logging]
    end
    
    subgraph "Data Security"
        Encrypt[Encryption at Rest]
        Transit[Encryption in Transit]
        Masking[Data Masking]
        Backup[Secure Backup]
    end
    
    subgraph "Infrastructure Security"
        Secrets[Secrets Management]
        Scanning[Vulnerability Scanning]
        Patching[Security Patching]
        Monitoring[Security Monitoring]
    end
    
    VPC --> Subnet
    Subnet --> NACL
    NACL --> SG
    
    Auth --> Authz
    Authz --> RBAC
    RBAC --> Audit
    
    Encrypt --> Transit
    Transit --> Masking
    Masking --> Backup
    
    Secrets --> Scanning
    Scanning --> Patching
    Patching --> Monitoring
```

### RBAC Configuration

```yaml
# k8s/rbac/climaris-rbac.yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: climaris-sa
  namespace: climaris-apps

---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: climaris-role
rules:
- apiGroups: [""]
  resources: ["pods", "services", "endpoints"]
  verbs: ["get", "list", "watch"]
- apiGroups: ["apps"]
  resources: ["deployments", "statefulsets"]
  verbs: ["get", "list", "watch", "update"]
- apiGroups: ["networking.k8s.io"]
  resources: ["ingresses"]
  verbs: ["get", "list", "watch"]

---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: climaris-role-binding
subjects:
- kind: ServiceAccount
  name: climaris-sa
  namespace: climaris-apps
roleRef:
  kind: ClusterRole
  name: climaris-role
  apiGroup: rbac.authorization.k8s.io
```

### Network Policies

```yaml
# k8s/network-policies/default-deny.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: climaris-apps
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress

---
# k8s/network-policies/airflow-policy.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: airflow-network-policy
  namespace: climaris-apps
spec:
  podSelector:
    matchLabels:
      app: airflow
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: climaris-ingress
    ports:
    - protocol: TCP
      port: 8080
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          name: climaris-data
    ports:
    - protocol: TCP
      port: 5432
```

## Troubleshooting

### Common Issues and Solutions

```mermaid
flowchart TD
    A[Issue Reported] --> B{Type of Issue?}
    
    B -->|Performance| C[Performance Issues]
    B -->|Connectivity| D[Connectivity Issues]
    B -->|Data| E[Data Issues]
    B -->|Security| F[Security Issues]
    
    C --> C1[Check Resource Usage]
    C1 --> C2[Scale Resources]
    C2 --> C3[Optimize Queries]
    
    D --> D1[Check Network Policies]
    D1 --> D2[Verify Service Discovery]
    D2 --> D3[Test Connectivity]
    
    E --> E1[Check Data Pipeline]
    E1 --> E2[Validate Data Quality]
    E2 --> E3[Review Logs]
    
    F --> F1[Check Authentication]
    F1 --> F2[Review Access Logs]
    F2 --> F3[Update Security Policies]
    
    C3 --> G[Issue Resolved?]
    D3 --> G
    E3 --> G
    F3 --> G
    
    G -->|Yes| H[Document Solution]
    G -->|No| I[Escalate to Team]
    
    H --> J[Update Runbook]
    I --> K[Create Incident Report]
```

### Diagnostic Commands

```bash
# Check pod status
kubectl get pods -n climaris-apps

# Check service endpoints
kubectl get endpoints -n climaris-apps

# Check logs
kubectl logs -f deployment/airflow-webserver -n climaris-apps

# Check resource usage
kubectl top pods -n climaris-apps

# Check network policies
kubectl get networkpolicies -n climaris-apps

# Check secrets
kubectl get secrets -n climaris-apps

# Check events
kubectl get events -n climaris-apps --sort-by='.lastTimestamp'
```

### Health Check Endpoints

| Service | Health Endpoint | Expected Response |
|---------|----------------|-------------------|
| Airflow | `/health` | `{"status": "healthy"}` |
| GeoServer | `/geoserver/rest/about/status` | `{"status": "running"}` |
| MLflow | `/health` | `{"status": "healthy"}` |
| PostgreSQL | `/health` | `{"status": "ok"}` |
| Redis | `/ping` | `PONG` |

### Rollback Procedures

```mermaid
flowchart TD
    A[Issue Detected] --> B{Can Rollback?}
    B -->|Yes| C[Identify Previous Version]
    B -->|No| D[Investigate Root Cause]
    
    C --> E[Stop Traffic]
    E --> F[Rollback Deployment]
    F --> G[Verify Rollback]
    G --> H{Rollback Successful?}
    
    H -->|Yes| I[Resume Traffic]
    H -->|No| J[Manual Intervention]
    
    D --> K[Fix Issue]
    K --> L[Deploy Fix]
    L --> M[Verify Fix]
    
    I --> N[Monitor System]
    J --> N
    M --> N
    
    N --> O{System Stable?}
    O -->|Yes| P[Document Incident]
    O -->|No| Q[Escalate]
```
