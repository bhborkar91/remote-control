from typing import Dict, Any, Tuple
import os
from pathlib import Path
from helpers.context import Context
from fields import StringField, Button, FieldGroup, ReadOnlyField, ReadOnlyUpdateField
from adapters.music_player import MusicPlayer
from fields.data_response import Data

class MusicApp:
    def __init__(self, music_dir: Path = None):
        self.music_dir = music_dir if music_dir is not None else Path.home() / "Music"
    
    def _format_status(self, status: dict, current_file: str = None):
        """Format player status for display.
        
        Args:
            status: Dictionary containing player status (from player.status())
            current_file: Fallback filename if not in status
            
        Returns:
            Formatted status string
        """
        filename = status.get('filename', current_file or 'Unknown')
        time_pos = status.get('time_pos', 0)
        duration = status.get('duration', 0)
        paused = status.get('paused', False)
        
        # Format time as mm:ss
        def format_time(seconds):
            if seconds is None or seconds == 0:
                return "--:--"
            mins = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{mins:02d}:{secs:02d}"
        
        state = "⏸️ Paused" if paused else "▶️ Playing"
        time_str = f"{format_time(time_pos)} / {format_time(duration)}"
        
        return f"{filename} - {state} - {time_str}"
    
    def _get_player_state(self, is_running: bool, status: Dict[str, Any]) -> str:
        """Get the current state of the player.
        
        Args:
            is_running: Whether the player is running (from _get_player_status)
            status: Status dict (from _get_player_status)
        
        Returns:
            str: One of 'playing', 'paused', or 'not_running'
        """
        if not is_running:
            return 'not_running'
        
        is_paused = status.get('paused', False)
        return 'paused' if is_paused else 'playing'
    
    def _get_player_status(self, player: MusicPlayer) -> Tuple[bool, Dict[str, Any]]:
        """Get the current status from the player.
        
        Returns:
            Tuple (is_running: bool, status: dict)
        """
        if not player or not player.current_file:
            return (False, {})
        
        try:
            status = player.status()
            return (True, status)
        except Exception:
            return (False, {})

    def _get_player_status_fields(self, player: MusicPlayer):
        """Get fields for displaying player status. Returns list of fields."""
        if not player or not player.current_file:
            return []
        
        # Get status once
        try:
            status = player.status()
            status_text = self._format_status(status, player.current_file)
            is_paused = status.get('paused', False)
            button_label = "Play" if is_paused else "Pause"
            return [
                ReadOnlyUpdateField("Now Playing", status_text, "music", "status"),
                Button(button_label, "music", "post", "action", "toggle_pause")
            ]
        except Exception as e:
            # Player is not running, show restart button
            print(f"Error getting player status: {e}")
            return [
                ReadOnlyUpdateField("Now Playing", f"{player.current_file} - Player not running", "music", "status"),
                Button("Restart Player", "music", "post", "action", "restart_player")
            ]
    
    def get(self, context: Context):
        fields = []
        
        # Get player from session
        player = context.get_session("music_player")
        fields.extend(self._get_player_status_fields(player))
        
        # Get search term and results from session
        search_term = context.get_session("music_search_term", "")
        results = context.get_session("music_search_results", [])
        
        fields.extend([
            StringField("search", search_term),
            Button("Search", "music", "post")
        ])
        
        # Add results group if there are any results
        if results:
            result_buttons = [
                Button(result['name'], "music", "post", "selected", result['path']) 
                for result in results
            ]
            fields.append(
                FieldGroup("Results", result_buttons)
            )
        
        return FieldGroup("Music Search", fields)
    
    def post(self, context: Context):
        selected = context.get_data("selected", "")
        search_term = context.get_data("search", "")
        action = context.get_data("action", "")
        
        # Get or create player in session
        player = context.get_session("music_player")
        if not player:
            player = MusicPlayer()
            context.set_session("music_player", player)
        
        # Handle toggle pause action
        if action == "toggle_pause":
            try:
                player.toggle_pause()
            except Exception as e:
                print(f"Error toggling pause: {e}")
                import traceback
                traceback.print_exc()
            # Clear search results when action is performed
            context.set_session("music_search_results", [])
            context.set_session("music_search_term", "")
        
        # Handle restart player action
        if action == "restart_player":
            try:
                if player.current_file:
                    print(f"Restarting player with: {player.current_file}")
                    player.play(player.current_file)
            except Exception as e:
                print(f"Error restarting player: {e}")
                import traceback
                traceback.print_exc()
            # Clear search results when action is performed
            context.set_session("music_search_results", [])
            context.set_session("music_search_term", "")
        
        # If a song is selected, validate and play it
        if selected:
            # Construct full path from relative path
            full_path = self.music_dir / selected
            
            # Validate that the file exists and is within the Music directory
            try:
                # Resolve to absolute path and check if it's within music_dir
                resolved_path = full_path.resolve()
                resolved_music_dir = self.music_dir.resolve()
                
                if resolved_path.is_relative_to(resolved_music_dir) and resolved_path.exists():
                    print(f"Playing: {resolved_path}")
                    # Play the file using music player
                    player.play(str(resolved_path))
                else:
                    print(f"Invalid file path: {selected}")
            except Exception as e:
                print(f"Error playing file: {e}")
                import traceback
                traceback.print_exc()
            
            # Clear search results when action is performed
            context.set_session("music_search_results", [])
            context.set_session("music_search_term", "")
            
            fields = []
            fields.extend(self._get_player_status_fields(player))
            fields.extend([
                StringField("search", ""),
                Button("Search", "music", "post")
            ])
            
            return FieldGroup("Music Search", fields)
        
        # Get search results
        results = self._search_music(search_term)
        
        # Save search results and search term to session
        context.set_session("music_search_results", results)
        context.set_session("music_search_term", search_term)
        
        # Create field list with search field and button
        fields = []
        fields.extend(self._get_player_status_fields(player))
        fields.extend([
            StringField("search", search_term),
            Button("Search", "music", "post")
        ])
        
        # Add results group if there are any results
        if results:
            result_buttons = [
                Button(result['name'], "music", "post", "selected", result['path']) 
                for result in results
            ]
            fields.append(
                FieldGroup("Results", result_buttons)
            )
        
        return FieldGroup("Music Search", fields)

    def data(self, context: Context, key: str):
        """Return data for WebSocket polling"""
        if key == "status":
            player = context.get_session("music_player")
            
            # Get player status once
            is_running, status = self._get_player_status(player)
            
            # Get current state using the fetched status
            current_state = self._get_player_state(is_running, status)
            
            # Get previous state from session
            previous_state = context.get_session("music_player_state")
            
            # Check if state has changed
            state_changed = previous_state is not None and previous_state != current_state
            
            # Update stored state
            context.set_session("music_player_state", current_state)
            
            if player and is_running:
                status_text = self._format_status(status, player.current_file)
                return Data(status_text, refresh=state_changed)
            elif player:
                return Data("Player not running", refresh=state_changed)
            else:
                return Data("No music player in session", refresh=state_changed)
        return None

    def _search_music(self, search_term: str):
        """Search for MP3 files in $HOME/Music directory"""
        if not search_term:
            return []
        
        # Split search term into words and convert to lowercase
        search_words = [word.lower() for word in search_term.split()]
        
        # Check if music directory exists
        if not self.music_dir.exists():
            return []
        
        results = []
        
        # Search for MP3 files recursively
        for mp3_file in self.music_dir.rglob("*.mp3"):
            filename_lower = mp3_file.stem.lower()
            
            # Check if all search words are in the filename
            if all(word in filename_lower for word in search_words):
                # Get relative path from Music directory
                relative_path = mp3_file.relative_to(self.music_dir)
                results.append({
                    'name': mp3_file.stem,
                    'path': str(relative_path)
                })
        
        # Sort results alphabetically
        results.sort(key=lambda x: x['name'])
        
        return results
