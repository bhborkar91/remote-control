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
│   │   ├── readonly_update_field.py # ReadOnlyUpdateField with WebSocket support
│   │   ├── dropdown_field.py    # DropdownField class
│   │   ├── button.py            # Button class
│   │   └── field_group.py       # FieldGroup class
│   ├── context.py               # Context for session and request data
│   ├── file_opener.py           # File opener utility
│   ├── music_player.py          # MusicPlayer utility for MPV control
│   ├── serializable.py          # @serializable decorator for class serialization
│   ├── inspect_session.py       # CLI tool to inspect session storage
│   ├── app.py                   # Flask application
│   ├── constants.py             # Constants
│   ├── test.http                # HTTP test requests
│   └── requirements.txt         # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── FormRenderer.jsx        # Dynamic form renderer
│   │   │   ├── FormRenderer.css        # Form styles
│   │   │   ├── StringFieldComponent.jsx
│   │   │   ├── ReadOnlyFieldComponent.jsx
│   │   │   ├── ReadOnlyUpdateFieldComponent.jsx  # WebSocket-enabled auto-updating field
│   │   │   ├── DropdownFieldComponent.jsx
│   │   │   ├── ButtonComponent.jsx
│   │   │   └── FieldGroupComponent.jsx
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
- **Field Types**: StringField, ReadOnlyField, ReadOnlyUpdateField, DropdownField, Button, FieldGroup
- **Real-time Updates**: WebSocket-based auto-updating fields with server-side polling
- **Session Management**: Server-side session storage with pickle persistence
- **Session Persistence**: Sessions retained across server restarts
- **REST API**: GET/POST endpoints for app interaction
- **WebSocket API**: Real-time data streaming for live updates
- **Data Polling**: Server-side polling with WebSocket push to clients
- **React Frontend**: Dynamic form rendering with nested field group support
- **Component Architecture**: Modular field components for easy customization
- **Music Search**: Search and play MP3 files from $HOME/Music
- **Music Player Control**: Play, pause, and monitor MPV player via IPC socket
- **Player Status Display**: Real-time playback status with time position via WebSocket
- **Auto-restart**: Development server automatically restarts on crash
- **Type-safe Apps**: Class-based app definitions
- **Serialization Support**: Custom @serializable decorator for class persistence
- **Session Inspection**: CLI tool to inspect session storage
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
- `GET /apps/:appname/data/:key` - Get data from app's data method (one-time fetch)
- `GET /session` - Get current session ID for WebSocket connections
- `WebSocket /socket.io` - WebSocket endpoint for real-time data streaming

### WebSocket Protocol

1. Connect to `ws://localhost:5000/socket.io`
2. Send `session_id <id>` message with your session ID
3. Send `data <appname> <key>` message to start polling
4. Receive `data` events with updated values every second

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

- **ReadOnlyUpdateField**: Auto-updating read-only field (WebSocket-enabled)
  ```python
  ReadOnlyUpdateField(
      name="status",
      value="initial value",
      appname="music",      # App to poll data from
      data_key="status"     # Key for data method
  )
  ```
  The field automatically updates via WebSocket by calling `app.data(context, data_key)` every second.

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
- MusicPlayer integration with Celluloid/MPV
- Player control (play, pause, restart)
- Real-time status display with playback position via WebSocket
- ReadOnlyUpdateField for auto-updating status
- Session persistence of player state
- Connection error handling with auto-retry
- Security validation (path traversal protection)
- Data method implementation for WebSocket polling

## Music Player

The Music App uses the `MusicPlayer` utility class to control Celluloid media player via MPV's IPC socket:

### Features
- **Start Player**: Launches Celluloid with IPC socket enabled
- **Play Files**: Load and play music files with space-safe handling
- **Toggle Pause**: Control playback state
- **Status Query**: Get current playback status, position, and file
- **Auto-retry**: Automatically restart player on connection errors
- **Session Persistence**: Player state survives server restarts
- **File Replay**: Resume playing same file after connection errors

### Usage
```python
from music_player import MusicPlayer

# Create player instance
player = MusicPlayer()

# Start the player
player.start_player()

# Play a file
player.play("/path/to/music.mp3")

# Toggle pause/play
player.toggle_pause()

# Get status
status = player.status()  # Returns dict with player state
```

## Serializable Decorator

The `@serializable` decorator simplifies class serialization for session persistence:

```python
from serializable import serializable

@serializable(['pid', 'socket_path', 'current_file'])
class MusicPlayer:
    def __init__(self):
        self.pid = None
        self.socket_path = '/tmp/mpvsocket'
        self.current_file = None
        self.process = None  # Not serialized
    
    # Methods automatically get to_dict() and from_dict()
```

### Features
- **Selective Serialization**: Only specified attributes are serialized
- **Automatic Methods**: Generates `__getstate__`, `__setstate__`, `to_dict()`, `from_dict()`
- **Proper Deserialization**: Calls `__init__` to ensure all attributes exist
- **Pickle Support**: Works seamlessly with pickle serialization

## Session Inspection

Use the `inspect_session.py` CLI tool to debug session storage:

```bash
cd backend
./inspect_session.py

# List all sessions
Sessions found: 3

# Inspect specific session
./inspect_session.py <session-id>
```

## Running Tests

```bash
cd backend
./venv/bin/python -m pytest apps/test_music_app.py -v
```

## Context API

The Context class provides session and request data access with server-side persistence:

```python
def post(self, context: Context):
    # Get data from request body
    value = context.get_data("field_name", default="")
    
    # Store data in session (persisted server-side)
    context.set_session("key", value)
    
    # Retrieve from session
    stored = context.get_session("key", default=None)
    
    # Save session (automatically persisted to disk)
    context.save()

def data(self, context: Context, key: str):
    """Data method for WebSocket polling"""
    if key == "status":
        # Return data that will be pushed to clients via WebSocket
        player = context.get_session("music_player")
        return player.get_status() if player else "No player"
    return None
```

### Session Storage
- **Server-side Storage**: Sessions stored in backend, not in browser
- **Pickle Persistence**: Sessions saved to `.session_storage.pkl`
- **UUID Session IDs**: Secure session identification
- **Automatic Persistence**: Sessions saved after each API call
- **Serialization Support**: Custom classes can be stored with `@serializable`
- **WebSocket Support**: Session ID shared between REST and WebSocket connections
```

## Testing

Use the included `.http` file in `backend/tests/` with the REST Client extension in VS Code to test the API endpoints.
