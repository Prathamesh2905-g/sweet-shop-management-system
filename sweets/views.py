from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Sweet, Purchase, Restock
from .forms import SweetForm, PurchaseForm, RestockForm, SweetSearchForm

def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.is_admin)

def sweet_list_view(request):
    form = SweetSearchForm(request.GET or None)
    sweets = Sweet.objects.all()
    
    if form.is_valid():
        search = form.cleaned_data.get('search')
        category = form.cleaned_data.get('category')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')
        in_stock = form.cleaned_data.get('in_stock')
        
        if search:
            sweets = sweets.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )
        
        if category:
            sweets = sweets.filter(category=category)
        
        if min_price:
            sweets = sweets.filter(price__gte=min_price)
        
        if max_price:
            sweets = sweets.filter(price__lte=max_price)
        
        if in_stock:
            sweets = sweets.filter(quantity__gt=0)
    
    # Pagination
    paginator = Paginator(sweets, 9)  # 9 sweets per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'sweets': page_obj,
        'form': form,
        'categories': Sweet.CATEGORIES,
    }
    return render(request, 'sweets/sweet_list.html', context)

@login_required
def sweet_detail_view(request, pk):
    sweet = get_object_or_404(Sweet, pk=pk)
    purchase_form = PurchaseForm()
    
    context = {
        'sweet': sweet,
        'purchase_form': purchase_form,
    }
    return render(request, 'sweets/sweet_detail.html', context)

@user_passes_test(is_admin)
def sweet_create_view(request):
    if request.method == 'POST':
        form = SweetForm(request.POST, request.FILES)
        if form.is_valid():
            sweet = form.save()
            messages.success(request, f'Sweet "{sweet.name}" created successfully!')
            return redirect('sweet_detail', pk=sweet.pk)
    else:
        form = SweetForm()
    
    context = {'form': form}
    return render(request, 'sweets/sweet_form.html', context)

@user_passes_test(is_admin)
def sweet_update_view(request, pk):
    sweet = get_object_or_404(Sweet, pk=pk)
    
    if request.method == 'POST':
        form = SweetForm(request.POST, request.FILES, instance=sweet)
        if form.is_valid():
            sweet = form.save()
            messages.success(request, f'Sweet "{sweet.name}" updated successfully!')
            return redirect('sweet_detail', pk=sweet.pk)
    else:
        form = SweetForm(instance=sweet)
    
    context = {'form': form, 'sweet': sweet}
    return render(request, 'sweets/sweet_form.html', context)

@user_passes_test(is_admin)
def sweet_delete_view(request, pk):
    sweet = get_object_or_404(Sweet, pk=pk)
    
    if request.method == 'POST':
        sweet_name = sweet.name
        sweet.delete()
        messages.success(request, f'Sweet "{sweet_name}" deleted successfully!')
        return redirect('sweet_list')
    
    context = {'sweet': sweet}
    return render(request, 'sweets/sweet_confirm_delete.html', context)

@login_required
def purchase_sweet_view(request, pk):
    sweet = get_object_or_404(Sweet, pk=pk)
    
    if request.method == 'POST':
        form = PurchaseForm(request.POST)
        if form.is_valid():
            quantity = form.cleaned_data['quantity']
            
            if quantity > sweet.quantity:
                messages.error(request, f'Not enough stock. Available: {sweet.quantity}')
                return redirect('sweet_detail', pk=pk)
            
            # Create purchase
            total_price = sweet.price * quantity
            purchase = Purchase.objects.create(
                sweet=sweet,
                user=request.user,
                quantity=quantity,
                total_price=total_price
            )
            
            # Update sweet quantity
            sweet.quantity -= quantity
            sweet.save()
            
            messages.success(request, f'Successfully purchased {quantity} {sweet.name}(s)! Total: ${total_price:.2f}')
            return redirect('sweet_detail', pk=pk)
    
    return redirect('sweet_detail', pk=pk)

@user_passes_test(is_admin)
def restock_sweet_view(request, pk):
    sweet = get_object_or_404(Sweet, pk=pk)
    
    if request.method == 'POST':
        form = RestockForm(request.POST)
        if form.is_valid():
            quantity = form.cleaned_data['quantity']
            
            # Create restock record
            restock = Restock.objects.create(
                sweet=sweet,
                user=request.user,
                quantity=quantity
            )
            
            # Update sweet quantity
            sweet.quantity += quantity
            sweet.save()
            
            messages.success(request, f'Successfully restocked {quantity} {sweet.name}(s)! New quantity: {sweet.quantity}')
            return redirect('sweet_detail', pk=pk)
    
    context = {'sweet': sweet, 'form': RestockForm()}
    return render(request, 'sweets/restock_form.html', context)