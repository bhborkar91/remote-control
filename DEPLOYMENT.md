# Production Deployment with Nginx and Ngrok

This guide explains how to deploy the Remote Control application with frontend and backend behind Nginx, with optional public exposure via ngrok.

## Quick Start

### Basic Production Deployment

```bash
./start_production.sh
```

This will:
1. Build the frontend to static files
2. Start the backend WSGI server with Gunicorn
3. Configure and start Nginx to serve both
4. Display the local access URL

### Production Deployment with Ngrok

```bash
./start_production.sh --ngrok
```

With custom subdomain (requires paid ngrok account):
```bash
./start_production.sh --ngrok --ngrok-subdomain myapp
```

### Stop All Services

```bash
./stop_production.sh
```

## Prerequisites

### Required Software

1. **Node.js and npm** (for frontend build)
   ```bash
   # Ubuntu/Debian
   sudo apt-get install nodejs npm
   
   # macOS
   brew install node
   ```

2. **Python 3.8+** (for backend)
   ```bash
   python3 --version
   ```

3. **Nginx** (for serving)
   ```bash
   # Ubuntu/Debian
   sudo apt-get install nginx
   
   # CentOS/RHEL
   sudo yum install nginx
   
   # macOS
   brew install nginx
   ```

4. **Ngrok** (optional, for public exposure)
   ```bash
   # Download from https://ngrok.com/download
   # Or using snap (Linux)
   sudo snap install ngrok
   
   # Authenticate
   ngrok authtoken YOUR_TOKEN
   ```

## Architecture

```
┌─────────────┐
│   Client    │
│  (Browser)  │
└──────┬──────┘
       │ HTTP/HTTPS
       ▼
┌─────────────┐     Optional Public Access
│   Ngrok     │◄────────────────────────────
│  (Port 80)  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Nginx     │
│  (Port 80)  │
└──────┬──────┘
       │
       ├──────► Frontend Static Files (React build)
       │         └─ /frontend/dist/
       │
       └──────► Backend API (/api/*)
                 │
                 ▼
          ┌─────────────┐
          │  Gunicorn   │
          │  (Port 5000)│
          │   + Gevent  │
          │  WebSocket  │
          └─────────────┘
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BACKEND_PORT` | `5000` | Backend Gunicorn port |
| `NGINX_PORT` | `80` | Nginx listening port |
| `WORKERS` | `4` | Number of Gunicorn workers |
| `LOG_LEVEL` | `info` | Backend logging level |
| `SECRET_KEY` | *(dev key)* | Flask secret key |
| `JWT_SECRET` | *(dev key)* | JWT signing secret |

### Custom Configuration Example

```bash
export BACKEND_PORT=8000
export NGINX_PORT=8080
export WORKERS=8
export SECRET_KEY="$(openssl rand -hex 32)"
export JWT_SECRET="$(openssl rand -hex 32)"
./start_production.sh
```

## File Structure

```
remote-control/
├── start_production.sh      # Main deployment script
├── stop_production.sh        # Stop all services
├── nginx.conf                # Nginx configuration template
├── PRODUCTION.md             # Production deployment guide
├── DEPLOYMENT.md             # This file
├── frontend/
│   ├── src/
│   │   └── config.js         # Environment-aware API config
│   └── dist/                 # Built static files (generated)
└── backend/
    ├── app.py                # Flask application
    ├── gunicorn_config.py    # Gunicorn configuration
    └── venv/                 # Python virtual environment
```

## Nginx Configuration

The deployment automatically generates an nginx configuration that:

- Serves frontend static files from `/frontend/dist/`
- Proxies API requests from `/api/*` to backend at `http://127.0.0.1:5000`
- Handles WebSocket connections at `/socket.io`
- Provides health check at `/health`
- Sets proper caching headers for static assets

### Custom Nginx Configuration

Edit `nginx.conf` before running `start_production.sh` to customize:

- Add SSL/HTTPS support
- Configure custom domains
- Add rate limiting
- Set up additional security headers

## Frontend Configuration

The frontend automatically adapts to the environment:

- **Development mode** (npm run dev): Connects to `http://localhost:5000`
- **Production mode** (built): Uses relative URLs (`/api`, `/socket.io`) proxied by Nginx

This is configured in [frontend/src/config.js](frontend/src/config.js).

## Ngrok Setup

### First-time Setup

1. Create account at https://ngrok.com
2. Install ngrok
3. Get auth token from dashboard
4. Authenticate:
   ```bash
   ngrok authtoken YOUR_TOKEN_HERE
   ```

### Using Ngrok

**Free tier (random URL):**
```bash
./start_production.sh --ngrok
```

**Paid tier (custom subdomain):**
```bash
./start_production.sh --ngrok --ngrok-subdomain myapp
# Will be accessible at: https://myapp.ngrok.io
```

### Ngrok Dashboard

When ngrok is running, access the dashboard at:
```
http://localhost:4040
```

View:
- Request/response inspection
- Traffic statistics
- Replay requests

## Service Management

### Check Service Status

```bash
# Backend status
ps aux | grep gunicorn

# Nginx status
sudo systemctl status nginx
# or
ps aux | grep nginx

# Ngrok status
ps aux | grep ngrok
```

### View Logs

```bash
# Nginx access log
tail -f /var/log/nginx/access.log

# Nginx error log
tail -f /var/log/nginx/error.log

# Backend logs (if not using daemon mode)
# Check the terminal where start_production.sh is running
```

### Restart Individual Services

```bash
# Restart backend only
kill $(cat gunicorn.pid)
cd backend
source venv/bin/activate
gunicorn --config gunicorn_config.py --bind 127.0.0.1:5000 \
  --worker-class geventwebsocket.gunicorn.workers.GeventWebSocketWorker \
  --daemon --pid ../gunicorn.pid app:app

# Restart nginx
sudo nginx -s reload

# Restart ngrok
pkill ngrok
ngrok http 80 &
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 80
sudo lsof -i :80
sudo lsof -i :5000

# Kill process
sudo kill -9 <PID>
```

### Permission Denied (Port 80)

Ports below 1024 require sudo on Linux:

**Option 1: Use higher port**
```bash
export NGINX_PORT=8080
./start_production.sh
```

**Option 2: Run with sudo**
```bash
sudo -E ./start_production.sh
```

**Option 3: Grant nginx capability**
```bash
sudo setcap 'cap_net_bind_service=+ep' /usr/sbin/nginx
```

### Frontend Not Loading

1. Check if build succeeded:
   ```bash
   ls -la frontend/dist/
   ```

2. Check nginx configuration:
   ```bash
   nginx -t -c nginx.conf.generated
   ```

3. Check nginx error log:
   ```bash
   tail -f /var/log/nginx/error.log
   ```

### Backend Not Responding

1. Check if backend is running:
   ```bash
   curl http://localhost:5000/health
   ```

2. Check gunicorn logs

3. Verify Python dependencies:
   ```bash
   cd backend
   source venv/bin/activate
   pip list
   ```

### WebSocket Connection Issues

1. Verify gevent-websocket is installed:
   ```bash
   pip list | grep gevent-websocket
   ```

2. Check nginx WebSocket proxy configuration in `nginx.conf`

3. Test WebSocket directly:
   ```bash
   curl -i -N \
     -H "Connection: Upgrade" \
     -H "Upgrade: websocket" \
     -H "Sec-WebSocket-Version: 13" \
     -H "Sec-WebSocket-Key: test" \
     http://localhost/socket.io/
   ```

### Ngrok Issues

**"Ngrok not found":**
```bash
# Install ngrok
snap install ngrok
# or download from https://ngrok.com/download
```

**"Authentication required":**
```bash
ngrok authtoken YOUR_TOKEN
```

**"Subdomain not available" (free tier):**
Remove the `--ngrok-subdomain` flag or upgrade to paid plan.

## Production Best Practices

### 1. Security

**Change default secrets:**
```bash
export SECRET_KEY="$(openssl rand -hex 32)"
export JWT_SECRET="$(openssl rand -hex 32)"
```

**Add these to a secure location:**
```bash
# Create .env file (add to .gitignore!)
cat > .env << EOF
SECRET_KEY=$(openssl rand -hex 32)
JWT_SECRET=$(openssl rand -hex 32)
EOF

# Load before starting
source .env
./start_production.sh
```

**Use HTTPS in production:**
- Get SSL certificate (Let's Encrypt, etc.)
- Update nginx.conf with SSL configuration
- Or use ngrok HTTPS (automatic with free tier)

### 2. Monitoring

Set up monitoring for:
- Server health (`/health` endpoint)
- Response times
- Error rates
- Resource usage (CPU, memory, disk)

### 3. Backups

Backup important data:
```bash
# User data
cp backend/users.json backup/users.json.$(date +%Y%m%d)

# Session data (if persisted)
# Configuration files
```

### 4. Updates

Keep dependencies updated:
```bash
# Frontend
cd frontend
npm update
npm audit fix

# Backend
cd backend
source venv/bin/activate
pip list --outdated
pip install -U package_name
```

### 5. Resource Limits

Set appropriate worker count:
```bash
# Rule of thumb: (2 * CPU_CORES) + 1
WORKERS=$((2 * $(nproc) + 1))
export WORKERS
```

## Systemd Service (Optional)

For automatic startup on system boot:

Create `/etc/systemd/system/remote-control.service`:

```ini
[Unit]
Description=Remote Control Application
After=network.target

[Service]
Type=forking
User=your-username
WorkingDirectory=/path/to/remote-control
Environment="SECRET_KEY=your-secret"
Environment="JWT_SECRET=your-jwt-secret"
ExecStart=/path/to/remote-control/start_production.sh
ExecStop=/path/to/remote-control/stop_production.sh
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable remote-control
sudo systemctl start remote-control
sudo systemctl status remote-control
```

## Docker Deployment (Alternative)

See [PRODUCTION.md](PRODUCTION.md) for Docker deployment instructions.

## Support

For issues or questions:
- Check [PRODUCTION.md](PRODUCTION.md) for backend-specific details
- Check logs in `/var/log/nginx/`
- Review [troubleshooting](#troubleshooting) section above

## License

See main README.md for license information.
