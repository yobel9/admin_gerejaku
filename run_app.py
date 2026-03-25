#!/usr/bin/env python3
"""
GerejaKu Admin - Auto Start Script
This script starts the Django server automatically on system boot.
Platform: Cross-platform (macOS, Windows, Linux)
"""
import os
import sys
import webbrowser
import time
import threading
from urllib.request import urlopen
from urllib.error import URLError

# Change to the directory where the script is located
if getattr(sys, 'frozen', False):
    # Running as compiled exe
    application_path = os.path.dirname(sys.executable)
    os.chdir(application_path)
else:
    application_path = os.path.dirname(os.path.abspath(__file__))

# Set environment variables
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gerejaku.settings')

# Add current directory to Python path
sys.path.insert(0, application_path)

def check_server():
    """Check if server is ready"""
    for _ in range(30):  # Try for 30 seconds
        try:
            urlopen('http://127.0.0.1:8000/', timeout=1)
            return True
        except URLError:
            time.sleep(1)
    return False

def open_browser():
    """Open browser after server is ready"""
    time.sleep(3)  # Wait a bit for server to start
    webbrowser.open('http://127.0.0.1:8000/')

def main():
    print("=" * 50)
    print("GerejaKu Admin - Aplikasi Desktop")
    print("=" * 50)
    print("\nMemulai server...")
    print("Buka browser: http://127.0.0.1:8000/")
    print("\nTekan Ctrl+C untuk menghentikan server")
    print("=" * 50)
    
    # Start browser in separate thread (optional - comment out if not needed)
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Import Django and run server
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed?"
        ) from exc
    
    # Run Django development server
    execute_from_command_line(['manage.py', 'runserver', '8000', '--noreload'])

if __name__ == '__main__':
    main()
