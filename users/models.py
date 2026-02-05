from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

class CustomUser(AbstractUser):
    """Extended user model with additional profile information"""
    USER_ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('admin', 'Administrator'),
    ]
    
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=USER_ROLE_CHOICES, default='customer')
    profile_picture = models.ImageField(upload_to='users/profiles/', null=True, blank=True)
    bio = models.TextField(blank=True, max_length=500)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    # Address fields
    street_address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    
    class Meta:
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
    
    @property
    def is_admin(self):
        return self.role == 'admin' or self.is_staff


class Address(models.Model):
    """Multiple shipping/billing addresses for users"""
    ADDRESS_TYPE_CHOICES = [
        ('shipping', 'Shipping'),
        ('billing', 'Billing'),
        ('both', 'Both'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='addresses')
    address_type = models.CharField(max_length=20, choices=ADDRESS_TYPE_CHOICES)
    
    recipient_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    street_address = models.CharField(max_length=255)
    apartment = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)
    
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-is_default', '-created_at']
        verbose_name_plural = "Addresses"
    
    def __str__(self):
        return f"{self.recipient_name} - {self.street_address}, {self.city}"
    
    def save(self, *args, **kwargs):
        # Ensure only one default address per type
        if self.is_default:
            Address.objects.filter(
                user=self.user,
                address_type=self.address_type
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class Wishlist(models.Model):
    """User wishlist for tracking favorite products"""
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='wishlist')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.user.get_full_name()}'s Wishlist"


class PriceAlert(models.Model):
    """Price alert notifications for wishlist items"""
    ALERT_STATUS_CHOICES = [
        ('active', 'Active'),
        ('triggered', 'Triggered'),
        ('inactive', 'Inactive'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='price_alerts')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='price_alerts')
    target_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=ALERT_STATUS_CHOICES, default='active')
    
    created_at = models.DateTimeField(auto_now_add=True)
    triggered_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['user', 'product']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Price Alert: {self.product.name} <= ${self.target_price}"
    
    def check_trigger(self):
        """Check if alert should be triggered"""
        if self.status == 'active' and self.product.current_price <= self.target_price:
            self.status = 'triggered'
            self.triggered_at = timezone.now()
            self.save()
            return True
        return False


class Notification(models.Model):
    """User notifications for various events"""
    NOTIFICATION_TYPE_CHOICES = [
        ('price_alert', 'Price Alert'),
        ('order_status', 'Order Status'),
        ('product_available', 'Product Available'),
        ('review_response', 'Review Response'),
        ('promotional', 'Promotional'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPE_CHOICES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    related_product = models.ForeignKey('products.Product', on_delete=models.SET_NULL, 
                                       null=True, blank=True)
    
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.notification_type}: {self.title}"
    
    def mark_as_read(self):
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()