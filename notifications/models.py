from django.db import models

class NotificationPreference(models.Model):
    """User notification preferences"""
    user = models.OneToOneField('users.CustomUser', on_delete=models.CASCADE, related_name='notification_preferences')
    
    price_alerts = models.BooleanField(default=True)
    order_updates = models.BooleanField(default=True)
    promotional = models.BooleanField(default=True)
    review_responses = models.BooleanField(default=True)
    product_restocks = models.BooleanField(default=True)
    
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Notification Preferences"
    
    def __str__(self):
        return f"Notification preferences for {self.user.username}"


class NotificationLog(models.Model):
    """Log of all notifications sent to users"""
    DELIVERY_STATUS_CHOICES = [
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
        ('bounced', 'Bounced'),
    ]
    
    user = models.ForeignKey('users.CustomUser', on_delete=models.CASCADE, related_name='notification_logs')
    notification_type = models.CharField(max_length=50)
    subject = models.CharField(max_length=255)
    message = models.TextField()
    
    delivery_status = models.CharField(max_length=20, choices=DELIVERY_STATUS_CHOICES, default='sent')
    delivery_method = models.CharField(max_length=20, choices=[('email', 'Email'), ('sms', 'SMS'), ('in-app', 'In-App')])
    
    sent_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-sent_at']
        indexes = [
            models.Index(fields=['user', 'sent_at']),
            models.Index(fields=['delivery_status']),
        ]
    
    def __str__(self):
        return f"{self.notification_type} to {self.user.email}"
