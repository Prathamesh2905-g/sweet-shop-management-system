from django.db import models
from django.core.validators import MinValueValidator
from django.contrib.auth import get_user_model

User = get_user_model()

class Sweet(models.Model):
    CATEGORIES = [
        ('chocolate', 'Chocolate'),
        ('candy', 'Candy'),
        ('gum', 'Gum'),
        ('pastry', 'Pastry'),
        ('cake', 'Cake'),
        ('cookie', 'Cookie'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=50, choices=CATEGORIES)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    quantity = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    image = models.ImageField(upload_to='sweets/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def is_available(self):
        return self.quantity > 0
    
    def get_category_display_name(self):
        return dict(self.CATEGORIES).get(self.category, self.category)

class Purchase(models.Model):
    sweet = models.ForeignKey(Sweet, on_delete=models.CASCADE, related_name='purchases')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    purchased_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-purchased_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.sweet.name}"

class Restock(models.Model):
    sweet = models.ForeignKey(Sweet, on_delete=models.CASCADE, related_name='restocks')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    restocked_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-restocked_at']
    
    def __str__(self):
        return f"{self.sweet.name} - +{self.quantity}"