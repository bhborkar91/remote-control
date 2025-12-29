class Payload:
    def __init__(self, **kwargs):
        """Initialize all fields with their default values or provided values from kwargs."""
        for attr_name in dir(self.__class__):
            if attr_name.startswith('_'):
                continue
            
            attr_value = getattr(self.__class__, attr_name)
            
            # Initialize fields with their default values or provided values
            if isinstance(attr_value, (IntField, StringField)):
                if attr_name in kwargs:
                    setattr(self, attr_name, kwargs[attr_name])
                else:
                    setattr(self, f'_{attr_name}', attr_value.default)
    
    def describe(self):
        """Return a dictionary describing all fields in this instance."""
        properties = {}
        for attr_name in dir(self.__class__):
            # Skip private/magic attributes
            if attr_name.startswith('_'):
                continue
            
            attr_value = getattr(self.__class__, attr_name)
            
            # Check if it's a field instance (IntField, StringField, etc.)
            if isinstance(attr_value, (IntField, StringField)):
                # Get the actual value from the instance
                instance_value = getattr(self, attr_name)
                properties[attr_name] = {
                    'type': attr_value.__class__.__name__,
                    'default': attr_value.default,
                    'value': instance_value
                }
        
        # Convert class name to kebab-case (e.g., DummyAction -> dummy-action)
        class_name = self.__class__.__name__
        # Insert hyphen before uppercase letters and convert to lowercase
        kebab_name = ''.join(['-' + c.lower() if c.isupper() else c for c in class_name]).lstrip('-')
        
        return {
            'name': kebab_name,
            'properties': properties
        }
    

class IntField:
    def __init__(self, default=0):
        self.default = default
    
    def __set_name__(self, owner, name):
        self.name = name
        self.private_name = f'_{name}'
    
    def __get__(self, instance, owner):
        if instance is None:
            return self
        return getattr(instance, self.private_name, self.default)
    
    def __set__(self, instance, value):
        setattr(instance, self.private_name, value)

class StringField:
    def __init__(self, default=""):
        self.default = default
    
    def __set_name__(self, owner, name):
        self.name = name
        self.private_name = f'_{name}'
    
    def __get__(self, instance, owner):
        if instance is None:
            return self
        return getattr(instance, self.private_name, self.default)
    
    def __set__(self, instance, value):
        setattr(instance, self.private_name, value)

class DummyPayload(Payload):
    priority = IntField(default=0)
    name = StringField(default="DummyPayload")


class SimpleMessage(Payload):
    message = StringField(default="")

def payload(payload_class):
    """Decorator to mark an action class with its expected payload type."""
    def decorator(cls):
        cls._payload_class = payload_class
        
        @classmethod
        def get_payload_class(cls):
            """Return the payload class this action expects."""
            return cls._payload_class
        
        cls.get_payload_class = get_payload_class
        return cls
    return decorator

@payload(SimpleMessage)
class SimpleMessageAction:
    def execute(self, payload: SimpleMessage):
        """Print the message to console."""
        print(payload.message)

    
