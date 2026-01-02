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
        
        fields.extend([
            StringField("search", ""),
            Button("Search", "music", "post")
        ])
        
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
            
            fields = []
            fields.extend(self._get_player_status_fields(player))
            fields.extend([
                StringField("search", ""),
                Button("Search", "music", "post")
            ])
            
            return FieldGroup("Music Search", fields)
        
        # Get search results
        results = self._search_music(search_term)
        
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
            if player:
                try:
                    status = player.status()
                    status_text = self._format_status(status, player.current_file)
                    return Data(status_text, refresh=False)
                except Exception as e:
                    print(f"Error getting player status: {e}")
                    return Data("Player not running", refresh=False)
            else:
                return Data("No music player in session", refresh=False)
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
