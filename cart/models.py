from django.db import models
from django.core.validators import MinValueValidator

class Cart(models.Model):
    """Shopping cart for users"""
    user = models.OneToOneField('users.CustomUser', on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.user.get_full_name()}'s Cart"
    
    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())
    
    @property
    def subtotal(self):
        return sum(item.total_price for item in self.items.all())
    
    @property
    def tax(self):
        return round(self.subtotal * 0.1, 2)  # 10% tax
    
    @property
    def shipping_cost(self):
        if self.subtotal > 100:
            return 0.0
        return 10.0
    
    @property
    def total(self):
        return self.subtotal + self.tax + self.shipping_cost


class CartItem(models.Model):
    """Items in shopping cart"""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    price_at_addition = models.DecimalField(max_digits=10, decimal_places=2)
    added_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-added_at']
        unique_together = ['cart', 'product']
    
    def __str__(self):
        return f"{self.cart.user.username} - {self.product.name}"
    
    @property
    def total_price(self):
        return self.price_at_addition * self.quantity
