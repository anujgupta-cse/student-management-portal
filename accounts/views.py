from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm
from .models import User

# Home Page
def home(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    return render(request, 'accounts/home.html')


# Registration View
def register(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created successfully for {username}!')
            login(request, user)
            return redirect('accounts:dashboard')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


# Login View
def user_login(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name}!')
                return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Invalid username or password!')
    else:
        form = UserLoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


# Logout View
@login_required
def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully!')
    return redirect('accounts:login')


# Dashboard View
@login_required
def dashboard(request):
    user = request.user
    context = {
        'user': user,
        'total_users': User.objects.count(),
    }
    
    # Role-based dashboard templates
    if user.user_type == 'admin':
        return render(request, 'accounts/admin_dashboard.html', context)
    elif user.user_type == 'teacher':
        return render(request, 'accounts/teacher_dashboard.html', context)
    elif user.user_type == 'student':
        return render(request, 'accounts/student_dashboard.html', context)
    elif user.user_type == 'parent':
        return render(request, 'accounts/parent_dashboard.html', context)
    else:
        return render(request, 'accounts/dashboard.html', context)


# Profile View
@login_required
def profile(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'accounts/profile.html', {'form': form})