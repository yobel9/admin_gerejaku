# Workaround for older OpenSSL compatibility with reportlab
import hashlib
_original_md5 = hashlib.md5
def _patched_md5(*args, **kwargs):
    kwargs.pop('usedforsecurity', None)
    return _original_md5(*args, **kwargs)
hashlib.md5 = _patched_md5

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.utils import timezone
from django.conf import settings
from datetime import datetime, timedelta
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

from .models import LaporanKeuangan, Kas


@login_required
def keuangan_list(request):
    """List all Laporan Keuangan"""
    jenis = request.GET.get('jenis')
    status = request.GET.get('status')
    tanggal_awal = request.GET.get('tanggal_awal')
    tanggal_akhir = request.GET.get('tanggal_akhir')
    
    queryset = LaporanKeuangan.objects.all()
    
    if jenis:
        queryset = queryset.filter(jenis=jenis)
    
    if status:
        queryset = queryset.filter(status=status)
    
    if tanggal_awal:
        queryset = queryset.filter(tanggal__gte=tanggal_awal)
    
    if tanggal_akhir:
        queryset = queryset.filter(tanggal__lte=tanggal_akhir)
    
    # Calculate totals
    total_pemasukan = queryset.filter(jenis='pemasukan', status='confirmed').aggregate(total=Sum('jumlah'))['total'] or 0
    total_pengeluaran = queryset.filter(jenis='pengeluaran', status='confirmed').aggregate(total=Sum('jumlah'))['total'] or 0
    
    paginator = Paginator(queryset, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'jenis': jenis,
        'status': status,
        'tanggal_awal': tanggal_awal,
        'tanggal_akhir': tanggal_akhir,
        'total_pemasukan': total_pemasukan,
        'total_pengeluaran': total_pengeluaran,
        'saldo': total_pemasukan - total_pengeluaran,
    }
    
    return render(request, 'Keuangan/keuangan_list.html', context)


@login_required
def keuangan_create(request):
    """Create new Laporan Keuangan"""
    if request.method == 'POST':
        import traceback
        try:
            # Generate kode transaksi
            last_trans = LaporanKeuangan.objects.order_by('-id').first()
            if last_trans and last_trans.kode_transaksi:
                try:
                    last_num = int(last_trans.kode_transaksi.split('-')[-1])
                    new_num = last_num + 1
                except (ValueError, IndexError):
                    new_num = 1
            else:
                new_num = 1
            kode = f"TRX-{datetime.now().strftime('%Y%m')}-{new_num:04d}"
            
            # Get form data
            tanggal = request.POST.get('tanggal')
            jenis = request.POST.get('jenis')
            nama_pihak = request.POST.get('nama_pihak')
            jumlah = request.POST.get('jumlah')
            kategori = request.POST.get('kategori')
            metode_pembayaran = request.POST.get('metode_pembayaran')
            catatan = request.POST.get('catatan')
            status = request.POST.get('status') or 'confirmed'
            file_bukti = request.FILES.get('file_bukti')
            
            print(f"DEBUG: Creating transaksi - {kode}, tanggal={tanggal}, jenis={jenis}, jumlah={jumlah}")
            
            keuangan = LaporanKeuangan.objects.create(
                kode_transaksi=kode,
                tanggal=tanggal,
                jenis=jenis,
                nama_pihak=nama_pihak,
                jumlah=jumlah,
                kategori=kategori,
                metode_pembayaran=metode_pembayaran,
                catatan=catatan,
                status=status,
                file_bukti=file_bukti,
                recorded_by=request.user,
            )
            print(f"DEBUG: Created transaksi successfully: {keuangan.id}")
            messages.success(request, f'Transaksi "{keuangan.kode_transaksi}" berhasil ditambahkan!')
            return redirect('keuangan_list')
        except Exception as e:
            print(f"ERROR: {str(e)}")
            print(traceback.format_exc())
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'Keuangan/keuangan_form.html', {'action': 'create'})


@login_required
def keuangan_edit(request, pk):
    """Edit Laporan Keuangan"""
    keuangan = get_object_or_404(LaporanKeuangan, pk=pk)
    
    if request.method == 'POST':
        try:
            keuangan.tanggal = request.POST.get('tanggal')
            keuangan.jenis = request.POST.get('jenis')
            keuangan.nama_pihak = request.POST.get('nama_pihak')
            keuangan.jumlah = request.POST.get('jumlah')
            keuangan.kategori = request.POST.get('kategori')
            keuangan.metode_pembayaran = request.POST.get('metode_pembayaran')
            keuangan.catatan = request.POST.get('catatan')
            keuangan.status = request.POST.get('status')
            
            if request.FILES.get('file_bukti'):
                keuangan.file_bukti = request.FILES.get('file_bukti')
            
            keuangan.save()
            
            messages.success(request, f'Transaksi "{keuangan.kode_transaksi}" berhasil diperbarui!')
            return redirect('keuangan_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    context = {
        'keuangan': keuangan,
        'action': 'edit',
    }
    return render(request, 'Keuangan/keuangan_form.html', context)


@login_required
def keuangan_delete(request, pk):
    """Delete Laporan Keuangan"""
    if request.method == 'POST':
        keuangan = get_object_or_404(LaporanKeuangan, pk=pk)
        kode = keuangan.kode_transaksi
        keuangan.delete()
        messages.success(request, f'Transaksi "{kode}" berhasil dihapus!')
    
    return redirect('keuangan_list')


@login_required
def keuangan_detail(request, pk):
    """Detail Laporan Keuangan"""
    keuangan = get_object_or_404(LaporanKeuangan, pk=pk)
    context = {
        'keuangan': keuangan,
    }
    return render(request, 'Keuangan/keuangan_detail.html', context)


@login_required
def export_keuangan_excel(request):
    """Export Keuangan to Excel"""
    # Get filter parameters from request
    jenis = request.GET.get('jenis')
    status = request.GET.get('status')
    tanggal_awal = request.GET.get('tanggal_awal')
    tanggal_akhir = request.GET.get('tanggal_akhir')
    
    queryset = LaporanKeuangan.objects.all()
    
    # Apply same filters as list view (handle empty string and None)
    if jenis and jenis != '' and jenis != 'None':
        queryset = queryset.filter(jenis=jenis)
    
    if status and status != '' and status != 'None':
        queryset = queryset.filter(status=status)
    
    if tanggal_awal and tanggal_awal != '' and tanggal_awal.lower() != 'none':
        queryset = queryset.filter(tanggal__gte=tanggal_awal)
    
    if tanggal_akhir and tanggal_akhir != '' and tanggal_akhir.lower() != 'none':
        queryset = queryset.filter(tanggal__lte=tanggal_akhir)
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Laporan Keuangan"
    
    headers = ['No', 'Kode', 'Tanggal', 'Jenis', 'Nama/Pihak', 'Kategori', 'Metode', 'Jumlah', 'Catatan', 'Status']
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    for row, k in enumerate(queryset, 2):
        ws.cell(row=row, column=1, value=row-1)
        ws.cell(row=row, column=2, value=k.kode_transaksi)
        ws.cell(row=row, column=3, value=str(k.tanggal))
        ws.cell(row=row, column=4, value=k.get_jenis_display())
        ws.cell(row=row, column=5, value=k.nama_pihak or '-')
        ws.cell(row=row, column=6, value=k.get_kategori_display())
        ws.cell(row=row, column=7, value=k.get_metode_pembayaran_display())
        ws.cell(row=row, column=8, value=str(k.jumlah))
        ws.cell(row=row, column=9, value=k.catatan or '-')
        ws.cell(row=row, column=10, value=k.get_status_display())
    
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = 20
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=laporan_keuangan.xlsx'
    wb.save(response)
    return response


@login_required
def export_keuangan_pdf(request):
    """Export Keuangan to PDF - using browser print"""
    # Get filter parameters from request
    jenis = request.GET.get('jenis')
    status = request.GET.get('status')
    tanggal_awal = request.GET.get('tanggal_awal')
    tanggal_akhir = request.GET.get('tanggal_akhir')
    
    queryset = LaporanKeuangan.objects.all()
    
    # Apply same filters as list view (handle empty string and None)
    if jenis and jenis != '' and jenis != 'None':
        queryset = queryset.filter(jenis=jenis)
    
    if status and status != '' and status != 'None':
        queryset = queryset.filter(status=status)
    
    if tanggal_awal and tanggal_awal != '' and tanggal_awal.lower() != 'none':
        queryset = queryset.filter(tanggal__gte=tanggal_awal)
    
    if tanggal_akhir and tanggal_akhir != '' and tanggal_akhir.lower() != 'none':
        queryset = queryset.filter(tanggal__lte=tanggal_akhir)
    
    # Calculate totals
    total_pemasukan = queryset.filter(jenis='pemasukan', status='confirmed').aggregate(total=Sum('jumlah'))['total'] or 0
    total_pengeluaran = queryset.filter(jenis='pengeluaran', status='confirmed').aggregate(total=Sum('jumlah'))['total'] or 0
    
    # Get pengaturan for header
    from core.models import Pengaturan
    pengaturan = Pengaturan.objects.filter(utama=True).first()
    
    context = {
        'queryset': queryset,
        'total_pemasukan': total_pemasukan,
        'total_pengeluaran': total_pengeluaran,
        'saldo': total_pemasukan - total_pengeluaran,
        'title': 'Laporan Keuangan Gereja',
        'pengaturan': pengaturan,
        'filter_info': f"{' - ' + jenis.upper() if jenis else ''}{' (' + tanggal_awal + ' - ' + tanggal_akhir + ')' if tanggal_awal or tanggal_akhir else ''}",
    }
    
    # Return HTML that can be printed to PDF from browser
    return render(request, 'Keuangan/keuangan_pdf.html', context)
