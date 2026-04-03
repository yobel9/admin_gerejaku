from django.contrib import admin
from .models import StrukturJabatan, AnggotaStruktur


@admin.register(StrukturJabatan)
class StrukturJabatanAdmin(admin.ModelAdmin):
    list_display = ['nama_jabatan', 'jenis', 'urutan', 'is_active', 'created_at']
    list_filter = ['jenis', 'is_active']
    search_fields = ['nama_jabatan', 'deskripsi']
    ordering = ['urutan', 'nama_jabatan']


@admin.register(AnggotaStruktur)
class AnggotaStrukturAdmin(admin.ModelAdmin):
    list_display = ['jemaat', 'jabatan', 'jabatan_khusus', 'is_active', 'tanggal_mulai']
    list_filter = ['jabatan', 'is_active', 'tanggal_mulai']
    search_fields = ['jemaat__nama_lengkap', 'jabatan_khusus']
    ordering = ['jabatan__urutan', 'jemaat__nama_lengkap']
