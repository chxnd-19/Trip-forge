#!/bin/bash

echo "=============================================="
echo "        Starting TripForge via Docker         "
echo "=============================================="
echo ""
echo "🚀 Frontend URL: http://localhost:3000"
echo "⚙️  Backend API Gateway: http://localhost:8080"
echo "📊 Eureka Dashboard: http://localhost:8761"
echo ""
echo "Press Ctrl+C to gracefully stop all services."
echo "=============================================="
echo ""

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "Error: docker-compose could not be found."
    echo "Please ensure Docker is installed and running."
    exit 1
fi

# Start the frontend, backend, and all dependencies
docker-compose up --build
