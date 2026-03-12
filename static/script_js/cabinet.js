
// ---- Функции для корзины и избранного ----
function getCart() { return JSON.parse(localStorage.getItem('cart')) || []; }
function updateCartCount() {
    const cart = getCart();
    const count = cart.reduce((total, item) => total + item.quantity, 0);
    const cartLink = document.getElementById('cartLink');
    if (cartLink) {
        const oldCounter = cartLink.querySelector('.cart-counter');
        if (oldCounter) oldCounter.remove();
        if (count > 0) {
            const counterSpan = document.createElement('span');
            counterSpan.className = 'cart-counter';
            counterSpan.textContent = ` (${count})`;
            cartLink.appendChild(counterSpan);
        }
    }
}
function getFavorites() { return JSON.parse(localStorage.getItem('favorites')) || []; }
function updateFavoritesCounter() {
    const favorites = getFavorites();
    const count = favorites.length;
    const favoritesLink = document.getElementById('favoritesLink');
    if (favoritesLink) {
        let heartIcon = favoritesLink.querySelector('i');
        if (!heartIcon) {
            heartIcon = document.createElement('i');
            heartIcon.className = 'far fa-heart';
            favoritesLink.insertBefore(heartIcon, favoritesLink.firstChild);
        }
        if (count > 0) {
            heartIcon.className = 'fas fa-heart';
            heartIcon.style.color = '#ff0000';
        } else {
            heartIcon.className = 'far fa-heart';
            heartIcon.style.color = '';
        }
        const oldCounter = favoritesLink.querySelector('.favorites-counter');
        if (oldCounter) oldCounter.remove();
        if (count > 0) {
            const counterSpan = document.createElement('span');
            counterSpan.className = 'favorites-counter';
            counterSpan.textContent = ` (${count})`;
            favoritesLink.appendChild(counterSpan);
        }
    }
}

//  Проверка авторизации 
const userId = localStorage.getItem('userId');
async function loadOrders() {
    const ordersList = document.getElementById('ordersList');
    const noOrders = document.getElementById('noOrders');

    if (!userId) {
        // Неавторизован – показываем приглашение
        ordersList.innerHTML = `
                    <div class="welcome-message">
                        <i class="fas fa-user-lock"></i>
                        <h3>Доступ ограничен</h3>
                        <p>Пожалуйста, войдите или зарегистрируйтесь, чтобы просматривать историю заказов.</p>
                        <a href="${window.authorizationUrl}" class="btn">Войти</a>
                        <a href="${window.registrationUrl}" class="btn">Зарегистрироваться</a>
                    </div>
                `;
        noOrders.style.display = 'none';
        return;
    }
}

// Инициализация
document.addEventListener('DOMContentLoaded', function () {
    updateCartCount();
    updateFavoritesCounter();
    loadOrders();
});
