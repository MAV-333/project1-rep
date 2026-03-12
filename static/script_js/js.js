document.addEventListener('DOMContentLoaded', () => {
    updateAuthUI();
    setupLogout();
    updateCartCount();
    updateFavoritesCounter();
    initCallModal();
});

// -------------------- РАБОТА С ПОЛЬЗОВАТЕЛЕМ --------------------
function getUser() {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
}

function updateAuthUI() {
    const user = getUser();
    const loginLink = document.getElementById('loginLink');
    const logoutBtn = document.getElementById('logoutBtn');
    const ordersLinkContainer = document.getElementById('ordersLinkContainer');

    if (loginLink) loginLink.style.display = user ? 'none' : 'inline-block';
    if (logoutBtn) logoutBtn.style.display = user ? 'inline-block' : 'none';
    if (ordersLinkContainer) ordersLinkContainer.style.display = user ? 'list-item' : 'none';
}

function setupLogout() {
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            localStorage.removeItem('user');
            localStorage.removeItem('isLoggedIn');
            localStorage.removeItem('rememberLogin');
            updateAuthUI();
            window.location.href = '/';
        });
    }
}

// -------------------- КОРЗИНА --------------------
function getCart() {
    return JSON.parse(localStorage.getItem('cart')) || [];
}

function saveCart(cart) {
    localStorage.setItem('cart', JSON.stringify(cart));
}

function updateCartCount() {
    const cart = getCart();
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    const cartLink = document.getElementById('cartLink');
    if (cartLink) {
        const oldCounter = cartLink.querySelector('.cart-counter');
        if (oldCounter) oldCounter.remove();
        if (count > 0) {
            const span = document.createElement('span');
            span.className = 'cart-counter';
            span.textContent = ` (${count})`;
            cartLink.appendChild(span);
        }
    }
}

// -------------------- ИЗБРАННОЕ --------------------
class FavoritesManager {
    constructor() {
        this.key = 'favorites';
        this.favorites = this.load();
    }

    load() {
        return JSON.parse(localStorage.getItem(this.key)) || [];
    }

    save() {
        localStorage.setItem(this.key, JSON.stringify(this.favorites));
    }

    getAll() {
        return this.favorites;
    }

    isFavorite(productId) {
        return this.favorites.some(p => p.id === productId);
    }

    add(product) {
        if (!this.isFavorite(product.id)) {
            this.favorites.push(product);
            this.save();
            return true;
        }
        return false;
    }

    remove(productId) {
        this.favorites = this.favorites.filter(p => p.id !== productId);
        this.save();
    }

    getCount() {
        return this.favorites.length;
    }
}

// Глобальный экземпляр менеджера избранного
const favoritesManager = new FavoritesManager();

function updateFavoritesCounter() {
    const count = favoritesManager.getCount();
    const favLink = document.getElementById('favoritesLink');
    if (!favLink) return;

    let heart = favLink.querySelector('i');
    if (!heart) {
        heart = document.createElement('i');
        heart.className = 'far fa-heart';
        heart.style.marginRight = '5px';
        favLink.insertBefore(heart, favLink.firstChild);
    }

    if (count > 0) {
        heart.className = 'fas fa-heart';
        heart.style.color = '#ff0000';
    } else {
        heart.className = 'far fa-heart';
        heart.style.color = '';
    }

    const oldCounter = favLink.querySelector('.favorites-counter');
    if (oldCounter) oldCounter.remove();

    if (count > 0) {
        const span = document.createElement('span');
        span.className = 'favorites-counter';
        span.textContent = ` (${count})`;
        favLink.appendChild(span);
    }
}

// -------------------- УВЕДОМЛЕНИЯ --------------------
function showNotification(message, duration = 2000) {
    let notification = document.getElementById('notification');
    if (!notification) {
        notification = document.createElement('div');
        notification.id = 'notification';
        notification.className = 'notification';
        notification.innerHTML = '<i class="fas fa-check-circle"></i><span></span>';
        document.body.appendChild(notification);
    }
    const textSpan = notification.querySelector('span');
    if (textSpan) textSpan.textContent = message;
    notification.classList.add('show');
    setTimeout(() => {
        notification.classList.remove('show');
    }, duration);
}

// -------------------- ФОРМАТИРОВАНИЕ ЦЕНЫ --------------------
function formatPrice(price) {
    return price.toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ");
}

// -------------------- ЦЕНА СО СКИДКОЙ --------------------
function calculateFinalPrice(product) {
    if (product.discount && product.discount > 0) {
        return product.discountPrice || (product.price * (1 - product.discount / 100));
    }
    return product.price;
}

// -------------------- СТАТУС НАЛИЧИЯ --------------------
function getStockStatus(totalQuantity) {
    if (totalQuantity > 0) {
        return {
            text: `В наличии: ${totalQuantity} шт.`,
            class: 'in-stock',
            available: true
        };
    } else {
        return {
            text: 'Нет в наличии, возможен заказ (7-14 дней)',
            class: 'out-of-stock',
            available: false
        };
    }
}

function renderProductActions(product, container) {
    const status = getStockStatus(product.total_quantity);
    if (status.available) {
        container.innerHTML = `
            <button class="add-to-cart" data-id="${product.id}">
                <i class="fas fa-cart-plus"></i> В корзину
            </button>
        `;
    } else {
        container.innerHTML = `
            <button class="preorder-btn" data-id="${product.id}">
                <i class="fas fa-truck"></i> Заказать
            </button>
            <button class="notify-stock-btn" data-id="${product.id}">
                <i class="fas fa-bell"></i> Сообщить о поступлении
            </button>
        `;
    }
}

// -------------------- МОДАЛЬНОЕ ОКНО ЗАКАЗА ЗВОНКА --------------------
function initCallModal() {
    const modal = document.getElementById('callModal');
    const btn = document.getElementById('callRequestLink');
    const closeBtn = document.querySelector('.close-call-modal');
    const form = document.getElementById('callRequestForm');

    if (!modal) return;

    if (btn) {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            modal.classList.add('show');
        });
    }

    if (closeBtn) {
        closeBtn.addEventListener('click', () => {
            modal.classList.remove('show');
            if (form) form.reset();
        });
    }

    window.addEventListener('click', (event) => {
        if (event.target === modal) {
            modal.classList.remove('show');
            if (form) form.reset();
        }
    });

    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const name = document.getElementById('callName').value.trim();
            const phone = document.getElementById('callPhone').value.trim();
            const agreePersonal = document.getElementById('agreePersonal').checked;

            if (!name || !phone || !agreePersonal) {
                alert('Пожалуйста, заполните имя, телефон и согласитесь на обработку данных');
                return;
            }

            const submitBtn = form.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Отправка...';

            try {
                const response = await fetch('http://127.0.0.1:5000/api/call-request', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        name,
                        phone,
                        agree_marketing: document.getElementById('agreeMarketing').checked,
                        agree_personal: agreePersonal
                    })
                });

                const result = await response.json();

                if (result.success) {
                    showNotification('Заявка успешно отправлена! Ожидайте звонка.');
                    modal.classList.remove('show');
                    form.reset();
                } else {
                    alert('Ошибка: ' + (result.error || 'Не удалось отправить заявку'));
                }
            } catch (error) {
                console.error('Ошибка:', error);
                alert('Ошибка соединения с сервером. Попробуйте позже.');
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = 'Отправить заявку';
            }
        });
    }
}

