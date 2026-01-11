# Production Deployment Guide

This guide explains how to run the Remote Control backend as a production-grade WSGI server.

## Overview

The backend can run in two modes:
- **Development mode**: Uses Flask's built-in development server (not suitable for production)
- **Production mode**: Uses Gunicorn with Gevent workers for high performance and WebSocket support

## Quick Start

### Development Mode
```bash
cd backend
python app.py
```

### Production Mode

#### Option 1: Using the production script (Recommended)
```bash
./start_production.sh
```

#### Option 2: Using environment variables
```bash
export MODE=production
cd backend
python app.py
```

#### Option 3: Direct Gunicorn command
```bash
cd backend
gunicorn --config gunicorn_config.py app:app
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MODE` | `development` | Set to `production` for production mode |
| `HOST` | `0.0.0.0` | Host to bind the server to |
| `PORT` | `5000` | Port to bind the server to |
| `WORKERS` | `4` | Number of Gunicorn worker processes |
| `LOG_LEVEL` | `info` | Logging level (debug, info, warning, error, critical) |
| `SECRET_KEY` | `dev-secret-key...` | Flask secret key (must be changed in production) |
| `JWT_SECRET` | `jwt-secret-key...` | JWT signing secret (must be changed in production) |

### Example Production Configuration
```bash
export MODE=production
export HOST=0.0.0.0
export PORT=8000
export WORKERS=8
export LOG_LEVEL=warning
export SECRET_KEY="your-secure-random-secret-key-here"
export JWT_SECRET="your-secure-jwt-secret-here"
./start_production.sh
```

## Production Dependencies

The following packages are required for production:
- `gunicorn`: Production WSGI server
- `gevent`: Async networking library for efficient concurrency
- `gevent-websocket`: WebSocket support for Gunicorn

These are automatically installed when you run:
```bash
cd backend
pip install -r requirements.txt
```

## Gunicorn Configuration

The application includes a `gunicorn_config.py` file with optimized settings:

- **Worker Class**: `GeventWebSocketWorker` for WebSocket support
- **Workers**: Auto-calculated based on CPU cores (or configurable via env var)
- **Timeout**: 120 seconds
- **Max Requests**: 1000 (workers restart after this many requests to prevent memory leaks)
- **Logging**: Outputs to stdout/stderr for container-friendly logging

## Production Best Practices

### 1. Security
- **Always change default secrets** in production:
  ```bash
  export SECRET_KEY="$(openssl rand -hex 32)"
  export JWT_SECRET="$(openssl rand -hex 32)"
  ```
- Use HTTPS in production (configure reverse proxy like Nginx)
- Implement rate limiting
- Keep dependencies updated

### 2. Performance
- Set `WORKERS` to `2 * CPU_CORES + 1` for optimal performance
- Use a reverse proxy (Nginx, Apache) for static files and SSL termination
- Enable connection pooling if using a database
- Monitor memory usage and adjust `max_requests` if needed

### 3. Monitoring & Logging
- Use structured logging for easier parsing
- Set up application monitoring (e.g., Prometheus, DataDog)
- Configure log aggregation (e.g., ELK stack, Splunk)
- Monitor worker health and restart on failures

### 4. Deployment
- Use process managers like systemd or supervisor for auto-restart
- Implement health check endpoints
- Use container orchestration (Docker, Kubernetes) for scalability
- Set up CI/CD pipelines for automated deployments

## Systemd Service (Linux)

Create a systemd service file at `/etc/systemd/system/remote-control.service`:

```ini
[Unit]
Description=Remote Control Backend
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/path/to/remote-control/backend
Environment="MODE=production"
Environment="HOST=0.0.0.0"
Environment="PORT=5000"
Environment="WORKERS=4"
Environment="SECRET_KEY=your-secret-key"
Environment="JWT_SECRET=your-jwt-secret"
ExecStart=/path/to/remote-control/backend/venv/bin/gunicorn --config gunicorn_config.py app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable remote-control
sudo systemctl start remote-control
sudo systemctl status remote-control
```

## Docker Deployment

Create a `Dockerfile` in the backend directory:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV MODE=production
ENV HOST=0.0.0.0
ENV PORT=5000
ENV WORKERS=4

EXPOSE 5000

CMD ["gunicorn", "--config", "gunicorn_config.py", "app:app"]
```

Build and run:
```bash
docker build -t remote-control-backend .
docker run -p 5000:5000 \
  -e SECRET_KEY="your-secret" \
  -e JWT_SECRET="your-jwt-secret" \
  remote-control-backend
```

## Nginx Reverse Proxy

Example Nginx configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 86400;
    }
}
```

## Troubleshooting

### Workers not starting
- Check if the port is already in use: `sudo lsof -i :5000`
- Verify Python dependencies: `pip list`
- Check logs for errors

### WebSocket connection issues
- Ensure `gevent-websocket` is installed
- Verify worker class is `GeventWebSocketWorker`
- Check firewall settings
- Verify reverse proxy WebSocket configuration

### Performance issues
- Increase number of workers
- Check system resources (CPU, RAM)
- Enable connection pooling
- Consider horizontal scaling

## Health Check Endpoint

Add this to `app.py` for load balancer health checks:

```python
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "timestamp": time.time()})
```

## Monitoring

### Basic monitoring with systemd
```bash
sudo systemctl status remote-control
journalctl -u remote-control -f
```

### Resource monitoring
```bash
# CPU and memory usage
top -p $(pgrep -f gunicorn)

# Network connections
netstat -tulpn | grep :5000
```

## Support

For issues or questions, please refer to the main README.md or open an issue on GitHub.
