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


@login_required
def dashboard(request):
    """Dashboard view"""
    today = timezone.now().date()
    
    # Count statistics
    total_jemaat = Jemaat.objects.filter(status='aktif').count()
    total_pengumuman = PengumumanGereja.objects.filter(
        status='published',
        is_active=True
    ).count()
    total_inventaris = Inventaris.objects.count()
    
    # Get upcoming announcements - Pengumuman Gereja
    pengumumans = PengumumanGereja.objects.filter(
        status='published',
        is_active=True
    ).order_by('-tanggal_mulai')[:5]
    
    # Also get upcoming events
    events = Event.objects.filter(
        is_active=True,
        status='akan_datang'
    ).order_by('tanggal_acara')[:3]
    
    # Get high priority event for countdown
    high_priority_event = Event.objects.filter(
        is_active=True,
        prioritas='tinggi',
        status='akan_datang'
    ).order_by('tanggal_acara', 'waktu_mulai').first()
    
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
    
    # Get church settings
    pengaturan = Pengaturan.objects.filter(utama=True).first()
    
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
        'pengaturan': pengaturan,
    }
    
    return render(request, 'core/dashboard.html', context)


@login_required
def pengaturan_view(request):
    """View and edit church settings - Hanya bisa diakses oleh admin"""
    # Cek apakah user adalah admin
    try:
        profile = request.user.profile
        if profile.role != 'admin':
            messages.error(request, 'Anda tidak memiliki akses ke pengaturan!')
            return redirect('dashboard')
    except:
        messages.error(request, 'Anda tidak memiliki akses ke pengaturan!')
        return redirect('dashboard')
    
    pengaturan = Pengaturan.objects.filter(utama=True).first()
    
    if request.method == 'POST':
        if pengaturan:
            pengaturan.nama_gereja = request.POST.get('nama_gereja')
            pengaturan.alamat = request.POST.get('alamat')
            pengaturan.telepon = request.POST.get('telepon')
            pengaturan.email = request.POST.get('email')
            pengaturan.website = request.POST.get('website')
            pengaturan.facebook = request.POST.get('facebook')
            pengaturan.instagram = request.POST.get('instagram')
            pengaturan.youtube = request.POST.get('youtube')
            
            if request.FILES.get('logo'):
                pengaturan.logo = request.FILES.get('logo')
            if request.FILES.get('favicon'):
                pengaturan.favicon = request.FILES.get('favicon')
            
            pengaturan.save()
            messages.success(request, 'Pengaturan berhasil diperbarui!')
        else:
            Pengaturan.objects.create(
                nama_gereja=request.POST.get('nama_gereja'),
                alamat=request.POST.get('alamat'),
                telepon=request.POST.get('telepon'),
                email=request.POST.get('email'),
                website=request.POST.get('website'),
                facebook=request.POST.get('facebook'),
                instagram=request.POST.get('instagram'),
                youtube=request.POST.get('youtube'),
                logo=request.FILES.get('logo'),
                favicon=request.FILES.get('favicon'),
                utama=True
            )
            messages.success(request, 'Pengaturan berhasil dibuat!')
        return redirect('pengaturan')
    
    return render(request, 'core/pengaturan.html', {'pengaturan': pengaturan})
