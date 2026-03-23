from django.contrib import admin
from .models import Pengaturan

@admin.register(Pengaturan)
class PengaturanAdmin(admin.ModelAdmin):
    list_display = ('nama_gereja', 'email', 'telepon', 'utama')
    list_editable = ('utama',)
    search_fields = ('nama_gereja',)
