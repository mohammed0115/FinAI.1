# E1 Enterprise ERP - Deployment Guide

## Quick Start (Local Development)

```bash
# 1. Check requirements
python deploy.py check

# 2. Generate configuration files
python deploy.py config

# 3. Edit .env files with your settings
# - backend/.env: Set MONGO_URL, JWT_SECRET
# - frontend/.env: Set REACT_APP_BACKEND_URL

# 4. Install dependencies
python deploy.py setup

# 5. Run the application
python deploy.py run
```

## Production Deployment Options

### Option 1: Docker Deployment (Recommended)

```bash
# Generate Docker files
python server_deploy.py docker

# Build and run
docker-compose build
docker-compose up -d

# Access at http://localhost
```

### Option 2: Linux Server (Ubuntu/Debian)

```bash
# 1. Build frontend
python server_deploy.py build

# 2. Generate systemd services
python server_deploy.py systemd

# 3. Install services
sudo cp systemd/*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable erp-backend
sudo systemctl start erp-backend

# 4. Setup nginx
python server_deploy.py nginx
sudo cp nginx/erp.conf /etc/nginx/sites-available/erp
sudo ln -s /etc/nginx/sites-available/erp /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

### Option 3: Cloud Platforms

#### Railway
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

#### Render
1. Push code to GitHub
2. Create new Web Service on Render
3. Connect repository
4. Set environment variables
5. Deploy

## Environment Variables

### Backend (.env)
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=erp_database
JWT_SECRET=your-super-secret-key-change-me
CORS_ORIGINS=*
EMERGENT_LLM_KEY=sk-emergent-xxx  # For AI features
```

### Frontend (.env)
```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

## MongoDB Setup

### Local MongoDB
```bash
# Ubuntu/Debian
sudo apt install mongodb
sudo systemctl start mongodb

# macOS (Homebrew)
brew install mongodb-community
brew services start mongodb-community
```

### MongoDB Atlas (Cloud)
1. Create account at https://www.mongodb.com/cloud/atlas
2. Create a cluster
3. Get connection string
4. Update MONGO_URL in backend/.env

## SSL/HTTPS Setup

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal is configured automatically
```

## Troubleshooting

### Backend won't start
- Check MongoDB is running: `sudo systemctl status mongodb`
- Check .env file exists and has correct values
- Check logs: `journalctl -u erp-backend -f`

### Frontend build fails
- Clear node_modules: `rm -rf node_modules && yarn install`
- Check Node.js version: `node --version` (needs 16+)

### Connection refused
- Check backend is running on correct port
- Check REACT_APP_BACKEND_URL matches backend URL
- Check CORS_ORIGINS allows frontend domain

## Default Credentials

After first registration, use your created credentials.
Or register a new account at /register

## Support

For issues specific to the Emergent platform:
- Use the support chat in Emergent
- Check documentation at https://emergent.sh/docs
