from flask import request
from flask_socketio import emit
from helpers.context import Context, has_session, get_session_data
import time


def init_socketio_handlers(socketio, apps, auth_service):
    """Initialize WebSocket handlers
    
    Args:
        socketio: SocketIO instance
        apps: Dictionary of app instances
        auth_service: AuthService instance for token verification
    """
    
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
        
        # Parse first message: "auth <token>"
        if msg.startswith('auth '):
            token = msg.split(' ', 1)[1]
            payload = auth_service.verify_token(token)
            
            if not payload:
                emit('error', {'message': 'Invalid or expired token'})
                return
            
            session_id = payload['session_id']
            # Store session_id in the connection context
            request.environ['ws_session_id'] = session_id
            emit('status', {'message': 'Authentication successful'})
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
                emit('error', {'message': 'Not authenticated. Send "auth <token>" first.'})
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
                    if not has_session(session_id):
                        emit('error', {'message': 'Session not found'})
                        break
                    
                    session_data = get_session_data(session_id)
                    context = Context({'_session_id': session_id})
                    context.session = session_data
                    
                    # Call the data method
                    try:
                        result = app_instance.data(context, key)
                        response_data = {
                            'appname': appname,
                            'key': key,
                            'timestamp': time.time()
                        }
                        
                        # Check if result is a Data object with refresh attribute
                        if hasattr(result, 'content'):
                            response_data['result'] = result.content
                            response_data['refresh'] = getattr(result, 'refresh', False)
                        else:
                            response_data['result'] = result
                            response_data['refresh'] = False
                        
                        emit('data', response_data)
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
