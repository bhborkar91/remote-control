import subprocess

def open_file(file_path: str):
    """Open a file with the default system application using xdg-open"""
    subprocess.Popen(['xdg-open', file_path])
