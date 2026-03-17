from django.db import models
from django.utils import timezone


class KategoriKeuangan(models.Model):
    """Model for Financial Categories"""
    
    JENIS_CHOICES = [
        ('pemasukan', 'Pemasukan'),
        ('pengeluaran', 'Pengeluaran'),
    ]
    
    nama = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    jenis = models.CharField(max_length=20, choices=JENIS_CHOICES)
    deskripsi = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Kategori Keuangan'
        verbose_name_plural = 'Kategori Keuangan'
    
    def __str__(self):
        return f"{self.nama} ({self.get_jenis_display()})"


class LaporanKeuangan(models.Model):
    """Model for Financial Reports"""
    
    JENIS_CHOICES = [
        ('pemasukan', 'Pemasukan'),
        ('pengeluaran', 'Pengeluaran'),
    ]
    
    KATEGORI_CHOICES = [
        ('persepuluhan', 'Persepuluhan'),
        ('kolekte', 'Kolekte'),
        ('donasi', 'Donasi/Bantuan'),
        ('lainnya', 'Lainnya'),
    ]
    
    METODE_CHOICES = [
        ('tunai', 'Tunai'),
        ('transfer', 'Transfer Bank'),
        ('qris', 'QRIS'),
        ('lainnya', 'Lainnya'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]
    
    kode_transaksi = models.CharField(max_length=50, unique=True)
    tanggal = models.DateField(default=timezone.now)
    jenis = models.CharField(max_length=20, choices=JENIS_CHOICES)
    nama_pihak = models.CharField(max_length=200, blank=True, verbose_name='Nama/Pihak')
    jumlah = models.DecimalField(max_digits=15, decimal_places=2)
    kategori = models.CharField(max_length=20, choices=KATEGORI_CHOICES, verbose_name='Kategori')
    metode_pembayaran = models.CharField(max_length=20, choices=METODE_CHOICES, verbose_name='Metode Pembayaran')
    catatan = models.TextField(blank=True, verbose_name='Catatan')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    
    # Bukti transaksi
    file_bukti = models.FileField(upload_to='keuangan/bukti/', blank=True, null=True, verbose_name='Bukti Transaksi (Nota)')
    
    # User who recorded this
    recorded_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='keuangan_records')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-tanggal', '-created_at']
        verbose_name = 'Laporan Keuangan'
        verbose_name_plural = 'Laporan Keuangan'
    
    def __str__(self):
        return f"{self.kode_transaksi} - {self.jumlah}"


class Kas(models.Model):
    """Model for Cash/Bank Account"""
    
    nama = models.CharField(max_length=100)
    jenis = models.CharField(max_length=20, choices=[
        ('tunai', 'Tunai'),
        ('bank', 'Bank'),
    ])
    nama_bank = models.CharField(max_length=100, blank=True)
    nomor_rekening = models.CharField(max_length=50, blank=True)
    saldo_awal = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    saldo_sekarang = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    deskripsi = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Kas'
        verbose_name_plural = 'Kas'
    
    def __str__(self):
        return self.nama


class Anggaran(models.Model):
    """Model for Budget"""
    
    tahun = models.PositiveIntegerField()
    kategori = models.ForeignKey(KategoriKeuangan, on_delete=models.CASCADE, related_name='anggarans')
    jumlah_anggaran = models.DecimalField(max_digits=15, decimal_places=2)
    deskripsi = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-tahun']
        verbose_name = 'Anggaran'
        verbose_name_plural = 'Anggaran'
        unique_together = ['tahun', 'kategori']
    
    def __str__(self):
        return f"{self.tahun} - {self.kategori.nama}"
