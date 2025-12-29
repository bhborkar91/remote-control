
from typing import *

class StringField:
    def __init__(self, name, value: str = ""):
        self.name = name
        self.value = value

class Button:
    def __init__(self, name: str, action: str = ""):
        self.name = name
        self.action = action

class FieldGroup:
    def __init__(self, name: str, fields: List = None):
        self.name = name
        self.fields = []
        if fields:
            self.fields.extend(fields)



class RootApp:

    def get(self):
        return FieldGroup("apps", [
            Button("Messaging", "message")
            ])
    

class MessageApp:

    def get(self):
        return FieldGroup("Chat", [
            StringField("history"),
            StringField("message"),
            Button("Send", "message")
            ])
    
    def post(self, data: Dict):
        message = data.get("message", "")
        history = data.get("history", "")
        if history:
            history += "\n"
        history += f"User: {message}\nBot: This is a response to '{message}'"
        return FieldGroup("Chat", [
            StringField("history", history),
            StringField("message", ""),
            Button("Send", "message")
            ])