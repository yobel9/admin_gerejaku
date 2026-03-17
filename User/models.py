from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Profile(models.Model):
    """Extended User Profile"""
    
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('bendahara', 'Bendahara'),
        ('sekretaris', 'Sekretaris'),
        ('pengurus', 'Pengurus'),
        ('user', 'User Biasa'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    nip = models.CharField(max_length=20, blank=True)
    telepon = models.CharField(max_length=15, blank=True)
    alamat = models.TextField(blank=True)
    foto = models.ImageField(upload_to='user/foto/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'
    
    def __str__(self):
        return self.user.username


class UserActivity(models.Model):
    """Model for tracking user activities"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'User Activity'
        verbose_name_plural = 'User Activities'
    
    def __str__(self):
        return f"{self.user.username} - {self.activity}"
