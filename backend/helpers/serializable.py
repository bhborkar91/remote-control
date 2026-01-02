"""
Decorator to make classes serializable by specifying which attributes to persist.
"""
from typing import List, Any, Dict
from functools import wraps


def serializable(attributes: List[str]):
    """
    Decorator to make a class serializable for pickle/JSON.
    
    Args:
        attributes: List of attribute names to include in serialization
        
    Usage:
        @serializable(['name', 'value', 'settings'])
        class MyClass:
            def __init__(self):
                self.name = "test"
                self.value = 42
                self.settings = {}
                self.temp_data = []  # This won't be serialized
    """
    def decorator(cls):
        original_init = cls.__init__
        
        @wraps(original_init)
        def new_init(self, *args, **kwargs):
            original_init(self, *args, **kwargs)
            # Store the list of serializable attributes
            self._serializable_attrs = attributes
        
        def __getstate__(self) -> Dict[str, Any]:
            """Get state for pickling/JSON serialization."""
            state = {}
            for attr in attributes:
                if hasattr(self, attr):
                    state[attr] = getattr(self, attr)
            return state
        
        def __setstate__(self, state: Dict[str, Any]) -> None:
            """Restore state from pickling/JSON deserialization."""
            # Initialize all attributes by calling __init__ if possible
            # This ensures non-serialized attributes are properly initialized
            try:
                original_init(self)
            except TypeError:
                # __init__ requires arguments, skip initialization
                pass
            
            # Then apply the serialized state
            for attr, value in state.items():
                setattr(self, attr, value)
            # Store the list of serializable attributes
            self._serializable_attrs = attributes
        
        def to_dict(self) -> Dict[str, Any]:
            """Convert to dictionary for JSON serialization."""
            return self.__getstate__()
        
        @classmethod
        def from_dict(cls_method, data: Dict[str, Any]):
            """Create instance from dictionary."""
            obj = cls_method.__new__(cls_method)
            obj.__setstate__(data)
            return obj
        
        # Add methods to the class
        cls.__init__ = new_init
        cls.__getstate__ = __getstate__
        cls.__setstate__ = __setstate__
        cls.to_dict = to_dict
        cls.from_dict = from_dict
        
        return cls
    
    return decorator
