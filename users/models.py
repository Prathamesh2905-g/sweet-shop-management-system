from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    # Additional profile fields
    phone = models.CharField(_('phone number'), max_length=15, blank=True)
    address = models.TextField(_('address'), blank=True)
    city = models.CharField(_('city'), max_length=100, blank=True)
    state = models.CharField(_('state'), max_length=100, blank=True)
    zip_code = models.CharField(_('zip code'), max_length=10, blank=True)
    country = models.CharField(_('country'), max_length=100, blank=True, default='USA')
    birth_date = models.DateField(_('birth date'), null=True, blank=True)
    profile_picture = models.ImageField(_('profile picture'), upload_to='profile_pictures/', blank=True, null=True)
    bio = models.TextField(_('biography'), blank=True)
    
    # Account type
    is_admin = models.BooleanField(default=False)
    is_vip = models.BooleanField(default=False)
    loyalty_points = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.email
    
    def get_full_address(self):
        """Return formatted full address"""
        parts = [self.address]
        if self.city:
            parts.append(self.city)
        if self.state:
            parts.append(self.state)
        if self.zip_code:
            parts.append(self.zip_code)
        if self.country and self.country != 'USA':
            parts.append(self.country)
        return ', '.join(filter(None, parts))
    
    def get_monthly_purchases(self):
        """Get purchases for the current month"""
        today = timezone.now()
        first_day = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return self.purchase_set.filter(purchased_at__gte=first_day)
    
    def get_monthly_spent(self):
        """Get total spent this month"""
        purchases = self.get_monthly_purchases()
        return purchases.aggregate(total=Sum('total_price'))['total'] or 0
    
    def get_favorite_category(self):
        """Get user's favorite sweet category"""
        from sweets.models import Purchase
        return Purchase.objects.filter(user=self).values(
            'sweet__category'
        ).annotate(
            count=Count('id')
        ).order_by('-count').first()
       

    def get_age(self):
        """Calculate age from birth date"""
        if self.birth_date:
            from datetime import date
            today = date.today()
            return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
        return None
    
    class Meta:
        ordering = ['-date_joined']
        verbose_name = _('user')
        verbose_name_plural = _('users')