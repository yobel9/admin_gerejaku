from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.db.models import Q
from decimal import Decimal
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO

from .models import Inventaris, KategoriInventaris, PeminjamanInventaris


@login_required
def inventaris_list(request):
    """List all Inventaris"""
    kategori = request.GET.get('kategori')
    search = request.GET.get('search')
    
    queryset = Inventaris.objects.all()
    
    if kategori:
        queryset = queryset.filter(kategori_id=kategori)
    
    if search:
        queryset = queryset.filter(
            Q(nama_barang__icontains=search)
        )
    
    paginator = Paginator(queryset, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    kategori_list = KategoriInventaris.objects.all()
    
    context = {
        'page_obj': page_obj,
        'kategori_list': kategori_list,
        'kategori': kategori,
        'search': search,
    }
    
    return render(request, 'Inventaris/inventaris_list.html', context)


@login_required
def inventaris_create(request):
    """Create new Inventaris"""
    if request.method == 'POST':
        try:
            inventaris = Inventaris.objects.create(
                nama_barang=request.POST.get('nama_barang'),
                kategori_id=request.POST.get('kategori'),
                jumlah=request.POST.get('jumlah'),
                satuan=request.POST.get('satuan'),
                kondisi=request.POST.get('kondisi'),
                tanggal_perolehan=request.POST.get('tanggal_perolehan'),
                nilai=Decimal(request.POST.get('nilai', 0)) if request.POST.get('nilai') else Decimal(0),
                catatan=request.POST.get('catatan'),
                foto=request.FILES.get('foto'),
            )
            messages.success(request, f'Inventaris "{inventaris.nama_barang}" berhasil ditambahkan!')
            return redirect('inventaris_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    kategori = KategoriInventaris.objects.all()
    return render(request, 'Inventaris/inventaris_form.html', {'action': 'create', 'kategori': kategori})


@login_required
def inventaris_edit(request, pk):
    """Edit Inventaris"""
    inventaris = get_object_or_404(Inventaris, pk=pk)
    
    if request.method == 'POST':
        try:
            inventaris.nama_barang = request.POST.get('nama_barang')
            inventaris.kategori_id = request.POST.get('kategori')
            inventaris.jumlah = request.POST.get('jumlah')
            inventaris.satuan = request.POST.get('satuan')
            inventaris.kondisi = request.POST.get('kondisi')
            inventaris.tanggal_perolehan = request.POST.get('tanggal_perolehan')
            inventaris.nilai = Decimal(request.POST.get('nilai', 0)) if request.POST.get('nilai') else Decimal(0)
            inventaris.catatan = request.POST.get('catatan')
            
            if request.FILES.get('foto'):
                inventaris.foto = request.FILES.get('foto')
            
            inventaris.save()
            
            messages.success(request, f'Inventaris "{inventaris.nama_barang}" berhasil diperbarui!')
            return redirect('inventaris_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    kategori = KategoriInventaris.objects.all()
    context = {
        'inventaris': inventaris,
        'action': 'edit',
        'kategori': kategori,
    }
    return render(request, 'Inventaris/inventaris_form.html', context)


@login_required
def inventaris_detail(request, pk):
    """Detail Inventaris"""
    inventaris = get_object_or_404(Inventaris, pk=pk)
    
    context = {
        'inventaris': inventaris,
    }
    return render(request, 'Inventaris/inventaris_detail.html', context)


@login_required
def inventaris_delete(request, pk):
    """Delete Inventaris"""
    if request.method == 'POST':
        inventaris = get_object_or_404(Inventaris, pk=pk)
        nama = inventaris.nama_barang
        inventaris.delete()
        messages.success(request, f'Inventaris "{nama}" berhasil dihapus!')
    
    return redirect('inventaris_list')


@login_required
def export_inventaris_excel(request):
    """Export Inventaris to Excel"""
    queryset = Inventaris.objects.all()
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Data Inventaris"
    
    headers = ['No', 'Nama Barang', 'Kategori', 'Jumlah', 'Satuan', 'Kondisi', 'Tanggal Perolehan', 'Nilai (Rp)']
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    for row, inv in enumerate(queryset, 2):
        ws.cell(row=row, column=1, value=row-1)
        ws.cell(row=row, column=2, value=inv.nama_barang)
        ws.cell(row=row, column=3, value=inv.kategori.nama if inv.kategori else '-')
        ws.cell(row=row, column=4, value=inv.jumlah)
        ws.cell(row=row, column=5, value=inv.satuan)
        ws.cell(row=row, column=6, value=inv.get_kondisi_display())
        ws.cell(row=row, column=7, value=str(inv.tanggal_perolehan) if inv.tanggal_perolehan else '-')
        ws.cell(row=row, column=8, value=float(inv.nilai) if inv.nilai else 0)
    
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = 18
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=data_inventaris.xlsx'
    wb.save(response)
    return response


@login_required
def export_inventaris_pdf(request):
    """Export Inventaris to PDF - using browser print"""
    from django.conf import settings
    from core.models import Pengaturan

    kategori = request.GET.get('kategori')
    search = request.GET.get('search')

    queryset = Inventaris.objects.all()

    if kategori:
        queryset = queryset.filter(kategori_id=kategori)
    if search:
        queryset = queryset.filter(nama_barang__icontains=search)
    
    # Get church settings
    pengaturan = Pengaturan.objects.filter(utama=True).first()

    context = {
        'inventaris_list': queryset,
        'title': 'Data Inventaris Gereja',
        'church_name': settings.CHURCH_NAME,
        'church_location': settings.CHURCH_LOCATION,
        'church_address': settings.CHURCH_ADDRESS,
        'pengaturan': pengaturan,
    }

    # Return HTML that can be printed to PDF from browser
    return render(request, 'Inventaris/inventaris_pdf.html', context)


# Kategori Views
@login_required
def kategori_inventaris_list(request):
    """List all Kategori Inventaris"""
    queryset = KategoriInventaris.objects.all()
    return render(request, 'Inventaris/kategori_list.html', {'page_obj': queryset})


@login_required
def kategori_inventaris_create(request):
    """Create new Kategori Inventaris"""
    if request.method == 'POST':
        try:
            KategoriInventaris.objects.create(
                nama=request.POST.get('nama'),
                slug=request.POST.get('slug') or request.POST.get('nama').lower().replace(' ', '-'),
                deskripsi=request.POST.get('deskripsi'),
            )
            messages.success(request, 'Kategori berhasil ditambahkan!')
            return redirect('kategori_inventaris_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'Inventaris/kategori_form.html', {'action': 'create'})


@login_required
def kategori_inventaris_delete(request, pk):
    """Delete Kategori Inventaris"""
    if request.method == 'POST':
        kategori = get_object_or_404(KategoriInventaris, pk=pk)
        kategori.delete()
        messages.success(request, 'Kategori berhasil dihapus!')
    
    return redirect('kategori_inventaris_list')
