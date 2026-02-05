from django.contrib import admin
from .models import DashboardStatistic, ActivityLog

@admin.register(DashboardStatistic)
class DashboardStatisticAdmin(admin.ModelAdmin):
    list_display = ('date', 'total_sales', 'total_orders', 'total_customers', 'average_order_value')
    list_filter = ('date',)
    readonly_fields = ('updated_at',)
    ordering = ('-date',)

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'product', 'created_at')
    list_filter = ('activity_type', 'created_at')
    search_fields = ('user__username', 'product__name')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
