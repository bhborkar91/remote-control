from typing import List
from .field import Field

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
