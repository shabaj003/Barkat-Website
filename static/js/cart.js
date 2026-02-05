// Cart Management JavaScript

let cart = {};

// Initialize cart
function initializeCart() {
    loadCart();
    attachAddToCartListeners();
}

// Load cart from server
function loadCart() {
    fetch('/api/cart/')
        .then(response => {
            if (!response.ok) throw new Error('Not authenticated');
            return response.json();
        })
        .then(data => {
            cart = data;
            updateCartUI();
        })
        .catch(error => {
            console.log('Cart load error:', error);
        });
}

// Add item to cart
function addToCart(productId, quantity = 1) {
    if (!productId) return;
    
    fetch('/api/cart/add/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({
            product_id: productId,
            quantity: parseInt(quantity)
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateCartCount(data.cart_total);
            showNotification('Product added to cart!', 'success');
            loadCart();
        } else {
            showNotification(data.error || 'Error adding to cart', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error adding to cart', 'error');
    });
}

// Update cart item quantity
function updateCartItem(itemId, quantity) {
    if (quantity < 1) {
        removeFromCart(itemId);
        return;
    }
    
    fetch(`/api/cart/item/${itemId}/update/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({
            quantity: parseInt(quantity)
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateCartCount(cart.total_items);
            loadCart();
            showNotification('Cart updated', 'success');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error updating cart', 'error');
    });
}

// Remove item from cart
function removeFromCart(itemId) {
    fetch(`/api/cart/item/${itemId}/remove/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateCartCount(data.cart_total);
            loadCart();
            showNotification('Item removed from cart', 'success');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error removing item', 'error');
    });
}

// Clear entire cart
function clearCart() {
    if (confirm('Are you sure you want to clear your cart?')) {
        fetch('/api/cart/clear/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                updateCartCount(0);
                cart = { items: [], subtotal: 0, tax: 0, shipping: 0, total: 0, total_items: 0 };
                updateCartUI();
                showNotification('Cart cleared', 'success');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showNotification('Error clearing cart', 'error');
        });
    }
}

// Update cart UI
function updateCartUI() {
    // Update cart badge
    updateCartCount(cart.total_items || 0);
    
    // Update cart display
    const cartContainer = document.getElementById('cartContainer');
    if (cartContainer) {
        if (!cart.items || cart.items.length === 0) {
            cartContainer.innerHTML = '<p class="text-center">Your cart is empty</p>';
            return;
        }
        
        let html = '<div class="cart-items">';
        cart.items.forEach(item => {
            html += `
                <div class="cart-item animate-fade-in">
                    <img src="${item.product_image || '/static/images/placeholder.jpg'}" alt="${item.product_name}" class="cart-item-image">
                    <div class="cart-item-details">
                        <h5>${item.product_name}</h5>
                        <p class="price">$${parseFloat(item.price).toFixed(2)}</p>
                    </div>
                    <div class="cart-item-quantity">
                        <button onclick="updateCartItem(${item.id}, ${item.quantity - 1})" class="qty-btn">-</button>
                        <input type="number" value="${item.quantity}" min="1" onchange="updateCartItem(${item.id}, this.value)" class="qty-input">
                        <button onclick="updateCartItem(${item.id}, ${item.quantity + 1})" class="qty-btn">+</button>
                    </div>
                    <div class="cart-item-total">
                        <p>$${parseFloat(item.total).toFixed(2)}</p>
                    </div>
                    <button onclick="removeFromCart(${item.id})" class="cart-item-remove">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            `;
        });
        html += '</div>';
        
        html += `
            <div class="cart-summary">
                <div class="summary-row">
                    <span>Subtotal:</span>
                    <span>$${parseFloat(cart.subtotal).toFixed(2)}</span>
                </div>
                <div class="summary-row">
                    <span>Tax (10%):</span>
                    <span>$${parseFloat(cart.tax).toFixed(2)}</span>
                </div>
                <div class="summary-row">
                    <span>Shipping:</span>
                    <span>${cart.shipping > 0 ? '$' + parseFloat(cart.shipping).toFixed(2) : 'FREE'}</span>
                </div>
                <div class="summary-row total">
                    <span>Total:</span>
                    <span>$${parseFloat(cart.total).toFixed(2)}</span>
                </div>
                <button class="btn btn-primary btn-block" onclick="proceedToCheckout()">
                    Proceed to Checkout
                </button>
                <button class="btn btn-secondary btn-block" onclick="continueShopping()">
                    Continue Shopping
                </button>
            </div>
        `;
        
        cartContainer.innerHTML = html;
    }
}

// Proceed to checkout
function proceedToCheckout() {
    if (!cart.items || cart.items.length === 0) {
        showNotification('Your cart is empty', 'error');
        return;
    }
    
    // Check if user is authenticated
    fetch('/api/users/profile/')
        .then(response => {
            if (response.status === 401) {
                // Not authenticated
                showNotification('Please log in to checkout', 'info');
                window.location.href = '/api/users/login/?next=/checkout/';
            } else {
                // Redirect to checkout
                window.location.href = '/checkout/';
            }
        })
        .catch(() => {
            showNotification('Please log in to checkout', 'info');
            window.location.href = '/api/users/login/?next=/checkout/';
        });
}

// Continue shopping
function continueShopping() {
    window.location.href = '/';
}

// Attach listeners to add to cart buttons
function attachAddToCartListeners() {
    document.querySelectorAll('.add-to-cart').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const quantity = this.closest('.product-card')?.querySelector('.quantity-input')?.value || 1;
            addToCart(productId, quantity);
        });
    });
}

// Handle quantity input changes in product details
function setupQuantityInputs() {
    document.querySelectorAll('.quantity-input').forEach(input => {
        input.addEventListener('change', function() {
            if (this.value < 1) this.value = 1;
            if (this.value > 999) this.value = 999;
        });
    });
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    initializeCart();
    setupQuantityInputs();
});
