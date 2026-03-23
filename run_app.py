#!/usr/bin/env python3
"""
Desktop App Launcher untuk GerejaKu Admin
Aplikasi ini akan membuka browser secara otomatis
"""
import os
import sys
import webbrowser
import time
import threading
from urllib.request import urlopen
from urllib.error import URLError

# Change to the directory where the exe is located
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
    """Cek apakah server sudah ready"""
    for _ in range(30):  # Try for 30 seconds
        try:
            urlopen('http://127.0.0.1:8000/', timeout=1)
            return True
        except URLError:
            time.sleep(1)
    return False

def open_browser():
    """Buka browser setelah server ready"""
    time.sleep(3)  # Wait a bit for server to start
    webbrowser.open('http://127.0.0.1:8000/')

def main():
    print("=" * 50)
    print("GerejaKu Admin - Aplikasi Desktop")
    print("=" * 50)
    print("\nMemulai server...")
    
    # Start browser in separate thread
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
