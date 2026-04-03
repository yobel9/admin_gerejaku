from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q, Count, Sum
from django.utils import timezone
from datetime import datetime, timedelta
from openpyxl import Workbook
from io import BytesIO

from .models import Pengaturan
from Jemaat.models import Jemaat
from Pengumuman.models import JadwalIbadah, PengumumanGereja, Event
from Inventaris.models import Inventaris
from Keuangan.models import LaporanKeuangan


def login_view(request):
    """Login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Username atau password salah')
    
    return render(request, 'registration/login.html')


def logout_view(request):
    """Logout view"""
    logout(request)
    return redirect('login')


def update_event_status():
    """Update event status automatically based on date and time"""
    now = timezone.now()
    today = now.date()
    
    # Update events that have ended (tanggal_acara < today)
    Event.objects.filter(
        tanggal_acara__lt=today
    ).update(status='selesai')
    
    # Update events happening today - already started
    events_today = Event.objects.filter(
        tanggal_acara=today,
        is_active=True
    )
    
    for event in events_today:
        event_datetime = datetime.combine(event.tanggal_acara, event.waktu_mulai)
        # Make timezone aware if needed
        if timezone.is_naive(event_datetime):
            event_datetime = timezone.make_aware(event_datetime)
        
        # Check if event has started
        if now >= event_datetime:
            Event.objects.filter(id=event.id).update(status='sedang_berlangsung')


def update_pengumuman_status():
    """Update pengumuman status automatically based on date"""
    today = timezone.now().date()
    
    # Archive pengumuman that have ended (tanggal_selesai < today)
    PengumumanGereja.objects.filter(
        tanggal_selesai__lt=today,
        is_active=True
    ).update(is_active=False)


@login_required
def dashboard(request):
    """Dashboard view"""
    today = timezone.now().date()
    
    # Auto-update status for events and pengumuman
    update_event_status()
    update_pengumuman_status()

    # Count statistics
    total_jemaat = Jemaat.objects.filter(status='aktif').count()
    total_pengumuman = PengumumanGereja.objects.filter(
        status='published',
        is_active=True
    ).count()
    total_inventaris = Inventaris.objects.count()

    # Get upcoming announcements - Pengumuman Gereja (filter expired by tanggal_selesai)
    pengumumans = PengumumanGereja.objects.filter(
        status='published',
        is_active=True,
        tanggal_mulai__lte=today,
        tanggal_selesai__gte=today
    ).order_by('-tanggal_mulai')[:5]

    # Also get upcoming events (filter by tanggal_selesai if exists, else tanggal_acara)
    # Exclude events that have ended
    events = Event.objects.filter(
        is_active=True,
        tanggal_acara__gte=today
    ).exclude(status='selesai').order_by('tanggal_acara')[:3]

    # Get high priority event for countdown (only future events)
    high_priority_event = Event.objects.filter(
        is_active=True,
        prioritas='tinggi',
        tanggal_acara__gte=today
    ).exclude(status='selesai').order_by('tanggal_acara', 'waktu_mulai').first()
    
    # Get upcoming birthdays
    current_month = today.month
    current_day = today.day
    
    # Get birthdays this month and calculate age
    birthday_jemaat = []
    for j in Jemaat.objects.filter(
        status='aktif',
        tanggal_lahir__month=current_month
    ).order_by('tanggal_lahir__day')[:5]:
        # Calculate age
        age = today.year - j.tanggal_lahir.year
        if (today.month, today.day) < (j.tanggal_lahir.month, j.tanggal_lahir.day):
            age -= 1
        j.age = age
        birthday_jemaat.append(j)
    
    # Get jadwal ibadah
    jadwal_ibadah = JadwalIbadah.objects.filter(is_active=True).order_by('hari', 'jam_mulai')
    
    # Financial summary
    total_pemasukan = LaporanKeuangan.objects.filter(
        jenis='pemasukan',
        status='confirmed',
        tanggal__month=today.month,
        tanggal__year=today.year
    ).aggregate(total=Sum('jumlah'))['total'] or 0
    
    total_pengeluaran = LaporanKeuangan.objects.filter(
        jenis='pengeluaran',
        status='confirmed',
        tanggal__month=today.month,
        tanggal__year=today.year
    ).aggregate(total=Sum('jumlah'))['total'] or 0
    
    context = {
        'total_jemaat': total_jemaat,
        'total_pengumuman': total_pengumuman,
        'total_inventaris': total_inventaris,
        'pengumumans': pengumumans,
        'events': events,
        'high_priority_event': high_priority_event,
        'birthday_jemaat': birthday_jemaat,
        'jadwal_ibadah': jadwal_ibadah,
        'total_pemasukan': total_pemasukan,
        'total_pengeluaran': total_pengeluaran,
        'saldo_bulan_ini': total_pemasukan - total_pengeluaran,
    }
    
    return render(request, 'core/dashboard.html', context)


@login_required
def pengaturan_gereja(request):
    """Pengaturan Gereja view"""
    import os
    from django.conf import settings
    
    if request.method == 'POST':
        try:
            # Get or create pengaturan
            pengaturan = Pengaturan.objects.filter(utama=True).first()
            if not pengaturan:
                pengaturan = Pengaturan.objects.create(utama=True)
            
            # Update fields
            pengaturan.nama_gereja = request.POST.get('nama_gereja', '')
            pengaturan.alamat = request.POST.get('alamat', '')
            pengaturan.telepon = request.POST.get('telepon', '')
            pengaturan.email = request.POST.get('email', '')
            pengaturan.website = request.POST.get('website', '')
            
            # Social media
            pengaturan.facebook = request.POST.get('facebook', '')
            pengaturan.instagram = request.POST.get('instagram', '')
            pengaturan.youtube = request.POST.get('youtube', '')
            
            # Handle file uploads
            if request.FILES.get('logo'):
                pengaturan.logo = request.FILES.get('logo')
            
            if request.FILES.get('favicon'):
                pengaturan.favicon = request.FILES.get('favicon')
            
            pengaturan.save()
            
            messages.success(request, 'Pengaturan gereja berhasil disimpan!')
            return redirect('pengaturan_gereja')
            
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    # Get current pengaturan
    pengaturan = Pengaturan.objects.filter(utama=True).first()
    
    # Get list of backup files
    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    backup_files = []
    if os.path.exists(backup_dir):
        for f in os.listdir(backup_dir):
            if f.endswith('.db') or f.endswith('.sql'):
                file_path = os.path.join(backup_dir, f)
                file_size = os.path.getsize(file_path)
                # Use modification time instead of creation time
                file_time = os.path.getmtime(file_path)
                # Convert timestamp to datetime object
                from datetime import datetime
                backup_datetime = datetime.fromtimestamp(file_time)
                backup_files.append({
                    'name': f,
                    'size': file_size,
                    'created': backup_datetime,
                })
        # Sort by created time (newest first)
        backup_files.sort(key=lambda x: x['created'], reverse=True)
    
    # Check if there's a pending backup to download
    backup_to_download = request.session.pop('backup_to_download', None)
    
    context = {
        'pengaturan': pengaturan,
        'backup_files': backup_files,
        'backup_to_download': backup_to_download,
    }
    
    return render(request, 'core/pengaturan.html', context)


@login_required
def restore_database(request):
    """Restore database from backup file"""
    from django.conf import settings
    import subprocess
    import os
    from datetime import datetime
    import shutil
    import traceback
    
    if request.method == 'POST':
        backup_file = request.FILES.get('backup_file')
        
        if not backup_file:
            messages.error(request, 'Pilih file backup terlebih dahulu!')
            return redirect('pengaturan_gereja')
        
        try:
            # Save uploaded file temporarily
            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            temp_path = os.path.join(temp_dir, 'restore_backup.db')
            
            # Save file in chunks
            with open(temp_path, 'wb+') as destination:
                for chunk in backup_file.chunks():
                    destination.write(chunk)
            
            # Get database settings
            db_name = str(settings.DATABASES['default']['NAME'])
            db_engine = settings.DATABASES['default']['ENGINE']
            
            print(f"=== RESTORE DEBUG ===")
            print(f"DB Name: {db_name}")
            print(f"DB Engine: {db_engine}")
            print(f"Temp path: {temp_path}")
            print(f"Temp exists: {os.path.exists(temp_path)}")
            
            if 'sqlite' in db_engine:
                # For SQLite, replace the database file
                # Backup current database first
                backup_current = db_name + '.backup_' + datetime.now().strftime('%Y%m%d_%H%M%S')
                
                print(f"Creating backup: {backup_current}")
                shutil.copy2(db_name, backup_current)
                print(f"Backup created: {os.path.exists(backup_current)}")
                
                # Close any open connections
                from django.db import connection
                connection.close()
                
                # Wait a moment for connections to close
                import time
                time.sleep(0.5)
                
                print(f"Restoring from {temp_path} to {db_name}")
                # Restore from uploaded file
                shutil.copy2(temp_path, db_name)
                print(f"Restore completed: {os.path.exists(db_name)}")
                
                # Clean up temp file
                os.remove(temp_path)
                print(f"Temp file cleaned")
                print(f"=== RESTORE SUCCESS ===")
                
                messages.success(request, f'Database berhasil di-restore! Backup database sebelumnya disimpan di {backup_current}')
            else:
                os.remove(temp_path)
                messages.error(request, 'Restore otomatis hanya didukung untuk SQLite database.')
                
        except PermissionError as e:
            error_msg = f'Error: Database sedang digunakan. Tutup semua aplikasi yang mengakses database dan coba lagi. Detail: {str(e)}'
            print(f"=== RESTORE ERROR (PermissionError) ===")
            print(error_msg)
            print(traceback.format_exc())
            messages.error(request, error_msg)
        except Exception as e:
            error_msg = f'Restore gagal: {str(e)}'
            print(f"=== RESTORE ERROR ===")
            print(error_msg)
            print(traceback.format_exc())
            messages.error(request, error_msg)
    
    return redirect('pengaturan_gereja')


@login_required
def backup_database(request):
    """Backup database to file"""
    from django.conf import settings
    import os
    from datetime import datetime
    import shutil
    
    print("\n=== BACKUP_DATABASE CALLED ===")
    print(f"Request method: {request.method}")
    
    try:
        # Get database settings
        db_name = str(settings.DATABASES['default']['NAME'])
        db_engine = settings.DATABASES['default']['ENGINE']
        
        print(f"DB Name: {db_name}")
        print(f"DB Engine: {db_engine}")
        
        # Create backup directory
        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        print(f"Backup dir: {backup_dir}")
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        print(f"Timestamp: {timestamp}")
        
        # Only support SQLite for now
        if 'sqlite' in db_engine:
            backup_filename = f'backup_gereja_{timestamp}.db'
            backup_path = os.path.join(backup_dir, backup_filename)
            
            print(f"Copying to {backup_path}")
            shutil.copy(db_name, backup_path)
            
            print(f"Backup created: {os.path.exists(backup_path)}")
            print(f"=== BACKUP SUCCESS ===\n")

            messages.success(request, f'Backup berhasil: {backup_filename}')
            
            from django.urls import reverse
            return redirect(reverse('pengaturan_gereja'))
        else:
            messages.error(request, 'Hanya SQLite yang didukung')
            return redirect('pengaturan_gereja')
            
    except Exception as e:
        print(f"=== BACKUP ERROR: {e} ===\n")
        import traceback
        traceback.print_exc()
        messages.error(request, f'Backup gagal: {str(e)}')
        return redirect('pengaturan_gereja')


@login_required
def backup_download_page(request, filename):
    """Intermediate page to trigger download and redirect back"""
    from django.conf import settings
    
    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    backup_path = os.path.join(backup_dir, filename)
    
    if not os.path.exists(backup_path):
        messages.error(request, 'File backup tidak ditemukan!')
        return redirect('pengaturan_gereja')
    
    context = {
        'filename': filename,
        'download_url': f'{settings.MEDIA_URL}../backups/{filename}',
    }
    
    return render(request, 'core/backup_download.html', context)


@login_required
def download_backup_and_refresh(request, filename):
    """Download backup file and redirect back with refresh signal"""
    from django.conf import settings
    from django.http import FileResponse
    import os
    
    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    backup_path = os.path.join(backup_dir, filename)
    
    # Security check
    if not os.path.abspath(backup_path).startswith(os.path.abspath(backup_dir)):
        messages.error(request, 'File tidak valid!')
        return redirect('pengaturan_gereja')
    
    if not os.path.exists(backup_path):
        messages.error(request, 'File backup tidak ditemukan!')
        return redirect('pengaturan_gereja')
    
    # Return file for download
    response = FileResponse(open(backup_path, 'rb'))
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Set cookie to trigger page refresh
    response.set_cookie('backup_refresh', '1', max_age=10)
    
    return response


@login_required
def download_backup(request, filename):
    """Download specific backup file"""
    from django.conf import settings
    from django.http import FileResponse
    import os
    
    backup_dir = os.path.join(settings.BASE_DIR, 'backups')
    backup_path = os.path.join(backup_dir, filename)
    
    # Security check - ensure file is in backups directory
    if not os.path.abspath(backup_path).startswith(os.path.abspath(backup_dir)):
        messages.error(request, 'File tidak valid!')
        return redirect('pengaturan_gereja')
    
    if not os.path.exists(backup_path):
        messages.error(request, 'File backup tidak ditemukan!')
        return redirect('pengaturan_gereja')
    
    response = FileResponse(open(backup_path, 'rb'))
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def delete_backup(request, filename):
    """Delete specific backup file"""
    from django.conf import settings
    import os
    
    if request.method == 'POST':
        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        backup_path = os.path.join(backup_dir, filename)
        
        # Security check
        if not os.path.abspath(backup_path).startswith(os.path.abspath(backup_dir)):
            messages.error(request, 'File tidak valid!')
            return redirect('pengaturan_gereja')
        
        if os.path.exists(backup_path):
            os.remove(backup_path)
            messages.success(request, f'Backup {filename} berhasil dihapus!')
        else:
            messages.error(request, 'File backup tidak ditemukan!')
    
    return redirect('pengaturan_gereja')
