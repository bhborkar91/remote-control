# Remote Control

A Flask backend with React frontend for managing apps through a REST API with dynamic form rendering.

## Project Structure

```
remote-control/
├── backend/
│   ├── apps/
│   │   ├── __init__.py
│   │   ├── root_app.py          # Root app with app list
│   │   ├── message_app.py       # Chat message app
│   │   ├── music_app.py         # Music search and player
│   │   └── test_music_app.py    # Music app tests
│   ├── fields/
│   │   ├── __init__.py
│   │   ├── field.py             # Base Field class
│   │   ├── option.py            # Option class for dropdowns
│   │   ├── string_field.py      # StringField class
│   │   ├── readonly_field.py    # ReadOnlyField class
│   │   ├── dropdown_field.py    # DropdownField class
│   │   ├── button.py            # Button class
│   │   └── field_group.py       # FieldGroup class
│   ├── context.py               # Context for session and request data
│   ├── file_opener.py           # File opener utility
│   ├── app.py                   # Flask application
│   ├── constants.py             # Constants
│   ├── test.http                # HTTP test requests
│   └── requirements.txt         # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── FormRenderer.jsx # Dynamic form renderer
│   │   │   └── FormRenderer.css # Form styles
│   │   ├── App.jsx              # Main app component
│   │   ├── App.css              # App styles
│   │   ├── index.css            # Global styles
│   │   └── main.jsx             # Entry point
│   ├── package.json             # Node dependencies
│   └── vite.config.js           # Vite configuration
└── start.sh                     # Start script with auto-restart

```

## Features

- **Dynamic App System**: Define apps with typed fields
- **Field Types**: StringField, ReadOnlyField, DropdownField, Button, FieldGroup
- **Session Management**: Context-based session storage
- **REST API**: GET/POST endpoints for app interaction
- **React Frontend**: Dynamic form rendering based on API responses
- **Music Search**: Search and play MP3 files from $HOME/Music
- **Auto-restart**: Development server automatically restarts on crash
- **Type-safe Apps**: Class-based app definitions
- **Comprehensive Tests**: Pytest test suite with mocked dependencies

## Setup

1. Install Python dependencies:
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Install frontend dependencies:
```bash
cd frontend
npm install
```

3. Run both servers (with auto-restart):
```bash
./start.sh
```

The backend will be available at `http://localhost:5000`
The frontend will be available at `http://localhost:5173`

### API Endpoints

- `GET /apps` - List all available apps
- `GET /apps/:appname` - Get app interface (calls app's get method)
- `POST /apps/:appname` - Submit data to app (calls app's post method)

## Creating New Apps

1. Create a new app class in `backend/apps/`:
```python
from context import Context
from fields import StringField, Button, FieldGroup

class MyApp:
    def get(self, context: Context):
        return FieldGroup("My App", [
            StringField("input", ""),
            Button("Submit", "myapp", "post")
        ])
    
    def post(self, context: Context):
        input_value = context.get_data("input", "")
        # Process the input
        return FieldGroup("My App", [
            StringField("input", input_value),
            Button("Submit", "myapp", "post")
        ])
```

2. Register the app in `backend/apps/__init__.py`:
```python
from .my_app import MyApp

__all__ = ['RootApp', 'MessageApp', 'MusicApp', 'MyApp']
```

3. Add the app instance in `backend/app.py`:
```python
apps = {
    "root": RootApp(),
    "message": MessageApp(),
    "music": MusicApp(),
    "myapp": MyApp()
}
```

## Field Types

- **StringField**: Text input
  ```python
  StringField(name="field_name", value="default")
  ```

- **ReadOnlyField**: Read-only text display
  ```python
  ReadOnlyField(name="output", value="text")
  ```

- **DropdownField**: Dropdown selection
  ```python
  DropdownField(
      name="choice",
      options=[
          Option("key1", "Display 1"),
          Option("key2", "Display 2")
      ],
      value="key1"
  )
  ```

- **Button**: Action button
  ```python
  Button(
      name="Submit",
      action="myapp",
      method="post",
      parameter="action",  # optional
      value="submit"       # optional
  )
  ```

- **FieldGroup**: Group of fields
  ```python
  FieldGroup(
      name="Group Name",
      fields=[field1, field2, button]
  )
  ```

## Example Apps

### Message App
Demonstrates:
- Session-based chat history storage
- String input for messages
- Read-only field for history display
- POST method for processing

### Music App
Demonstrates:
- File system search ($HOME/Music)
- Dynamic result buttons
- Button parameters for file selection
- Security validation (path traversal protection)
- Integration with system file opener

## Running Tests

```bash
cd backend
./venv/bin/python -m pytest apps/test_music_app.py -v
```

## Context API

The Context class provides session and request data access:

```python
def post(self, context: Context):
    # Get data from request body
    value = context.get_data("field_name", default="")
    
    # Store data in session
    context.set_session("key", value)
    
    # Retrieve from session
    stored = context.get_session("key", default=None)
```

## Testing

Use the included `.http` file in `backend/tests/` with the REST Client extension in VS Code to test the API endpoints.
