import subprocess
import socket
import json
import time
from typing import Optional


class MusicPlayer:
    """Utility class to manage Celluloid music player instance."""
    
    def __init__(self):
        self.pid: Optional[int] = None
        self.process: Optional[subprocess.Popen] = None
        self.socket_path = "/tmp/mpvsocket"
        self.current_file: Optional[str] = None
    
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
