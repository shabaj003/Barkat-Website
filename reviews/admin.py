from django.contrib import admin
from .models import ProductReview, ReviewResponse

class ReviewResponseInline(admin.StackedInline):
    model = ReviewResponse
    extra = 0

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'rating', 'is_approved', 'verified_purchase', 'created_at')
    list_filter = ('rating', 'is_approved', 'verified_purchase', 'created_at')
    search_fields = ('user__username', 'product__name', 'title', 'content')
    inlines = [ReviewResponseInline]
    readonly_fields = ('created_at', 'updated_at')

@admin.register(ReviewResponse)
class ReviewResponseAdmin(admin.ModelAdmin):
    list_display = ('review', 'responder', 'created_at')
    search_fields = ('review__title', 'responder__username')
    readonly_fields = ('created_at', 'updated_at')
