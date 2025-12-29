import unittest
from base import Action, IntField, StringField, DummyAction


class TestActionFields(unittest.TestCase):
    """Test cases for Action class field behavior."""
    
    def test_default_values(self):
        """Test that fields are initialized with default values."""
        action = DummyAction()
        self.assertEqual(action.priority, 0)
        self.assertEqual(action.name, "DummyAction")
    
    def test_set_attributes(self):
        """Test that instance attributes can be set."""
        action = DummyAction()
        action.priority = 10
        action.name = "CustomAction"
        
        self.assertEqual(action.priority, 10)
        self.assertEqual(action.name, "CustomAction")
    
    def test_get_attributes(self):
        """Test that instance attributes can be retrieved."""
        action = DummyAction()
        action.priority = 42
        action.name = "TestAction"
        
        retrieved_priority = action.priority
        retrieved_name = action.name
        
        self.assertEqual(retrieved_priority, 42)
        self.assertEqual(retrieved_name, "TestAction")
    
    def test_describe_method(self):
        """Test that describe method returns correct field information."""
        action = DummyAction()
        description = action.describe()
        
        self.assertIn('priority', description)
        self.assertIn('name', description)
        
        self.assertEqual(description['priority']['type'], 'IntField')
        self.assertEqual(description['priority']['default'], 0)
        self.assertEqual(description['priority']['value'], 0)
        
        self.assertEqual(description['name']['type'], 'StringField')
        self.assertEqual(description['name']['default'], 'DummyAction')
        self.assertEqual(description['name']['value'], 'DummyAction')
    
    def test_describe_with_modified_values(self):
        """Test that describe method reflects modified values."""
        action = DummyAction()
        action.priority = 99
        action.name = "ModifiedAction"
        
        description = action.describe()
        
        self.assertEqual(description['priority']['value'], 99)
        self.assertEqual(description['name']['value'], 'ModifiedAction')
        
        # Defaults should remain unchanged
        self.assertEqual(description['priority']['default'], 0)
        self.assertEqual(description['name']['default'], 'DummyAction')
    
    def test_multiple_instances_independence(self):
        """Test that multiple instances have independent values."""
        action1 = DummyAction()
        action2 = DummyAction()
        
        action1.priority = 10
        action1.name = "Action1"
        
        action2.priority = 20
        action2.name = "Action2"
        
        self.assertEqual(action1.priority, 10)
        self.assertEqual(action1.name, "Action1")
        self.assertEqual(action2.priority, 20)
        self.assertEqual(action2.name, "Action2")
    
    def test_custom_action_subclass(self):
        """Test that custom Action subclasses work correctly."""
        class CustomAction(Action):
            level = IntField(default=5)
            description = StringField(default="Custom")
        
        action = CustomAction()
        
        # Test defaults
        self.assertEqual(action.level, 5)
        self.assertEqual(action.description, "Custom")
        
        # Test setting values
        action.level = 100
        action.description = "CustomDescription"
        
        self.assertEqual(action.level, 100)
        self.assertEqual(action.description, "CustomDescription")
        
        # Test describe
        description = action.describe()
        self.assertEqual(description['level']['value'], 100)
        self.assertEqual(description['description']['value'], 'CustomDescription')
    
    def test_int_field_type_flexibility(self):
        """Test that IntField accepts different integer values."""
        action = DummyAction()
        
        test_values = [0, 1, -1, 100, -100, 999999]
        for value in test_values:
            action.priority = value
            self.assertEqual(action.priority, value)
    
    def test_string_field_type_flexibility(self):
        """Test that StringField accepts different string values."""
        action = DummyAction()
        
        test_values = ["", "test", "Test Action", "123", "special!@#$"]
        for value in test_values:
            action.name = value
            self.assertEqual(action.name, value)


if __name__ == '__main__':
    unittest.main()
