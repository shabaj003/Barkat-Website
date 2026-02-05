from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q, Avg
from .models import Product, Category, Review, ProductImage
import json


def price_range(request):
    """Return minimum and maximum product prices (for frontend slider initialization)"""
    prices = Product.objects.values_list('price', flat=True)
    prices = [float(p) for p in prices]
    if not prices:
        return JsonResponse({'min_price': 0, 'max_price': 1000})
    return JsonResponse({'min_price': min(prices), 'max_price': max(prices)})

def product_list(request):
    """Get all products with filtering"""
    products = Product.objects.filter(status='active')
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Filter by category
    category = request.GET.get('category', '')
    if category:
        products = products.filter(category__slug=category)
    
    # Filter by price range
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    if min_price:
        products = products.filter(price__gte=float(min_price))
    if max_price:
        products = products.filter(price__lte=float(max_price))
    
    # Filter by rating
    min_rating = request.GET.get('min_rating', '')
    if min_rating:
        products = products.filter(average_rating__gte=float(min_rating))
    
    # Sorting
    sort_by = request.GET.get('sort', '-created_at')
    products = products.order_by(sort_by)
    
    # Pagination
    page = int(request.GET.get('page', 1))
    per_page = 12
    start = (page - 1) * per_page
    total = products.count()
    products_page = products[start:start + per_page]
    
    return JsonResponse({
        'products': [
            {
                'id': p.id,
                'name': p.name,
                'slug': p.slug,
                'price': float(p.price),
                'original_price': float(p.original_price) if p.original_price else None,
                'discount': p.discount_percentage,
                'image': p.featured_image.url if p.featured_image else None,
                'rating': p.average_rating,
                'reviews_count': p.total_reviews,
                'in_stock': p.is_in_stock,
                'category': p.category.name if p.category else None,
            }
            for p in products_page
        ],
        'total': total,
        'page': page,
        'total_pages': (total + per_page - 1) // per_page,
    })


def product_detail(request, slug):
    """Get product details"""
    product = get_object_or_404(Product, slug=slug)
    images = ProductImage.objects.filter(product=product)
    reviews = Review.objects.filter(product=product, is_approved=True)
    
    return JsonResponse({
        'id': product.id,
        'name': product.name,
        'slug': product.slug,
        'description': product.description,
        'price': float(product.price),
        'original_price': float(product.original_price) if product.original_price else None,
        'discount': product.discount_percentage,
        'sku': product.sku,
        'category': product.category.name if product.category else None,
        'image': product.featured_image.url if product.featured_image else None,
        'images': [{'image': img.image.url, 'alt': img.alt_text} for img in images],
        'stock': product.stock_quantity,
        'in_stock': product.is_in_stock,
        'rating': product.average_rating,
        'reviews_count': product.total_reviews,
        'reviews': [
            {
                'id': r.id,
                'user': r.user.get_full_name(),
                'rating': r.rating,
                'title': r.title,
                'content': r.content,
                'helpful_count': r.helpful_count,
                'created_at': r.created_at.isoformat(),
            }
            for r in reviews[:5]
        ],
    })


def categories(request):
    """Get all categories"""
    categories = Category.objects.filter(is_active=True)
    
    return JsonResponse({
        'categories': [
            {
                'id': c.id,
                'name': c.name,
                'slug': c.slug,
                'product_count': c.products.filter(status='active').count(),
            }
            for c in categories
        ]
    })


@login_required(login_url='login')
def add_review(request, product_id):
    """Add a review to a product"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=400)
    
    try:
        data = json.loads(request.body)
        product = get_object_or_404(Product, id=product_id)
        
        # Check if user already reviewed this product
        existing_review = Review.objects.filter(product=product, user=request.user).first()
        
        rating = int(data.get('rating', 5))
        title = data.get('title', '')
        content = data.get('content', '')
        
        if existing_review:
            existing_review.rating = rating
            existing_review.title = title
            existing_review.content = content
            existing_review.save()
            message = 'Review updated successfully'
        else:
            Review.objects.create(
                product=product,
                user=request.user,
                rating=rating,
                title=title,
                content=content,
                is_approved=True,  # Auto-approve for now
            )
            message = 'Review submitted successfully'
        
        return JsonResponse({'success': True, 'message': message})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required(login_url='login')
def get_user_review(request, product_id):
    """Get user's review for a product"""
    product = get_object_or_404(Product, id=product_id)
    review = Review.objects.filter(product=product, user=request.user).first()
    
    if review:
        return JsonResponse({
            'id': review.id,
            'rating': review.rating,
            'title': review.title,
            'content': review.content,
        })
    
    return JsonResponse({'review': None})
