from .field import Field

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
