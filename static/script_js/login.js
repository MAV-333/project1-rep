// Регистрация
// Открытие модального окна политики конфиденциальности
document.addEventListener('DOMContentLoaded', function () {
    const privacyLink = document.getElementById('privacyLink');
    const modal = document.getElementById('privacyModal');
    const closeBtn = document.querySelector('.close-privacy-modal');

    if (privacyLink && modal) {
        privacyLink.addEventListener('click', function (event) {
            event.preventDefault();
            modal.classList.add('show');
        });
    }

    if (closeBtn && modal) {
        closeBtn.addEventListener('click', function () {
            modal.classList.remove('show');
        });
    }

    window.addEventListener('click', function (event) {
        if (event.target === modal) {
            modal.classList.remove('show');
        }
    });
});



async function submitData(event) {
    event.preventDefault();
    // Получаем значения полей
    const username = document.getElementById('username').value.trim();
    const last_name = document.getElementById('last_name').value.trim();
    const date_of_birth = document.getElementById('date_of_birth').value;
    const login = document.getElementById('login').value.trim();
    const password = document.getElementById('password_hash').value;
    const email = document.getElementById('email').value.trim();
    const phone = document.getElementById('phone_number').value.trim();
    const privacyAgreed = document.getElementById('privacy_agreed').checked;

    // ----- Валидация логина -----
    const loginRegex = /^[a-zA-Z0-9_]{3,20}$/;
    if (!loginRegex.test(login)) {
        alert('Логин должен содержать от 3 до 20 символов: латинские буквы, цифры или подчёркивание.');
        return;
    }
    // ----- Валидация email -----
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
        alert('Введите корректный email (например, user@example.com).');
        return;
    }
    // ----- Валидация пароля (минимум 6 символов) -----
    if (password.length < 6) {
        alert('Пароль должен содержать не менее 6 символов.');
        return;
    }
    // ----- Валидация телефона -----
    const phoneCleaned = phone.replace(/[^0-9+]/g, '');
    const phoneRegex = /^\+?\d{10,15}$/;
    if (!phoneRegex.test(phoneCleaned)) {
        alert('Введите корректный номер телефона (10-15 цифр, возможно с +).');
        return;
    }

    // Проверка согласия
    if (!privacyAgreed) {
        alert('Необходимо согласие с политикой конфиденциальности');
        return;
    }

    // Формируем объект для отправки, включая поле privacy_agreed
    const formData = {
        username: username,
        last_name: last_name,
        date_of_birth: date_of_birth,
        login: login,
        password_hash: password,
        email: email,
        phone_number: phoneCleaned,
        privacy_agreed: privacyAgreed
    };

    console.log('Отправляемые данные:', formData);

    try {
        const response = await fetch('http://127.0.0.1:5000/registration', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        const data = await response.json();
        console.log('Ответ от сервера:', data);

        if (data.success) {
            alert(data.message);
            // Автоматический вход после успешной регистрации пользователь будет авторизован без необходимости вводить данные повторно.
            const loginResponse = await fetch('http://127.0.0.1:5000/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    login: login,
                    password: password
                })
            });
            const loginData = await loginResponse.json();
            if (loginData.success) {
                localStorage.setItem('user', JSON.stringify(loginData.user));
                localStorage.setItem('isLoggedIn', 'true');
                window.location.href = window.profile; // переход в профиль
            } else {
                alert('Ошибка: ' + (loginData.message || 'Не удалось войти автоматически'));
                window.location.href = window.authorizationUrl;
            }
        } else {
            alert('Ошибка регистрации: ' + data.message);
        }
    } catch (error) {
        console.error('Ошибка при отправке запроса:', error);
        alert('Ошибка сети или сервера. Проверьте консоль для деталей.');
    }
}

// Тестовая функция для проверки связи с сервером
async function testConnection() {
    try {
        const response = await fetch('http://127.0.0.1:5500/test');
        const data = await response.json();
        console.log('Тест соединения:', data);
    } catch (error) {
        console.error('Нет связи с сервером:', error);
    }
}

// Авторизация
async function submitLogin(event) {
    event.preventDefault();

    const loginData = {
        login: document.getElementById('login').value,
        password: document.getElementById('password').value
    };

    console.log('Отправляемые данные:', loginData);

    try {
        const response = await fetch('http://127.0.0.1:5000/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify(loginData)
        });

        const data = await response.json();
        console.log('Ответ от сервера:', data);

        if (data.success) {
            // Сохраняем данные пользователя
            if (data.user) {
                localStorage.setItem('user', JSON.stringify(data.user));
                localStorage.setItem('isLoggedIn', 'true');
            }

            const rememberMe = document.getElementById('remember').checked;
            if (rememberMe) {
                localStorage.setItem('rememberLogin', loginData.login);
            } else {
                localStorage.removeItem('rememberLogin');
            }

            alert(data.message);
            // Перенаправляем в личный кабинет
            window.location.href = window.profile;
        } else {
            alert('Ошибка: ' + data.message);
        }
    } catch (error) {
        console.error('Ошибка при отправке запроса:', error);
        alert('Ошибка сети или сервера. Проверьте консоль для деталей.');
    }
}

// Показ/скрытие пароля
document.getElementById('showPassword').addEventListener('change', function (e) {
    const passwordInput = document.getElementById('password');
    passwordInput.type = e.target.checked ? 'text' : 'password';
});

// Проверка сервера при загрузке
window.addEventListener('load', function () {
    checkServerStatus();
});

// Обработка отправки формы
document.getElementById('authorizationForm').addEventListener('submit', async function (event) {
    event.preventDefault();
    await submitLogin(event);
});

