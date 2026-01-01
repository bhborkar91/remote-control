
from typing import *

class Context:
    def __init__(self, session: Dict, request_data: Dict = None):
        self.session = session
        self.request_data = request_data or {}
    
    def get_session(self, key: str, default=None):
        """Get a value from the session"""
        return self.session.get(key, default)
    
    def set_session(self, key: str, value):
        """Store a value in the session"""
        self.session[key] = value
    
    def get_data(self, key: str, default=None):
        """Get a value from the request body"""
        return self.request_data.get(key, default)

class Field:
    pass

class Option:
    def __init__(self, key: str, value: str):
        self.key = key
        self.value = value
    
    def describe(self):
        return {
            "key": self.key,
            "value": self.value
        }

class StringField(Field):
    def __init__(self, name, value: str = ""):
        self.name = name
        self.value = value
    
    def describe(self):
        return {
            "type": "string",
            "name": self.name,
            "value": self.value
        }

class ReadOnlyField(Field):
    def __init__(self, name, value: str = ""):
        self.name = name
        self.value = value
    
    def describe(self):
        return {
            "type": "readonly",
            "name": self.name,
            "value": self.value
        }

class DropdownField(Field):
    def __init__(self, name: str, options: List[Option], value: str = ""):
        self.name = name
        self.options = options
        self.value = value if value else (options[0].key if options else "")
    
    def describe(self):
        return {
            "type": "dropdown",
            "name": self.name,
            "options": [option.describe() for option in self.options],
            "value": self.value
        }

class Button(Field):
    def __init__(self, name: str, action: str = "", method: str = "get"):
        self.name = name
        self.action = action
        self.method = method
    
    def describe(self):
        return {
            "type": "button",
            "name": self.name,
            "action": self.action,
            "method": self.method
        }

class FieldGroup(Field):
    def __init__(self, name: str, fields: List = None):
        self.name = name
        self.fields = []
        if fields:
            self.fields.extend(fields)
    
    def describe(self):
        return {
            "type": "group",
            "name": self.name,
            "fields": [field.describe() for field in self.fields]
        }



class RootApp:

    def get(self, context: Context):
        return FieldGroup("apps", [
            Button("Messaging", "message")
            ])
    

class MessageApp:

    def get(self, context: Context):
        history = context.get_session("chat_history", "")
        return FieldGroup("Chat", [
            ReadOnlyField("history", history),
            StringField("message"),
            Button("Send", "message", "post")
            ])
    
    def post(self, context: Context):
        message = context.get_data("message", "")
        history = context.get_session("chat_history", "")
        if history:
            history += "\n"
        history += f"User: {message}\nBot: This is a response to '{message}'"
        context.set_session("chat_history", history)
        return FieldGroup("Chat", [
            ReadOnlyField("history", history),
            StringField("message", ""),
            Button("Send", "message", "post")
            ])