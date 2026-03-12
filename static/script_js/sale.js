let allProducts = [];

document.addEventListener('DOMContentLoaded', function () {
    updateFavoritesCounter(); // обновляем счётчик избранного
    loadSaleProducts();
});

// Загрузка товаров со скидкой
async function loadSaleProducts() {
    try {
        console.log('Загрузка товаров со скидкой...');
        const response = await fetch('http://127.0.0.1:5000/api/sale');

        if (!response.ok) {
            throw new Error(`HTTP ошибка ${response.status}`);
        }

        let result = await response.json();

        if (!result.success) {
            throw new Error('Ошибка сервера');
        }

        allProducts = result.data;
        console.log('Товары со скидкой загружены:', allProducts.length);

        renderProducts(allProducts);
        populateBrandFilter(allProducts);
        setupEventListeners();
        updateCartCount();
        updateFavoritesCounter();

    } catch (error) {
        console.error('Ошибка при загрузке товаров со скидкой:', error);
        const productsList = document.getElementById('productsList');
        if (productsList) {
            productsList.innerHTML = '<div class="no-products">Ошибка загрузки товаров. Пожалуйста, попробуйте позже.</div>';
        }
    }
}

// Заполнение фильтра по брендам
function populateBrandFilter(products) {
    const brandFilter = document.getElementById('brandFilter');
    if (!brandFilter) return;

    const brands = [...new Set(products.map(p => p.brand))].sort();

    while (brandFilter.options.length > 1) {
        brandFilter.remove(1);
    }

    brands.forEach(brand => {
        const option = document.createElement('option');
        option.value = brand;
        option.textContent = brand;
        brandFilter.appendChild(option);
    });
}

// Настройка обработчиков фильтров
function setupEventListeners() {
    const brandFilter = document.getElementById('brandFilter');
    const priceFilter = document.getElementById('priceFilter');
    if (brandFilter) brandFilter.addEventListener('change', filterProducts);
    if (priceFilter) priceFilter.addEventListener('change', sortProducts);
}

// Фильтрация по бренду
function filterProducts() {
    const selectedBrand = document.getElementById('brandFilter')?.value || '';
    let filtered = allProducts;

    if (selectedBrand) {
        filtered = filtered.filter(product => product.brand === selectedBrand);
    }

    renderProducts(filtered);
}

// Сортировка по цене (с учётом скидки)
function sortProducts() {
    const sortValue = document.getElementById('priceFilter')?.value || '';
    let sorted = [...allProducts];

    if (sortValue === 'asc') {
        sorted.sort((a, b) => {
            const priceA = a.discount > 0 ? a.price * (1 - a.discount / 100) : a.price;
            const priceB = b.discount > 0 ? b.price * (1 - b.discount / 100) : b.price;
            return priceA - priceB;
        });
    } else if (sortValue === 'desc') {
        sorted.sort((a, b) => {
            const priceA = a.discount > 0 ? a.price * (1 - a.discount / 100) : a.price;
            const priceB = b.discount > 0 ? b.price * (1 - b.discount / 100) : b.price;
            return priceB - priceA;
        });
    }

    renderProducts(sorted);
}

// Создание карточки товара
function createProductCard(product) {
    const isFavorite = favoritesManager.isFavorite(product.id);
    const priceFormatted = product.price.toLocaleString('ru-RU');
    const hasDiscount = product.discount > 0;

    // Цена с учетом скидки
    const finalPrice = hasDiscount ?
        (product.price * (1 - product.discount / 100)).toFixed(2) :
        product.price;

    const finalPriceFormatted = Number(finalPrice).toLocaleString('ru-RU', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });

    const discountAmount = (product.price - finalPrice).toFixed(2);
    const discountAmountFormatted = Number(discountAmount).toLocaleString('ru-RU', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });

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

    const specsHtml = Object.entries(fieldLabels)
        .filter(([key]) => product[key] && product[key] !== '' && product[key] !== '-')
        .map(([key, label]) => `
            <div class="spec-item">
                <div class="spec-label">${label}</div>
                <div class="spec-value">${product[key]}</div>
            </div>
        `).join('');

    return `
        <div class="product-card-detail" data-id="${product.id}">
            <button class="favorite-btn ${isFavorite ? 'active' : ''}" 
                    data-id="${product.id}" 
                    title="${isFavorite ? 'Удалить из избранного' : 'Добавить в избранное'}">
                <i class="${isFavorite ? 'fas' : 'far'} fa-heart"></i>
            </button>
            
            <div class="product-header">
                <div class="product-image-container">
                    <img src="${product.image_url}" alt="${product.name}" class="product-image">
                </div>
                
                <div class="product-basic-info">
                    <div class="product-brand">${product.brand}</div>
                    <h3 class="product-name">${product.name}</h3>
                    <p class="product-description-short">
                        ${product.description ? product.description.substring(0, 200) : ''}
                    </p>
                    
                    <div class="product-price-section">
                        <div>
                            <div class="current-price">${finalPriceFormatted} ₽</div>
                            <div style="color: #ccc; font-size: 0.9rem; margin-top: 5px;">
                                Экономия: ${discountAmountFormatted} ₽
                            </div>
                        </div>
                        <div class="old-price">${priceFormatted} ₽</div>
                        <div class="discount-badge">-${product.discount}%</div>
                    </div>
                    
                    <div class="product-actions">
                        <button class="add-to-cart-btn" data-id="${product.id}">
                            <i class="fas fa-cart-plus"></i> Купить со скидкой
                        </button>
                        <button class="details-btn" onclick="toggleDetails(${product.id})">
                            <i class="fas fa-info-circle"></i> Подробнее
                        </button>
                    </div>
                </div>
            </div>
            
            <div class="product-details" id="details-${product.id}">
                <h4 class="specs-title">Технические характеристики</h4>
                <div class="specs-grid">
                    ${specsHtml}
                </div>
                
                ${product.description ? `
                    <div class="full-description">
                        <div class="spec-label">Полное описание</div>
                        <div class="spec-value">${product.description}</div>
                    </div>
                ` : ''}
            </div>
        </div>
    `;
}

// Переключение отображения деталей
function toggleDetails(productId) {
    const detailsElement = document.getElementById(`details-${productId}`);
    if (detailsElement) {
        detailsElement.classList.toggle('show');
    }
}

// Отрисовка списка товаров
function renderProducts(products) {
    const productsList = document.getElementById('productsList');
    if (!productsList) return;

    if (products.length === 0) {
        productsList.innerHTML = '<div class="no-products">В данный момент нет товаров со скидкой</div>';
        return;
    }

    productsList.innerHTML = products.map(product => createProductCard(product)).join('');

    attachEventListeners();
}

// Привязка обработчиков к кнопкам
function attachEventListeners() {
    document.querySelectorAll('.add-to-cart-btn').forEach(button => {
        button.addEventListener('click', function () {
            const productId = parseInt(this.getAttribute('data-id'));
            const product = allProducts.find(p => p.id === productId);
            if (product) {
                addToCart(product);
            }
        });
    });

    document.querySelectorAll('.favorite-btn').forEach(button => {
        button.addEventListener('click', function (e) {
            e.preventDefault();
            const productId = parseInt(this.getAttribute('data-id'));
            const product = allProducts.find(p => p.id === productId);

            if (product) {
                if (favoritesManager.isFavorite(productId)) {
                    favoritesManager.remove(productId);
                    this.innerHTML = '<i class="far fa-heart"></i>';
                    this.classList.remove('active');
                    showNotification(`${product.name} удален из избранного`);
                } else {
                    if (favoritesManager.add(product)) {
                        this.innerHTML = '<i class="fas fa-heart"></i>';
                        this.classList.add('active');
                        showNotification(`${product.name} добавлен в избранное`);
                    }
                }
                updateFavoritesCounter();
            }
        });
    });
}

// Добавление товара в корзину с учётом скидки
function addToCart(product) {
    let cart = getCart();
    const existingItem = cart.find(item => item.id === product.id);

    const discountPrice = product.discount > 0
        ? product.price * (1 - product.discount / 100)
        : product.price;

    if (existingItem) {
        existingItem.quantity += 1;
        existingItem.price = discountPrice;
        existingItem.discount = product.discount;
        existingItem.originalPrice = product.price;
    } else {
        cart.push({
            id: product.id,
            name: product.name,
            price: discountPrice,
            originalPrice: product.price,
            image: product.image_url,
            discount: product.discount,
            quantity: 1
        });
    }

    saveCart(cart);
    updateCartCount();

    const discountAmount = product.price - discountPrice;
    showNotification(`${product.name} добавлен в корзину! Цена со скидкой ${discountPrice.toLocaleString('ru-RU', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    })} ₽ (экономия ${discountAmount.toLocaleString('ru-RU', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    })} ₽)`);
}