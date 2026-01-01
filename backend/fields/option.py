class Option:
    def __init__(self, key: str, value: str):
        self.key = key
        self.value = value
    
    def describe(self):
        return {
            "key": self.key,
            "value": self.value
        }
