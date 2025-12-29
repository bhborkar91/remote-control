# Remote Control

A Flask backend for managing activities through a REST API.

## Project Structure

```
remote-control/
└── backend/
    ├── actions/
    │   ├── base.py              # Base Activity class
    │   └── simple_message.py    # SimpleMessage activity
    ├── fields/
    │   ├── int_field.py         # IntField class
    │   ├── string_field.py      # StringField class
    │   └── option_field.py      # OptionField class
    ├── tests/
    │   └── actions.http         # HTTP test requests
    ├── app.py                   # Flask application
    ├── constants.py             # Activities registry
    └── requirements.txt         # Python dependencies
```

## Features

- **Dynamic Activity System**: Define activities with typed fields
- **Field Types**: Support for StringField, IntField, and OptionField
- **REST API**: GET activities list with their schemas
- **Type-safe Activities**: Class-based activity definitions

## Setup

1. Install Python dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Run the Flask server:
```bash
python app.py
```

The backend will be available at `http://localhost:5000`

### API Endpoints

- `GET /activities` - List all available activities with their field schemas

## Creating New Activities

1. Create a new activity class:
```python
from actions.base import Activity
from fields.string_field import StringField

class MyActivity(Activity):
    my_field = StringField(default="")
```

2. Register the activity in `constants.py`:
```python
from actions.my_activity import MyActivity

Activities = [
    SimpleMessage,
    MyActivity  # Add your activity here
]
```

## Field Types

- **StringField**: Text input
  ```python
  field_name = StringField(default="")
  ```

- **IntField**: Numeric input
  ```python
  field_name = IntField(default=0)
  ```

- **OptionField**: Dropdown selection
  ```python
  field_name = OptionField(
      default="option1",
      options=[
          {"key": "option1", "display_name": "Option 1"},
          {"key": "option2", "display_name": "Option 2"}
      ]
  )
  ```

## Example Activity

The included SimpleMessage activity demonstrates:
- String input for the message
- Option field for case transformation (upper/lower/default)
- Field schema generation

## Testing

Use the included `.http` file in `backend/tests/` with the REST Client extension in VS Code to test the API endpoints.
