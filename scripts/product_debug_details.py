import os
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
import django
django.setup()

from products.models import Product

for p in Product.objects.all():
    print('ID:', p.id)
    print('Name:', p.name)
    print('Price:', p.price)
    print('Original Price:', p.original_price)
    print('Discount %:', p.discount_percentage)
    print('Status repr:', repr(p.status))
    print('Stock:', p.stock_quantity)
    print('Category slug:', p.category.slug if p.category else None)
    print('Average rating:', p.average_rating)
    print('In API in_stock value:', p.is_in_stock)
    print('Featured image:', p.featured_image.url if p.featured_image else None)
    print('---')
