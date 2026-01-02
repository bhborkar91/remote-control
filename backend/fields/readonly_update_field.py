from .field import Field

class ReadOnlyUpdateField(Field):
    def __init__(self, name, value: str = "", appname: str = "", data_key: str = ""):
        self.name = name
        self.value = value
        self.appname = appname
        self.data_key = data_key
    
    def describe(self):
        return {
            "type": "readonly_update",
            "name": self.name,
            "value": self.value,
            "appname": self.appname,
            "data_key": self.data_key
        }
