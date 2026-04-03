from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from datetime import datetime

from .models import StrukturJabatan, AnggotaStruktur
from Jemaat.models import Jemaat


@login_required
def struktur_list(request):
    """List all Struktur Jabatan"""
    search = request.GET.get('search')
    jenis = request.GET.get('jenis')
    
    queryset = StrukturJabatan.objects.all()
    
    if search:
        queryset = queryset.filter(
            Q(nama_jabatan__icontains=search) |
            Q(deskripsi__icontains=search)
        )
    
    if jenis:
        queryset = queryset.filter(jenis=jenis)
    
    # Pagination
    paginator = Paginator(queryset, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
        'jenis': jenis,
    }
    
    return render(request, 'Majelis/struktur_list.html', context)


@login_required
def struktur_create(request):
    """Create new Struktur Jabatan"""
    if request.method == 'POST':
        try:
            struktur = StrukturJabatan.objects.create(
                nama_jabatan=request.POST.get('nama_jabatan'),
                jenis=request.POST.get('jenis'),
                deskripsi=request.POST.get('deskripsi', ''),
                urutan=int(request.POST.get('urutan', 0)),
                is_active='is_active' in request.POST,
            )
            messages.success(request, f'Struktur "{struktur.nama_jabatan}" berhasil ditambahkan!')
            return redirect('struktur_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'Majelis/struktur_form.html', {'action': 'create'})


@login_required
def struktur_edit(request, pk):
    """Edit Struktur Jabatan"""
    struktur = get_object_or_404(StrukturJabatan, pk=pk)
    
    if request.method == 'POST':
        try:
            struktur.nama_jabatan = request.POST.get('nama_jabatan')
            struktur.jenis = request.POST.get('jenis')
            struktur.deskripsi = request.POST.get('deskripsi', '')
            struktur.urutan = int(request.POST.get('urutan', 0))
            struktur.is_active = 'is_active' in request.POST
            struktur.save()
            
            messages.success(request, f'Struktur "{struktur.nama_jabatan}" berhasil diperbarui!')
            return redirect('struktur_list')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'Majelis/struktur_form.html', {'action': 'edit', 'struktur': struktur})


@login_required
def struktur_delete(request, pk):
    """Delete Struktur Jabatan"""
    if request.method == 'POST':
        struktur = get_object_or_404(StrukturJabatan, pk=pk)
        nama = struktur.nama_jabatan
        struktur.delete()
        messages.success(request, f'Struktur "{nama}" berhasil dihapus!')
    return redirect('struktur_list')


@login_required
def struktur_detail(request, pk):
    """Detail Struktur Jabatan dengan Anggota"""
    struktur = get_object_or_404(StrukturJabatan, pk=pk)
    anggota_list = AnggotaStruktur.objects.filter(
        jabatan=struktur,
        is_active=True
    ).select_related('jemaat').order_by('jabatan_khusus', 'jemaat__nama_lengkap')
    
    context = {
        'struktur': struktur,
        'anggota_list': anggota_list,
    }
    
    return render(request, 'Majelis/struktur_detail.html', context)


# Anggota Struktur Views

@login_required
def anggota_create(request, jabatan_pk):
    """Add Anggota to Struktur"""
    jabatan = get_object_or_404(StrukturJabatan, pk=jabatan_pk)
    
    if request.method == 'POST':
        try:
            jemaat_pk = request.POST.get('jemaat')
            if not jemaat_pk:
                messages.error(request, 'Pilih jemaat terlebih dahulu!')
                return redirect('struktur_detail', pk=jabatan.pk)
            
            jemaat = get_object_or_404(Jemaat, pk=jemaat_pk)

            # Check if already exists
            existing = AnggotaStruktur.objects.filter(
                jabatan=jabatan,
                jemaat=jemaat,
                jabatan_khusus=request.POST.get('jabatan_khusus', '')
            ).first()

            if existing:
                messages.error(request, 'Anggota ini sudah ada di struktur ini!')
            else:
                # Convert date strings to date objects
                tanggal_mulai_str = request.POST.get('tanggal_mulai')
                tanggal_selesai_str = request.POST.get('tanggal_selesai')
                tanggal_sk_str = request.POST.get('tanggal_sk')
                
                tanggal_mulai = datetime.strptime(tanggal_mulai_str, '%Y-%m-%d').date() if tanggal_mulai_str else timezone.now().date()
                tanggal_selesai = datetime.strptime(tanggal_selesai_str, '%Y-%m-%d').date() if tanggal_selesai_str else None
                tanggal_sk = datetime.strptime(tanggal_sk_str, '%Y-%m-%d').date() if tanggal_sk_str else None
                
                anggota = AnggotaStruktur.objects.create(
                    jabatan=jabatan,
                    jemaat=jemaat,
                    jabatan_khusus=request.POST.get('jabatan_khusus', ''),
                    periode=request.POST.get('periode', ''),
                    tanggal_mulai=tanggal_mulai,
                    tanggal_selesai=tanggal_selesai,
                    no_sk=request.POST.get('no_sk', ''),
                    tanggal_sk=tanggal_sk,
                    catatan=request.POST.get('catatan', ''),
                )

                # Handle file uploads
                if request.FILES.get('foto_profil'):
                    anggota.foto_profil = request.FILES.get('foto_profil')
                if request.FILES.get('file_sk'):
                    anggota.file_sk = request.FILES.get('file_sk')

                anggota.save()
                messages.success(request, f'{jemaat.nama_lengkap} berhasil ditambahkan ke {jabatan.nama_jabatan}!')

            return redirect('struktur_detail', pk=jabatan.pk)
        except Exception as e:
            import traceback
            error_detail = f'Error: {str(e)}\n{traceback.format_exc()}'
            print(f"\n=== ANGGOTA CREATE ERROR ===")
            print(error_detail)
            print(f"=== END ERROR ===\n")
            messages.error(request, f'Error: {str(e)}')
            return redirect('struktur_detail', pk=jabatan.pk)
    
    # Get jemaat list for dropdown
    jemaat_list = Jemaat.objects.filter(status='aktif').order_by('nama_lengkap')
    
    context = {
        'jabatan': jabatan,
        'jemaat_list': jemaat_list,
        'action': 'create',
        'anggota': None,  # Add None for create mode
    }
    
    return render(request, 'Majelis/anggota_form.html', context)


@login_required
def anggota_edit(request, pk):
    """Edit Anggota Struktur"""
    anggota = get_object_or_404(AnggotaStruktur, pk=pk)
    
    if request.method == 'POST':
        try:
            anggota.jabatan_khusus = request.POST.get('jabatan_khusus', '')
            anggota.periode = request.POST.get('periode', '')
            
            # Convert date strings to date objects
            tanggal_mulai_str = request.POST.get('tanggal_mulai')
            tanggal_selesai_str = request.POST.get('tanggal_selesai')
            tanggal_sk_str = request.POST.get('tanggal_sk')
            
            if tanggal_mulai_str:
                anggota.tanggal_mulai = datetime.strptime(tanggal_mulai_str, '%Y-%m-%d').date()
            else:
                anggota.tanggal_mulai = timezone.now().date()
            
            if tanggal_selesai_str:
                anggota.tanggal_selesai = datetime.strptime(tanggal_selesai_str, '%Y-%m-%d').date()
            else:
                anggota.tanggal_selesai = None
            
            if tanggal_sk_str:
                anggota.tanggal_sk = datetime.strptime(tanggal_sk_str, '%Y-%m-%d').date()
            else:
                anggota.tanggal_sk = None
            
            anggota.no_sk = request.POST.get('no_sk', '')
            anggota.catatan = request.POST.get('catatan', '')
            anggota.is_active = 'is_active' in request.POST

            # Handle file uploads
            if request.FILES.get('foto_profil'):
                anggota.foto_profil = request.FILES.get('foto_profil')
            if request.FILES.get('file_sk'):
                anggota.file_sk = request.FILES.get('file_sk')

            anggota.save()

            messages.success(request, f'Data anggota berhasil diperbarui!')
            return redirect('struktur_detail', pk=anggota.jabatan.pk)
        except Exception as e:
            import traceback
            error_detail = f'Error: {str(e)}\n{traceback.format_exc()}'
            print(f"\n=== ANGGOTA EDIT ERROR ===")
            print(error_detail)
            print(f"=== END ERROR ===\n")
            messages.error(request, f'Error: {str(e)}')
            return redirect('struktur_detail', pk=anggota.jabatan.pk)
    
    return render(request, 'Majelis/anggota_form.html', {
        'action': 'edit', 
        'anggota': anggota,
        'jabatan': anggota.jabatan,  # Add jabatan for the cancel button
    })


@login_required
def anggota_delete(request, pk):
    """Delete Anggota from Struktur"""
    if request.method == 'POST':
        anggota = get_object_or_404(AnggotaStruktur, pk=pk)
        jabatan_pk = anggota.jabatan.pk
        anggota.delete()
        messages.success(request, 'Anggota berhasil dihapus dari struktur!')
        return redirect('struktur_detail', pk=jabatan_pk)
    
    return redirect('struktur_list')


@login_required
def anggota_nonaktif(request, pk):
    """Set Anggota as non-aktif (soft delete)"""
    if request.method == 'POST':
        anggota = get_object_or_404(AnggotaStruktur, pk=pk)
        jabatan_pk = anggota.jabatan.pk
        anggota.is_active = False
        anggota.tanggal_selesai = timezone.now().date()
        anggota.save()
        messages.success(request, 'Anggota berhasil dinonaktifkan!')
        return redirect('struktur_detail', pk=jabatan_pk)

    return redirect('struktur_list')


@login_required
def export_jabatan_pdf(request, pk):
    """Export Struktur Jabatan members to PDF"""
    from django.conf import settings
    from core.models import Pengaturan
    
    struktur = get_object_or_404(StrukturJabatan, pk=pk)
    anggota_list = AnggotaStruktur.objects.filter(
        jabatan=struktur
    ).select_related('jemaat').order_by('jabatan_khusus', 'jemaat__nama_lengkap')
    
    # Get church settings
    pengaturan = Pengaturan.objects.filter(utama=True).first()
    
    context = {
        'struktur': struktur,
        'anggota_list': anggota_list,
        'title': f'Daftar Anggota - {struktur.nama_jabatan}',
        'church_name': settings.CHURCH_NAME,
        'pengaturan': pengaturan,
    }
    
    return render(request, 'Majelis/struktur_pdf.html', context)
