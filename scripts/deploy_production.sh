#!/bin/bash

# Production Deployment Script for Climaris
# This script deploys the Climaris platform to production environment

set -e  # Exit on any error

# Color definitions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="climaris"
NAMESPACE="climaris-prod"
REGISTRY="your-registry.com"
VERSION=${1:-"latest"}
ENVIRONMENT="production"

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check if kubectl is installed
    if ! command -v kubectl &> /dev/null; then
        log_error "kubectl is not installed or not in PATH"
        exit 1
    fi
    
    # Check if helm is installed
    if ! command -v helm &> /dev/null; then
        log_error "helm is not installed or not in PATH"
        exit 1
    fi
    
    # Check if docker is installed
    if ! command -v docker &> /dev/null; then
        log_error "docker is not installed or not in PATH"
        exit 1
    fi
    
    # Check kubectl connection
    if ! kubectl cluster-info &> /dev/null; then
        log_error "Cannot connect to Kubernetes cluster"
        exit 1
    fi
    
    log_success "Prerequisites check passed"
}

# Build and push Docker images
build_and_push_images() {
    log_info "Building and pushing Docker images..."
    
    # Build API image
    log_info "Building API image..."
    docker build -f Dockerfile.api -t ${REGISTRY}/${PROJECT_NAME}-api:${VERSION} .
    docker push ${REGISTRY}/${PROJECT_NAME}-api:${VERSION}
    
    # Build Dashboard image
    log_info "Building Dashboard image..."
    docker build -f Dockerfile.dashboard -t ${REGISTRY}/${PROJECT_NAME}-dashboard:${VERSION} .
    docker push ${REGISTRY}/${PROJECT_NAME}-dashboard:${VERSION}
    
    # Build Airflow image
    log_info "Building Airflow image..."
    docker build -f Dockerfile.airflow -t ${REGISTRY}/${PROJECT_NAME}-airflow:${VERSION} .
    docker push ${REGISTRY}/${PROJECT_NAME}-airflow:${VERSION}
    
    log_success "Images built and pushed successfully"
}

# Create namespace
create_namespace() {
    log_info "Creating namespace ${NAMESPACE}..."
    
    if kubectl get namespace ${NAMESPACE} &> /dev/null; then
        log_warning "Namespace ${NAMESPACE} already exists"
    else
        kubectl create namespace ${NAMESPACE}
        log_success "Namespace ${NAMESPACE} created"
    fi
}

# Deploy PostgreSQL
deploy_postgresql() {
    log_info "Deploying PostgreSQL..."
    
    # Create PostgreSQL secret
    kubectl create secret generic postgres-secret \
        --from-literal=postgres-password=climaris-prod-password \
        --namespace=${NAMESPACE} \
        --dry-run=client -o yaml | kubectl apply -f -
    
    # Deploy PostgreSQL
    helm upgrade --install postgresql \
        oci://registry-1.docker.io/bitnamicharts/postgresql \
        --namespace ${NAMESPACE} \
        --set auth.postgresPassword=climaris-prod-password \
        --set auth.database=climaris \
        --set primary.persistence.size=50Gi \
        --set primary.resources.requests.memory=1Gi \
        --set primary.resources.requests.cpu=500m \
        --set primary.resources.limits.memory=2Gi \
        --set primary.resources.limits.cpu=1000m \
        --wait
    
    log_success "PostgreSQL deployed successfully"
}

# Deploy Redis
deploy_redis() {
    log_info "Deploying Redis..."
    
    helm upgrade --install redis \
        oci://registry-1.docker.io/bitnamicharts/redis \
        --namespace ${NAMESPACE} \
        --set auth.enabled=false \
        --set master.persistence.size=10Gi \
        --set master.resources.requests.memory=512Mi \
        --set master.resources.requests.cpu=250m \
        --set master.resources.limits.memory=1Gi \
        --set master.resources.limits.cpu=500m \
        --wait
    
    log_success "Redis deployed successfully"
}

# Deploy Prometheus
deploy_prometheus() {
    log_info "Deploying Prometheus..."
    
    # Add Prometheus Helm repository
    helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
    helm repo update
    
    # Deploy Prometheus
    helm upgrade --install prometheus \
        prometheus-community/kube-prometheus-stack \
        --namespace ${NAMESPACE} \
        --set prometheus.prometheusSpec.storageSpec.volumeClaimTemplate.spec.resources.requests.storage=20Gi \
        --set prometheus.prometheusSpec.resources.requests.memory=1Gi \
        --set prometheus.prometheusSpec.resources.requests.cpu=500m \
        --set prometheus.prometheusSpec.resources.limits.memory=2Gi \
        --set prometheus.prometheusSpec.resources.limits.cpu=1000m \
        --wait
    
    log_success "Prometheus deployed successfully"
}

# Deploy Climaris services
deploy_climaris_services() {
    log_info "Deploying Climaris services..."
    
    # Create ConfigMap for environment variables
    kubectl create configmap climaris-config \
        --from-literal=DATABASE_URL=postgresql://postgres:climaris-prod-password@postgresql:5432/climaris \
        --from-literal=REDIS_URL=redis://redis:6379 \
        --from-literal=ENVIRONMENT=production \
        --namespace=${NAMESPACE} \
        --dry-run=client -o yaml | kubectl apply -f -
    
    # Deploy API service
    kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: climaris-api
  namespace: ${NAMESPACE}
spec:
  replicas: 3
  selector:
    matchLabels:
      app: climaris-api
  template:
    metadata:
      labels:
        app: climaris-api
    spec:
      containers:
      - name: api
        image: ${REGISTRY}/${PROJECT_NAME}-api:${VERSION}
        ports:
        - containerPort: 5001
        envFrom:
        - configMapRef:
            name: climaris-config
        resources:
          requests:
            memory: 512Mi
            cpu: 250m
          limits:
            memory: 1Gi
            cpu: 500m
        livenessProbe:
          httpGet:
            path: /api/health
            port: 5001
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/health
            port: 5001
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: climaris-api
  namespace: ${NAMESPACE}
spec:
  selector:
    app: climaris-api
  ports:
  - port: 80
    targetPort: 5001
  type: ClusterIP
EOF

    # Deploy Dashboard service
    kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: climaris-dashboard
  namespace: ${NAMESPACE}
spec:
  replicas: 2
  selector:
    matchLabels:
      app: climaris-dashboard
  template:
    metadata:
      labels:
        app: climaris-dashboard
    spec:
      containers:
      - name: dashboard
        image: ${REGISTRY}/${PROJECT_NAME}-dashboard:${VERSION}
        ports:
        - containerPort: 5002
        envFrom:
        - configMapRef:
            name: climaris-config
        resources:
          requests:
            memory: 256Mi
            cpu: 125m
          limits:
            memory: 512Mi
            cpu: 250m
        livenessProbe:
          httpGet:
            path: /
            port: 5002
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /
            port: 5002
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: climaris-dashboard
  namespace: ${NAMESPACE}
spec:
  selector:
    app: climaris-dashboard
  ports:
  - port: 80
    targetPort: 5002
  type: ClusterIP
EOF

    log_success "Climaris services deployed successfully"
}

# Deploy Ingress
deploy_ingress() {
    log_info "Deploying Ingress..."
    
    # Install NGINX Ingress Controller
    helm upgrade --install ingress-nginx \
        oci://registry-1.docker.io/bitnamicharts/nginx-ingress-controller \
        --namespace ${NAMESPACE} \
        --set controller.service.type=LoadBalancer \
        --wait
    
    # Create Ingress resource
    kubectl apply -f - <<EOF
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: climaris-ingress
  namespace: ${NAMESPACE}
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  tls:
  - hosts:
    - api.climaris.com
    - dashboard.climaris.com
    secretName: climaris-tls
  rules:
  - host: api.climaris.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: climaris-api
            port:
              number: 80
  - host: dashboard.climaris.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: climaris-dashboard
            port:
              number: 80
EOF

    log_success "Ingress deployed successfully"
}

# Run health checks
run_health_checks() {
    log_info "Running health checks..."
    
    # Wait for deployments to be ready
    kubectl wait --for=condition=available --timeout=300s deployment/climaris-api -n ${NAMESPACE}
    kubectl wait --for=condition=available --timeout=300s deployment/climaris-dashboard -n ${NAMESPACE}
    
    # Get service endpoints
    API_ENDPOINT=$(kubectl get service climaris-api -n ${NAMESPACE} -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
    DASHBOARD_ENDPOINT=$(kubectl get service climaris-dashboard -n ${NAMESPACE} -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
    
    if [ -n "$API_ENDPOINT" ]; then
        log_info "Testing API health endpoint..."
        if curl -f "http://${API_ENDPOINT}/api/health" &> /dev/null; then
            log_success "API health check passed"
        else
            log_warning "API health check failed"
        fi
    fi
    
    if [ -n "$DASHBOARD_ENDPOINT" ]; then
        log_info "Testing Dashboard endpoint..."
        if curl -f "http://${DASHBOARD_ENDPOINT}/" &> /dev/null; then
            log_success "Dashboard health check passed"
        else
            log_warning "Dashboard health check failed"
        fi
    fi
    
    log_success "Health checks completed"
}

# Display deployment information
display_deployment_info() {
    log_info "Deployment Information:"
    echo "=================================="
    echo "Project: ${PROJECT_NAME}"
    echo "Namespace: ${NAMESPACE}"
    echo "Version: ${VERSION}"
    echo "Environment: ${ENVIRONMENT}"
    echo "Registry: ${REGISTRY}"
    echo ""
    
    log_info "Service Endpoints:"
    kubectl get services -n ${NAMESPACE}
    echo ""
    
    log_info "Pod Status:"
    kubectl get pods -n ${NAMESPACE}
    echo ""
    
    log_info "Ingress Status:"
    kubectl get ingress -n ${NAMESPACE}
    echo ""
}

# Main deployment function
main() {
    log_info "Starting Climaris production deployment..."
    echo "Version: ${VERSION}"
    echo "Environment: ${ENVIRONMENT}"
    echo ""
    
    check_prerequisites
    build_and_push_images
    create_namespace
    deploy_postgresql
    deploy_redis
    deploy_prometheus
    deploy_climaris_services
    deploy_ingress
    run_health_checks
    display_deployment_info
    
    log_success "Climaris production deployment completed successfully!"
    log_info "You can access the services at:"
    log_info "  API: http://api.climaris.com"
    log_info "  Dashboard: http://dashboard.climaris.com"
}

# Run main function
main "$@"
