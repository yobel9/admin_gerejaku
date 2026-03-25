# GerejaKu Admin - Aplikasi Desktop

## Cara Install di Komputer Gereja

### Cara 1: Pakai EXE Langsung (Tidak perlu install Python)

1. Copy folder `dist` ke komputer gereja
2. Didalam folder `dist` ada file `GerejaKuAdmin`
3. Buat folder baru di komputer gereja, misal: `GerejaKu`

4. Copy folder-folder ini dari komputer разработки ke komputer gereja:
   - `gerejaku/`
   - `core/`
   - `User/`
   - `Jemaat/`
   - `Inventaris/`
   - `Keuangan/`
   - `Pengumuman/`
   - `templates/`
   - `db.sqlite3` (database)
   - `media/` (foto-foto)

5. Buat file `run_app.py` di folder yang sama dengan exe:

```python
#!/usr/bin/env python3
import os, sys, webbrowser, time, threading
from urllib.request import urlopen
from urllib.error import URLError

if getattr(sys, 'frozen', False):
    application_path = os.path.dirname(sys.executable)
    os.chdir(application_path)
else:
    application_path = os.path.dirname(os.path.abspath(__file__))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gerejaku.settings')
sys.path.insert(0, application_path)

def open_browser():
    time.sleep(3)
    webbrowser.open('http://127.0.0.1:8000/')

def main():
    print("=" * 50)
    print("GerejaKu Admin - Aplikasi Desktop")
    print("=" * 50)
    print("\nMemulai server...")
    
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    from django.core.management import execute_from_command_line
    execute_from_command_line(['manage.py', 'runserver', '8000', '--noreload'])

if __name__ == '__main__':
    main()
```

### Cara Jalankan

1. Buka folder `GerejaKu` di komputer gereja
2. Klik 2x pada `GerejaKuAdmin.exe` 
3. Aplikasi akan membuka browser otomatis ke http://127.0.0.1:8000/

### Catatan Penting

- Komputer gereja harus terinstall Python dan Django
- Atau gunakan cara portable dengan menyalin semua file seperti di atas

## Cara Pakai

1. Buka aplikasi (klik 2x pada GerejaKuAdmin)
2. Browser akan otomatis terbuka
3. Login dengan username admin yang sudah dibuat
4. Untuk menghentikan: tekan Ctrl+C di terminal

---

## Cara Auto Start (Otomatis saat Komputer Nyala)

### macOS
1. Buka **System Settings** → **General** → **Login Items**
2. Klik **+** dan pilih `run_app.py`
3. Aktifkan "Open at Login"

### Windows
1. Tekan `Win + R`, ketik `shell:startup`
2. Buat shortcut ke `run_app.py`
3. Letakkan di folder startup

Atau gunakan **Task Scheduler**:
1. Buka Task Scheduler
2. Create Basic Task → Nama: GerejaKu
3. Trigger: When computer starts
4. Program: python.exe, Arguments: run_app.py

### Linux
Buat systemd service atau tambahkan ke rc.local:
```bash
cd /path/to/gerejaku
python3 run_app.py &
```

---
Dibuat: 23 Maret 2026
Diperbarui: 25 Maret 2026
