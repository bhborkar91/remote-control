from flask import Flask, jsonify, request, session
from flask_cors import CORS
from flask_socketio import SocketIO, emit, disconnect
from context import Context, _server_session_storage
from apps import RootApp, MessageApp, MusicApp
from fields import FieldGroup, Button
import os
import time
import json

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app, supports_credentials=True)  # Enable CORS for all routes with credentials
socketio = SocketIO(app, cors_allowed_origins="*")

apps = {
    "root": RootApp(),
    "message": MessageApp(),
    "music": MusicApp()
}

def get_session_dict():
    """Get session dict, optionally overridden by X-Session-ID header"""
    session_id = request.headers.get('X-Session-ID')
    if session_id:
        # Use custom session ID from header
        return {'_session_id': session_id}
    return session

@app.route('/apps', methods=['GET'])
def get_apps():
    """Get a list of all available apps"""
    app_list = list(apps.keys())
    return jsonify({"apps": app_list})

@app.route('/session', methods=['GET'])
def get_session_info():
    """Get session ID for WebSocket connections"""
    context = Context(get_session_dict())
    context.save()
    return jsonify({"session_id": context._session_id})

@app.route('/apps/<appname>', methods=['GET'])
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
    
    # Create common controls fieldgroup with refresh button
    common_controls = FieldGroup("Controls", [
        Button("Refresh", appname, "get")
    ])
    
    # Wrap result in parent FieldGroup with common controls prepended
    parent = FieldGroup("App", [common_controls, result])
    return jsonify(parent.describe())

@app.route('/apps/<appname>/data/<key>', methods=['GET'])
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
        return jsonify({
            "appname": appname,
            "key": key,
            "result": result,
            "timestamp": time.time()
        })
    except Exception as e:
        print(f"Error calling {appname}.data({key}): {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    print('Client disconnected')

@socketio.on('message')
def handle_message(msg):
    """Handle WebSocket messages for data polling"""
    print(f'Received message: {msg}')
    
    # Parse first message: "session_id <id>"
    if msg.startswith('session_id '):
        session_id = msg.split(' ', 1)[1]
        # Store session_id in the connection context
        request.environ['ws_session_id'] = session_id
        emit('status', {'message': 'Session ID received'})
        return
    
    # Parse second message: "data <appname> <key>"
    if msg.startswith('data '):
        parts = msg.split(' ', 2)
        if len(parts) != 3:
            emit('error', {'message': 'Invalid data message format. Expected: data <appname> <key>'})
            return
        
        _, appname, key = parts
        session_id = request.environ.get('ws_session_id')
        
        if not session_id:
            emit('error', {'message': 'Session ID not set. Send "session_id <id>" first.'})
            return
        
        if appname not in apps:
            emit('error', {'message': f'App "{appname}" not found'})
            return
        
        app_instance = apps[appname]
        
        if not hasattr(app_instance, 'data'):
            emit('error', {'message': f'App "{appname}" does not support data method'})
            return
        
        # Start polling
        emit('status', {'message': f'Starting to poll {appname}.data({key})'})
        
        try:
            while True:
                # Get session data
                if session_id not in _server_session_storage:
                    emit('error', {'message': 'Session not found'})
                    break
                
                session_data = _server_session_storage[session_id]
                context = Context({'_session_id': session_id})
                context.session = session_data
                
                # Call the data method
                try:
                    result = app_instance.data(context, key)
                    emit('data', {
                        'appname': appname,
                        'key': key,
                        'result': result,
                        'timestamp': time.time()
                    })
                except Exception as e:
                    emit('error', {'message': f'Error calling data method: {str(e)}'})
                    print(f"Error calling {appname}.data({key}): {e}")
                    import traceback
                    traceback.print_exc()
                
                # Wait 1 second before next poll
                socketio.sleep(1)
        except Exception as e:
            emit('error', {'message': f'Polling stopped: {str(e)}'})
            print(f"Polling error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    socketio.run(app, debug=True, allow_unsafe_werkzeug=True)
