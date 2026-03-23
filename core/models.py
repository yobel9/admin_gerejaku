from django.db import models
from django.utils import timezone


class Pengaturan(models.Model):
    """Model for Church Settings"""
    
    nama_gereja = models.CharField(max_length=200, default='Gereja')
    alamat = models.TextField(blank=True)
    telepon = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to='pengaturan/logo/', blank=True, null=True)
    favicon = models.ImageField(upload_to='pengaturan/favicon/', blank=True, null=True)
    
    # Social Media
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    
    # Settings
    utama = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Pengaturan'
        verbose_name_plural = 'Pengaturan'
    
    def __str__(self):
        return self.nama_gereja
    
    def save(self, *args, **kwargs):
        if self.utama:
            # Set other settings to not utama
            Pengaturan.objects.filter(utama=True).exclude(pk=self.pk).update(utama=False)
        super().save(*args, **kwargs)
