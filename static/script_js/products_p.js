// Инициализация страницы товаров
document.addEventListener('DOMContentLoaded', function () {
    loadProducts();
    // updateCartCount и updateFavoritesCounter вызываются в общем файле
});

let productsData = []; // Объявляем переменную для хранения товаров

async function loadProducts() {
    try {
        console.log('Начинаю загрузку товаров...');
        const response = await fetch('http://127.0.0.1:5000/api/top');
        if (!response.ok) {
            throw new Error(`HTTP ошибка ${response.status}`);
        }
        let products = await response.json();
        if (!products.success) {
            throw new Error('Ошибка сервера');
        }
        console.log(products);
        productsData = products.data;
        console.log('Товары загружены:', productsData);
        renderProducts(productsData);
        updateCartCount();
        updateFavoritesCounter();
    }
    catch (error) {
        console.error('Ошибка при загрузке товаров:', error);
    }
}

// DOM элементы
const productsGrid = document.getElementById('productsGrid');
const notification = document.getElementById('notification');

// Функция для создания карточки товара с сердечком
function createProductCard(product) {
    const isFavorite = favoritesManager.isFavorite(product.id); // глобальный favoritesManager

    // Форматирование цен
    const priceFormatted = product.price.toLocaleString('ru-RU', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    });

    const hasDiscount = product.discount > 0;
    let finalPrice = product.price;
    if (hasDiscount) {
        finalPrice = product.discountPrice || (product.price * (1 - product.discount / 100));
    }
    const finalPriceFormatted = finalPrice.toLocaleString('ru-RU', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    });

    // ---------- ПОЛНЫЙ СПИСОК ХАРАКТЕРИСТИК ----------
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

    const charsHTML = fieldsOrder.map(key => {
        const label = fieldLabels[key];
        let value = product[key];
        if (value === null || value === undefined || value === '') {
            value = '—';
        }
        return `<p class="product-char"><span class="char-label">${label}:</span> <span class="char-value">${value}</span></p>`;
    }).join('');

    return `
        <div class="product-card" data-id="${product.id}">
            <div class="product">
                <button class="favorite-btn ${isFavorite ? 'active' : ''}" 
                        data-id="${product.id}" 
                        style="position: absolute; top: 10px; right: 10px; background: white; border: none; width: 40px; height: 40px; border-radius: 50%; cursor: pointer; font-size: 20px; z-index: 10; box-shadow: 0 2px 5px rgba(0,0,0,0.2);">
                    <i class="${isFavorite ? 'fas' : 'far'} fa-heart" style="color: ${isFavorite ? '#ff0000' : 'white'}; -webkit-text-stroke: 0.5px #000;"></i>
                </button>
                <div class="product-img"> 
                    <img src="${product.image_url}" alt="${product.name}" loading="lazy">
                </div>
                <div class="product-info">
                    <h3 class="product-name">${product.name}</h3>
                    ${charsHTML}
                    <div class="product-footer">
                        <div class="product-price">
                            ${finalPriceFormatted} ₽
                            ${hasDiscount ? `<br><span style="text-decoration: line-through; font-size: 0.9em; color: #999;">${priceFormatted} ₽</span>` : ''}
                            ${hasDiscount ? `<span style="background: #ff5722; color: white; padding: 2px 8px; border-radius: 10px; font-size: 0.8em; margin-left: 8px;">-${product.discount}%</span>` : ''}
                        </div>
                        <button class="add-to-cart" data-id="${product.id}">
                            <i class="fas fa-cart-plus"></i> В корзину
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
}

// Функция отрисовки карточек
function renderProducts(productsData) {
    productsGrid.innerHTML = '';

    productsData.forEach(product => {
        const productCard = document.createElement('div');
        productCard.className = 'product-card';
        productCard.innerHTML = createProductCard(product);
        productsGrid.appendChild(productCard);
    });

    // Обработчики для кнопок "В корзину"
    document.querySelectorAll('.add-to-cart').forEach(button => {
        button.addEventListener('click', function () {
            const productId = parseInt(this.getAttribute('data-id'));
            addToCart(productId);
        });
    });

    // Обработчики для кнопок избранного
    document.querySelectorAll('.favorite-btn').forEach(button => {
        button.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();

            const productId = parseInt(this.getAttribute('data-id'));
            const product = productsData.find(p => p.id === productId);

            if (product) {
                if (favoritesManager.isFavorite(productId)) {
                    favoritesManager.remove(productId);
                    this.innerHTML = '<i class="far fa-heart" style="color: #000000"></i>';
                    this.classList.remove('active');
                    showFavoriteNotification(`${product.name} удален из избранного`);
                } else {
                    if (favoritesManager.add(product)) {
                        this.innerHTML = '<i class="fas fa-heart" style="color: #ff0000"></i>';
                        this.classList.add('active');
                        showFavoriteNotification(`${product.name} добавлен в избранное`);
                    }
                }
                updateFavoritesCounter();
            }
        });
    });
}

// Функция добавления товара в корзину с учетом скидки
function addToCart(productId) {
    const product = productsData.find(p => p.id === productId);
    let cart = getCart();

    if (!product) {
        console.error('Товар не найден:', productId);
        return;
    }

    const hasDiscount = product.discount > 0;
    const finalPrice = hasDiscount ?
        (product.discountPrice || product.price * (1 - product.discount / 100)) :
        product.price;

    const existingItem = cart.find(item => item.id === productId);

    if (existingItem) {
        existingItem.quantity += 1;
        existingItem.price = finalPrice;
        existingItem.discount = product.discount || 0;
        existingItem.originalPrice = product.price;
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
    updateCartCount();

    if (hasDiscount) {
        showNotification(`${product.name} добавлен в корзину! Цена со скидкой ${finalPrice.toLocaleString('ru-RU')} ₽`);
    } else {
        showNotification(`${product.name} добавлен в корзину!`);
    }
}

// Функция показа уведомления для избранного (оставляем, так как она специфична)
function showFavoriteNotification(message) {
    if (!notification) return;

    const textSpan = notification.querySelector('span');
    if (textSpan) {
        textSpan.textContent = message;
    }

    notification.classList.add('show');

    setTimeout(() => {
        notification.classList.remove('show');
    }, 2000);
}