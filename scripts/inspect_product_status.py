import os
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
import django
django.setup()

from products.models import Product

for p in Product.objects.all():
    status = p.status
    print(f'ID: {p.id} | name: {p.name}')
    print('status repr:', repr(status))
    print('status len:', len(status) if isinstance(status, str) else type(status))
    print("equals 'active'?:", status == 'active')
    print('---')
