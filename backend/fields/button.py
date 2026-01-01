from .field import Field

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
