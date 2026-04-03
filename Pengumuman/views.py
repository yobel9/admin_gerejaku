from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO

from .models import Pengumuman, JadwalIbadah, KategoriPengumuman, Event, PengumumanGereja


@login_required
def pengumuman_list(request):
    """List all Pengumuman"""
    jenis = request.GET.get('jenis')
    search = request.GET.get('search')
    
    queryset = Pengumuman.objects.all()
    
    if jenis:
        queryset = queryset.filter(jenis=jenis)
    
    if search:
        queryset = queryset.filter(
            Q(judul__icontains=search) |
            Q(deskripsi__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(queryset, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'jenis': jenis,
        'search': search,
    }
    
    return render(request, 'Pengumuman/pengumuman_list.html', context)


@login_required
def pengumuman_create(request):
    """Create new Pengumuman"""
    if request.method == 'POST':
        try:
            pengumuman = Pengumuman.objects.create(
                judul=request.POST.get('judul'),
                slug=request.POST.get('slug') or request.POST.get('judul').lower().replace(' ', '-'),
                jenis=request.POST.get('jenis'),
                kategori_id=request.POST.get('kategori'),
                deskripsi=request.POST.get('deskripsi'),
                tanggal_mulai=datetime.strptime(request.POST.get('tanggal_mulai'), '%Y-%m-%dT%H:%M'),
                tanggal_selesai=datetime.strptime(request.POST.get('tanggal_selesai'), '%Y-%m-%dT%H:%M') if request.POST.get('tanggal_selesai') else None,
                lokasi=request.POST.get('lokasi'),
                status=request.POST.get('status'),
                is_featured='is_featured' in request.POST,
                file_lampiran=request.FILES.get('file_lampiran'),
            )
            messages.success(request, f'Pengumuman "{pengumuman.judul}" berhasil ditambahkan!')
            return redirect('pengumuman_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    kategori = KategoriPengumuman.objects.all()
    return render(request, 'Pengumuman/pengumuman_form.html', {'action': 'create', 'kategori': kategori})


@login_required
def pengumuman_edit(request, pk):
    """Edit Pengumuman"""
    pengumuman = get_object_or_404(Pengumuman, pk=pk)
    
    if request.method == 'POST':
        try:
            pengumuman.judul = request.POST.get('judul')
            pengumuman.jenis = request.POST.get('jenis')
            pengumuman.kategori_id = request.POST.get('kategori')
            pengumuman.deskripsi = request.POST.get('deskripsi')
            pengumuman.tanggal_mulai = datetime.strptime(request.POST.get('tanggal_mulai'), '%Y-%m-%dT%H:%M')
            pengumuman.tanggal_selesai = datetime.strptime(request.POST.get('tanggal_selesai'), '%Y-%m-%dT%H:%M') if request.POST.get('tanggal_selesai') else None
            pengumuman.lokasi = request.POST.get('lokasi')
            pengumuman.status = request.POST.get('status')
            pengumuman.is_featured = 'is_featured' in request.POST
            
            if request.FILES.get('file_lampiran'):
                pengumuman.file_lampiran = request.FILES.get('file_lampiran')
            
            pengumuman.save()
            
            messages.success(request, f'Pengumuman "{pengumuman.judul}" berhasil diperbarui!')
            return redirect('pengumuman_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    kategori = KategoriPengumuman.objects.all()
    context = {
        'pengumuman': pengumuman,
        'action': 'edit',
        'kategori': kategori,
    }
    return render(request, 'Pengumuman/pengumuman_form.html', context)


@login_required
def pengumuman_delete(request, pk):
    """Delete Pengumuman"""
    if request.method == 'POST':
        pengumuman = get_object_or_404(Pengumuman, pk=pk)
        judul = pengumuman.judul
        pengumuman.delete()
        messages.success(request, f'Pengumuman "{judul}" berhasil dihapus!')
    
    return redirect('pengumuman_list')


# Jadwal Ibadah Views
@login_required
def jadwal_ibadah_list(request):
    """List all Jadwal Ibadah"""
    queryset = JadwalIbadah.objects.all().order_by('hari', 'jam_mulai')
    return render(request, 'Pengumuman/jadwal_ibadah_list.html', {'page_obj': queryset})


@login_required
def jadwal_ibadah_create(request):
    """Create new Jadwal Ibadah"""
    from datetime import datetime
    
    if request.method == 'POST':
        try:
            jenis_ibadah = request.POST.get('jenis_ibadah')
            
            # Handle tanggal and jam_mulai for Ibadah Khusus
            tanggal_str = request.POST.get('tanggal')
            jam_mulai_str = request.POST.get('jam_mulai')
            jam_selesai_str = request.POST.get('jam_selesai')
            
            # Convert to date/time object if provided
            from datetime import time, date
            tanggal = None
            jam_mulai = None
            jam_selesai = None
            
            if tanggal_str:
                tanggal = datetime.strptime(tanggal_str, '%Y-%m-%d').date()
            if jam_mulai_str:
                jam_mulai = datetime.strptime(jam_mulai_str, '%H:%M').time()
            if jam_selesai_str:
                jam_selesai = datetime.strptime(jam_selesai_str, '%H:%M').time()
            
            jadwal = JadwalIbadah.objects.create(
                jenis_ibadah=jenis_ibadah,
                nama_ibadah=request.POST.get('nama_ibadah'),
                hari=request.POST.get('hari'),
                jam_mulai=jam_mulai,
                jam_selesai=jam_selesai,
                tanggal=tanggal,
                lokasi=request.POST.get('lokasi', ''),
                deskripsi=request.POST.get('deskripsi'),
                is_active='is_active' in request.POST,
            )
            
            nama = jadwal.nama_ibadah if jadwal.jenis_ibadah == 'rutin' else jadwal.nama_ibadah
            messages.success(request, f'Jadwal Ibadah "{nama}" berhasil ditambahkan!')
            return redirect('jadwal_ibadah_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'Pengumuman/jadwal_ibadah_form.html', {'action': 'create'})


@login_required
def jadwal_ibadah_edit(request, pk):
    """Edit Jadwal Ibadah"""
    from datetime import datetime
    
    jadwal = get_object_or_404(JadwalIbadah, pk=pk)
    
    if request.method == 'POST':
        try:
            jenis_ibadah = request.POST.get('jenis_ibadah')
            
            # Handle jam_mulai and jam_selesai
            from datetime import time, date
            jam_mulai_str = request.POST.get('jam_mulai')
            jam_selesai_str = request.POST.get('jam_selesai')
            tanggal_str = request.POST.get('tanggal')
            
            jam_mulai = None
            jam_selesai = None
            tanggal = None
            
            if jam_mulai_str:
                jam_mulai = datetime.strptime(jam_mulai_str, '%H:%M').time()
            if jam_selesai_str:
                jam_selesai = datetime.strptime(jam_selesai_str, '%H:%M').time()
            if tanggal_str:
                tanggal = datetime.strptime(tanggal_str, '%Y-%m-%d').date()
            
            jadwal.jenis_ibadah = jenis_ibadah
            jadwal.nama_ibadah = request.POST.get('nama_ibadah')
            jadwal.hari = request.POST.get('hari')
            jadwal.jam_mulai = jam_mulai
            jadwal.jam_selesai = jam_selesai
            jadwal.tanggal = tanggal
            jadwal.lokasi = request.POST.get('lokasi', '')
            jadwal.deskripsi = request.POST.get('deskripsi')
            jadwal.is_active = 'is_active' in request.POST
            jadwal.save()
            
            nama = jadwal.nama_ibadah if jadwal.jenis_ibadah == 'rutin' else jadwal.nama_ibadah
            messages.success(request, f'Jadwal Ibadah "{nama}" berhasil diperbarui!')
            return redirect('jadwal_ibadah_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'Pengumuman/jadwal_ibadah_form.html', {'action': 'edit', 'jadwal': jadwal})


@login_required
def jadwal_ibadah_delete(request, pk):
    """Delete Jadwal Ibadah"""
    if request.method == 'POST':
        jadwal = get_object_or_404(JadwalIbadah, pk=pk)
        nama = jadwal.nama_ibadah if jadwal.jenis_ibadah == 'rutin' else jadwal.get_jenis_khusus_display()
        jadwal.delete()
        messages.success(request, f'Jadwal Ibadah "{nama}" berhasil dihapus!')
    
    return redirect('jadwal_ibadah_list')


@login_required
def jadwal_ibadah_detail(request, pk):
    """Detail Jadwal Ibadah"""
    jadwal = get_object_or_404(JadwalIbadah, pk=pk)
    
    # Return JSON if requested
    if request.GET.get('format') == 'json':
        from django.http import JsonResponse
        return JsonResponse({
            'jenis_ibadah': jadwal.jenis_ibadah,
            'jenis_khusus': jadwal.get_jenis_khusus_display() if jadwal.jenis_khusus else None,
            'nama_ibadah': jadwal.nama_ibadah if jadwal.nama_ibadah else 'IBADAH RAYA',
            'hari': jadwal.get_hari_display() if jadwal.hari else None,
            'tanggal': jadwal.tanggal.strftime('%d %b %Y') if jadwal.tanggal else None,
            'jam_mulai': jadwal.jam_mulai.strftime('%H:%M') if jadwal.jam_mulai else None,
            'jam_selesai': jadwal.jam_selesai.strftime('%H:%M') if jadwal.jam_selesai else None,
            'deskripsi': jadwal.deskripsi,
        })
    
    return render(request, 'Pengumuman/jadwal_ibadah_detail.html', {'jadwal': jadwal})


# Export functions
@login_required
def export_pengumuman_excel(request):
    """Export Pengumuman to Excel"""
    jenis = request.GET.get('jenis')
    queryset = Pengumuman.objects.all()
    if jenis:
        queryset = queryset.filter(jenis=jenis)
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Data Pengumuman"
    
    headers = ['No', 'Judul', 'Jenis', 'Tanggal Mulai', 'Tanggal Selesai', 'Lokasi', 'Status']
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    for row, p in enumerate(queryset, 2):
        ws.cell(row=row, column=1, value=row-1)
        ws.cell(row=row, column=2, value=p.judul)
        ws.cell(row=row, column=3, value=p.get_jenis_display())
        ws.cell(row=row, column=4, value=str(p.tanggal_mulai))
        ws.cell(row=row, column=5, value=str(p.tanggal_selesai) if p.tanggal_selesai else '-')
        ws.cell(row=row, column=6, value=p.lokasi)
        ws.cell(row=row, column=7, value=p.get_status_display())
    
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = 20
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=data_pengumuman.xlsx'
    wb.save(response)
    return response


@login_required
def export_pengumuman_pdf(request):
    """Export Pengumuman to PDF - using browser print"""
    from django.conf import settings
    from core.models import Pengaturan

    queryset = Pengumuman.objects.all()
    
    # Get church settings
    pengaturan = Pengaturan.objects.filter(utama=True).first()

    context = {
        'pengumuman_list': queryset,
        'title': 'Data Pengumuman Gereja',
        'church_name': settings.CHURCH_NAME,
        'pengaturan': pengaturan,
    }

    return render(request, 'Pengumuman/pengumuman_pdf.html', context)


@login_required
def export_jadwal_excel(request):
    """Export Jadwal Ibadah to Excel"""
    queryset = JadwalIbadah.objects.all()
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Jadwal Ibadah"
    
    headers = ['No', 'Nama Ibadah', 'Hari', 'Jam Mulai', 'Jam Selesai', 'Lokasi', 'Pemimpin', 'Status']
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    for row, j in enumerate(queryset, 2):
        ws.cell(row=row, column=1, value=row-1)
        ws.cell(row=row, column=2, value=j.nama_ibadah)
        ws.cell(row=row, column=3, value=j.get_hari_display())
        ws.cell(row=row, column=4, value=str(j.jam_mulai))
        ws.cell(row=row, column=5, value=str(j.jam_selesai))
        ws.cell(row=row, column=6, value=j.lokasi)
        ws.cell(row=row, column=7, value=j.pemimpin)
        ws.cell(row=row, column=8, value='Aktif' if j.is_active else 'Nonaktif')
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=jadwal_ibadah.xlsx'
    wb.save(response)
    return response


@login_required
def export_jadwal_pdf(request):
    """Export Jadwal Ibadah to PDF - using browser print"""
    from django.conf import settings
    from core.models import Pengaturan

    queryset = JadwalIbadah.objects.all()
    
    # Get church settings
    pengaturan = Pengaturan.objects.filter(utama=True).first()

    context = {
        'jadwal_list': queryset,
        'title': 'Jadwal Ibadah Gereja',
        'church_name': settings.CHURCH_NAME,
        'pengaturan': pengaturan,
    }

    return render(request, 'Pengumuman/jadwal_ibadah_pdf.html', context)


# Event Views
@login_required
def event_list(request):
    """List all Events"""
    from core.views import update_event_status
    
    # Auto-update event status
    update_event_status()
    
    search = request.GET.get('search')
    status = request.GET.get('status')
    prioritas = request.GET.get('prioritas')

    queryset = Event.objects.all()

    if search:
        queryset = queryset.filter(nama_acara__icontains=search)

    if status:
        queryset = queryset.filter(status=status)

    if prioritas:
        queryset = queryset.filter(prioritas=prioritas)

    # Pagination
    paginator = Paginator(queryset, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'search': search,
        'status': status,
        'prioritas': prioritas,
    }

    return render(request, 'Event/event_list.html', context)


@login_required
def event_create(request):
    """Create new Event"""
    if request.method == 'POST':
        try:
            event = Event(
                nama_acara=request.POST.get('nama_acara'),
                tanggal_acara=request.POST.get('tanggal_acara'),
                waktu_mulai=request.POST.get('waktu_mulai'),
                lokasi=request.POST.get('lokasi'),
                deskripsi=request.POST.get('deskripsi'),
                prioritas=request.POST.get('prioritas'),
                status=request.POST.get('status'),
            )
            event.save()
            messages.success(request, f'Event {event.nama_acara} berhasil ditambahkan!')
            return redirect('event_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'Event/event_form.html', {'action': 'create'})


@login_required
def event_edit(request, pk):
    """Edit Event"""
    event = get_object_or_404(Event, pk=pk)
    
    if request.method == 'POST':
        try:
            event.nama_acara = request.POST.get('nama_acara')
            event.tanggal_acara = request.POST.get('tanggal_acara')
            event.waktu_mulai = request.POST.get('waktu_mulai')
            event.lokasi = request.POST.get('lokasi')
            event.deskripsi = request.POST.get('deskripsi')
            event.prioritas = request.POST.get('prioritas')
            event.status = request.POST.get('status')
            event.save()
            
            messages.success(request, f'Event {event.nama_acara} berhasil diperbarui!')
            return redirect('event_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    context = {
        'event': event,
        'action': 'edit',
    }
    return render(request, 'Event/event_form.html', context)


@login_required
def event_delete(request, pk):
    """Delete Event"""
    event = get_object_or_404(Event, pk=pk)
    nama = event.nama_acara
    event.delete()
    messages.success(request, f'Event {nama} berhasil dihapus!')
    return redirect('event_list')


@login_required
def event_detail(request, pk):
    """Event Detail"""
    event = get_object_or_404(Event, pk=pk)
    return render(request, 'Event/event_detail.html', {'event': event})


@login_required
def export_event_excel(request):
    """Export Event to Excel"""
    queryset = Event.objects.all()
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Data Event"
    
    headers = ['No', 'Nama Acara', 'Tanggal', 'Waktu', 'Lokasi', 'Prioritas', 'Status']
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    for row, e in enumerate(queryset, 2):
        ws.cell(row=row, column=1, value=row-1)
        ws.cell(row=row, column=2, value=e.nama_acara)
        ws.cell(row=row, column=3, value=str(e.tanggal_acara))
        ws.cell(row=row, column=4, value=str(e.waktu_mulai))
        ws.cell(row=row, column=5, value=e.lokasi)
        ws.cell(row=row, column=6, value=e.get_prioritas_display())
        ws.cell(row=row, column=7, value=e.get_status_display())
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=event.xlsx'
    wb.save(response)
    return response


@login_required
def export_event_pdf(request):
    """Export Event to PDF - using browser print"""
    from django.conf import settings
    from core.models import Pengaturan

    queryset = Event.objects.all()
    
    # Get church settings
    pengaturan = Pengaturan.objects.filter(utama=True).first()

    context = {
        'event_list': queryset,
        'title': 'Data Event Gereja',
        'church_name': settings.CHURCH_NAME,
        'pengaturan': pengaturan,
    }

    return render(request, 'Event/event_pdf.html', context)


@login_required
def event_json(request, pk):
    """Get Event JSON for WhatsApp share"""
    event = get_object_or_404(Event, pk=pk)
    from django.utils import timezone
    from django.core.serializers.json import DjangoJSONEncoder
    import json
    
    data = {
        'nama_acara': event.nama_acara,
        'tanggal_acara': event.tanggal_acara.strftime('%d %B %Y') if event.tanggal_acara else '',
        'waktu_mulai': event.waktu_mulai.strftime('%H:%M') if event.waktu_mulai else '',
        'lokasi': event.lokasi,
        'deskripsi': event.deskripsi,
        'status': event.get_status_display(),
    }
    return JsonResponse(data)


# Pengumuman Gereja Views
@login_required
def pengumuman_gereja_list(request):
    """List all Pengumuman Gereja"""
    search = request.GET.get('search')
    status = request.GET.get('status')
    prioritas = request.GET.get('prioritas')
    
    queryset = PengumumanGereja.objects.all()
    
    if search:
        queryset = queryset.filter(judul__icontains=search)
    
    if status:
        queryset = queryset.filter(status=status)
    
    if prioritas:
        queryset = queryset.filter(prioritas=prioritas)
    
    # Pagination
    paginator = Paginator(queryset, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
        'status': status,
        'prioritas': prioritas,
    }
    
    return render(request, 'PengumumanGereja/pengumuman_gereja_list.html', context)


@login_required
def pengumuman_gereja_create(request):
    """Create new Pengumuman Gereja"""
    if request.method == 'POST':
        try:
            pengumuman = PengumumanGereja(
                judul=request.POST.get('judul'),
                deskripsi=request.POST.get('deskripsi'),
                tanggal_mulai=request.POST.get('tanggal_mulai'),
                tanggal_selesai=request.POST.get('tanggal_selesai') or None,
                prioritas=request.POST.get('prioritas'),
                status=request.POST.get('status'),
            )
            pengumuman.save()
            messages.success(request, f'Pengumuman {pengumuman.judul} berhasil ditambahkan!')
            return redirect('pengumuman_gereja_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'PengumumanGereja/pengumuman_gereja_form.html', {'action': 'create'})


@login_required
def pengumuman_gereja_edit(request, pk):
    """Edit Pengumuman Gereja"""
    pengumuman = get_object_or_404(PengumumanGereja, pk=pk)
    
    if request.method == 'POST':
        try:
            pengumuman.judul = request.POST.get('judul')
            pengumuman.deskripsi = request.POST.get('deskripsi')
            pengumuman.tanggal_mulai = request.POST.get('tanggal_mulai')
            pengumuman.tanggal_selesai = request.POST.get('tanggal_selesai') or None
            pengumuman.prioritas = request.POST.get('prioritas')
            pengumuman.status = request.POST.get('status')
            pengumuman.save()
            
            messages.success(request, f'Pengumuman {pengumuman.judul} berhasil diperbarui!')
            return redirect('pengumuman_gereja_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    context = {
        'pengumuman': pengumuman,
        'action': 'edit',
    }
    return render(request, 'PengumumanGereja/pengumuman_gereja_form.html', context)


@login_required
def pengumuman_gereja_delete(request, pk):
    """Delete Pengumuman Gereja"""
    pengumuman = get_object_or_404(PengumumanGereja, pk=pk)
    nama = pengumuman.judul
    pengumuman.delete()
    messages.success(request, f'Pengumuman {nama} berhasil dihapus!')
    return redirect('pengumuman_gereja_list')


@login_required
def pengumuman_gereja_detail(request, pk):
    """Pengumuman Gereja Detail"""
    pengumuman = get_object_or_404(PengumumanGereja, pk=pk)
    return render(request, 'PengumumanGereja/pengumuman_gereja_detail.html', {'pengumuman': pengumuman})


@login_required
def export_pengumuman_gereja_excel(request):
    """Export Pengumuman Gereja to Excel"""
    queryset = PengumumanGereja.objects.all()
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Data Pengumuman Gereja"
    
    headers = ['No', 'Judul', 'Tanggal Mulai', 'Tanggal Selesai', 'Prioritas', 'Status']
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    for row, p in enumerate(queryset, 2):
        ws.cell(row=row, column=1, value=row-1)
        ws.cell(row=row, column=2, value=p.judul)
        ws.cell(row=row, column=3, value=str(p.tanggal_mulai))
        ws.cell(row=row, column=4, value=str(p.tanggal_selesai) if p.tanggal_selesai else '-')
        ws.cell(row=row, column=5, value=p.get_prioritas_display())
        ws.cell(row=row, column=6, value=p.get_status_display())
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=pengumuman_gereja.xlsx'
    wb.save(response)
    return response


@login_required
def export_pengumuman_gereja_pdf(request):
    """Export Pengumuman Gereja to PDF - using browser print"""
    from django.conf import settings
    from core.models import Pengaturan

    queryset = PengumumanGereja.objects.all()
    
    # Get church settings
    pengaturan = Pengaturan.objects.filter(utama=True).first()

    context = {
        'pengumuman_list': queryset,
        'title': 'Pengumuman Gereja',
        'church_name': settings.CHURCH_NAME,
        'pengaturan': pengaturan,
    }

    return render(request, 'PengumumanGereja/pengumuman_gereja_pdf.html', context)


@login_required
def pengumuman_gereja_json(request, pk):
    """Get Pengumuman Gereja JSON for WhatsApp share"""
    pengumuman = get_object_or_404(PengumumanGereja, pk=pk)
    
    data = {
        'judul': pengumuman.judul,
        'tanggal_mulai': pengumuman.tanggal_mulai.strftime('%d %B %Y') if pengumuman.tanggal_mulai else '',
        'tanggal_selesai': pengumuman.tanggal_selesai.strftime('%d %B %Y') if pengumuman.tanggal_selesai else '',
        'deskripsi': pengumuman.deskripsi,
        'prioritas': pengumuman.get_prioritas_display(),
        'status': pengumuman.get_status_display(),
    }
    return JsonResponse(data)
