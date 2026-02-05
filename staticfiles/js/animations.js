// Advanced Animations and Interactions

document.addEventListener('DOMContentLoaded', function() {
    initializeAdvancedAnimations();
});

function initializeAdvancedAnimations() {
    setupParallaxEffect();
    setupCountupAnimation();
    setupStaggeredAnimations();
    setupMouseFollowEffect();
    setupScrollRevealAnimation();
}

// Parallax Effect
function setupParallaxEffect() {
    const parallaxElements = document.querySelectorAll('[data-parallax]');
    
    if (parallaxElements.length === 0) return;
    
    window.addEventListener('scroll', throttle(function() {
        const scrollY = window.scrollY;
        
        parallaxElements.forEach(element => {
            const speed = element.dataset.parallax || 0.5;
            element.style.transform = `translateY(${scrollY * speed}px)`;
        });
    }, 30));
}

// Count-up Animation for Numbers
function setupCountupAnimation() {
    const countElements = document.querySelectorAll('[data-count]');
    
    if (countElements.length === 0) return;
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting && !entry.target.classList.contains('counted')) {
                animateCountup(entry.target);
                entry.target.classList.add('counted');
            }
        });
    }, { threshold: 0.5 });
    
    countElements.forEach(element => observer.observe(element));
}

function animateCountup(element) {
    const target = parseInt(element.dataset.count);
    const duration = parseInt(element.dataset.duration) || 2000;
    const startTime = Date.now();
    
    function update() {
        const elapsed = Date.now() - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        const current = Math.floor(progress * target);
        element.textContent = current.toLocaleString();
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    update();
}

// Staggered List Animations
function setupStaggeredAnimations() {
    const lists = document.querySelectorAll('[data-stagger]');
    
    lists.forEach(list => {
        const items = list.children;
        const delay = parseInt(list.dataset.stagger) || 100;
        
        Array.from(items).forEach((item, index) => {
            item.style.opacity = '0';
            item.style.animation = `slideInUp 0.6s ease-out forwards`;
            item.style.animationDelay = `${index * delay}ms`;
        });
    });
}

// Mouse Follow Effect
function setupMouseFollowEffect() {
    const followElements = document.querySelectorAll('[data-mouse-follow]');
    
    if (followElements.length === 0) return;
    
    document.addEventListener('mousemove', throttle(function(e) {
        const mouseX = e.clientX;
        const mouseY = e.clientY;
        
        followElements.forEach(element => {
            const rect = element.getBoundingClientRect();
            const elementX = rect.left + rect.width / 2;
            const elementY = rect.top + rect.height / 2;
            
            const distX = (mouseX - elementX) * 0.1;
            const distY = (mouseY - elementY) * 0.1;
            
            element.style.transform = `translate(${distX}px, ${distY}px)`;
        });
    }, 30));
}

// Scroll Reveal Animation
function setupScrollRevealAnimation() {
    const revealElements = document.querySelectorAll('[data-reveal]');
    
    if (revealElements.length === 0) return;
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const revealType = entry.target.dataset.reveal || 'fadeIn';
                entry.target.classList.add(`animate-${revealType}`);
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.15,
        rootMargin: '0px 0px -100px 0px'
    });
    
    revealElements.forEach(element => observer.observe(element));
}

// Smooth Scroll Navigation
function setupSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Loading Animation
function showLoadingAnimation() {
    const loader = document.createElement('div');
    loader.className = 'page-loader animate-fade-in';
    loader.innerHTML = `
        <div class="loader-content">
            <div class="spinner"></div>
            <p>Loading...</p>
        </div>
    `;
    document.body.appendChild(loader);
    
    return () => {
        loader.classList.remove('animate-fade-in');
        loader.classList.add('animate-fade-out');
        setTimeout(() => loader.remove(), 300);
    };
}

// Toast Notification with Animation
function showToast(message, duration = 3000) {
    const toast = document.createElement('div');
    toast.className = 'toast animate-slide-in-up';
    toast.textContent = message;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.classList.remove('animate-slide-in-up');
        toast.classList.add('animate-slide-in-down');
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

// Modal Animation
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
        modal.querySelector('.modal-content')?.classList.add('animate-scale-in');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.querySelector('.modal-content')?.classList.remove('animate-scale-in');
        modal.classList.remove('active');
    }
}

// Ripple Effect on Click
function addRippleEffect() {
    const buttons = document.querySelectorAll('.btn, button');
    
    buttons.forEach(button => {
        button.addEventListener('click', function(e) {
            const rect = this.getBoundingClientRect();
            const ripple = document.createElement('span');
            
            ripple.className = 'ripple';
            ripple.style.left = (e.clientX - rect.left) + 'px';
            ripple.style.top = (e.clientY - rect.top) + 'px';
            
            this.appendChild(ripple);
            
            setTimeout(() => ripple.remove(), 600);
        });
    });
}

// Keyboard Navigation
function setupKeyboardNavigation() {
    document.addEventListener('keydown', function(e) {
        // Escape to close modals
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal.active').forEach(modal => {
                modal.classList.remove('active');
            });
        }
        
        // Tab navigation focus styles
        if (e.key === 'Tab') {
            document.body.classList.add('keyboard-nav');
        }
    });
    
    document.addEventListener('mousedown', function() {
        document.body.classList.remove('keyboard-nav');
    });
}

// Throttle utility (if not already defined)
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

// Export to window
window.animationUtils = {
    showLoadingAnimation,
    showToast,
    openModal,
    closeModal,
    addRippleEffect,
    setupKeyboardNavigation,
    setupSmoothScroll
};

// CSS for animations (add to your CSS files)
const animationStyles = `
.page-loader {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.7);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;
}

.loader-content {
    text-align: center;
    color: white;
}

.spinner {
    width: 50px;
    height: 50px;
    border: 4px solid rgba(255, 255, 255, 0.3);
    border-top-color: white;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin: 0 auto 1rem;
}

.toast {
    position: fixed;
    bottom: 2rem;
    right: 2rem;
    background: var(--primary-color, #d4af37);
    color: var(--text-dark, #333);
    padding: 1rem 2rem;
    border-radius: 10px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    z-index: 9999;
    font-weight: 500;
}

.modal {
    display: none;
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 1000;
    align-items: center;
    justify-content: center;
}

.modal.active {
    display: flex;
}

.modal-content {
    background: white;
    border-radius: 15px;
    padding: 2rem;
    max-width: 600px;
    max-height: 90vh;
    overflow-y: auto;
}

.ripple {
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.5);
    transform: scale(0);
    animation: ripple-animation 0.6s ease-out;
    pointer-events: none;
}

@keyframes ripple-animation {
    to {
        transform: scale(4);
        opacity: 0;
    }
}

@keyframes spin {
    to {
        transform: rotate(360deg);
    }
}

.keyboard-nav *:focus {
    outline: 2px solid var(--primary-color, #d4af37);
    outline-offset: 2px;
}
`;

// Append styles if not already in CSS
if (!document.querySelector('style[data-animations]')) {
    const style = document.createElement('style');
    style.setAttribute('data-animations', 'true');
    style.textContent = animationStyles;
    document.head.appendChild(style);
}
