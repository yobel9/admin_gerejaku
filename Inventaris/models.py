from django.db import models
from django.utils import timezone


class KategoriInventaris(models.Model):
    """Model for Inventory Categories"""
    
    nama = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    catatan = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Kategori Inventaris'
        verbose_name_plural = 'Kategori Inventaris'
    
    def __str__(self):
        return self.nama


class Inventaris(models.Model):
    """Model for Church Inventory"""
    
    KONDISI_CHOICES = [
        ('baik', 'Baik'),
        ('rusak_ringan', 'Rusak Ringan'),
        ('rusak', 'Rusak'),
    ]
    
    nama_barang = models.CharField(max_length=200)
    kategori = models.ForeignKey(KategoriInventaris, on_delete=models.SET_NULL, null=True, blank=True, related_name='inventariss')
    jumlah = models.PositiveIntegerField(default=1)
    satuan = models.CharField(max_length=20, default='unit')
    kondisi = models.CharField(max_length=20, choices=KONDISI_CHOICES, default='baik')
    tanggal_perolehan = models.DateField(null=True, blank=True)
    nilai = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    catatan = models.TextField(blank=True)
    foto = models.ImageField(upload_to='inventaris/foto/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['nama_barang']
        verbose_name = 'Inventaris'
        verbose_name_plural = 'Inventaris'
    
    def __str__(self):
        return self.nama_barang


class PeminjamanInventaris(models.Model):
    """Model for Inventory Loans"""
    
    inventaris = models.ForeignKey(Inventaris, on_delete=models.CASCADE, related_name='peminjamans')
    peminjam = models.CharField(max_length=200)
    tanggal_pinjam = models.DateTimeField(default=timezone.now)
    tanggal_kembali_rencana = models.DateField()
    tanggal_kembali_aktual = models.DateField(blank=True, null=True)
    jumlah = models.PositiveIntegerField(default=1)
    tujuan = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[
        ('dipinjam', 'Dipinjam'),
        ('dikembalikan', 'Dikembalikan'),
        ('terlambat', 'Terlambat'),
    ], default='dipinjam')
    catatan = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-tanggal_pinjam']
        verbose_name = 'Peminjaman Inventaris'
        verbose_name_plural = 'Peminjaman Inventaris'
    
    def __str__(self):
        return f"{self.inventaris.nama_barang} - {self.peminjam}"
