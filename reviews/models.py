from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class ProductReview(models.Model):
    """Duplicate of products.Review for reviews app organization"""
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='detailed_reviews')
    user = models.ForeignKey('users.CustomUser', on_delete=models.CASCADE, related_name='product_reviews')
    
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(max_length=255)
    content = models.TextField()
    
    verified_purchase = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    helpful_count = models.IntegerField(default=0)
    unhelpful_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-helpful_count', '-created_at']
        unique_together = ['product', 'user']
    
    def __str__(self):
        return f"Review: {self.product.name} by {self.user.username}"
    
    @property
    def helpful_ratio(self):
        total = self.helpful_count + self.unhelpful_count
        if total == 0:
            return 0
        return (self.helpful_count / total) * 100


class ReviewResponse(models.Model):
    """Admin response to product reviews"""
    review = models.OneToOneField(ProductReview, on_delete=models.CASCADE, related_name='response')
    responder = models.ForeignKey('users.CustomUser', on_delete=models.SET_NULL, null=True)
    
    response_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Response to review #{self.review.id}"
