from .field import Field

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
