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
