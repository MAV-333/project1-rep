// DOM элементы
const orderItems = document.getElementById('orderItems');
const placeOrderBtn = document.getElementById('placeOrderBtn');
const checkoutForm = document.getElementById('checkoutForm');
const successModal = document.getElementById('successModal');
const totalItems = document.getElementById('totalItems');
const subtotal = document.getElementById('subtotal');
const totalAmount = document.getElementById('totalAmount');
const orderNumber = document.getElementById('orderNumber');
const continueShoppingBtn = document.getElementById('continueShoppingBtn');

// Запуск при загрузке страницы
document.addEventListener('DOMContentLoaded', function () {
    loadOrderItems();
    setupEventListeners();
    updateCartCount();
    updateFavoritesCounter();
});

// Загрузка товаров из корзины
function loadOrderItems() {
    const cart = getCart();

    if (cart.length === 0) {
        orderItems.innerHTML = `
            <div class="empty-order">
                <i class="fas fa-shopping-cart"></i>
                <h3>Корзина пуста</h3>
                <p>Добавьте товары для оформления заказа</p>
                <a href="${window.catalogUrl}" class="back-to-cart">В каталог</a>
            </div>
        `;
        placeOrderBtn.disabled = true;
        updateOrderSummary();
        return;
    }

    // Показываем товары
    cart.forEach(item => {
        const orderItem = document.createElement('div');
        orderItem.className = 'order-item';
        orderItem.innerHTML = `
            <img src="${item.image || '#'}" alt="${item.name}" class="order-item-image">
            <div class="order-item-details">
                <div class="order-item-name">${item.name}</div>
                <div class="order-item-meta">
                    <span>${item.quantity} × ${formatPrice(item.price)} ₽</span>
                    <span>${formatPrice(item.price * item.quantity)} ₽</span>
                </div>
            </div>
        `;
        orderItems.appendChild(orderItem);
    });

    updateOrderSummary();
}

// Обновление суммы заказа
function updateOrderSummary() {
    const cart = getCart();
    const totalItemsCount = cart.reduce((sum, item) => sum + item.quantity, 0);
    const subtotalAmount = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);

    totalItems.textContent = `${totalItemsCount} шт.`;
    subtotal.textContent = `${formatPrice(subtotalAmount)} ₽`;
    totalAmount.textContent = `${formatPrice(subtotalAmount)} ₽`;
}

// Настройка обработчиков
function setupEventListeners() {
    placeOrderBtn.addEventListener('click', placeOrder);

    continueShoppingBtn.addEventListener('click', function () {
        window.location.href = window.catalogUrl;
    });
}

// Оформление заказа
async function placeOrder() {
    // Проверяем форму
    const fullName = document.getElementById('fullName').value;
    const phone = document.getElementById('phone').value;
    const email = document.getElementById('email').value;
    const agreeTerms = document.getElementById('agreeTerms').checked;

    if (!fullName || !phone || !email) {
        alert('Заполните ФИО, телефон и email');
        return;
    }
    if (!agreeTerms) {
        alert('Необходимо дать согласие на обработку персональных данных');
        return;
    }

    // Проверяем корзину
    const cart = getCart();
    if (cart.length === 0) {
        alert('Корзина пуста');
        return;
    }

    // Показываем загрузку
    placeOrderBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Отправка...';
    placeOrderBtn.disabled = true;

    // Получаем данные пользователя из localStorage
    const user = JSON.parse(localStorage.getItem('user') || 'null');
    const orderData = {
        fullName: fullName,
        phone: phone,
        email: email,
        userId: user ? user.id : null,
        city: document.getElementById('city').value || '',
        address: document.getElementById('address').value || '',
        paymentMethod: document.getElementById('paymentMethod').value,
        deliveryMethod: document.getElementById('deliveryMethod').value,
        comments: document.getElementById('comments').value || '',
        agreeTerms: document.getElementById('agreeTerms').checked,
        subscribe: document.getElementById('subscribe').checked,
        total: cart.reduce((sum, item) => sum + (item.price * item.quantity), 0),
        itemsCount: cart.reduce((sum, item) => sum + item.quantity, 0),
        items: cart.map(item => ({
            id: item.id,
            name: item.name,
            price: item.price,
            quantity: item.quantity
        }))
    };

    try {
        const response = await fetch('http://127.0.0.1:5000/api/orders', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(orderData)
        });

        const result = await response.json();

        if (result.success) {
            // Успешно – очищаем корзину и показываем сообщение
            localStorage.removeItem('cart');
            loadOrderItems();
            updateOrderSummary();
            updateCartCount();

            orderNumber.innerHTML = `
                Номер вашего заказа: <strong>#${result.order_number}</strong><br>
                Дата оформления: <strong>${result.created_at}</strong>
            `;
            successModal.style.display = 'flex';
        } else {
            alert('Ошибка: ' + result.error);
        }
    } catch (error) {
        console.error('Ошибка:', error);
        alert('Ошибка соединения. Попробуйте позже.');
    } finally {
        placeOrderBtn.innerHTML = '<i class="fas fa-check-circle"></i> Подтвердить заказ';
        placeOrderBtn.disabled = false;
    }
}

// Закрытие модального окна при клике вне его
window.addEventListener('click', function (event) {
    if (event.target === successModal) {
        successModal.style.display = 'none';
    }
});