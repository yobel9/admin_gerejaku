from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from io import BytesIO
from django.template.loader import render_to_string
from xhtml2pdf import pisa

from .models import Jemaat


@login_required
def jemaat_list(request):
    """List all Jemaat with filtering"""
    komisi = request.GET.get('komisi')
    status = request.GET.get('status')
    search = request.GET.get('search')
    
    queryset = Jemaat.objects.all()
    
    if komisi:
        queryset = queryset.filter(komisi=komisi)
    
    if status:
        queryset = queryset.filter(status=status)
    
    if search:
        queryset = queryset.filter(
            Q(nama_lengkap__icontains=search) |
            Q(nik__icontains=search) |
            Q(telepon__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(queryset, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'komisi': komisi,
        'status': status,
        'search': search,
    }
    
    return render(request, 'Jemaat/jemaat_list.html', context)


@login_required
def jemaat_detail(request, pk):
    """Show Jemaat detail"""
    jemaat = get_object_or_404(Jemaat, pk=pk)
    return render(request, 'Jemaat/jemaat_detail.html', {'jemaat': jemaat})


@login_required
def jemaat_create(request):
    """Create new Jemaat"""
    from datetime import datetime
    
    if request.method == 'POST':
        # Validation: Check required fields
        errors = []
        
        if not request.POST.get('nama_lengkap'):
            errors.append('Nama Lengkap wajib diisi')
        if not request.POST.get('jenis_kelamin'):
            errors.append('Jenis Kelamin wajib diisi')
        if not request.POST.get('tanggal_lahir'):
            errors.append('Tanggal Lahir wajib diisi')
        if not request.POST.get('tempat_lahir'):
            errors.append('Tempat Lahir wajib diisi')
        if not request.POST.get('alamat'):
            errors.append('Alamat wajib diisi')
        if not request.POST.get('tanggal_bergabung'):
            errors.append('Tanggal Bergabung wajib diisi')
        
        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'Jemaat/jemaat_form.html', {'action': 'create'})
        
        try:
            tanggal_lahir_str = request.POST.get('tanggal_lahir')
            tanggal_bergabung_str = request.POST.get('tanggal_bergabung')
            
            # Convert string to date object
            tanggal_lahir = None
            if tanggal_lahir_str:
                tanggal_lahir = datetime.strptime(tanggal_lahir_str, '%Y-%m-%d').date()
            
            tanggal_bergabung = None
            if tanggal_bergabung_str:
                tanggal_bergabung = datetime.strptime(tanggal_bergabung_str, '%Y-%m-%d').date()
            
            # Check for duplicate NIK if provided
            nik = request.POST.get('nik')
            if nik and Jemaat.objects.filter(nik=nik).exists():
                messages.error(request, 'NIK sudah terdaftar')
                return render(request, 'Jemaat/jemaat_form.html', {'action': 'create'})
            
            jemaat = Jemaat.objects.create(
                nama_lengkap=request.POST.get('nama_lengkap'),
                jenis_kelamin=request.POST.get('jenis_kelamin'),
                tanggal_lahir=tanggal_lahir,
                tempat_lahir=request.POST.get('tempat_lahir'),
                nik=nik,
                status_baptis=request.POST.get('status_baptis'),
                komisi=request.POST.get('komisi'),
                telepon=request.POST.get('telepon'),
                email=request.POST.get('email'),
                alamat=request.POST.get('alamat'),
                kota=request.POST.get('kota'),
                kode_pos=request.POST.get('kode_pos'),
                tanggal_bergabung=tanggal_bergabung,
                status=request.POST.get('status'),
                catatan=request.POST.get('catatan'),
            )
            messages.success(request, f'Data jemaat {jemaat.nama_lengkap} berhasil ditambahkan!')
            return redirect('jemaat_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'Jemaat/jemaat_form.html', {'action': 'create'})


@login_required
def jemaat_edit(request, pk):
    """Edit Jemaat"""
    from datetime import datetime
    
    jemaat = get_object_or_404(Jemaat, pk=pk)
    
    if request.method == 'POST':
        try:
            tanggal_lahir_str = request.POST.get('tanggal_lahir')
            tanggal_bergabung_str = request.POST.get('tanggal_bergabung')
            
            jemaat.nama_lengkap = request.POST.get('nama_lengkap')
            jemaat.jenis_kelamin = request.POST.get('jenis_kelamin')
            
            # Convert string to date object
            if tanggal_lahir_str:
                jemaat.tanggal_lahir = datetime.strptime(tanggal_lahir_str, '%Y-%m-%d').date()
            
            jemaat.tempat_lahir = request.POST.get('tempat_lahir')
            jemaat.nik = request.POST.get('nik')
            jemaat.status_baptis = request.POST.get('status_baptis')
            jemaat.komisi = request.POST.get('komisi')
            jemaat.telepon = request.POST.get('telepon')
            jemaat.email = request.POST.get('email')
            jemaat.alamat = request.POST.get('alamat')
            jemaat.kota = request.POST.get('kota')
            jemaat.kode_pos = request.POST.get('kode_pos')
            
            # Convert string to date object
            if tanggal_bergabung_str:
                jemaat.tanggal_bergabung = datetime.strptime(tanggal_bergabung_str, '%Y-%m-%d').date()
            
            jemaat.status = request.POST.get('status')
            jemaat.catatan = request.POST.get('catatan')
            jemaat.save()
            
            messages.success(request, f'Data jemaat {jemaat.nama_lengkap} berhasil diperbarui!')
            # Preserve the query string (komisi, status, search)
            query_string = request.GET.urlencode()
            # Debug: print query_string
            # print(f"DEBUG: query_string = {query_string}")
            if query_string:
                return redirect(f'{reverse("jemaat_list")}?{query_string}')
            # Try to get the referer URL and preserve filters
            referer = request.META.get('HTTP_REFERER', '')
            if 'komisi=' in referer or 'status=' in referer or 'search=' in referer:
                # Extract query string from referer
                if '?' in referer:
                    # Get the query part and redirect properly
                    from urllib.parse import urlparse, parse_qs
                    parsed = urlparse(referer)
                    if parsed.query:
                        return redirect(f'{reverse("jemaat_list")}?{parsed.query}')
            return redirect('jemaat_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    context = {
        'jemaat': jemaat,
        'action': 'edit',
    }
    return render(request, 'Jemaat/jemaat_form.html', context)


@login_required
def jemaat_delete(request, pk):
    """Delete Jemaat"""
    if request.method == 'POST':
        jemaat = get_object_or_404(Jemaat, pk=pk)
        nama = jemaat.nama_lengkap
        jemaat.delete()
        messages.success(request, f'Data jemaat {nama} berhasil dihapus!')
    
    return redirect('jemaat_list')


@login_required
def export_excel(request):
    """Export Jemaat to Excel"""
    komisi = request.GET.get('komisi')
    status = request.GET.get('status')
    search = request.GET.get('search')
    
    queryset = Jemaat.objects.all()
    
    if komisi:
        queryset = queryset.filter(komisi=komisi)
    if status:
        queryset = queryset.filter(status=status)
    if search:
        queryset = queryset.filter(
            Q(nama_lengkap__icontains=search) |
            Q(nik__icontains=search) |
            Q(telepon__icontains=search)
        )
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Data Jemaat"
    
    # Headers
    headers = [
        'No', 'Nama Lengkap', 'NIK', 'Tempat Lahir', 
        'Tanggal Lahir', 'Jenis Kelamin', 'Alamat', 'Telepon', 'Email',
        'Komisi', 'Status Baptis', 'Status', 'Kota', 'Kode Pos', 'Catatan'
    ]
    
    # Style
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Data
    for row, jemaat in enumerate(queryset, 2):
        ws.cell(row=row, column=1, value=row-1)
        ws.cell(row=row, column=2, value=jemaat.nama_lengkap)
        ws.cell(row=row, column=3, value=jemaat.nik or '')
        ws.cell(row=row, column=4, value=jemaat.tempat_lahir)
        ws.cell(row=row, column=5, value=str(jemaat.tanggal_lahir))
        ws.cell(row=row, column=6, value=jemaat.get_jenis_kelamin_display())
        ws.cell(row=row, column=7, value=jemaat.alamat)
        ws.cell(row=row, column=8, value=jemaat.telepon)
        ws.cell(row=row, column=9, value=jemaat.email or '')
        ws.cell(row=row, column=10, value=jemaat.get_komisi_display())
        ws.cell(row=row, column=11, value=jemaat.get_status_baptis_display())
        ws.cell(row=row, column=12, value=jemaat.get_status_display())
        ws.cell(row=row, column=13, value=jemaat.kota or '')
        ws.cell(row=row, column=14, value=jemaat.kode_pos or '')
        ws.cell(row=row, column=15, value=jemaat.catatan or '')
    
    # Adjust column width
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = 15
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=data_jemaat.xlsx'
    wb.save(response)
    
    return response


@login_required
def export_pdf(request):
    """Export Jemaat to PDF - using browser print"""
    from django.conf import settings
    
    komisi = request.GET.get('komisi')
    status = request.GET.get('status')
    search = request.GET.get('search')
    
    queryset = Jemaat.objects.all()
    
    if komisi:
        queryset = queryset.filter(komisi=komisi)
    if status:
        queryset = queryset.filter(status=status)
    if search:
        queryset = queryset.filter(
            Q(nama_lengkap__icontains=search) |
            Q(nik__icontains=search) |
            Q(telepon__icontains=search)
        )
    
    context = {
        'jemaat_list': queryset,
        'title': 'Data Jemaat Gereja',
        'church_name': settings.CHURCH_NAME,
        'church_location': settings.CHURCH_LOCATION,
        'church_address': settings.CHURCH_ADDRESS,
        'church_phone': settings.CHURCH_PHONE,
        'church_email': settings.CHURCH_EMAIL,
    }
    
    # Return HTML that can be printed to PDF from browser
    return render(request, 'Jemaat/jemaat_pdf.html', context)


def import_excel(request):
    """Import Jemaat from Excel"""
    if request.method == 'POST' and request.FILES.get('file'):
        try:
            import openpyxl
            wb = openpyxl.load_workbook(request.FILES['file'])
            ws = wb.active
            
            row_count = 0
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row[0] is None:
                    break
                    
                Jemaat.objects.create(
                    nama_lengkap=row[1] or '',
                    nik=str(row[2]) if row[2] else None,
                    tempat_lahir=row[3] or '',
                    tanggal_lahir=row[4] if row[4] else timezone.now().date(),
                    jenis_kelamin=row[5] or 'L',
                    alamat=row[6] or '',
                    telepon=str(row[7]) if row[7] else '',
                    email=str(row[8]) if row[8] else '',
                    komisi=row[9] if row[9] else 'semua',
                    status_baptis=row[10] if row[10] else 'belum',
                    status=row[11] if row[11] else 'aktif',
                    kota=str(row[12]) if row[12] else '',
                    kode_pos=str(row[13]) if row[13] else '',
                    catatan=str(row[14]) if row[14] else '',
                )
                row_count += 1
            
            messages.success(request, f'Berhasil import {row_count} data jemaat!')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return redirect('jemaat_list')


@login_required
def download_template(request):
    """Download Excel template for Jemaat import"""
    wb = Workbook()
    ws = wb.active
    ws.title = "Template Import Jemaat"
    
    # Headers
    headers = [
        'No', 'Nama Lengkap', 'NIK', 'Tempat Lahir', 
        'Tanggal Lahir', 'Jenis Kelamin', 'Alamat', 'Telepon', 'Email',
        'Komisi', 'Status Baptis', 'Status', 'Kota', 'Kode Pos', 'Catatan'
    ]
    
    # Style
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Add sample data (example row)
    sample_data = [
        1, 'Contoh Nama Lengkap', '1234567890123456', 'Jakarta', 
        '1990-01-01', 'L', 'Jl. Contoh No. 1', '081234567890', 'email@contoh.com',
        'semua', 'belum', 'aktif', 'Jakarta', '12345', 'Catatan contoh'
    ]
    
    for col, value in enumerate(sample_data, 1):
        ws.cell(row=2, column=col, value=value)
    
    # Add dropdowns for choice fields
    from openpyxl.worksheet.datavalidation import DataValidation
    
    # Jenis Kelamin dropdown
    jk_dv = DataValidation(type="list", formula1='"L,P"', allow_blank=True)
    jk_dv.add('F2:F1000')
    ws.add_data_validation(jk_dv)
    
    # Komisi dropdown
    komisi_dv = DataValidation(type="list", formula1='"semua,sekolah_minggu,pemuda_remaja,wanita,pria"', allow_blank=True)
    komisi_dv.add('J2:J1000')
    ws.add_data_validation(komisi_dv)
    
    # Status Baptis dropdown
    baptis_dv = DataValidation(type="list", formula1='"sudah,belum"', allow_blank=True)
    baptis_dv.add('K2:K1000')
    ws.add_data_validation(baptis_dv)
    
    # Status dropdown
    status_dv = DataValidation(type="list", formula1='"aktif,nonaktif,meninggal,pindah"', allow_blank=True)
    status_dv.add('L2:L1000')
    ws.add_data_validation(status_dv)
    
    # Adjust column width
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = 18
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=template_import_jemaat.xlsx'
    wb.save(response)
    
    return response
