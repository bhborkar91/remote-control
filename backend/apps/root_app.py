from helpers.context import Context
from fields import Button, FieldGroup

class RootApp:
    def get(self, context: Context):
        return FieldGroup("apps", [
            Button("Messaging", "message"),
            Button("Music", "music")
        ])
