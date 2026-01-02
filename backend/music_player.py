import subprocess
import socket
import json
import time
from typing import Optional, Dict, Any


class MusicPlayer:
    """Utility class to manage Celluloid music player instance."""
    
    def __init__(self):
        self.pid: Optional[int] = None
        self.process: Optional[subprocess.Popen] = None
        self.socket_path = "/tmp/mpvsocket"
        self.current_file: Optional[str] = None
    
    def __getstate__(self) -> Dict[str, Any]:
        """Get state for pickling/JSON serialization."""
        # Don't serialize the subprocess.Popen object
        return {
            'pid': self.pid,
            'socket_path': self.socket_path,
            'current_file': self.current_file
        }
    
    def __setstate__(self, state: Dict[str, Any]) -> None:
        """Restore state from pickling/JSON deserialization."""
        self.pid = state.get('pid')
        self.socket_path = state.get('socket_path', '/tmp/mpvsocket')
        self.current_file = state.get('current_file')
        self.process = None  # Process handle cannot be serialized, will reconnect if needed
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return self.__getstate__()
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MusicPlayer':
        """Create MusicPlayer instance from dictionary."""
        player = cls()
        player.__setstate__(data)
        return player
    
    def start_player(self) -> int:
        """
        Start an instance of Celluloid with MPV IPC server.
        
        Returns:
            int: The process ID (PID) of the started Celluloid instance.
            
        Raises:
            RuntimeError: If player is already running or fails to start.
        """
        if self.process and self.process.poll() is None:
            raise RuntimeError(f"Player already running with PID {self.pid}")
        
        try:
            self.process = subprocess.Popen(
                ["celluloid", "--mpv-input-ipc-server=/tmp/mpvsocket"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            self.pid = self.process.pid
            return self.pid
        except FileNotFoundError:
            raise RuntimeError("Celluloid not found. Please install Celluloid.")
        except Exception as e:
            raise RuntimeError(f"Failed to start Celluloid: {e}")
    
    def _send_command(self, command: list, retry: bool = True) -> None:
        """
        Send a command to the MPV IPC socket.
        
        Args:
            command: The command array to send to MPV.
            retry: Whether to retry after starting the player if socket is closed.
            
        Raises:
            RuntimeError: If unable to send command after retrying.
        """
        try:
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            sock.connect(self.socket_path)
            
            # MPV expects JSON formatted commands
            command_json = json.dumps({"command": command}) + "\n"
            sock.sendall(command_json.encode('utf-8'))
            sock.close()
        except (FileNotFoundError, ConnectionRefusedError, socket.error) as e:
            if retry:
                # Socket is closed, start the player and try again
                self.start_player()
                # Give the player a moment to start and create the socket
                time.sleep(1)
                
                # If there's a current file, replay it first
                if self.current_file:
                    try:
                        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                        sock.connect(self.socket_path)
                        replay_command = json.dumps({"command": ["loadfile", self.current_file, "replace"]}) + "\n"
                        sock.sendall(replay_command.encode('utf-8'))
                        sock.close()
                    except Exception:
                        pass  # Best effort to replay
                
                try:
                    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    sock.connect(self.socket_path)
                    command_json = json.dumps({"command": command}) + "\n"
                    sock.sendall(command_json.encode('utf-8'))
                    sock.close()
                except (FileNotFoundError, ConnectionRefusedError, socket.error) as retry_error:
                    raise RuntimeError(f"Failed to send command after starting player: {retry_error}")
            else:
                raise RuntimeError(f"Failed to connect to MPV socket: {e}")
    
    def play(self, filename: str, retry: bool = True) -> None:
        """
        Play a file in the Celluloid player.
        
        Args:
            filename: Path to the file to play.
            retry: Whether to retry after starting the player if socket is closed.
            
        Raises:
            RuntimeError: If unable to play the file after retrying.
        """
        self.current_file = filename
        self._send_command(["loadfile", filename, "replace"], retry=retry)
    
    def toggle_pause(self) -> None:
        """
        Toggle play/pause state in the MPV player.
        
        Raises:
            RuntimeError: If unable to send command after retrying.
        """
        self._send_command(["cycle", "pause"])
    
    def _send_query(self, command: list, retry: bool = True) -> Optional[Any]:
        """
        Send a query command to MPV and get the response.
        
        Args:
            command: The command array to send to MPV.
            retry: Whether to retry after starting the player if socket is closed.
            
        Returns:
            The data from the MPV response, or None if error.
            
        Raises:
            RuntimeError: If unable to send command after retrying.
        """
        try:
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            sock.connect(self.socket_path)
            
            # MPV expects JSON formatted commands
            command_json = json.dumps({"command": command}) + "\n"
            sock.sendall(command_json.encode('utf-8'))
            
            # Read response line by line
            response = b""
            while True:
                chunk = sock.recv(1)
                if not chunk:
                    break
                response += chunk
                # Check if we have a complete JSON response (ends with newline)
                if chunk == b"\n":
                    break
            
            sock.close()
            
            if response:
                # Parse only the first line
                response_str = response.decode('utf-8').strip()
                if response_str:
                    response_data = json.loads(response_str)
                    return response_data.get('data')
            return None
            
        except (FileNotFoundError, ConnectionRefusedError, socket.error) as e:
            if retry:
                # Socket is closed, start the player and try again
                self.start_player()
                time.sleep(1)
                
                # If there's a current file, replay it first
                if self.current_file:
                    try:
                        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                        sock.connect(self.socket_path)
                        replay_command = json.dumps({"command": ["loadfile", self.current_file, "replace"]}) + "\n"
                        sock.sendall(replay_command.encode('utf-8'))
                        sock.close()
                    except Exception:
                        pass
                
                # Retry the query
                try:
                    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    sock.connect(self.socket_path)
                    command_json = json.dumps({"command": command}) + "\n"
                    sock.sendall(command_json.encode('utf-8'))
                    
                    # Read response line by line
                    response = b""
                    while True:
                        chunk = sock.recv(1)
                        if not chunk:
                            break
                        response += chunk
                        if chunk == b"\n":
                            break
                    
                    sock.close()
                    
                    if response:
                        response_str = response.decode('utf-8').strip()
                        if response_str:
                            response_data = json.loads(response_str)
                            return response_data.get('data')
                    return None
                    
                except (FileNotFoundError, ConnectionRefusedError, socket.error) as retry_error:
                    raise RuntimeError(f"Failed to query after starting player: {retry_error}")
            else:
                raise RuntimeError(f"Failed to connect to MPV socket: {e}")
    
    def status(self) -> Dict[str, Any]:
        """
        Get the current status from MPV player.
        
        Returns:
            Dictionary containing player status including:
            - paused: Whether playback is paused
            - time_pos: Current playback position in seconds
            - duration: Total duration of current file in seconds
            - filename: Currently playing filename
            
        Raises:
            RuntimeError: If unable to query status.
        """
        status_info = {}
        
        try:
            # Get pause status
            paused = self._send_query(["get_property", "pause"])
            status_info['paused'] = paused if paused is not None else False
            
            # Get time position
            time_pos = self._send_query(["get_property", "time-pos"])
            status_info['time_pos'] = time_pos if time_pos is not None else 0
            
            # Get duration
            duration = self._send_query(["get_property", "duration"])
            status_info['duration'] = duration if duration is not None else 0
            
            # Get filename
            filename = self._send_query(["get_property", "filename"])
            status_info['filename'] = filename if filename is not None else self.current_file
            
        except Exception as e:
            raise RuntimeError(f"Failed to get status: {e}")
        
        return status_info
