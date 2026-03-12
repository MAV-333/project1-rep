document.addEventListener('DOMContentLoaded', function () {
    updateCartCount();
    updateFavoritesCounter();
    checkAuthAndLoadProfile();

    // Закрытие модального окна отслеживания
    const modal = document.getElementById('trackModal');
    if (modal) {
        document.addEventListener('click', function (e) {
            if (e.target.classList.contains('close-modal')) {
                modal.style.display = 'none';
            }
        });
        window.addEventListener('click', function (e) {
            if (e.target === modal) {
                modal.style.display = 'none';
            }
        });
    }
});

// Проверка авторизации и загрузка профиля
function checkAuthAndLoadProfile() {
    const user = getUser();
    const container = document.getElementById('profileContainer');

    if (!user) {
        container.innerHTML = `
            <div class="unauthorized-message">
                <i class="fas fa-user-lock"></i>
                <h3>Доступ ограничен</h3>
                <p>Пожалуйста, войдите или зарегистрируйтесь, чтобы просматривать личный кабинет.</p>
                <a href="${window.authorizationUrl}" class="btn">Вход / Регистрация</a>
            </div> 
        `;
        return;
    }

    loadUserProfile(user);
    loadUserOrders(user.id);
}

// Отображение информации о пользователе
function loadUserProfile(user) {
    const container = document.getElementById('profileContainer');
    if (!document.querySelector('.profile-header')) {
        const headerHtml = `
            <div class="profile-header">
                <div class="profile-avatar">
                    <i class="fas fa-user"></i>
                </div>
                <div class="profile-info">
                    <h2>${user.name || 'Пользователь'}</h2>
                    <p>${user.email || ''}</p>
                </div>
            </div>
            <h3 class="orders-title">История заказов</h3>
            <div id="ordersList" class="orders-list"></div>
        `;
        container.innerHTML = headerHtml;
    }
}

// Загрузка заказов пользователя с сервера
async function loadUserOrders(userId) {
    const ordersList = document.getElementById('ordersList');
    if (!ordersList) return;

    ordersList.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Загрузка заказов...</div>';

    try {
        const response = await fetch(`http://127.0.0.1:5000/api/user/orders?userId=${userId}`);
        const result = await response.json();

        if (result.success) {
            displayOrders(result.data);
        } else {
            ordersList.innerHTML = '<p class="error">Не удалось загрузить заказы</p>';
        }
    } catch (error) {
        console.error('Ошибка загрузки заказов:', error);
        ordersList.innerHTML = '<p class="error">Ошибка соединения с сервером</p>';
    }
}

// Отображение списка заказов
function displayOrders(orders) {
    const ordersList = document.getElementById('ordersList');
    if (!ordersList) return;

    if (orders.length === 0) {
        ordersList.innerHTML = '<p>У вас пока нет заказов.</p>';
        return;
    }

    let html = '';
    orders.forEach(order => {
        const statusClass = getStatusClass(order.status);
        html += `
            <div class="order-card" data-order-id="${order.id}">
                <div class="order-header" onclick="toggleOrderDetails(this)">
                    <span class="order-number">Заказ №${order.order_number}</span>
                    <span class="order-date">${order.created_at}</span>
                    <span class="order-status ${statusClass}">${getStatusText(order.status)}</span>
                    <i class="fas fa-chevron-down expand-icon"></i>
                </div>
                <div class="order-summary">
                    <span>Сумма: <span class="order-total">${formatPrice(order.total)} ₽</span></span>
                </div>
                <div class="order-details"></div>
                <button class="track-btn" data-id="${order.id}" data-number="${order.order_number}">Отследить</button>
            </div>
        `;
    });
    ordersList.innerHTML = html;

    orders.forEach(order => {
        loadOrderItems(order.id);
    });

    document.querySelectorAll('.track-btn').forEach(btn => {
        btn.addEventListener('click', function () {
            const orderId = this.getAttribute('data-id');
            const orderNumber = this.getAttribute('data-number');
            trackOrder(orderId, orderNumber);
        });
    });
}

// Загрузка состава заказа
async function loadOrderItems(orderId) {
    try {
        const response = await fetch(`http://127.0.0.1:5000/api/orders/${orderId}/items`);
        const result = await response.json();

        const card = document.querySelector(`.order-card[data-order-id="${orderId}"]`);
        if (!card) {
            console.warn(`Карточка заказа ${orderId} не найдена`);
            return;
        }

        const detailsDiv = card.querySelector('.order-details');
        if (!detailsDiv) {
            console.warn(`Блок деталей для заказа ${orderId} не найден`);
            return;
        }

        if (result.success && result.data.length > 0) {
            let itemsHtml = '<ul class="order-items-list">';
            result.data.forEach(item => {
                itemsHtml += `<li><span>${item.product_name} x${item.quantity}</span><span>${formatPrice(item.total_price)} ₽</span></li>`;
            });
            itemsHtml += '</ul>';
            detailsDiv.innerHTML = itemsHtml;
        } else {
            detailsDiv.innerHTML = '<p>Нет данных о составе</p>';
        }
    } catch (error) {
        console.error('Ошибка загрузки состава заказа:', error);
    }
}

// Отслеживание заказа
async function trackOrder(orderId, orderNumber) {
    try {
        const response = await fetch(`http://127.0.0.1:5000/api/order/${orderId}/track`);
        const result = await response.json();
        if (result.success) {
            const modal = document.getElementById('trackModal');
            document.getElementById('trackOrderNumber').textContent = orderNumber;
            const infoDiv = document.getElementById('trackingInfo');
            const tracking = result.tracking;
            let updatesHtml = '';
            if (tracking.updates && tracking.updates.length > 0) {
                updatesHtml = tracking.updates.map(up => `
                    <div class="tracking-update">
                        <div class="date">${up.date}</div>
                        <div class="status">${up.status}</div>
                        <div class="desc">${up.description}</div>
                    </div>
                `).join('');
            } else {
                updatesHtml = '<p>Нет данных о перемещении</p>';
            }
            infoDiv.innerHTML = `
                <p><strong>Текущий статус:</strong> ${tracking.current_status}</p>
                <h3>Этапы доставки:</h3>
                ${updatesHtml}
            `;
            modal.style.display = 'flex';
        } else {
            alert('Ошибка: ' + result.error);
        }
    } catch (error) {
        console.error(error);
        alert('Ошибка соединения');
    }
}

// Вспомогательные функции
function toggleOrderDetails(header) {
    const card = header.closest('.order-card');
    const details = card.querySelector('.order-details');
    details.classList.toggle('active');
    header.classList.toggle('expanded');
}

function getStatusClass(status) {
    const map = {
        'new': 'status-new',
        'processing': 'status-processing',
        'shipped': 'status-shipped',
        'delivered': 'status-delivered',
        'cancelled': 'status-cancelled'
    };
    return map[status] || 'status-new';
}

function getStatusText(status) {
    const map = {
        'new': 'Новый',
        'processing': 'В обработке',
        'shipped': 'Отправлен',
        'delivered': 'Доставлен',
        'cancelled': 'Отменён'
    };
    return map[status] || status;
}