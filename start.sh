#!/bin/bash

# BI Accelerations Tool Startup Script
# This script starts all the necessary services for the BI Accelerations tool

echo "🚀 Starting BI Accelerations Tool..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "📝 Please edit .env file with your configuration values before continuing."
    echo "   Required: OPENAI_API_KEY, JIRA_URL, JIRA_USERNAME, JIRA_API_TOKEN"
    read -p "Press Enter after editing .env file to continue..."
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p logs
mkdir -p uploads
mkdir -p infrastructure/grafana/provisioning

# Start services with Docker Compose
echo "🐳 Starting services with Docker Compose..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 30

# Check service health
echo "🔍 Checking service health..."
docker-compose ps

# Show service URLs
echo ""
echo "✅ BI Accelerations Tool is starting up!"
echo ""
echo "🌐 Service URLs:"
echo "   Frontend Dashboard: http://localhost:3000"
echo "   Backend API:        http://localhost:8000"
echo "   API Documentation:  http://localhost:8000/docs"
echo "   Prometheus:         http://localhost:9090"
echo "   Grafana:            http://localhost:3001 (admin/admin)"
echo ""
echo "📊 Monitor logs with: docker-compose logs -f"
echo "🛑 Stop services with: docker-compose down"
echo ""
echo "🎯 The system will be fully ready in a few minutes."
echo "   Check the logs for any startup issues."
