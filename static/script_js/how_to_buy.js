// Запуск при загрузке страницы
document.addEventListener('DOMContentLoaded', function () {
    updateCartCount();
    updateFavoritesCounter();
    loadHowToBuyContent();

    // Делегирование событий для ссылок внутри загруженного контента с классом call-request-trigger
    const container = document.getElementById('how-to-buy-container');
    if (container) {
        container.addEventListener('click', function (e) {
            const trigger = e.target.closest('.call-request-trigger');
            if (trigger) {
                e.preventDefault();

                const modal = document.getElementById('callModal');
                if (modal) modal.classList.add('show');
            }
        });
    }
});

// Загрузка и рендеринг контента страницы "Как купить"
async function loadHowToBuyContent() {
    const container = document.getElementById('how-to-buy-container');
    if (!container) return;

    try {
        const response = await fetch('http://127.0.0.1:5000/api/how-to-buy');
        const result = await response.json();
        if (result.success && result.data) {
            renderHowToBuy(result.data);
        } else {
            container.innerHTML = '<p class="error">Ошибка загрузки контента</p>';
        }
    } catch (error) {
        console.error('Ошибка загрузки how-to-buy:', error);
        container.innerHTML = '<p class="error">Не удалось загрузить информацию. Попробуйте позже.</p>';
    }
}

function renderHowToBuy(data) {
    // Группируем по секциям
    const sections = {};
    data.forEach(item => {
        if (!sections[item.section]) {
            sections[item.section] = [];
        }
        sections[item.section].push(item);
    });

    const container = document.getElementById('how-to-buy-container');
    container.innerHTML = ''; // очищаем

    // Порядок секций
    const sectionOrder = ['order', 'payment', 'delivery', 'regions'];
    for (const sectionName of sectionOrder) {
        const items = sections[sectionName];
        if (!items) continue;

        const sectionDiv = document.createElement('div');
        sectionDiv.className = 'info-block';

        let paymentMethodsContainer = null;

        items.sort((a, b) => a.order - b.order).forEach(item => {
            const { type, content, icon } = item;
            if (type === 'section_heading') {
                const h2 = document.createElement('h2');
                const i = document.createElement('i');
                i.className = `fas ${icon}`;
                h2.appendChild(i);
                h2.appendChild(document.createTextNode(' ' + content));
                sectionDiv.appendChild(h2);
            } else if (type === 'subsection_heading') {
                const h3 = document.createElement('h3');
                const i = document.createElement('i');
                i.className = `fas ${icon}`;
                i.style.marginRight = '8px';
                h3.appendChild(i);
                h3.appendChild(document.createTextNode(content));
                sectionDiv.appendChild(h3);
            } else if (type === 'paragraph') {
                const p = document.createElement('p');
                p.innerHTML = content;
                sectionDiv.appendChild(p);
            } else if (type === 'payment_method_item') {
                if (!paymentMethodsContainer) {
                    paymentMethodsContainer = document.createElement('div');
                    paymentMethodsContainer.className = 'payment-methods';
                    sectionDiv.appendChild(paymentMethodsContainer);
                }
                const span = document.createElement('span');
                span.className = 'payment-method-item';
                span.textContent = content;
                paymentMethodsContainer.appendChild(span);
            } else if (type === 'highlight') {
                const span = document.createElement('span');
                span.className = 'highlight';
                span.innerHTML = content;
                const p = document.createElement('p');
                p.appendChild(span);
                sectionDiv.appendChild(p);
            }
        });

        container.appendChild(sectionDiv);
    }
}