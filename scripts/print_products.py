import os
import sys

# Configure Django
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
import django
django.setup()

from products.models import Product

products = Product.objects.all()
if not products.exists():
    print('No products in database')
else:
    for p in products:
        print('ID:', p.id)
        print('Name:', p.name)
        print('Slug:', p.slug)
        print('Status:', p.status)
        print('Stock:', p.stock_quantity)
        print('Created by:', p.created_by)
        try:
            img = p.featured_image.url if p.featured_image else None
        except Exception as e:
            img = f'<error getting url: {e}>'
        print('Image URL:', img)
        print('Created at:', p.created_at)
        print('---')
