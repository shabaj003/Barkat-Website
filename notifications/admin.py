from django.contrib import admin
from .models import NotificationPreference, NotificationLog

@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ('user', 'email_notifications', 'sms_notifications', 'updated_at')
    list_filter = ('email_notifications', 'sms_notifications', 'updated_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'delivery_method', 'delivery_status', 'sent_at')
    list_filter = ('notification_type', 'delivery_method', 'delivery_status', 'sent_at')
    search_fields = ('user__username', 'user__email', 'subject', 'message')
    readonly_fields = ('sent_at',)
