#!/usr/bin/env python3
"""
E1 Enterprise ERP - Production Server Deployment
=================================================
This script provides production-ready deployment options including:
- Gunicorn/Uvicorn for backend
- Build and serve frontend
- Docker deployment
- Systemd service generation

Usage:
    python server_deploy.py build           # Build frontend for production
    python server_deploy.py serve           # Serve with production settings
    python server_deploy.py docker          # Generate Docker files
    python server_deploy.py systemd         # Generate systemd service files
    python server_deploy.py nginx           # Generate nginx configuration
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent
BACKEND_DIR = BASE_DIR / "backend"
FRONTEND_DIR = BASE_DIR / "frontend"
BUILD_DIR = FRONTEND_DIR / "build"


class Colors:
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    ENDC = '\033[0m'


def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.ENDC}")


def print_error(text):
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_info(text):
    print(f"{Colors.CYAN}ℹ {text}{Colors.ENDC}")


def build_frontend():
    """Build frontend for production"""
    print(f"\n{Colors.BOLD}Building Frontend for Production{Colors.ENDC}\n")
    
    os.chdir(FRONTEND_DIR)
    
    # Check for yarn or npm
    if shutil.which("yarn"):
        result = subprocess.run(["yarn", "build"], capture_output=False)
    else:
        result = subprocess.run(["npm", "run", "build"], capture_output=False)
    
    if result.returncode == 0:
        print_success(f"Frontend built successfully!")
        print_info(f"Build output: {BUILD_DIR}")
        return True
    else:
        print_error("Frontend build failed")
        return False


def serve_production():
    """Run production server"""
    print(f"\n{Colors.BOLD}Starting Production Server{Colors.ENDC}\n")
    
    # Check if gunicorn is installed
    if not shutil.which("gunicorn"):
        print_info("Installing gunicorn...")
        subprocess.run([sys.executable, "-m", "pip", "install", "gunicorn"])
    
    workers = os.cpu_count() * 2 + 1
    host = os.environ.get("HOST", "0.0.0.0")
    port = os.environ.get("PORT", "8001")
    
    print_info(f"Starting Gunicorn with {workers} workers on {host}:{port}")
    
    os.chdir(BACKEND_DIR)
    os.system(f"gunicorn server:app -w {workers} -k uvicorn.workers.UvicornWorker -b {host}:{port}")


def generate_dockerfile():
    """Generate Docker configuration files"""
    print(f"\n{Colors.BOLD}Generating Docker Configuration{Colors.ENDC}\n")
    
    # Backend Dockerfile
    backend_dockerfile = """# E1 Enterprise ERP - Backend Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

# Copy application code
COPY . .

# Environment variables
ENV HOST=0.0.0.0
ENV PORT=8001

EXPOSE 8001

# Run with gunicorn
CMD ["gunicorn", "server:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8001"]
"""
    
    with open(BACKEND_DIR / "Dockerfile", 'w') as f:
        f.write(backend_dockerfile)
    print_success(f"Created {BACKEND_DIR / 'Dockerfile'}")
    
    # Frontend Dockerfile
    frontend_dockerfile = """# E1 Enterprise ERP - Frontend Dockerfile
FROM node:18-alpine as builder

WORKDIR /app

# Copy package files
COPY package.json yarn.lock* ./
RUN yarn install --frozen-lockfile

# Copy source and build
COPY . .
RUN yarn build

# Production image with nginx
FROM nginx:alpine

# Copy build output
COPY --from=builder /app/build /usr/share/nginx/html

# Copy nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
"""
    
    with open(FRONTEND_DIR / "Dockerfile", 'w') as f:
        f.write(frontend_dockerfile)
    print_success(f"Created {FRONTEND_DIR / 'Dockerfile'}")
    
    # Frontend nginx.conf
    nginx_conf = """server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;

    # Handle React Router
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Cache static assets
    location ~* \\.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
"""
    
    with open(FRONTEND_DIR / "nginx.conf", 'w') as f:
        f.write(nginx_conf)
    print_success(f"Created {FRONTEND_DIR / 'nginx.conf'}")
    
    # docker-compose.yml
    docker_compose = """# E1 Enterprise ERP - Docker Compose
version: '3.8'

services:
  mongodb:
    image: mongo:7
    container_name: erp-mongodb
    restart: unless-stopped
    volumes:
      - mongodb_data:/data/db
    ports:
      - "27017:27017"
    environment:
      - MONGO_INITDB_DATABASE=erp_database

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: erp-backend
    restart: unless-stopped
    ports:
      - "8001:8001"
    environment:
      - MONGO_URL=mongodb://mongodb:27017
      - DB_NAME=erp_database
      - JWT_SECRET=${JWT_SECRET:-your-super-secret-jwt-key}
      - CORS_ORIGINS=*
      - EMERGENT_LLM_KEY=${EMERGENT_LLM_KEY:-}
    depends_on:
      - mongodb

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      args:
        - REACT_APP_BACKEND_URL=http://localhost:8001
    container_name: erp-frontend
    restart: unless-stopped
    ports:
      - "80:80"
    depends_on:
      - backend

volumes:
  mongodb_data:
"""
    
    with open(BASE_DIR / "docker-compose.yml", 'w') as f:
        f.write(docker_compose)
    print_success(f"Created {BASE_DIR / 'docker-compose.yml'}")
    
    print()
    print_info("Docker files generated! To deploy:")
    print_info("  1. docker-compose build")
    print_info("  2. docker-compose up -d")
    print_info("  3. Access at http://localhost")


def generate_systemd_services():
    """Generate systemd service files for Linux servers"""
    print(f"\n{Colors.BOLD}Generating Systemd Service Files{Colors.ENDC}\n")
    
    user = os.environ.get("USER", "www-data")
    app_dir = str(BASE_DIR.absolute())
    
    # Backend service
    backend_service = f"""[Unit]
Description=E1 Enterprise ERP Backend
After=network.target mongodb.service

[Service]
Type=simple
User={user}
WorkingDirectory={app_dir}/backend
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
EnvironmentFile={app_dir}/backend/.env
ExecStart=/usr/local/bin/gunicorn server:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8001
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
"""
    
    service_dir = BASE_DIR / "systemd"
    service_dir.mkdir(exist_ok=True)
    
    with open(service_dir / "erp-backend.service", 'w') as f:
        f.write(backend_service)
    print_success(f"Created {service_dir / 'erp-backend.service'}")
    
    print()
    print_info("To install systemd services:")
    print_info(f"  sudo cp {service_dir}/*.service /etc/systemd/system/")
    print_info("  sudo systemctl daemon-reload")
    print_info("  sudo systemctl enable erp-backend")
    print_info("  sudo systemctl start erp-backend")


def generate_nginx_config():
    """Generate nginx reverse proxy configuration"""
    print(f"\n{Colors.BOLD}Generating Nginx Configuration{Colors.ENDC}\n")
    
    nginx_config = """# E1 Enterprise ERP - Nginx Configuration
# Place this file in /etc/nginx/sites-available/erp
# Then: sudo ln -s /etc/nginx/sites-available/erp /etc/nginx/sites-enabled/

upstream backend {
    server 127.0.0.1:8001;
}

server {
    listen 80;
    server_name your-domain.com;  # Change to your domain

    # Frontend static files
    root /var/www/erp/frontend/build;
    index index.html;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;

    # API requests to backend
    location /api {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 86400;
    }

    # Frontend routes (React Router)
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Cache static assets
    location ~* \\.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}

# HTTPS configuration (uncomment after setting up SSL)
# server {
#     listen 443 ssl http2;
#     server_name your-domain.com;
#
#     ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
#     ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
#
#     # ... copy location blocks from above ...
# }
"""
    
    config_dir = BASE_DIR / "nginx"
    config_dir.mkdir(exist_ok=True)
    
    with open(config_dir / "erp.conf", 'w') as f:
        f.write(nginx_config)
    print_success(f"Created {config_dir / 'erp.conf'}")
    
    print()
    print_info("To use this nginx configuration:")
    print_info(f"  1. sudo cp {config_dir / 'erp.conf'} /etc/nginx/sites-available/erp")
    print_info("  2. sudo ln -s /etc/nginx/sites-available/erp /etc/nginx/sites-enabled/")
    print_info("  3. Edit the config to set your domain name")
    print_info("  4. sudo nginx -t && sudo systemctl reload nginx")
    print()
    print_info("For HTTPS with Let's Encrypt:")
    print_info("  sudo certbot --nginx -d your-domain.com")


def print_usage():
    print(f"""
{Colors.BOLD}E1 Enterprise ERP - Production Deployment Tool{Colors.ENDC}

Usage: python server_deploy.py <command>

Commands:
  build     Build frontend for production
  serve     Run with production settings (Gunicorn)
  docker    Generate Docker configuration files
  systemd   Generate systemd service files (Linux)
  nginx     Generate nginx reverse proxy config

Deployment Options:

  1. Simple Server Deployment:
     python server_deploy.py build
     python server_deploy.py serve

  2. Docker Deployment:
     python server_deploy.py docker
     docker-compose up -d

  3. Full Linux Server Setup:
     python server_deploy.py build
     python server_deploy.py systemd
     python server_deploy.py nginx
     # Then follow printed instructions

Environment Variables:
  HOST          Backend host (default: 0.0.0.0)
  PORT          Backend port (default: 8001)
  JWT_SECRET    JWT secret key
  MONGO_URL     MongoDB connection string
""")


def main():
    if len(sys.argv) < 2:
        print_usage()
        return
    
    command = sys.argv[1].lower()
    
    if command == "build":
        build_frontend()
    elif command == "serve":
        serve_production()
    elif command == "docker":
        generate_dockerfile()
    elif command == "systemd":
        generate_systemd_services()
    elif command == "nginx":
        generate_nginx_config()
    elif command in ["help", "-h", "--help"]:
        print_usage()
    else:
        print_error(f"Unknown command: {command}")
        print_usage()


if __name__ == "__main__":
    main()
