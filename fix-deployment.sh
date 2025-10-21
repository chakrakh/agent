#!/bin/bash
# fix-deployment.sh

echo "🔧 Fixing deployment issues..."

# Create missing files
mkdir -p backend/app/api

# Create the missing routes.py
cat > backend/app/api/routes.py << 'EOL'
from fastapi import APIRouter, HTTPException
from app.models.drone import DroneConfig
from app.services.agentic_service import AgenticDroneService
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

agentic_service = AgenticDroneService()

@router.post("/drones/configure")
async def configure_drone(config: DroneConfig):
    """Configure drone using real agentic system"""
    try:
        logger.info(f"Configuration request: {config.drone_type}, ${config.budget}")
        result = await agentic_service.configure_drone(config)
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error"))
            
        return result
        
    except Exception as e:
        logger.error(f"API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "agentic-drone-backend"}
EOL

# Create init files
touch backend/app/__init__.py
touch backend/app/models/__init__.py
touch backend/app/services/__init__.py
touch backend/app/api/__init__.py

# Create nginx config for frontend
cat > frontend/nginx.conf << 'EOL'
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        add_header 'Access-Control-Allow-Origin' '*' always;
        add_header 'Access-Control-Allow-Methods' 'GET, POST, PUT, DELETE, OPTIONS' always;
        add_header 'Access-Control-Allow-Headers' 'Authorization,Content-Type,Accept,Origin,User-Agent,DNT,Cache-Control,X-Mx-ReqToken,Keep-Alive,X-Requested-With,If-Modified-Since' always;
        
        if ($request_method = 'OPTIONS') {
            return 204;
        }
    }
}
EOL

# Update frontend Dockerfile
cat > frontend/Dockerfile << 'EOL'
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
EOL

# Update docker-compose with health checks
cat > docker-compose.yml << 'EOL'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      backend:
        condition: service_healthy
    restart: unless-stopped
EOL

echo "✅ Fixes applied! Restarting services..."

# Restart services
docker-compose down
docker-compose build --no-cache
docker-compose up -d

echo "⏳ Waiting for backend to be healthy..."
sleep 10

# Check if services are running
echo "🔍 Checking services..."
docker-compose ps

# Test backend
echo "🧪 Testing backend..."
curl -f http://localhost:8000/health && echo "Backend: ✅" || echo "Backend: ❌"

echo ""
echo "🎯 Your agentic drone configurator should now be working!"
echo "🌐 Open: http://localhost"
echo "🔧 API: http://localhost:8000/health"

