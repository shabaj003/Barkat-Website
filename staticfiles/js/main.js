// Main JavaScript File for Barkat Imperial Elegance

document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    setupMenuToggle();
    setupMessageAutoDismiss();
    setupScrollAnimations();
    loadCartCount();
    setupDropdownMenus();
    setupThemeToggle();
}

// Mobile Menu Toggle
function setupMenuToggle() {
    const menuToggle = document.getElementById('menuToggle');
    const navbarNav = document.querySelector('.navbar-nav');
    
    if (menuToggle) {
        menuToggle.addEventListener('click', function() {
            navbarNav.classList.toggle('active');
            this.classList.toggle('active');
        });
        
        // Close menu when clicking outside
        document.addEventListener('click', function(event) {
            if (!event.target.closest('.navbar-main')) {
                navbarNav.classList.remove('active');
                menuToggle.classList.remove('active');
            }
        });
    }
}

// Auto-dismiss messages
function setupMessageAutoDismiss() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        const closeBtn = alert.querySelector('.alert-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                alert.remove();
            });
        }
        
        // Auto dismiss after 5 seconds
        setTimeout(() => {
            if (alert.parentElement) {
                alert.remove();
            }
        }, 5000);
    });
}

// Scroll Animations
function setupScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -100px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('scroll-fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    document.querySelectorAll('.scroll-fade-in').forEach(element => {
        observer.observe(element);
    });
}

// Update Cart Count
function loadCartCount() {
    const user = document.querySelector('[data-user]');
    if (!user) return;
    
    fetch('/api/cart/')
        .then(response => {
            if (!response.ok) throw new Error('Not authenticated');
            return response.json();
        })
        .then(data => {
            updateCartCount(data.total_items);
        })
        .catch(() => {
            // User not authenticated
        });
}

function updateCartCount(count) {
    const badge = document.querySelector('.cart-count');
    if (badge) {
        badge.textContent = count;
    }
}

// Setup Dropdown Menus
function setupDropdownMenus() {
    const dropdowns = document.querySelectorAll('.dropdown');
    dropdowns.forEach(dropdown => {
        dropdown.addEventListener('mouseleave', function() {
            const menu = this.querySelector('.dropdown-menu');
            if (menu) {
                menu.style.opacity = '0';
                menu.style.visibility = 'hidden';
            }
        });
    });
}

// Theme Toggle - Enhanced
function setupThemeToggle() {
    const themeToggleBtn = document.getElementById('themeToggle');
    const html = document.documentElement;
    const body = document.body;
    const navbar = document.querySelector('.navbar-main');
    
    // Load saved theme preference (default: 'light' for better user experience)
    const savedTheme = localStorage.getItem('theme') || 'light';
    
    // Apply saved theme on page load
    applyTheme(savedTheme);
    
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', function(e) {
            e.preventDefault();
            const currentTheme = localStorage.getItem('theme') || 'light';
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            
            applyTheme(newTheme);
            localStorage.setItem('theme', newTheme);
        });
    }
    
    function applyTheme(theme) {
        if (theme === 'dark') {
            body.classList.add('dark-mode');
            html.setAttribute('data-theme', 'dark');
            updateThemeIcon('dark');
        } else {
            body.classList.remove('dark-mode');
            html.setAttribute('data-theme', 'light');
            updateThemeIcon('light');
        }
    }
}

function updateThemeIcon(theme) {
    const themeToggleBtn = document.getElementById('themeToggle');
    if (themeToggleBtn) {
        const icon = themeToggleBtn.querySelector('i');
        if (theme === 'dark') {
            icon.classList.remove('fa-sun');
            icon.classList.add('fa-moon');
            themeToggleBtn.title = 'Switch to Light Mode';
            themeToggleBtn.setAttribute('aria-label', 'Switch to Light Mode');
        } else {
            icon.classList.remove('fa-moon');
            icon.classList.add('fa-sun');
            themeToggleBtn.title = 'Switch to Dark Mode';
            themeToggleBtn.setAttribute('aria-label', 'Switch to Dark Mode');
        }
    }
}

// Utility: Get CSRF Token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Utility: Show Notification
function showNotification(message, type = 'info') {
    const container = document.querySelector('.messages-container') || document.body;
    
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} animate-slide-down`;
    notification.innerHTML = `
        ${message}
        <button type="button" class="alert-close" data-dismiss="alert">×</button>
    `;
    
    container.insertBefore(notification, container.firstChild);
    
    const closeBtn = notification.querySelector('.alert-close');
    closeBtn.addEventListener('click', function() {
        notification.remove();
    });
    
    setTimeout(() => {
        if (notification.parentElement) {
            notification.remove();
        }
    }, 3000);
}

// Utility: Format Currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

// Utility: Format Date
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

// Utility: Debounce Function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Utility: Throttle Function
function throttle(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// Smooth Scroll to Element
function smoothScrollTo(element) {
    if (element) {
        element.scrollIntoView({ behavior: 'smooth' });
    }
}

// API Request Helper
async function apiRequest(url, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        }
    };
    
    const finalOptions = {
        ...defaultOptions,
        ...options,
        headers: {
            ...defaultOptions.headers,
            ...options.headers
        }
    };
    
    try {
        const response = await fetch(url, finalOptions);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('API Request Error:', error);
        throw error;
    }
}

// Export functions for use in other scripts
window.appUtils = {
    getCookie,
    showNotification,
    formatCurrency,
    formatDate,
    debounce,
    throttle,
    smoothScrollTo,
    apiRequest,
    updateCartCount,
    loadCartCount
};
