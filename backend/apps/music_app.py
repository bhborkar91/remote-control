import os
from pathlib import Path
from context import Context
from fields import StringField, Button, FieldGroup
from file_opener import open_file

class MusicApp:
    def __init__(self, music_dir: Path = None):
        self.music_dir = music_dir if music_dir is not None else Path.home() / "Music"
    
    def get(self, context: Context):
        return FieldGroup("Music Search", [
            StringField("search", ""),
            Button("Search", "music", "post")
        ])
    
    def post(self, context: Context):
        selected = context.get_data("selected", "")
        search_term = context.get_data("search", "")
        
        # If a song is selected, validate and open it
        if selected:
            # Construct full path from relative path
            full_path = self.music_dir / selected
            
            # Validate that the file exists and is within the Music directory
            try:
                # Resolve to absolute path and check if it's within music_dir
                resolved_path = full_path.resolve()
                resolved_music_dir = self.music_dir.resolve()
                
                if resolved_path.is_relative_to(resolved_music_dir) and resolved_path.exists():
                    print(f"Opening: {resolved_path}")
                    open_file(str(resolved_path))
                else:
                    print(f"Invalid file path: {selected}")
            except Exception as e:
                print(f"Error opening file: {e}")
            
            fields = [
                StringField("search", search_term),
                Button("Search", "music", "post")
            ]
            return FieldGroup("Music Search", fields)
        
        # Get search results
        results = self._search_music(search_term)
        
        # Create field list with search field and button
        fields = [
            StringField("search", search_term),
            Button("Search", "music", "post")
        ]
        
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
