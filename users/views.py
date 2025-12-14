from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta
from sweets.models import Sweet, Purchase
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm, PasswordChangeForm

@login_required
def profile_view(request):
    """Main profile view with tabs"""
    user = request.user
    profile_form = UserProfileForm(instance=user)
    password_form = PasswordChangeForm()
    
    # Get user statistics
    today = timezone.now()
    last_month = today - timedelta(days=30)
    
    # Purchase statistics
    total_purchases = Purchase.objects.filter(user=user).count()
    total_spent = Purchase.objects.filter(user=user).aggregate(Sum('total_price'))['total_price__sum'] or 0
    monthly_purchases = Purchase.objects.filter(
        user=user, 
        purchased_at__gte=last_month
    ).count()
    
    # Recent purchases
    recent_purchases = Purchase.objects.filter(user=user).order_by('-purchased_at')[:5]
    
    # Favorite category
    favorite_category = Purchase.objects.filter(user=user).values(
        'sweet__category'
    ).annotate(
        count=Count('id')
    ).order_by('-count').first()
    
    context = {
        'user': user,
        'profile_form': profile_form,
        'password_form': password_form,
        'total_purchases': total_purchases,
        'total_spent': total_spent,
        'monthly_purchases': monthly_purchases,
        'recent_purchases': recent_purchases,
        'favorite_category': favorite_category,
        'active_tab': 'profile'
    }
    
    return render(request, 'users/profile.html', context)

@login_required
def profile_update_view(request):
    """Update profile information"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'users/profile_edit.html', {'form': form})

@login_required
def password_change_view(request):
    """Change password"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.POST)
        if form.is_valid():
            current_password = form.cleaned_data['current_password']
            new_password = form.cleaned_data['new_password']
            
            # Verify current password
            user = authenticate(username=request.user.username, password=current_password)
            if user is not None:
                user.set_password(new_password)
                user.save()
                update_session_auth_hash(request, user)  # Keep user logged in
                messages.success(request, 'Password changed successfully!')
                return redirect('profile')
            else:
                messages.error(request, 'Current password is incorrect.')
        else:
            messages.error(request, 'Please correct the errors below.')
    
    return redirect('profile')

@login_required
def purchase_history_view(request):
    """View purchase history"""
    purchases = Purchase.objects.filter(user=request.user).order_by('-purchased_at')
    
    # Pagination
    paginator = Paginator(purchases, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    total_items = purchases.aggregate(Sum('quantity'))['quantity__sum'] or 0
    total_amount = purchases.aggregate(Sum('total_price'))['total_price__sum'] or 0
    
    context = {
        'purchases': page_obj,
        'total_items': total_items,
        'total_amount': total_amount,
        'active_tab': 'purchases'
    }
    return render(request, 'users/purchase_history.html', context)

@login_required
def account_settings_view(request):
    """Account settings and preferences"""
    user = request.user
    
    if request.method == 'POST':
        # Handle newsletter subscription
        newsletter = request.POST.get('newsletter') == 'on'
        user.profile.newsletter_subscription = newsletter  # You might need to create a Profile model
        user.save()
        messages.success(request, 'Settings updated successfully!')
        return redirect('account_settings')
    
    context = {
        'user': user,
        'active_tab': 'settings'
    }
    return render(request, 'users/account_settings.html', context)


from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages

# Simple views to get you started
def home_view(request):
    return render(request, 'home.html')

def register_view(request):
    from .forms import UserRegistrationForm
    
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    from .forms import UserLoginForm
    
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, 'Login successful!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid email or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'users/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')

@login_required
def dashboard_view(request):
    user = request.user
    today = timezone.now()
    last_30_days = today - timedelta(days=30)
    last_7_days = today - timedelta(days=7)
    
    # Get user statistics
    is_admin = user.is_superuser or user.is_admin
    
    # USER STATISTICS (for regular users)
    user_stats = {
        'total_purchases': Purchase.objects.filter(user=user).count(),
        'total_spent': Purchase.objects.filter(user=user).aggregate(
            total=Sum('total_price')
        )['total'] or 0,
        'monthly_purchases': Purchase.objects.filter(
            user=user, 
            purchased_at__gte=last_30_days
        ).count(),
        'monthly_spent': Purchase.objects.filter(
            user=user, 
            purchased_at__gte=last_30_days
        ).aggregate(total=Sum('total_price'))['total'] or 0,
        'recent_purchases': Purchase.objects.filter(
            user=user
        ).order_by('-purchased_at')[:5],
        'favorite_category': Purchase.objects.filter(
            user=user
        ).values('sweet__category').annotate(
            count=Count('id')
        ).order_by('-count').first(),
        'loyalty_points': user.loyalty_points,
    }
    
    # ADMIN STATISTICS (only for admin users)
    admin_stats = {}
    if is_admin:
        # Sales statistics
        admin_stats.update({
            'total_sweets': Sweet.objects.count(),
            'low_stock_sweets': Sweet.objects.filter(quantity__lt=10, quantity__gt=0).count(),
            'out_of_stock_sweets': Sweet.objects.filter(quantity=0).count(),
            'total_sales': Purchase.objects.aggregate(total=Sum('total_price'))['total'] or 0,
            'total_sales_count': Purchase.objects.count(),
            'monthly_sales': Purchase.objects.filter(
                purchased_at__gte=last_30_days
            ).aggregate(total=Sum('total_price'))['total'] or 0,
            'monthly_sales_count': Purchase.objects.filter(
                purchased_at__gte=last_30_days
            ).count(),
            'weekly_sales': Purchase.objects.filter(
                purchased_at__gte=last_7_days
            ).aggregate(total=Sum('total_price'))['total'] or 0,
            'top_selling_sweets': Purchase.objects.values(
                'sweet__name', 'sweet__category'
            ).annotate(
                total_quantity=Sum('quantity'),
                total_revenue=Sum('total_price')
            ).order_by('-total_quantity')[:5],
            'recent_restocks': Restock.objects.all().order_by('-restocked_at')[:5],
            'recent_purchases_admin': Purchase.objects.all().order_by('-purchased_at')[:5],
            'category_stats': Sweet.objects.values('category').annotate(
                count=Count('id'),
                total_quantity=Sum('quantity'),
                avg_price=ExpressionWrapper(
                    Avg(F('price')),
                    output_field=FloatField()
                )
            ),
            'user_stats': User.objects.annotate(
                purchase_count=Count('purchase'),
                total_spent=Sum('purchase__total_price')
            ).order_by('-total_spent')[:5],
        })
        
        # Sales chart data (last 12 months)
        sales_by_month = Purchase.objects.annotate(
            month=TruncMonth('purchased_at')
        ).values('month').annotate(
            total=Sum('total_price'),
            count=Count('id')
        ).order_by('month')[:12]
        
        admin_stats['sales_by_month'] = sales_by_month
        
        # Weekly sales data
        sales_by_week = Purchase.objects.filter(
            purchased_at__gte=today - timedelta(days=90)
        ).annotate(
            week=TruncWeek('purchased_at')
        ).values('week').annotate(
            total=Sum('total_price')
        ).order_by('week')
        
        admin_stats['sales_by_week'] = sales_by_week
    
    # Sweet statistics for everyone
    sweet_stats = {
        'available_sweets': Sweet.objects.filter(quantity__gt=0).count(),
        'featured_sweets': Sweet.objects.filter(quantity__gt=0).order_by('?')[:3],
        'new_arrivals': Sweet.objects.order_by('-created_at')[:3],
        'popular_sweets': Purchase.objects.values(
            'sweet__name', 'sweet__id', 'sweet__price'
        ).annotate(
            times_purchased=Count('id')
        ).order_by('-times_purchased')[:3],
    }
    
    context = {
        'user': user,
        'is_admin': is_admin,
        'user_stats': user_stats,
        'admin_stats': admin_stats,
        'sweet_stats': sweet_stats,
        'today': today,
    }
    
    return render(request, 'users/dashboard.html', context)

@login_required
def profile_view(request):
    from .forms import UserProfileForm, PasswordChangeForm
    
    user = request.user
    profile_form = UserProfileForm(instance=user)
    password_form = PasswordChangeForm()
    
    context = {
        'user': user,
        'profile_form': profile_form,
        'password_form': password_form,
        'active_tab': 'profile'
    }
    
    return render(request, 'users/profile.html', context)