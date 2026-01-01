from typing import List
from .field import Field
from .option import Option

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
