document.addEventListener('DOMContentLoaded', function () {
    // Обновление счётчиков 
    updateCartCount();
    updateFavoritesCounter();

    // Управление звуком видео
    const video = document.getElementById('bg-video');
    const soundBtn = document.getElementById('soundToggle');

    if (!video || !soundBtn) {
        console.warn('Не найдены элементы видео или кнопки звука');
        return;
    }

    let icon = soundBtn.querySelector('i');
    if (!icon) {
        icon = document.createElement('i');
        soundBtn.prepend(icon);
    }
    icon.className = video.muted ? 'fas fa-volume-mute' : 'fas fa-volume-up';

    soundBtn.addEventListener('click', function (e) {
        e.preventDefault();
        video.muted = !video.muted;
        icon.className = video.muted ? 'fas fa-volume-mute' : 'fas fa-volume-up';
        console.log('Звук:', video.muted ? 'выключен' : 'включён');
    });

    video.addEventListener('loadeddata', function () {
        console.log('Видео загружено, звук доступен?', video.muted);
    });

    // Обработчик для email ссылки – убираем блокировку, чтобы работало стандартное поведение
    const emailLink = document.querySelector('.Email');
    if (emailLink) {
        emailLink.addEventListener('click', function (e) {
            // Не вызываем preventDefault – пусть браузер сам открывает почтовую программу
            console.log('Клик по email, переход:', this.href);
        });
    }
});
