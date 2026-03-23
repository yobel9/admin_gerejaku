from .models import Pengaturan
from django.contrib.auth.models import User

def pengaturan_processor(request):
    """Context processor to make church settings and user info available in all templates"""
    pengaturan = Pengaturan.objects.filter(utama=True).first()
    
    # Get user role
    user_role = None
    if request.user.is_authenticated:
        try:
            user_role = request.user.profile.role
        except:
            # If user doesn't have profile, check if they're superuser
            if request.user.is_superuser:
                user_role = 'admin'
    
    return {
        'pengaturan': pengaturan,
        'user_role': user_role,
    }
