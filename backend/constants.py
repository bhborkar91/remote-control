
# List of all available activities
Activities = []

def register_activity(activity_class):
    """Register an activity class."""
    if activity_class not in Activities:
        Activities.append(activity_class)

# Registry for action handlers
action_registry = {}

def register_action(action_name, action_class):
    """Register an action handler class."""
    action_registry[action_name] = action_class

# Import activities to trigger registration
import actions.simple_message
import actions.directory_list
