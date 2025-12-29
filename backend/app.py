from flask import Flask, jsonify, request
from constants import ACTIONS

app = Flask(__name__)


@app.route('/actions', methods=['GET'])
def get_actions():
    """Return a list of descriptions for all available actions."""
    action_descriptions = []
    
    for action_class in ACTIONS:
        payload_class = action_class.get_payload_class()
        payload_instance = payload_class()
        action_descriptions.append(payload_instance.describe())
    
    return jsonify(action_descriptions)



if __name__ == '__main__':
    app.run(debug=True)
