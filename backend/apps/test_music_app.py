import pytest
from pathlib import Path
from unittest.mock import Mock, patch
import tempfile
import os

from .music_app import MusicApp
from helpers.context import Context


class TestMusicApp:
    @pytest.fixture
    def temp_music_dir(self):
        """Create a temporary music directory with test MP3 files"""
        with tempfile.TemporaryDirectory() as tmpdir:
            music_dir = Path(tmpdir)
            
            # Create test MP3 files
            (music_dir / "song one.mp3").touch()
            (music_dir / "song two.mp3").touch()
            (music_dir / "another song.mp3").touch()
            (music_dir / "rock song one.mp3").touch()
            
            # Create subdirectory with files
            subdir = music_dir / "subfolder"
            subdir.mkdir()
            (subdir / "deep song.mp3").touch()
            
            yield music_dir
    
    @pytest.fixture
    def music_app(self, temp_music_dir):
        """Create MusicApp instance with temporary directory"""
        return MusicApp(music_dir=temp_music_dir)
    
    @pytest.fixture
    def mock_context(self):
        """Create a mock context"""
        session = {}
        return Mock(spec=Context, session=session)
    
    def test_get_returns_search_form(self, music_app, mock_context):
        """Test that GET method returns search field and button"""
        result = music_app.get(mock_context)
        
        assert result.name == "Music Search"
        assert len(result.fields) == 2
        assert result.fields[0].name == "search"
        assert result.fields[0].value == ""
        assert result.fields[1].name == "Search"
        assert result.fields[1].action == "music"
        assert result.fields[1].method == "post"
    
    def test_post_with_empty_search_returns_no_results(self, music_app):
        """Test that POST with empty search returns form without results"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": ""
        
        result = music_app.post(context)
        
        assert result.name == "Music Search"
        assert len(result.fields) == 2  # Only search field and button, no results
    
    def test_post_with_search_term_returns_results(self, music_app):
        """Test that POST with search term returns matching results"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": "song" if key == "search" else ""
        
        result = music_app.post(context)
        
        assert result.name == "Music Search"
        assert len(result.fields) == 3  # search field, button, and results group
        
        results_group = result.fields[2]
        assert results_group.name == "Results"
        assert len(results_group.fields) == 5  # 5 songs with "song" in name
    
    def test_post_with_multiple_search_words(self, music_app):
        """Test search with multiple words (AND logic)"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": "song one" if key == "search" else ""
        
        result = music_app.post(context)
        
        results_group = result.fields[2]
        assert len(results_group.fields) == 2  # Only "song one" and "rock song one"
        
        button_names = [btn.name for btn in results_group.fields]
        assert "song one" in button_names
        assert "rock song one" in button_names
    
    def test_post_search_is_case_insensitive(self, music_app):
        """Test that search is case insensitive"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": "SONG" if key == "search" else ""
        
        result = music_app.post(context)
        
        results_group = result.fields[2]
        assert len(results_group.fields) == 5  # Should find all songs
    
    @patch('apps.music_app.open_file')
    def test_post_with_selected_opens_file(self, mock_open_file, music_app, temp_music_dir):
        """Test that selecting a file opens it with open_file"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": {
            "selected": "song one.mp3",
            "search": "song"
        }.get(key, default)
        
        result = music_app.post(context)
        
        # Verify open_file was called with correct path
        expected_path = str(temp_music_dir / "song one.mp3")
        mock_open_file.assert_called_once_with(expected_path)
        
        # Verify results are cleared (no results group)
        assert len(result.fields) == 2  # Only search field and button
    
    @patch('apps.music_app.open_file')
    def test_post_with_selected_subfolder_file(self, mock_open_file, music_app, temp_music_dir):
        """Test selecting a file in a subfolder"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": {
            "selected": "subfolder/deep song.mp3",
            "search": ""
        }.get(key, default)
        
        result = music_app.post(context)
        
        expected_path = str(temp_music_dir / "subfolder" / "deep song.mp3")
        mock_open_file.assert_called_once_with(expected_path)
    
    @patch('apps.music_app.open_file')
    def test_post_with_invalid_path_does_not_open(self, mock_open_file, music_app):
        """Test that invalid file path does not open file"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": {
            "selected": "nonexistent.mp3",
            "search": ""
        }.get(key, default)
        
        result = music_app.post(context)
        
        # open_file should not be called for non-existent file
        mock_open_file.assert_not_called()
    
    @patch('apps.music_app.open_file')
    def test_post_with_path_traversal_blocked(self, mock_open_file, music_app, temp_music_dir):
        """Test that path traversal attacks are blocked"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": {
            "selected": "../../../etc/passwd",
            "search": ""
        }.get(key, default)
        
        result = music_app.post(context)
        
        # open_file should not be called for path outside music directory
        mock_open_file.assert_not_called()
    
    def test_result_buttons_have_correct_parameters(self, music_app):
        """Test that result buttons have correct parameter and value"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": "song one" if key == "search" else ""
        
        result = music_app.post(context)
        
        results_group = result.fields[2]
        button = results_group.fields[0]
        
        assert button.action == "music"
        assert button.method == "post"
        assert button.parameter == "selected"
        assert button.value  # Should have a path value
    
    def test_result_paths_are_relative(self, music_app):
        """Test that result paths are relative to music directory"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": "deep" if key == "search" else ""
        
        result = music_app.post(context)
        
        results_group = result.fields[2]
        button = results_group.fields[0]
        
        # Path should be relative (contain subfolder)
        assert button.value == "subfolder/deep song.mp3"
    
    def test_search_results_are_sorted(self, music_app):
        """Test that search results are sorted alphabetically"""
        context = Mock(spec=Context)
        context.get_data.side_effect = lambda key, default="": "song" if key == "search" else ""
        
        result = music_app.post(context)
        
        results_group = result.fields[2]
        button_names = [btn.name for btn in results_group.fields]
        
        # Should be sorted alphabetically
        assert button_names == sorted(button_names)
