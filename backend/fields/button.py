from .field import Field

class Button(Field):
    def __init__(self, name: str, action: str = "", method: str = "get", parameter: str = "", value: str = ""):
        self.name = name
        self.action = action
        self.method = method
        self.parameter = parameter
        self.value = value
    
    def describe(self):
        result = {
            "type": "button",
            "name": self.name,
            "action": self.action,
            "method": self.method
        }
        if self.parameter:
            result["parameter"] = self.parameter
            result["value"] = self.value
        return result
