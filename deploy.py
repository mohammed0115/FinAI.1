#!/usr/bin/env python3
"""
E1 Enterprise ERP - Local/Server Deployment Script
===================================================
This script helps you deploy the ERP application locally or on a server.

Usage:
    python deploy.py setup      # Install all dependencies
    python deploy.py run        # Run both backend and frontend
    python deploy.py backend    # Run only backend
    python deploy.py frontend   # Run only frontend
    python deploy.py check      # Check system requirements
    python deploy.py config     # Generate .env configuration files
"""

import os
import sys
import subprocess
import shutil
import platform
import time
import signal
from pathlib import Path

# Configuration
BASE_DIR = Path(__file__).parent
BACKEND_DIR = BASE_DIR / "backend"
FRONTEND_DIR = BASE_DIR / "frontend"

# Default configuration
DEFAULT_CONFIG = {
    "MONGO_URL": "mongodb://localhost:27017",
    "DB_NAME": "erp_database",
    "JWT_SECRET": "your-super-secret-jwt-key-change-in-production",
    "CORS_ORIGINS": "*",
    "EMERGENT_LLM_KEY": "",  # Optional: For AI features
    "BACKEND_HOST": "0.0.0.0",
    "BACKEND_PORT": "8001",
    "FRONTEND_PORT": "3000",
}


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text:^60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")


def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.ENDC}")


def print_error(text):
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_warning(text):
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def print_info(text):
    print(f"{Colors.CYAN}ℹ {text}{Colors.ENDC}")


def run_command(command, cwd=None, shell=True, capture_output=False):
    """Run a shell command and return the result"""
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            shell=shell,
            capture_output=capture_output,
            text=True
        )
        return result.returncode == 0, result
    except Exception as e:
        return False, str(e)


def check_command_exists(command):
    """Check if a command exists in the system"""
    return shutil.which(command) is not None


def check_requirements():
    """Check if all required tools are installed"""
    print_header("Checking System Requirements")
    
    requirements = {
        "python3": "Python 3.8+",
        "pip3": "pip (Python package manager)",
        "node": "Node.js 16+",
        "npm": "npm (Node package manager)",
        "mongod": "MongoDB (optional - can use cloud)",
    }
    
    all_ok = True
    optional_missing = []
    
    for cmd, name in requirements.items():
        if check_command_exists(cmd):
            # Get version
            if cmd == "python3":
                success, result = run_command("python3 --version", capture_output=True)
                version = result.stdout.strip() if success else "Unknown"
            elif cmd == "node":
                success, result = run_command("node --version", capture_output=True)
                version = result.stdout.strip() if success else "Unknown"
            elif cmd == "mongod":
                success, result = run_command("mongod --version", capture_output=True)
                version = "Installed" if success else "Unknown"
            else:
                version = "Installed"
            print_success(f"{name}: {version}")
        else:
            if cmd == "mongod":
                print_warning(f"{name}: Not found (You can use MongoDB Atlas instead)")
                optional_missing.append(cmd)
            else:
                print_error(f"{name}: Not found")
                all_ok = False
    
    # Check for yarn (preferred) or npm
    if check_command_exists("yarn"):
        print_success("yarn: Installed (preferred)")
    elif check_command_exists("npm"):
        print_warning("yarn: Not found (using npm instead)")
    
    print()
    
    if all_ok:
        print_success("All required dependencies are installed!")
        if optional_missing:
            print_info("Note: MongoDB is optional if using MongoDB Atlas")
    else:
        print_error("Some required dependencies are missing. Please install them first.")
        print_info("\nInstallation guides:")
        print_info("  Python: https://www.python.org/downloads/")
        print_info("  Node.js: https://nodejs.org/")
        print_info("  MongoDB: https://www.mongodb.com/docs/manual/installation/")
    
    return all_ok


def generate_config():
    """Generate configuration files"""
    print_header("Generating Configuration Files")
    
    # Backend .env
    backend_env_path = BACKEND_DIR / ".env"
    print_info(f"Generating {backend_env_path}")
    
    backend_env_content = f"""# E1 Enterprise ERP - Backend Configuration
# Generated by deploy.py

# MongoDB Connection
MONGO_URL="{DEFAULT_CONFIG['MONGO_URL']}"
DB_NAME="{DEFAULT_CONFIG['DB_NAME']}"

# Security
JWT_SECRET="{DEFAULT_CONFIG['JWT_SECRET']}"
CORS_ORIGINS="{DEFAULT_CONFIG['CORS_ORIGINS']}"

# AI Features (Optional - Get from Emergent profile)
EMERGENT_LLM_KEY="{DEFAULT_CONFIG['EMERGENT_LLM_KEY']}"
"""
    
    with open(backend_env_path, 'w') as f:
        f.write(backend_env_content)
    print_success(f"Created {backend_env_path}")
    
    # Frontend .env
    frontend_env_path = FRONTEND_DIR / ".env"
    print_info(f"Generating {frontend_env_path}")
    
    backend_url = f"http://localhost:{DEFAULT_CONFIG['BACKEND_PORT']}"
    frontend_env_content = f"""# E1 Enterprise ERP - Frontend Configuration
# Generated by deploy.py

REACT_APP_BACKEND_URL={backend_url}
"""
    
    with open(frontend_env_path, 'w') as f:
        f.write(frontend_env_content)
    print_success(f"Created {frontend_env_path}")
    
    print()
    print_warning("IMPORTANT: Edit the .env files to configure your settings:")
    print_info(f"  Backend:  {backend_env_path}")
    print_info(f"  Frontend: {frontend_env_path}")
    print()
    print_info("Key settings to update:")
    print_info("  - MONGO_URL: Your MongoDB connection string")
    print_info("  - JWT_SECRET: Change to a secure random string")
    print_info("  - EMERGENT_LLM_KEY: Add your key for AI features")


def setup_dependencies():
    """Install all dependencies"""
    print_header("Installing Dependencies")
    
    # Backend dependencies
    print_info("Installing backend dependencies (Python)...")
    success, _ = run_command("pip3 install -r requirements.txt", cwd=BACKEND_DIR)
    if success:
        print_success("Backend dependencies installed")
    else:
        print_error("Failed to install backend dependencies")
        return False
    
    # Frontend dependencies
    print_info("Installing frontend dependencies (Node.js)...")
    
    # Use yarn if available, otherwise npm
    if check_command_exists("yarn"):
        success, _ = run_command("yarn install", cwd=FRONTEND_DIR)
    else:
        success, _ = run_command("npm install", cwd=FRONTEND_DIR)
    
    if success:
        print_success("Frontend dependencies installed")
    else:
        print_error("Failed to install frontend dependencies")
        return False
    
    print()
    print_success("All dependencies installed successfully!")
    return True


def run_backend():
    """Run the backend server"""
    print_header("Starting Backend Server")
    
    host = DEFAULT_CONFIG['BACKEND_HOST']
    port = DEFAULT_CONFIG['BACKEND_PORT']
    
    print_info(f"Starting FastAPI server on http://{host}:{port}")
    print_info("Press Ctrl+C to stop")
    print()
    
    os.chdir(BACKEND_DIR)
    os.system(f"uvicorn server:app --host {host} --port {port} --reload")


def run_frontend():
    """Run the frontend development server"""
    print_header("Starting Frontend Server")
    
    port = DEFAULT_CONFIG['FRONTEND_PORT']
    
    print_info(f"Starting React development server on http://localhost:{port}")
    print_info("Press Ctrl+C to stop")
    print()
    
    os.chdir(FRONTEND_DIR)
    
    # Set environment variable for port
    os.environ['PORT'] = port
    
    if check_command_exists("yarn"):
        os.system("yarn start")
    else:
        os.system("npm start")


def run_both():
    """Run both backend and frontend"""
    print_header("Starting E1 Enterprise ERP")
    
    print_info("This will start both backend and frontend servers.")
    print_info("For production, consider using a process manager like PM2 or supervisord.")
    print()
    
    # Check if we're on Unix-like system for background processes
    if platform.system() != 'Windows':
        print_info("Starting backend in background...")
        backend_cmd = f"cd {BACKEND_DIR} && uvicorn server:app --host {DEFAULT_CONFIG['BACKEND_HOST']} --port {DEFAULT_CONFIG['BACKEND_PORT']} --reload"
        subprocess.Popen(backend_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print_success(f"Backend started on http://localhost:{DEFAULT_CONFIG['BACKEND_PORT']}")
        
        time.sleep(2)  # Wait for backend to start
        
        print_info("Starting frontend...")
        run_frontend()
    else:
        print_warning("On Windows, please run backend and frontend in separate terminals:")
        print_info("  Terminal 1: python deploy.py backend")
        print_info("  Terminal 2: python deploy.py frontend")


def print_usage():
    """Print usage information"""
    print_header("E1 Enterprise ERP - Deployment Tool")
    
    print("""
Usage: python deploy.py <command>

Commands:
  check     Check system requirements
  config    Generate .env configuration files
  setup     Install all dependencies
  backend   Run backend server only
  frontend  Run frontend server only
  run       Run both backend and frontend

Examples:
  python deploy.py check      # First, check requirements
  python deploy.py config     # Generate config files
  python deploy.py setup      # Install dependencies
  python deploy.py run        # Start the application

Quick Start:
  1. python deploy.py check
  2. python deploy.py config
  3. Edit .env files with your settings
  4. python deploy.py setup
  5. python deploy.py run

For production deployment, see README.md
""")


def main():
    if len(sys.argv) < 2:
        print_usage()
        return
    
    command = sys.argv[1].lower()
    
    if command == "check":
        check_requirements()
    elif command == "config":
        generate_config()
    elif command == "setup":
        if check_requirements():
            generate_config()
            setup_dependencies()
    elif command == "backend":
        run_backend()
    elif command == "frontend":
        run_frontend()
    elif command == "run":
        run_both()
    elif command in ["help", "-h", "--help"]:
        print_usage()
    else:
        print_error(f"Unknown command: {command}")
        print_usage()


if __name__ == "__main__":
    main()
