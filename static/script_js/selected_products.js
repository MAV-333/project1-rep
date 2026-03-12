
// Отображение избранных товаров
async function displayFavorites() {
    const favoritesGrid = document.getElementById('favoritesGrid');
    if (!favoritesGrid) return;

    // Получаем массив избранного через общий метод getAll()
    const favorites = favoritesManager.getAll();

    // Обновляем счётчики 
    updateFavoritesCounter();
    updateCartCount();

    if (favorites.length === 0) {
        favoritesGrid.innerHTML = `
            <div class="empty-favorites" style="grid-column: 1 / -1;">
                <i class="fas fa-heart"></i>
                <h2>В избранном пока ничего нет</h2>
                <p>Добавляйте понравившиеся товары, нажимая на сердечко на главной странице</p>
                <a href="${window.catalogUrl}" class="btn-browse">Перейти к покупкам</a>
            </div>
        `;
        return;
    }

    //  ПОЛНЫЙ СПИСОК ХАРАКТЕРИСТИК 
    const fieldLabels = {
        'frame': 'Рама',
        'engine_type': 'Тип двигателя',
        'engine_capacity': 'Объем двигателя, см³',
        'cooling_system': 'Система охлаждения',
        'max_power': 'Максимальная мощность, л.с.',
        'fuel_system': 'Система питания',
        'starting_system': 'Система запуска',
        'transmission': 'Трансмиссия',
        'drive': 'Привод',
        'front_suspension': 'Передняя подвеска',
        'rear_suspension': 'Задняя подвеска',
        'brakes_front_rear': 'Тормоза (перед/зад)',
        'tires_front_rear': 'Шины (перед/зад)',
        'wheels_front_rear': 'Колеса (перед/зад)',
        'dimensions_seat_height': 'Габариты / Высота седла, мм',
        'wheelbase': 'Колесная база, мм',
        'dry_weight': 'Сухой вес, кг',
        'fuel_capacity': 'Емкость топливного бака, л'
    };

    const fieldsOrder = [
        'frame', 'engine_type', 'engine_capacity', 'cooling_system', 'max_power',
        'fuel_system', 'starting_system', 'transmission', 'drive', 'front_suspension',
        'rear_suspension', 'brakes_front_rear', 'tires_front_rear', 'wheels_front_rear',
        'dimensions_seat_height', 'wheelbase', 'dry_weight', 'fuel_capacity'
    ];

    favoritesGrid.innerHTML = '';

    favorites.forEach(product => {
        const hasDiscount = product.discount && product.discount > 0;
        const finalPrice = calculateFinalPrice(product);
        const finalPriceFormatted = finalPrice.toLocaleString('ru-RU', {
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        });
        const originalPriceFormatted = product.price.toLocaleString('ru-RU', {
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        });

        // Генерируем строки характеристик
        const charsHTML = fieldsOrder.map(key => {
            const label = fieldLabels[key];
            let value = product[key];
            if (value === null || value === undefined || value === '') {
                value = '—';
            }
            return `<div class="favorite-char">
                        <span class="favorite-char-label">${label}:</span>
                        <span class="favorite-char-value">${value}</span>
                    </div>`;
        }).join('');

        const card = document.createElement('div');
        card.className = 'favorite-card';
        card.dataset.id = product.id;

        card.innerHTML = `
            <div class="favorite-img">
                <img src="${product.image_url || 'https://via.placeholder.com/300x200?text=No+Image'}" alt="${product.name}">
            </div>
            <div class="favorite-info">
                <h3 class="favorite-name">${product.name}</h3>
                <div class="favorite-specs">
                    ${charsHTML}
                </div>
                <div class="price-with-discount">
                    <span class="current-price">${finalPriceFormatted} ₽</span>
                    ${hasDiscount ? `
                        <span class="original-price">${originalPriceFormatted} ₽</span>
                        <span class="discount-badge" style="background: #ff5722; color: white; padding: 2px 8px; border-radius: 15px; font-size: 0.8rem; display: inline-block; margin-top: 5px;">-${product.discount}%</span>
                    ` : ''}
                </div>
                <div class="favorite-actions">
                    <button class="btn-add-cart" data-id="${product.id}">
                        <i class="fas fa-shopping-cart"></i> В корзину
                    </button>
                    <button class="btn-remove-favorite" data-id="${product.id}">
                        <i class="fas fa-trash-alt"></i>
                    </button>
                </div>
            </div>
        `;

        favoritesGrid.appendChild(card);
    });

    // Обработчики для кнопок
    document.querySelectorAll('.btn-remove-favorite').forEach(button => {
        button.addEventListener('click', function () {
            const productId = parseInt(this.getAttribute('data-id'));
            favoritesManager.remove(productId);
            displayFavorites();
            showNotification('Товар удален из избранного');
        });
    });

    document.querySelectorAll('.btn-add-cart').forEach(button => {
        button.addEventListener('click', function () {
            const productId = parseInt(this.getAttribute('data-id'));
            const product = favorites.find(p => p.id === productId);
            if (product) {
                addToCart(product);
                showNotification(`${product.name} добавлен в корзину!`);
                updateCartCount();
            }
        });
    });
}

// Локальная функция добавления в корзину 
function addToCart(product) {
    let cart = getCart();
    const finalPrice = calculateFinalPrice(product);

    const existingItem = cart.find(item => item.id === product.id);

    if (existingItem) {
        existingItem.quantity += 1;
        existingItem.price = finalPrice;
        existingItem.originalPrice = product.price;
        existingItem.discount = product.discount || 0;
    } else {
        cart.push({
            id: product.id,
            name: product.name,
            price: finalPrice,
            originalPrice: product.price,
            image: product.image_url,
            discount: product.discount || 0,
            quantity: 1
        });
    }

    saveCart(cart);
}

// Инициализация страницы
document.addEventListener('DOMContentLoaded', function () {
    displayFavorites();
});