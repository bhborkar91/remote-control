import os
from pathlib import Path
from context import Context
from fields import StringField, Button, FieldGroup, ReadOnlyField
from file_opener import open_file
from music_player import MusicPlayer

class MusicApp:
    def __init__(self, music_dir: Path = None):
        self.music_dir = music_dir if music_dir is not None else Path.home() / "Music"
        self.player = MusicPlayer()
    
    def get(self, context: Context):
        fields = []
        
        # If a song is selected in session, show currently playing file
        selected_file = context.get_session("selected_file")
        if selected_file:
            fields.append(ReadOnlyField("Now Playing", selected_file))
            fields.append(Button("Toggle Pause", "music", "post", "action", "toggle_pause"))
        
        fields.extend([
            StringField("search", ""),
            Button("Search", "music", "post")
        ])
        
        return FieldGroup("Music Search", fields)
    
    def post(self, context: Context):
        selected = context.get_data("selected", "")
        search_term = context.get_data("search", "")
        action = context.get_data("action", "")
        
        # Handle toggle pause action
        if action == "toggle_pause":
            try:
                self.player.toggle_pause()
            except Exception as e:
                print(f"Error toggling pause: {e}")
        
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
                    # Store selected file in session
                    context.set_session("selected_file", selected)
                    # Play the file using music player
                    self.player.play(str(resolved_path))
                else:
                    print(f"Invalid file path: {selected}")
            except Exception as e:
                print(f"Error playing file: {e}")
            
            fields = []
            
            # Add currently playing file
            if context.get_session("selected_file"):
                fields.append(ReadOnlyField("Now Playing", context.get_session("selected_file")))
                fields.append(Button("Toggle Pause", "music", "post", "action", "toggle_pause"))
            
            fields.extend([
                StringField("search", search_term),
                Button("Search", "music", "post")
            ])
            
            return FieldGroup("Music Search", fields)
        
        # Get search results
        results = self._search_music(search_term)
        
        # Create field list with search field and button
        fields = []
        
        # Add currently playing file if present
        selected_file = context.get_session("selected_file")
        if selected_file:
            fields.append(ReadOnlyField("Now Playing", selected_file))
            fields.append(Button("Toggle Pause", "music", "post", "action", "toggle_pause"))
        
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
