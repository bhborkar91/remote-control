from flask import Flask, jsonify, request, session
from flask_cors import CORS
from context import Context
from apps import RootApp, MessageApp, MusicApp
from fields import FieldGroup, Button
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app, supports_credentials=True)  # Enable CORS for all routes with credentials

apps = {
    "root": RootApp(),
    "message": MessageApp(),
    "music": MusicApp()
}

@app.route('/apps', methods=['GET'])
def get_apps():
    """Get a list of all available apps"""
    app_list = list(apps.keys())
    return jsonify({"apps": app_list})

@app.route('/apps/<appname>', methods=['GET'])
def get_app(appname):
    """Call the get method on the specified app"""
    if appname not in apps:
        return jsonify({"error": "App not found"}), 404
    
    app_instance = apps[appname]
    context = Context(session)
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
    
    context = Context(session, data)
    result = app_instance.post(context)
    context.save()
    
    # Create common controls fieldgroup with refresh button
    common_controls = FieldGroup("Controls", [
        Button("Refresh", appname, "get")
    ])
    
    # Wrap result in parent FieldGroup with common controls prepended
    parent = FieldGroup("App", [common_controls, result])
    return jsonify(parent.describe())

if __name__ == '__main__':
    app.run(debug=True)
