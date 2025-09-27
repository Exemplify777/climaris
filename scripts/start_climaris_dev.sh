#!/bin/bash
# Climaris Development Environment Startup Script
# This script starts the complete Climaris development environment

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if port is in use
port_in_use() {
    netstat -tlnp 2>/dev/null | grep -q ":$1 "
}

# Function to wait for service to be ready
wait_for_service() {
    local service_name=$1
    local port=$2
    local max_attempts=30
    local attempt=1
    
    print_status "Waiting for $service_name to be ready on port $port..."
    
    while [ $attempt -le $max_attempts ]; do
        if wget -q --spider "http://localhost:$port" 2>/dev/null; then
            print_success "$service_name is ready!"
            return 0
        fi
        
        echo -n "."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    print_warning "$service_name may not be fully ready yet"
    return 1
}

# Main startup function
start_climaris() {
    print_status "Starting Climaris Development Environment..."
    
    # Check if we're in the right directory
    if [ ! -f "docker-compose.dev.yml" ]; then
        print_error "docker-compose.dev.yml not found. Please run this script from the Climaris project root."
        exit 1
    fi
    
    # Check if Podman is available
    if ! command_exists podman; then
        print_error "Podman is not installed. Please install Podman first."
        exit 1
    fi
    
    # Check if docker-compose is available
    if ! command_exists docker-compose; then
        print_error "docker-compose is not installed. Please install docker-compose first."
        exit 1
    fi
    
    # Start Podman service if not running
    if ! pgrep -f "podman system service" > /dev/null; then
        print_status "Starting Podman system service..."
        podman system service --time=0 &
        sleep 3
    else
        print_status "Podman system service is already running"
    fi
    
    # Set Docker host to Podman socket
    export DOCKER_HOST=unix:///run/user/1000/podman/podman.sock
    print_status "Configured Docker host to use Podman socket"
    
    # Check for port conflicts
    local ports=(5432 6379 8080 8081 3000 5000 9090)
    local conflicting_ports=()
    
    for port in "${ports[@]}"; do
        if port_in_use $port; then
            conflicting_ports+=($port)
        fi
    done
    
    if [ ${#conflicting_ports[@]} -gt 0 ]; then
        print_warning "Ports in use: ${conflicting_ports[*]}"
        print_status "Attempting to clean up existing containers..."
        docker-compose -f docker-compose.dev.yml down 2>/dev/null || true
        sleep 2
    fi
    
    # Create required databases if they don't exist
    print_status "Ensuring required databases exist..."
    docker-compose -f docker-compose.dev.yml up -d postgres
    sleep 5
    
    # Wait for PostgreSQL to be ready
    wait_for_service "PostgreSQL" 5432
    
    # Create databases
    docker exec climaris-postgres psql -U climaris -d climaris -c "CREATE DATABASE IF NOT EXISTS airflow;" 2>/dev/null || true
    docker exec climaris-postgres psql -U climaris -d climaris -c "CREATE DATABASE IF NOT EXISTS mlflow;" 2>/dev/null || true
    print_success "Database setup completed"
    
    # Start all services
    print_status "Starting all Climaris services..."
    docker-compose -f docker-compose.dev.yml up -d
    
    # Wait for services to be ready
    print_status "Waiting for services to be ready..."
    sleep 10
    
    # Check service status
    print_status "Checking service status..."
    docker-compose -f docker-compose.dev.yml ps
    
    # Display access information
    echo ""
    print_success "Climaris Development Environment Started!"
    echo ""
    echo "🌐 Service Access URLs:"
    echo "  • Airflow UI:     http://localhost:8080 (admin/admin)"
    echo "  • Grafana:        http://localhost:3000 (admin/admin)"
    echo "  • Prometheus:     http://localhost:9090"
    echo "  • GeoServer:      http://localhost:8081 (admin/geoserver)"
    echo "  • MLflow:         http://localhost:5000"
    echo "  • PostgreSQL:     localhost:5432 (climaris/climaris)"
    echo ""
    echo "📊 Database Information:"
    echo "  • Main Database:  climaris"
    echo "  • Airflow DB:     airflow"
    echo "  • MLflow DB:      mlflow"
    echo ""
    echo "🔧 Useful Commands:"
    echo "  • View logs:      docker-compose -f docker-compose.dev.yml logs [service]"
    echo "  • Stop services:  docker-compose -f docker-compose.dev.yml down"
    echo "  • Restart:        docker-compose -f docker-compose.dev.yml restart [service]"
    echo ""
    print_status "Development environment is ready! 🚀"
}

# Function to stop all services
stop_climaris() {
    print_status "Stopping Climaris Development Environment..."
    docker-compose -f docker-compose.dev.yml down
    print_success "All services stopped"
}

# Function to show status
show_status() {
    print_status "Climaris Service Status:"
    docker-compose -f docker-compose.dev.yml ps
}

# Function to show logs
show_logs() {
    local service=${1:-""}
    if [ -n "$service" ]; then
        docker-compose -f docker-compose.dev.yml logs -f "$service"
    else
        docker-compose -f docker-compose.dev.yml logs -f
    fi
}

# Main script logic
case "${1:-start}" in
    start)
        start_climaris
        ;;
    stop)
        stop_climaris
        ;;
    restart)
        stop_climaris
        sleep 2
        start_climaris
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs "$2"
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs [service]}"
        echo ""
        echo "Commands:"
        echo "  start     - Start the Climaris development environment"
        echo "  stop      - Stop all services"
        echo "  restart   - Restart all services"
        echo "  status    - Show service status"
        echo "  logs      - Show logs (optionally for specific service)"
        echo ""
        echo "Examples:"
        echo "  $0 start"
        echo "  $0 logs airflow-webserver"
        echo "  $0 status"
        exit 1
        ;;
esac
