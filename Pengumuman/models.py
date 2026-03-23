from django.db import models
from django.utils import timezone


class KategoriPengumuman(models.Model):
    """Model for Announcement Categories"""
    
    nama = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    deskripsi = models.TextField(blank=True)
    warna = models.CharField(max_length=20, default='primary')  # Untuk warna badge
    
    class Meta:
        verbose_name = 'Kategori Pengumuman'
        verbose_name_plural = 'Kategori Pengumuman'
    
    def __str__(self):
        return self.nama


class Pengumuman(models.Model):
    """Model for Announcements (Pengumuman)"""
    
    JENIS_CHOICES = [
        ('jadwal_ibadah', 'Jadwal Ibadah'),
        ('event', 'Event'),
        ('pengumuman_gereja', 'Pengumuman Gereja'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Dipublish'),
        ('archived', 'Diarsipkan'),
    ]
    
    judul = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    jenis = models.CharField(max_length=20, choices=JENIS_CHOICES)
    kategori = models.ForeignKey(KategoriPengumuman, on_delete=models.SET_NULL, null=True, blank=True, related_name='pengumumans')
    deskripsi = models.TextField()
    tanggal_mulai = models.DateTimeField()
    tanggal_selesai = models.DateTimeField(blank=True, null=True)
    lokasi = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    is_featured = models.BooleanField(default=False)
    
    # File attachments
    file_lampiran = models.FileField(upload_to='pengumuman/lampiran/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-tanggal_mulai']
        verbose_name = 'Pengumuman'
        verbose_name_plural = 'Pengumuman'
    
    def __str__(self):
        return self.judul


class Event(models.Model):
    """Model for Church Events"""
    
    PRIORITAS_CHOICES = [
        ('tinggi', 'Tinggi'),
        ('normal', 'Normal'),
        ('rendah', 'Rendah'),
    ]
    
    STATUS_CHOICES = [
        ('akan_datang', 'Akan Datang'),
        ('sedang_berlangsung', 'Sedang Berlangsung'),
        ('selesai', 'Selesai'),
    ]
    
    nama_acara = models.CharField(max_length=200)
    tanggal_acara = models.DateField()
    waktu_mulai = models.TimeField()
    lokasi = models.CharField(max_length=200)
    deskripsi = models.TextField(blank=True)
    prioritas = models.CharField(max_length=20, choices=PRIORITAS_CHOICES, default='normal')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='akan_datang')
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-tanggal_acara', 'waktu_mulai']
        verbose_name = 'Event'
        verbose_name_plural = 'Event'
    
    def __str__(self):
        return self.nama_acara


class PengumumanGereja(models.Model):
    """Model for Church Announcements (Pengumuman Gereja)"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Dipublish'),
        ('archived', 'Diarsipkan'),
    ]
    
    PRIORITAS_CHOICES = [
        ('tinggi', 'Tinggi'),
        ('normal', 'Normal'),
        ('rendah', 'Rendah'),
    ]
    
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField()
    tanggal_mulai = models.DateTimeField()
    tanggal_selesai = models.DateTimeField(blank=True, null=True)
    prioritas = models.CharField(max_length=20, choices=PRIORITAS_CHOICES, default='normal')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    is_active = models.BooleanField(default=True)
    
    # File attachments
    file_lampiran = models.FileField(upload_to='pengumuman_gereja/lampiran/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-tanggal_mulai']
        verbose_name = 'Pengumuman Gereja'
        verbose_name_plural = 'Pengumuman Gereja'
    
    def __str__(self):
        return self.judul


class JadwalIbadah(models.Model):
    """Model for Worship Schedule"""
    
    JENIS_IBADAH_CHOICES = [
        ('rutin', 'Ibadah Rutin'),
        ('khusus', 'Ibadah Khusus'),
    ]
    
    HARI_CHOICES = [
        ('senin', 'Senin'),
        ('selasa', 'Selasa'),
        ('rabu', 'Rabu'),
        ('kamis', 'Kamis'),
        ('jumat', 'Jumat'),
        ('sabtu', 'Sabtu'),
        ('minggu', 'Minggu'),
    ]
    
    JENIS_KHUSUS_CHOICES = [
        ('syukuran', 'Ibadah Syukuran'),
        ('penghiburan', 'Ibadah Penghiburan (Meninggal)'),
        ('ultah', 'Ibadah Ultah'),
        ('pernikahan', 'Ibadah Pernikahan'),
        ('lainnya', 'Lainnya'),
    ]
    
    # Jenis Ibadah
    jenis_ibadah = models.CharField(max_length=10, choices=JENIS_IBADAH_CHOICES, default='rutin')
    
    # Fields for Ibadah Rutin
    nama_ibadah = models.CharField(max_length=100, blank=True)
    hari = models.CharField(max_length=10, choices=HARI_CHOICES, blank=True)
    jam_mulai = models.TimeField(blank=True, null=True)
    jam_selesai = models.TimeField(blank=True, null=True)
    pemimpin = models.CharField(max_length=200, blank=True)
    
    # Fields for Ibadah Khusus
    jenis_khusus = models.CharField(max_length=20, choices=JENIS_KHUSUS_CHOICES, blank=True)
    tanggal = models.DateField(blank=True, null=True)
    tanggal_jam = models.DateTimeField(blank=True, null=True)
    undang_oleh = models.CharField(max_length=200, blank=True)
    
    # Common fields
    lokasi = models.CharField(max_length=200, blank=True)
    deskripsi = models.TextField(blank=True)  # This will use CKEditor
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-tanggal_jam', 'hari', 'jam_mulai']
        verbose_name = 'Jadwal Ibadah'
        verbose_name_plural = 'Jadwal Ibadah'
    
    def __str__(self):
        if self.jenis_ibadah == 'rutin':
            return f"{self.nama_ibadah} - {self.get_hari_display()}"
        else:
            return f"{self.get_jenis_khusus_display()} - {self.tanggal_jam}"
