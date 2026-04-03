from django.db import models
from django.utils import timezone


class StrukturJabatan(models.Model):
    """Model for Church Structure Positions (Jabatan dalam Majelis/Seksi)"""
    
    JENIS_CHOICES = [
        ('majelis', 'Majelis Gereja'),
        ('seksi', 'Seksi'),
        ('pelayanan', 'Pelayanan Khusus'),
    ]
    
    nama_jabatan = models.CharField(max_length=100)
    jenis = models.CharField(max_length=20, choices=JENIS_CHOICES, default='majelis')
    deskripsi = models.TextField(blank=True)
    urutan = models.IntegerField(default=0, help_text="Urutan tampilan (semakin kecil semakin atas)")
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['urutan', 'nama_jabatan']
        verbose_name = 'Struktur Jabatan'
        verbose_name_plural = 'Struktur Jabatan'
    
    def __str__(self):
        return f"{self.get_jenis_display()} - {self.nama_jabatan}"


class AnggotaStruktur(models.Model):
    """Model for Members of Church Structure (Anggota Majelis/Seksi)"""
    
    jabatan = models.ForeignKey(StrukturJabatan, on_delete=models.CASCADE, related_name='anggota')
    jemaat = models.ForeignKey('Jemaat.Jemaat', on_delete=models.CASCADE, related_name='struktur')
    
    # Jabatan spesifik dalam struktur (opsional)
    # Contoh: Dalam "Seksi Musik" ada "Ketua", "Sekretaris", dll
    jabatan_khusus = models.CharField(max_length=100, blank=True, help_text="Contoh: Ketua, Sekretaris, Koordinator")
    
    # Periode Jabatan
    periode = models.CharField(max_length=20, blank=True, help_text="Contoh: 2024-2027")
    
    # Foto Profil (bisa upload foto baru atau gunakan dari jemaat)
    foto_profil = models.ImageField(upload_to='majelis/foto/', blank=True, null=True, help_text="Upload foto profil (opsional)")
    
    # SK Majelis
    no_sk = models.CharField(max_length=100, blank=True, help_text="Nomor SK Majelis")
    tanggal_sk = models.DateField(null=True, blank=True, help_text="Tanggal SK")
    file_sk = models.FileField(upload_to='majelis/sk/', blank=True, null=True, help_text="Upload file SK (PDF)")
    
    tanggal_mulai = models.DateField(default=timezone.now)
    tanggal_selesai = models.DateField(null=True, blank=True, help_text="Kosongkan jika masih aktif")
    
    catatan = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['jabatan__urutan', 'jabatan_khusus', 'jemaat__nama_lengkap']
        verbose_name = 'Anggota Struktur'
        verbose_name_plural = 'Anggota Struktur'
        unique_together = ['jabatan', 'jemaat', 'jabatan_khusus']
    
    def __str__(self):
        jabatan_str = f" - {self.jabatan_khusus}" if self.jabatan_khusus else ""
        return f"{self.jemaat.nama_lengkap} - {self.jabatan}{jabatan_str}"
    
    def save(self, *args, **kwargs):
        # Auto-set is_active based on tanggal_selesai
        if self.tanggal_selesai and self.tanggal_selesai < timezone.now().date():
            self.is_active = False
        super().save(*args, **kwargs)
