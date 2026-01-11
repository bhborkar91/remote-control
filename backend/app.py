from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO
from helpers.context import Context, initialize_session
from apps import RootApp, MessageApp, MusicApp
from fields import FieldGroup, Button
from websocket_handlers import init_socketio_handlers
from auth_service import AuthService
import os
import time
import json
import jwt
import uuid
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
JWT_SECRET = os.environ.get('JWT_SECRET', 'jwt-secret-key-change-in-production')
CORS(app)  # No credentials needed with JWT
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize authentication service
auth_service = AuthService(jwt_secret=JWT_SECRET)

# Initialize authentication service
auth_service = AuthService(jwt_secret=JWT_SECRET)

apps = {
    "root": RootApp(),
    "message": MessageApp(),
    "music": MusicApp()
}

# Initialize WebSocket handlers with auth_service
init_socketio_handlers(socketio, apps, auth_service)

def require_auth(f):
    """Decorator to require JWT authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"error": "Missing or invalid authorization header"}), 401
        
        token = auth_header.split(' ')[1]
        payload = auth_service.verify_token(token)
        
        if not payload:
            return jsonify({"error": "Invalid or expired token"}), 401
        
        request.session_id = payload['session_id']
        return f(*args, **kwargs)
    
    return decorated_function

def get_session_dict():
    """Get session dict from JWT token"""
    return {'_session_id': request.session_id}

@app.route('/auth', methods=['POST'])
def auth():
    """Authenticate user and return JWT with session ID"""
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    
    # Authenticate using AuthService
    token = auth_service.login(username, password)
    
    if not token:
        return jsonify({"error": "Invalid credentials"}), 401
    
    # Get session_id from token
    payload = auth_service.verify_token(token)
    session_id = payload['session_id']
    
    # Initialize session storage
    initialize_session(session_id)
    
    return jsonify({
        "token": token,
        "session_id": session_id
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for load balancers and monitoring"""
    return jsonify({
        "status": "healthy",
        "timestamp": time.time(),
        "service": "remote-control-backend"
    })

@app.route('/apps', methods=['GET'])
@require_auth
def get_apps():
    """Get a list of all available apps"""
    app_list = list(apps.keys())
    return jsonify({"apps": app_list})

@app.route('/apps/<appname>', methods=['GET'])
@require_auth
def get_app(appname):
    """Call the get method on the specified app"""
    if appname not in apps:
        return jsonify({"error": "App not found"}), 404
    
    app_instance = apps[appname]
    context = Context(get_session_dict())
    result = app_instance.get(context)
    context.save()
    
    # Create common controls fieldgroup with refresh button
    common_controls = FieldGroup("Controls", [
        Button("Refresh", appname, "get")
    ])
    
    # Wrap result in parent FieldGroup with common controls prepended
    parent = FieldGroup("App", [common_controls, result])
    return jsonify(parent.describe())

@app.route('/apps/<appname>', methods=['POST'])
@require_auth
def post_app(appname):
    """Call the post method on the specified app"""
    if appname not in apps:
        return jsonify({"error": "App not found"}), 404
    
    app_instance = apps[appname]
    data = request.get_json() or {}
    
    if not hasattr(app_instance, 'post'):
        return jsonify({"error": "App does not support POST method"}), 405
    
    context = Context(get_session_dict(), data)
    result = app_instance.post(context)
    context.save()
    
    # If post returns None, call get method instead
    if result is None:
        context = Context(get_session_dict())
        result = app_instance.get(context)
        context.save()
    
    # Create common controls fieldgroup with refresh button
    common_controls = FieldGroup("Controls", [
        Button("Refresh", appname, "get")
    ])
    
    # Wrap result in parent FieldGroup with common controls prepended
    parent = FieldGroup("App", [common_controls, result])
    return jsonify(parent.describe())

@app.route('/apps/<appname>/data/<key>', methods=['GET'])
@require_auth
def get_app_data(appname, key):
    """Call the data method on the specified app"""
    if appname not in apps:
        return jsonify({"error": "App not found"}), 404
    
    app_instance = apps[appname]
    
    if not hasattr(app_instance, 'data'):
        return jsonify({"error": "App does not support data method"}), 405
    
    context = Context(get_session_dict())
    try:
        result = app_instance.data(context, key)
        response_data = {
            "appname": appname,
            "key": key,
            "timestamp": time.time()
        }
        
        # Check if result is a Data object with refresh attribute
        if hasattr(result, 'content'):
            response_data["result"] = result.content
            response_data["refresh"] = getattr(result, 'refresh', False)
        else:
            response_data["result"] = result
            response_data["refresh"] = False
        
        return jsonify(response_data)
    except Exception as e:
        print(f"Error calling {appname}.data({key}): {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

def run_development():
    """Run the application in development mode"""
    socketio.run(app, debug=True, allow_unsafe_werkzeug=True, host='0.0.0.0', port=5000)

def run_production():
    """Run the application in production mode with Gunicorn"""
    import subprocess
    import sys
    
    # Get configuration from environment
    host = os.environ.get('HOST', '0.0.0.0')
    port = os.environ.get('PORT', '5000')
    workers = os.environ.get('WORKERS', '4')
    
    # Gunicorn command with gevent worker class for WebSocket support
    cmd = [
        'gunicorn',
        '--bind', f'{host}:{port}',
        '--workers', workers,
        '--worker-class', 'geventwebsocket.gunicorn.workers.GeventWebSocketWorker',
        '--log-level', 'info',
        '--access-logfile', '-',
        '--error-logfile', '-',
        '--timeout', '120',
        '--keepalive', '5',
        'app:app'
    ]
    
    print(f"Starting production server on {host}:{port} with {workers} workers...")
    subprocess.run(cmd)

if __name__ == '__main__':
    # Check if running in production mode
    mode = os.environ.get('MODE', 'development').lower()
    
    if mode == 'production':
        run_production()
    else:
        run_development()
