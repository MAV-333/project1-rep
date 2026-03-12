// Инициализация страницы корзины
document.addEventListener('DOMContentLoaded', function () {
    renderCart();
});

// Функция отображения корзины
function renderCart() {
    const cart = getCart();
    const cartItems = document.getElementById('cartItems');
    const cartSummary = document.getElementById('cartSummary');

    if (!cartItems || !cartSummary) return;

    cartItems.innerHTML = '';

    if (cart.length === 0) {
        cartItems.innerHTML = `
            <div class="empty-cart">
                <i class="fas fa-shopping-cart"></i>
                <h2>Ваша корзина пуста</h2>
                <p>Добавьте товары из каталога</p>
                <a href="${window.catalogUrl}" class="back-to-cart">Перейти в каталог</a>
            </div>
        `;
        cartSummary.innerHTML = '';
        return;
    }

    // Отображаем товары в корзине
    cart.forEach(item => {
        const cartItem = document.createElement('div');
        cartItem.className = 'cart-item';

        const hasDiscount = item.discount && item.discount > 0;
        const originalPrice = item.originalPrice || item.price;

        cartItem.innerHTML = `
            <img src="${item.image}" alt="${item.name}" class="cart-item-image">
            <div class="cart-item-details">
                <div class="cart-item-name">${item.name}</div>
                <div class="cart-item-price">
                    ${formatPrice(item.price)} ₽
                    ${hasDiscount ? `
                        <br>
                        <span style="text-decoration: line-through; font-size: 0.9em; color: #999;">
                            ${formatPrice(originalPrice)} ₽
                        </span>
                        <span style="background: #ff5722; color: white; padding: 2px 8px; border-radius: 16px; font-size: 0.8em; margin-left: 8px;">
                            -${item.discount}%
                        </span>
                    ` : ''}
                </div>
            </div>
            <div class="cart-item-controls">
                <div class="quantity-control">
                    <button class="quantity-btn minus" data-id="${item.id}">-</button>
                    <span class="quantity">${item.quantity}</span>
                    <button class="quantity-btn plus" data-id="${item.id}">+</button>
                </div>
                <button class="remove-item" data-id="${item.id}">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        `;

        cartItems.appendChild(cartItem);
    });

    // Добавляем обработчики событий для элементов корзины
    document.querySelectorAll('.quantity-btn.minus').forEach(button => {
        button.addEventListener('click', function () {
            const productId = parseInt(this.getAttribute('data-id'));
            updateQuantity(productId, -1);
        });
    });

    document.querySelectorAll('.quantity-btn.plus').forEach(button => {
        button.addEventListener('click', function () {
            const productId = parseInt(this.getAttribute('data-id'));
            updateQuantity(productId, 1);
        });
    });

    document.querySelectorAll('.remove-item').forEach(button => {
        button.addEventListener('click', function () {
            const productId = parseInt(this.getAttribute('data-id'));
            removeFromCart(productId);
        });
    });

    // Отображаем итоговую информацию
    renderCartSummary();
}

// Функция отображения итоговой информации в корзине
function renderCartSummary() {
    const cart = getCart();
    const total = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0);
    const cartSummary = document.getElementById('cartSummary');

    cartSummary.innerHTML = `
        <div class="total-price">Итого: ${formatPrice(total)} ₽</div>
        <div style="margin-bottom: 20px; color: white; font-size: 20px;">Товаров в корзине: ${totalItems}</div>
        <button class="checkout-btn" id="checkoutBtn">
            <i class="fas fa-credit-card"></i> Оформить заказ
        </button>
    `;

    document.getElementById('checkoutBtn').addEventListener('click', function () {
        window.location.href = '/making_an_order';
    });
}

// Функция обновления количества товара в корзине
function updateQuantity(productId, change) {
    let cart = getCart();
    const itemIndex = cart.findIndex(item => item.id === productId);

    if (itemIndex !== -1) {
        cart[itemIndex].quantity += change;

        if (cart[itemIndex].quantity <= 0) {
            cart.splice(itemIndex, 1);
        }

        saveCart(cart);
        updateCartCount();
        renderCart();
    }
}

// Функция удаления товара из корзины
function removeFromCart(productId) {
    let cart = getCart();
    cart = cart.filter(item => item.id !== productId);
    saveCart(cart);
    updateCartCount();
    renderCart();
}