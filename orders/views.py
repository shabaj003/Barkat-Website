from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from .models import Order, OrderItem, ShippingInfo
from cart.models import Cart, CartItem
from users.models import Address
import json

@login_required(login_url='login')
def get_orders(request):
    """Get user's orders"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    return JsonResponse({
        'orders': [
            {
                'id': order.id,
                'order_number': order.order_number,
                'status': order.status,
                'payment_status': order.payment_status,
                'total_amount': float(order.total_amount),
                'created_at': order.created_at.isoformat(),
                'items_count': order.items.count(),
            }
            for order in orders
        ]
    })


@login_required(login_url='login')
def order_detail(request, order_id):
    """Get order details"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    return JsonResponse({
        'id': order.id,
        'order_number': order.order_number,
        'status': order.status,
        'payment_status': order.payment_status,
        'subtotal': float(order.subtotal),
        'tax': float(order.tax),
        'shipping': float(order.shipping_cost),
        'discount': float(order.discount),
        'total': float(order.total_amount),
        'created_at': order.created_at.isoformat(),
        'tracking_number': order.tracking_number,
        'items': [
            {
                'id': item.id,
                'product_name': item.product.name if item.product else 'Deleted Product',
                'quantity': item.quantity,
                'price': float(item.price_at_order),
                'total': float(item.total_price),
            }
            for item in order.items.all()
        ],
        'shipping_address': {
            'name': order.shipping_address.recipient_name if order.shipping_address else None,
            'address': f"{order.shipping_address.street_address}, {order.shipping_address.city}" if order.shipping_address else None,
        } if order.shipping_address else None,
    })


@login_required(login_url='login')
@require_http_methods(["POST"])
def create_order(request):
    """Create order from cart"""
    try:
        data = json.loads(request.body)
        
        cart = get_object_or_404(Cart, user=request.user)
        
        if not cart.items.exists():
            return JsonResponse({'error': 'Cart is empty'}, status=400)
        
        # Get addresses
        shipping_address_id = data.get('shipping_address_id')
        billing_address_id = data.get('billing_address_id')
        
        shipping_address = get_object_or_404(Address, id=shipping_address_id, user=request.user)
        billing_address = get_object_or_404(Address, id=billing_address_id, user=request.user) if billing_address_id else shipping_address
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            shipping_address=shipping_address,
            billing_address=billing_address,
            subtotal=cart.subtotal,
            tax=cart.tax,
            shipping_cost=cart.shipping_cost,
            total_amount=cart.total,
            status='pending',
            payment_status='pending',
        )
        
        # Create order items
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price_at_order=cart_item.price_at_addition,
                total_price=cart_item.total_price,
            )
            
            # Update product stock
            cart_item.product.stock_quantity -= cart_item.quantity
            cart_item.product.save()
        
        # Create shipping info
        ShippingInfo.objects.create(
            order=order,
            shipping_method='standard',
            estimated_delivery=timezone.now(),
        )
        
        # Clear cart
        cart.items.all().delete()
        
        return JsonResponse({
            'success': True,
            'order_id': order.id,
            'order_number': order.order_number,
            'message': 'Order created successfully',
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required(login_url='login')
@require_http_methods(["POST"])
def update_order_status(request, order_id):
    """Update order status (admin only)"""
    if not (request.user.is_staff or request.user.role == 'admin'):
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    try:
        data = json.loads(request.body)
        order = Order.objects.get(id=order_id)
        
        new_status = data.get('status')
        if new_status:
            order.status = new_status
            
            if new_status == 'shipped':
                order.shipped_at = timezone.now()
            elif new_status == 'delivered':
                order.delivered_at = timezone.now()
            
            order.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Order status updated to {new_status}',
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
