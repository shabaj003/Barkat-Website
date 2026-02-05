import os
import sys

# Configure Django
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
import django
django.setup()

from products.models import Product

fixed = 0
for p in Product.objects.all():
    orig = p.status
    if isinstance(orig, str) and orig.strip() != orig:
        p.status = orig.strip()
        p.save()
        fixed += 1
        print(f'Fixed product {p.id} status: "{orig}" -> "{p.status}"')

print(f'Total fixed: {fixed}')
