from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from .models import CustomUser, Address
import json

# Authentication Views
def register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            first_name = data.get('first_name', '')
            last_name = data.get('last_name', '')
            
            if CustomUser.objects.filter(username=username).exists():
                return JsonResponse({'error': 'Username already exists'}, status=400)
            if CustomUser.objects.filter(email=email).exists():
                return JsonResponse({'error': 'Email already exists'}, status=400)
            
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role='customer'
            )
            
            return JsonResponse({'success': True, 'message': 'Account created successfully'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return render(request, 'auth/register.html')


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')
            password = data.get('password')
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                return JsonResponse({
                    'success': True,
                    'redirect': '/',
                    'message': 'Logged in successfully'
                })
            else:
                return JsonResponse({'error': 'Invalid username or password'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return render(request, 'auth/login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    return redirect('home')


# User Profile Views
@login_required(login_url='login')
def profile(request):
    """User profile view"""
    user = request.user
    addresses = user.addresses.all()
    
    context = {
        'user': user,
        'addresses': addresses,
    }
    
    return render(request, 'auth/profile.html', context)


@login_required(login_url='login')
def edit_profile(request):
    """Edit user profile"""
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.phone = request.POST.get('phone', user.phone)
        user.bio = request.POST.get('bio', user.bio)
        
        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']
        
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    return render(request, 'auth/edit_profile.html')


# Dashboard Views (Admin)
@login_required(login_url='login')
def admin_dashboard(request):
    """Admin dashboard"""
    if not (request.user.is_staff or request.user.role == 'admin'):
        return redirect('home')
    
    from products.models import Product
    from orders.models import Order
    
    context = {
        'total_products': Product.objects.count(),
        'total_orders': Order.objects.count(),
        'total_users': CustomUser.objects.filter(role='customer').count(),
        'pending_orders': Order.objects.filter(status='pending').count(),
        'recent_orders': Order.objects.all()[:5],
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)