#!/bin/bash
# deploy.sh

echo "🚀 Deploying Real Agentic Drone Configurator..."

# Create directory structure
mkdir -p backend/app/{models,services,api} frontend

# Build and start
docker-compose down
docker-compose build --no-cache
docker-compose up -d

echo "✅ Deployment complete!"
echo ""
echo "🌐 Frontend: http://localhost"
echo "🔧 Backend:  http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "🤖 Try it: Configure a racing drone with $1000 budget"
