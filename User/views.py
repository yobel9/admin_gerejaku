from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm

from .models import Profile, UserActivity


@login_required
def user_management(request):
    """List all Users"""
    search = request.GET.get('search')
    
    queryset = User.objects.all().select_related('profile')
    
    if search:
        queryset = queryset.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )
    
    paginator = Paginator(queryset, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
    }
    
    return render(request, 'User/user_list.html', context)


@login_required
def user_create(request):
    """Create new User"""
    if request.method == 'POST':
        try:
            user = User.objects.create_user(
                username=request.POST.get('username'),
                password=request.POST.get('password'),
                email=request.POST.get('email'),
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name'),
            )
            
            # Create profile
            profile = Profile.objects.create(
                user=user,
                role=request.POST.get('role'),
                nip=request.POST.get('nip'),
                telepon=request.POST.get('telepon'),
                alamat=request.POST.get('alamat'),
            )
            
            # Handle foto upload
            if request.FILES.get('foto'):
                profile.foto = request.FILES.get('foto')
                profile.save()
            
            messages.success(request, f'User "{user.username}" berhasil ditambahkan!')
            return redirect('user_management')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'User/user_form.html', {'action': 'create'})


@login_required
def user_edit(request, pk):
    """Edit User"""
    user = get_object_or_404(User, pk=pk)
    profile, created = Profile.objects.get_or_create(user=user)
    
    if request.method == 'POST':
        try:
            user.username = request.POST.get('username')
            user.email = request.POST.get('email')
            user.first_name = request.POST.get('first_name')
            user.last_name = request.POST.get('last_name')
            
            if request.POST.get('password'):
                user.set_password(request.POST.get('password'))
            
            user.save()
            
            profile.role = request.POST.get('role')
            profile.nip = request.POST.get('nip')
            profile.telepon = request.POST.get('telepon')
            profile.alamat = request.POST.get('alamat')
            
            # Handle foto upload
            if request.FILES.get('foto'):
                profile.foto = request.FILES.get('foto')
            
            profile.save()
            
            update_session_auth_hash(request, user)
            
            messages.success(request, f'User "{user.username}" berhasil diperbarui!')
            return redirect('user_management')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    context = {
        'user': user,
        'profile': profile,
        'action': 'edit',
    }
    return render(request, 'User/user_form.html', context)


@login_required
def user_delete(request, pk):
    """Delete User"""
    if request.method == 'POST':
        user = get_object_or_404(User, pk=pk)
        username = user.username
        
        if user == request.user:
            messages.error(request, 'Anda tidak dapat menghapus akun sendiri!')
            return redirect('user_management')
        
        user.delete()
        messages.success(request, f'User "{username}" berhasil dihapus!')
    
    return redirect('user_management')


@login_required
def user_profile(request):
    """View and edit current user profile"""
    user = request.user
    profile, created = Profile.objects.get_or_create(user=user)
    
    if request.method == 'POST':
        try:
            user.first_name = request.POST.get('first_name')
            user.last_name = request.POST.get('last_name')
            user.email = request.POST.get('email')
            user.save()
            
            profile.telepon = request.POST.get('telepon')
            profile.alamat = request.POST.get('alamat')
            
            if request.FILES.get('foto'):
                profile.foto = request.FILES.get('foto')
            
            profile.save()
            
            messages.success(request, 'Profile berhasil diperbarui!')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    context = {
        'user': user,
        'profile': profile,
    }
    return render(request, 'User/profile.html', context)


@login_required
def change_password(request):
    """Change password"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password berhasil diperbarui!')
            return redirect('user_profile')
        else:
            messages.error(request, 'Error: ' + str(form.errors))
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'User/change_password.html', {'form': form})


@login_required
def user_activities(request):
    """View user activities"""
    activities = UserActivity.objects.all()[:50]
    return render(request, 'User/activities.html', {'activities': activities})
