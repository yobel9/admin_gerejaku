from django.db import models
from django.utils import timezone


class Jemaat(models.Model):
    """Model for Church Members (Jemaat)"""
    
    KOMISI_CHOICES = [
        ('semua', 'Semua'),
        ('sekolah_minggu', 'Sekolah Minggu'),
        ('pemuda_remaja', 'Pemuda Remaja'),
        ('wanita', 'Wanita'),
        ('pria', 'Pria'),
    ]
    
    JENIS_KELAMIN_CHOICES = [
        ('L', 'Laki-laki'),
        ('P', 'Perempuan'),
    ]
    
    STATUS_BAPTIS_CHOICES = [
        ('sudah', 'Sudah'),
        ('belum', 'Belum'),
    ]
    
    STATUS_CHOICES = [
        ('aktif', 'Aktif'),
        ('nonaktif', 'Nonaktif'),
        ('meninggal', 'Meninggal'),
        ('pindah', 'Pindah'),
    ]
    
    # Personal Information
    nama_lengkap = models.CharField(max_length=200)
    jenis_kelamin = models.CharField(max_length=1, choices=JENIS_KELAMIN_CHOICES)
    tanggal_lahir = models.DateField()
    tempat_lahir = models.CharField(max_length=100)
    nik = models.CharField(max_length=16, unique=True, blank=True, null=True)
    
    # Church Information
    status_baptis = models.CharField(max_length=10, choices=STATUS_BAPTIS_CHOICES, default='belum')
    komisi = models.CharField(max_length=20, choices=KOMISI_CHOICES, default='semua')
    
    # Contact Information
    telepon = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    alamat = models.TextField()
    kota = models.CharField(max_length=100, blank=True)
    kode_pos = models.CharField(max_length=10, blank=True)
    
    # Registration
    tanggal_bergabung = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='aktif')
    
    # Additional Information
    catatan = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['nama_lengkap']
        verbose_name = 'Jemaat'
        verbose_name_plural = 'Jemaat'
    
    def __str__(self):
        return self.nama_lengkap
