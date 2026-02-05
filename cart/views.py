from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Cart, CartItem
from products.models import Product
import json

@login_required(login_url='login')
def get_cart(request):
    """Get user's cart"""
    cart, _ = Cart.objects.get_or_create(user=request.user)
    
    return JsonResponse({
        'id': cart.id,
        'items': [
            {
                'id': item.id,
                'product_id': item.product.id,
                'product_name': item.product.name,
                'product_image': item.product.featured_image.url if item.product.featured_image else None,
                'quantity': item.quantity,
                'price': float(item.price_at_addition),
                'total': float(item.total_price),
            }
            for item in cart.items.all()
        ],
        'subtotal': float(cart.subtotal),
        'tax': float(cart.tax),
        'shipping': float(cart.shipping_cost),
        'total': float(cart.total),
        'total_items': cart.total_items,
    })


@login_required(login_url='login')
@require_http_methods(["POST"])
def add_to_cart(request):
    """Add item to cart"""
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        quantity = int(data.get('quantity', 1))
        
        product = get_object_or_404(Product, id=product_id)
        cart, _ = Cart.objects.get_or_create(user=request.user)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity, 'price_at_addition': product.price}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        cart.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Product added to cart',
            'cart_total': cart.total_items
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required(login_url='login')
@require_http_methods(["POST"])
def update_cart_item(request, item_id):
    """Update cart item quantity"""
    try:
        data = json.loads(request.body)
        quantity = int(data.get('quantity', 1))
        
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        
        if quantity <= 0:
            cart_item.delete()
            message = 'Item removed from cart'
        else:
            cart_item.quantity = quantity
            cart_item.save()
            message = 'Cart updated'
        
        cart = cart_item.cart if quantity > 0 else Cart.objects.get(user=request.user)
        
        return JsonResponse({
            'success': True,
            'message': message,
            'cart': {
                'subtotal': float(cart.subtotal),
                'tax': float(cart.tax),
                'shipping': float(cart.shipping_cost),
                'total': float(cart.total),
                'total_items': cart.total_items,
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required(login_url='login')
@require_http_methods(["POST"])
def remove_from_cart(request, item_id):
    """Remove item from cart"""
    try:
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        cart = cart_item.cart
        cart_item.delete()
        
        return JsonResponse({
            'success': True,
            'message': 'Item removed from cart',
            'cart_total': cart.total_items,
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required(login_url='login')
@require_http_methods(["POST"])
def clear_cart(request):
    """Clear entire cart"""
    try:
        cart = get_object_or_404(Cart, user=request.user)
        cart.items.all().delete()
        
        return JsonResponse({
            'success': True,
            'message': 'Cart cleared',
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
