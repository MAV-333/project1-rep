document.addEventListener('DOMContentLoaded', function () {
    // Загрузка услуг из БД
    loadServices();

    // Обработка формы заявки
    const serviceForm = document.getElementById('serviceRequestForm');
    if (serviceForm) {
        serviceForm.addEventListener('submit', handleServiceRequest);
    }

    // Обновляем счётчики 
    updateCartCount();
    updateFavoritesCounter();
});

// Загрузка списка услуг с сервера
async function loadServices() {
    const container = document.getElementById('services-list');
    if (!container) return;

    try {
        const response = await fetch('http://127.0.0.1:5000/api/services');
        const result = await response.json();

        if (result.success && result.data) {
            renderServices(result.data);
        } else {
            container.innerHTML = '<p class="error">Ошибка загрузки услуг</p>';
        }
    } catch (error) {
        console.error('Ошибка загрузки услуг:', error);
        container.innerHTML = '<p class="error">Не удалось загрузить услуги. Попробуйте позже.</p>';
    }
}

// Отрисовка карточек услуг
function renderServices(services) {
    const container = document.getElementById('services-list');
    if (!services.length) {
        container.innerHTML = '<p>Услуги пока не добавлены.</p>';
        return;
    }

    let html = '';
    services.forEach(service => {
        html += `
            <div class="service-card">
                <div class="service-icon"><i class="fas ${service.icon}"></i></div>
                <div class="service-title">${service.title}</div>
                <div class="service-description">${service.description}</div>
            </div>
        `;
    });
    container.innerHTML = html;
}

// Отправка заявки на сервисное обслуживание
async function handleServiceRequest(e) {
    e.preventDefault();
    const form = e.target;

    // Проверка согласия
    const agree = document.getElementById('agree_personal');
    if (!agree || !agree.checked) {
        alert('Необходимо дать согласие на обработку персональных данных');
        return;
    }

    const data = {
        brand_model: document.getElementById('brand_model')?.value.trim() || '',
        year: document.getElementById('year')?.value ? parseInt(document.getElementById('year').value) : null,
        mileage: document.getElementById('mileage')?.value ? parseInt(document.getElementById('mileage').value) : null,
        contact_person: document.getElementById('contact_person')?.value.trim() || '',
        phone: document.getElementById('phone')?.value.trim() || '',
        desired_date: document.getElementById('desired_date')?.value || '',
        comments: document.getElementById('comments')?.value.trim() || ''
    };

    // Валидация обязательных полей
    if (!data.brand_model || !data.contact_person || !data.phone || !data.desired_date) {
        alert('Заполните все обязательные поля');
        return;
    }

    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.innerHTML;
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Отправка...';

    try {
        const response = await fetch('http://127.0.0.1:5000/api/service-request', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.success) {
            showNotification('Заявка успешно отправлена! Мы свяжемся с вами.');
            form.reset();
        } else {
            alert('Ошибка: ' + (result.error || 'Неизвестная ошибка'));
        }
    } catch (error) {
        console.error('Ошибка отправки:', error);
        alert('Ошибка соединения с сервером. Попробуйте позже.');
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalText;
    }
}