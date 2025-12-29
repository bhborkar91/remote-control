from flask import Flask, jsonify, request
from flask_cors import CORS
from base import RootApp,MessageApp

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

apps = {
    "message": MessageApp()
}

if __name__ == '__main__':
    app.run(debug=True)
