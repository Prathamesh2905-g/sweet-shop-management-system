from django.contrib import admin
from .models import Sweet, Purchase, Restock

@admin.register(Sweet)
class SweetAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'quantity', 'is_available', 'created_at')
    list_filter = ('category', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'category', 'image')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'quantity')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('sweet', 'user', 'quantity', 'total_price', 'purchased_at')
    list_filter = ('purchased_at', 'sweet')
    search_fields = ('sweet__name', 'user__username')
    readonly_fields = ('purchased_at', 'total_price')

@admin.register(Restock)
class RestockAdmin(admin.ModelAdmin):
    list_display = ('sweet', 'user', 'quantity', 'restocked_at')
    list_filter = ('restocked_at', 'sweet')
    search_fields = ('sweet__name', 'user__username')
    readonly_fields = ('restocked_at',)