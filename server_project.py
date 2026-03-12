from flask import Flask, request, jsonify, session, redirect, url_for, render_template, abort
import psycopg2
from flask_cors import CORS
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import re

def normalize_phone(phone):
    """Приводит телефон к единому формату: только цифры, российские номера начинаются с 7."""
    digits = re.sub(r'\D', '', phone)          # удаляем всё кроме цифр
    if len(digits) == 11 and digits.startswith('8'):
        digits = '7' + digits[1:]              # 8XXX... -> 7XXX...
    return digits

app = Flask(__name__)
# пароль приложения
app.secret_key = 'my-very-secret-key-is-here'
CORS(app)  # Разрешить все CORS запросы
# Настройки SMTP (лучше вынести в переменные окружения)

SMTP_USERNAME = ""# почта
SMTP_PASSWORD = ""  # пароль от почты
SMTP_SERVER = "smtp.mail.ru"
SMTP_PORT = 587
USE_TLS = True

conn = psycopg2.connect(
    database="db_project",
    user="postgres",
    password="1986",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

# Таблицы
# Таблица для данных при регистрации
# cur.execute('''CREATE TABLE IF NOT EXISTS user_pro  (
#              id SERIAL PRIMARY KEY,
#              username VARCHAR(100) NOT NULL,
#              last_name VARCHAR(100) NOT NULL,
#              date_of_birth DATE NOT NULL,
#              login TEXT NOT NULL,
#              password_hash VARCHAR(255) NOT NULL,
#              email VARCHAR(255) UNIQUE NOT NULL,
#              phone_number VARCHAR(20) UNIQUE NOT NULL
#
#                                        )''')
# conn.commit()
# cur.execute("ALTER TABLE user_pro ADD COLUMN privacy_agreed BOOLEAN DEFAULT FALSE")
# conn.commit()
# Таблица информации мототехники
# cur.execute('''CREATE TABLE IF NOT EXISTS moto_information1  (
#             id SERIAL PRIMARY KEY,
#             image VARCHAR(500),
#             brand VARCHAR(300) NOT NULL,
#             name VARCHAR(300) NOT NULL,
#             price DECIMAL(10,2) NOT NULL,
#             frame VARCHAR(300),
#             engine_type VARCHAR(300),
#             engine_capacity INT,
#             cooling_system VARCHAR(300),
#             max_power VARCHAR(300),
#             max_torque VARCHAR(300),
#             fuel_system VARCHAR(300),
#             starting_system VARCHAR(300),
#             transmission VARCHAR(300),
#             drive VARCHAR(300),
#             front_suspension VARCHAR(300),
#             rear_suspension VARCHAR(300),
#             brakes_front_rear VARCHAR(300),
#             tires_front_rear VARCHAR(300),
#             wheels_front_rear VARCHAR(300),
#             dimensions_seat_height VARCHAR(300),
#             wheelbase INT,
#             dry_weight INT,
#             fuel_capacity INT,
#             description TEXT,
#             discount DECIMAL(5,2) DEFAULT 0,
#             is_top BOOLEAN DEFAULT FALSE
# )''')
# conn.commit()

# Таблица данных покупателей:
# cur.execute('''
# CREATE TABLE IF NOT EXISTS orders (
#     id SERIAL PRIMARY KEY,
#     user_id INTEGER REFERENCES user_pro(id) ON DELETE SET NULL,
#     order_number VARCHAR(50) UNIQUE,
#     full_name VARCHAR(100) NOT NULL,
#     phone VARCHAR(20) NOT NULL,
#     email VARCHAR(100) NOT NULL,
#     city VARCHAR(100),
#     address TEXT,
#     payment_method VARCHAR(50),
#     delivery_method VARCHAR(50),
#     comments TEXT,
#     total_amount DECIMAL(10, 2) NOT NULL,
#     items_count INTEGER NOT NULL,
#     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#     status VARCHAR(20) DEFAULT 'new',
#     agree_terms BOOLEAN DEFAULT FALSE,
#     subscribe BOOLEAN DEFAULT FALSE
#   )
#     ''')
# conn.commit()

# Таблица данных заказа
# cur.execute('''
# CREATE TABLE IF NOT EXISTS order_items (
#     id SERIAL PRIMARY KEY,
#     order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
#     product_id INTEGER NOT NULL,
#     product_name VARCHAR(200) NOT NULL,
#     price DECIMAL(10, 2) NOT NULL,
#     quantity INTEGER NOT NULL,
#     total_price DECIMAL(10, 2) NOT NULL
# )
#      ''')
# conn.commit()


# Таблица заказа звонка:
# cur.execute('''
# CREATE TABLE IF NOT EXISTS ordering_a_call (
#     id SERIAL PRIMARY KEY,
#      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#      name VARCHAR(300) NOT NULL,
#      phone VARCHAR(20) NOT NULL,
#      agree_marketing BOOLEAN DEFAULT FALSE,
#      agree_personal BOOLEAN DEFAULT FALSE
#       )
#      ''')
# conn.commit()

# Таблица предоставляемых услуг (services)
# cur.execute('''
#     CREATE TABLE IF NOT EXISTS services (
#         id SERIAL PRIMARY KEY,
#         title VARCHAR(200) NOT NULL,
#         description TEXT NOT NULL,
#         icon VARCHAR(100),          -- класс иконки FontAwesome, например "fa-truck"
#         sort_order INTEGER DEFAULT 0
#     )
# ''')
# conn.commit()

# Таблица заявок на сервисное обслуживание
# cur.execute('''
#     CREATE TABLE IF NOT EXISTS service_requests (
#         id SERIAL PRIMARY KEY,
#         brand_model VARCHAR(300) NOT NULL,
#         year INTEGER,
#         mileage INTEGER,
#         contact_person VARCHAR(200) NOT NULL,
#         phone VARCHAR(20) NOT NULL,
#         desired_date DATE,
#         comments TEXT,
#         created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#         status VARCHAR(50) DEFAULT 'new'   -- new, in_progress, completed
#     )
# ''')
# conn.commit()

# Таблица для контента страницы "Как купить"
# cur.execute('''
#     CREATE TABLE IF NOT EXISTS how_to_buy_content (
#         id SERIAL PRIMARY KEY,
#         section_name VARCHAR(50) NOT NULL,
#         block_type VARCHAR(30) NOT NULL,
#         content TEXT NOT NULL,
#         icon VARCHAR(50),
#         sort_order INTEGER DEFAULT 0
#     )
# ''')
# conn.commit()

# Таблица администраторов
# cur.execute('''
#     CREATE TABLE IF NOT EXISTS admin_users (
#         id SERIAL PRIMARY KEY,
#         username VARCHAR(50) UNIQUE NOT NULL,
#         password_hash VARCHAR(255) NOT NULL,
#         created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#     )
# ''')
# conn.commit()

# Создаём администратора
# cur.execute("SELECT COUNT(*) FROM admin_users")
# if cur.fetchone()[0] == 0:
#     default_hash = generate_password_hash("admin123")
#     cur.execute("INSERT INTO admin_users (username, password_hash) VALUES (%s, %s)",
#                 ("admin", default_hash))
#     conn.commit()
#     print("Создан администратор: admin / admin123")

# Создание таблицы истории
# cur.execute('''CREATE TABLE IF NOT EXISTS order_status_history (
#     id SERIAL PRIMARY KEY,
#     order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
#     status VARCHAR(20) NOT NULL,
#     changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#     comment TEXT
# )''')
# conn.commit()

# Индекс для быстрого поиска
# cur.execute('''CREATE INDEX idx_order_status_history_order_id ON order_status_history(order_id)''')
# conn.commit()


info_moto = [
    ('image/BAJAJ%20Avenger%20Cruise%20220%20DTS-i/sz7174us9femt2w6exm2jlybmm3h5w3l.png',
     'BAJAJ',
     'Avenger Cruise 220 DTS-i', 245000, 'Трубчатая стальная рама', '4-тактный, 1 цилиндр, 2 клапана',
     220, 'Воздушное', '19', '17.5 Нм при 7000 об/мин', 'Карбюратор', 'Электростартер',
     '5-ступенчатая МКПП', 'Цепной привод', 'Телескопическая вилка', 'Два амортизатора',
     'Дисковый (260 мм)/Барабанный (130 мм)',
     '90/90-17 / 130/90-15', 'Передние:17/Задние:15', '2235x810x1095/705',
     1495, 155, 14, 'Запатентованная технология DTS-i, под пристальным присмотром конкурентов,'
                    ' сделала мотоциклы Bajaj (в частности Avenger) наиболее популярными мотоциклами на дороге. '
                    'Идеально подходит для городской езды и неспешных загородных поездок.', 0.00, True),
    ('image/BSE/BSEZ1.jpg',
     'BSE', 'BSE Z1', 149990, 'Высокопрочная стальная, усиленная линками', '4 тактный, 1 цилиндр',
     150, 'воздушное', '12', '9.5 (7500)Нм (об.м.)', 'карбюраторная, бензин с октановым числом не ниже 92',
     'электростартер/ножной стартер', 'КПП 5 ступенчатая', 'цепь',
     'телескопическая вилка с двумя перевёрнутыми гидравлическими амортизаторами',
     'маятниковая вилка с одним пружинно-гидравлическим амортизатором',
     'однодисковый с гидравлическим приводом/однодисковый с гидравлическим приводом',
     '70/100/80/100', 'Передние:19/Задние: 16', '1850х790х1130/840', 1260, 85, 6.3,
     'Z1 Y (ПТС) оснащен мощным, но в тоже время послушным и отзывчивым мотором Zongshen 150 куб см с вертикальным расположением цилиндра, надежным карбюратором Nibbi и 5-ступенчатой механической трансмиссией. Запатентованная прочная стальная рама BSE, увеличенная колёсная база, вилка "перевертыш", мощная тормозная система HSK Racing, внедорожная резина Yuanxing, колёса размером 19/16 позволят спокойно преодолевать легкий и средний уровень оффроуда. Препятствия, броды брёвна – Z1 все под силу.',
     10.00, True),
    ('image/эндуро%20SHARMAX%20PowerMax%20250/1052657617743-sx1920x1080i626894.jpg',
     'SHARMAX', 'эндуро SHARMAX MOTORS Powermax 250', 199405, 'Симметричная дуплексная', '4 тактный',
     250, 'воздушное', '21', '18Нм при 6500 об.м.',
     'карбюраторная, бензин с октановым числом не ниже 92',
     'электростартер и кик-стартер', 'Механика', 'цепь',
     'телескопическая вилка перевернутого типа; 850 мм, регулируемая, ход 200 мм',
     'маятник с моноамортизатором; 480 мм, регулируемый, ход 250-280 мм',
     'дисковый; гидравлический; 2х-поршневой суппорт/дисковый; гидравлический; 1-поршневой суппорт',
     '80/100/110/90', 'Передние:21/Задние:18', '2270х820х1240/890', 1390, 113, 8.5,
     'SHARMAX Powermax 250 — кроссовый эндуро, созданный для начинающих и опытных райдеров. Модель отличается симметричной дуплексной рамой из хромомолибденовой стали, позаимствованной у профессиональных гоночных байков. Это обеспечивает оптимальную жёсткость и отзывчивость, позволяет с лёгкостью преодолевать препятствия трека.',
     10.00, True),
    ('image/Honda%20VFR1200X/1444.750x0.png',
     'Honda', 'Honda VFR1200X Crosstourer', 1464900, 'диагональная алюминиевая рама', '4 тактный',
     1237, 'жидкостная', '130', '126Нм при 6500 об.м.',
     'инжекторная система подачи топлива',
     'электростартёр', 'Механика', 'карданный привод',
     'телескопическая вилка перевернутого типа',
     'маятник с моноамортизатором; с рычажной системой Pro-Link и газонаполненным моноамортизатором.',
     'дисковый 310 мм/дисковый 276 мм',
     '110/80/ 150/70', 'Передние:19/Задние:17', '2285 × 915 × 1460/850', 1595, 275, 21.5,
     'Модель туристического эндуро, вариация спортивного туристического мотоцикла VFR1200F. Вышла в 2012 году. Мотоцикл предназначен для путешествий, за рулём которого можно провести много километров.',
     0.00, True),
    ('image/Avantis MT300 GS (К19) ПТС/7f48c545-c602-11f0-acd7-005056a46a53_151dcb32-cf5f-11f0-acd7-005056a46a53.jpg',
     'Avantis', 'Avantis MT300 GS (К19) ПТС', 199900, 'стальная рама для повышенной надёжности', '4 тактный',
     300, 'воздушное', '21,76', '-',  # Исправлено: было 271,3 теперь 300
     'карбюратор',
     'электростартер и кик-стартер', 'классическая, 5-ступенчатая (1-N-2-3-4-5)', 'цепной',
     'перевёрнутая телескопическая вилка 835 мм',
     'моноамортизатор, ход 215 мм, регулируемый преднатяг',
     'дисковый гидравлический/дисковый гидравлический',
     '21/18', 'Передние:21/Задние:18', '2100×1420/880', 1360, 139, 14,
     'Модель туристического эндуро, вариация спортивного туристического мотоцикла VFR1200F. Вышла в 2012 году. Мотоцикл предназначен для путешествий, за рулём которого можно провести много километров.',
     5.00, False),
    ('image/эндуро%20SHARMAX%20Sport%20230/v9h3tw2gikwnzeoxsfrtv1n1e7a7xpcx.jpg',
     'Sharmax', 'Sharmax Motors Sport 230', 159900, 'симметричная дуплексная', '4 тактный',
     233, 'воздушное', '17', '-',
     'карбюратор',
     'электростартер и кик-стартер', 'механическая, 5-ступенчатая', 'цепной',
     'нерегулируемая вилка перевёрнутого типа с рабочим ходом 220 мм',
     'задняя подвеска оснащена моно-амортизатором, у которого есть регулировка преднатяга пружины и высоты.',
     'дисковый гидравлический/дисковый гидравлический',
     '70/100/90/100', 'Передние:19/Задние:16 ', '1990×820*1140/880', 1440, 109, 6,
     'кроссовый эндуро, новинка 2024 года от компании Sharmax («Шармакс»). Подходит для начинающих райдеров, имеет энергоёмкую подвеску с несколькими дополнительными регулировками.',
     5.00, True)
    ]

# cur.executemany('''
#     INSERT INTO moto_information1 (
#         image,
#         brand,
#         name,
#         price,
#         frame,
#         engine_type,
#         engine_capacity,
#         cooling_system,
#         max_power,
#         max_torque,
#         fuel_system,
#         starting_system,
#         transmission,
#         drive,
#         front_suspension,
#         rear_suspension,
#         brakes_front_rear,
#         tires_front_rear,
#         wheels_front_rear,
#         dimensions_seat_height,
#         wheelbase,
#         dry_weight,
#         fuel_capacity,
#         description,
#         discount,
#         is_top
#     ) VALUES (
#         %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
#     )
# ''', info_moto)
# conn.commit()
# print("Данные успешно вставлены")

cur.execute ('''UPDATE moto_information1 SET image = REPLACE(image, '%20', ' ')''')
conn.commit()

services_data = [
    ('Доставка мотоциклов',
     'Доставка по региону осуществляется собственным фирменным фургоном Avantis. '
     'Доставка в другие регионы России – транспортной компанией до пункта выдачи или до двери клиента. '
     'Стоимость рассчитывается по тарифам перевозчика и оплачивается отдельно.',
     'fa-truck', 1),
    ('Доставка на ремонт и обратно',
     'Предоставляем услугу транспортировки Вашего мотоцикла в наш сервисный центр и обратно. '
     'Специализированный фургон оборудован для безопасной перевозки техники. '
     'Стоимость услуги зависит от расстояния и согласовывается индивидуально.',
     'fa-truck-pickup', 2),
    ('Предпродажная подготовка',
     'Перед выдачей мотоцикла клиенту мы проводим полную предпродажную подготовку: '
     'сборка, регулировка узлов, проверка всех систем, заправка техническими жидкостями. '
     'Мотоцикл передаётся полностью готовым к эксплуатации.',
     'fa-clipboard-check', 3),
    ('Гарантийное и послегарантийное ТО',
     'Официальный сервисный центр выполняет техническое обслуживание любой сложности. '
     'Гарантийный ремонт производится бесплатно при соблюдении регламента. '
     'Послегарантийное обслуживание – с использованием оригинальных запчастей и качественных аналогов.',
     'fa-wrench', 4),
    ('Устранение неисправностей',
     'Сервисный центр нашей компании производит диагностику и ремонт мотоциклов любых моделей. '
     'На все работы предоставляются гарантийные обязательства. '
     'Возможна модернизация и тюнинг техники по желанию клиента.',
     'fa-tools', 5),
    ('Установка аксессуаров',
     'Выполним установку любого дополнительного оборудования: защита, кофры, ветровые стёкла, '
     'сигнализации, подогревы и многое другое. Работы проводятся квалифицированными мастерами.',
     'fa-cogs', 6)
]

# cur.executemany('''
#     INSERT INTO services (title, description, icon, sort_order)
#     VALUES (%s, %s, %s, %s)
# ''', services_data)
# conn.commit()

# Проверим, есть ли данные в таблице как купить
cur.execute("SELECT COUNT(*) FROM how_to_buy_content")
count = cur.fetchone()[0]
if count == 0:
    # Вставляем данные
    insert_data = [
        # order section оформление заказа
        ('order', 'section_heading', 'Оформление заказа', 'fa-shopping-cart', 1),
        ('order', 'paragraph', 'Оформить заказ можно как непосредственно в нашем магазине (при личном обращении к продавцу), так и через сайт в режиме онлайн.', None, 2),
        ('order', 'paragraph', 'Процедура оформления заказа на сайте включает несколько последовательных шагов. Для этого необходимо заполнить форму, которая становится доступной в корзине после нажатия кнопки «Оформить заказ». Следует обращать внимание на поля, обязательные для заполнения, – указанные данные необходимы для корректного оформления заказа и обеспечения оперативной доставки. После завершения оформления на указанный адрес электронной почты направляется письмо с детализацией заказа.', None, 3),
        ('order', 'paragraph', 'Для оформления заказа по телефону, а также для получения консультации по возникающим вопросам, на сайте предусмотрен сервис <a href="#" class="call-request-trigger">«Заказать звонок»</a>, активировать который можно на любой странице ресурса.', None, 4),
        ('order', 'paragraph', 'После поступления заявки наш менеджер свяжется с вами по указанному номеру телефона для подтверждения заказа и уточнения сроков доставки.', None, 5),

        # payment section методы оплаты
        ('payment', 'section_heading', 'Способы оплаты', 'fa-credit-card', 1),
        ('payment', 'payment_method_item', 'Наличные при получении', None, 2),
        ('payment', 'payment_method_item', 'SberPay / MirPay', None, 3),
        ('payment', 'payment_method_item', 'СБП по QR‑коду', None, 4),
        ('payment', 'payment_method_item', 'Картой в магазине', None, 5),
        ('payment', 'payment_method_item', 'Безналичный расчёт', None, 6),
        ('payment', 'paragraph', 'При осуществлении безналичной оплаты покупателю направляется счёт на оплату, который формируется менеджером компании. Оплата должна быть произведена в течение трёх банковских дней с момента получения счёта. После зачисления денежных средств на расчётный счёт продавца заказ передаётся в службу доставки.', None, 7),
        ('payment', 'paragraph', '<strong>В случае отправки техники транспортной компанией необходимо внесение предоплаты в размере 10% от полной стоимости заказа.</strong> Оплата может быть произведена по счёту-оферте либо на расчётный счёт, реквизиты которого предоставляются администратором после подтверждения заказа.', None, 8),
        ('payment', 'paragraph', 'После получения предоплаты техника направляется в ближайший к покупателю терминал выдачи транспортной компании. Оставшаяся сумма оплачивается по QR‑коду или путём перевода на расчётный счёт продавца при поступлении груза на терминал.', None, 9),

        # delivery section методы доставки
        ('delivery', 'section_heading', 'Способы доставки', 'fa-truck', 1),
        ('delivery', 'paragraph', 'Для получения заказа доступны следующие способы: самовывоз или доставка.', None, 2),
        ('delivery', 'subsection_heading', 'Самовывоз', 'fa-store-alt', 3),
        ('delivery', 'paragraph', 'После комплектации заказа вы можете забрать его самостоятельно в пункте выдачи. Режим работы пункта самовывоза:', None, 4),
        ('delivery', 'highlight', 'в будние дни — с 09:00 до 18:45, в выходные и праздничные дни — с 09:00 до 16:45.', None, 5),
        ('delivery', 'subsection_heading', 'Собственная доставка', 'fa-truck', 6),
        ('delivery', 'paragraph', 'Доставка осуществляется собственным специализированным транспортом — фирменным фургоном Avantis, оснащённым всем необходимым для обеспечения сохранности мототехники при перевозке.', None, 7),

        # regions section доставка в регионы
        ('regions', 'section_heading', 'Доставка в регионы', 'fa-map-marked-alt', 1),
        ('regions', 'paragraph', 'Доставка техники по территории Российской Федерации осуществляется через транспортные компании, с которыми у нас налажено долгосрочное сотрудничество: ПЭК, Деловые Линии, КИТ. В случае отсутствия терминалов указанных перевозчиков в регионе получателя производится индивидуальный подбор оптимальной транспортной компании. По согласованию с покупателем возможна отправка выбранным им перевозчиком.', None, 2),
        ('regions', 'paragraph', 'Для получения заказа в терминале транспортной компании необходимо предъявить документ, удостоверяющий личность (паспорт). Доставка техники осуществляется исключительно до пункта выдачи. Возможность доставки до иного адреса (за пределами терминала) в регионе получения обсуждается индивидуально. Стоимость доставки рассчитывается в соответствии с действующими тарифами транспортных компаний на момент отправки.', None, 3),
    ]
    # cur.executemany('''
    #     INSERT INTO how_to_buy_content (section_name, block_type, content, icon, sort_order)
    #     VALUES (%s, %s, %s, %s, %s)
    # ''', insert_data)
    # conn.commit()


# -- 1. Добавляем поля количества мотоциклов на складе и в шоуруме в таблицу мотоциклов
# cur.execute('''ALTER TABLE moto_information1
# ADD COLUMN stock_quantity INTEGER DEFAULT 3,
# ADD COLUMN showroom_quantity INTEGER DEFAULT 1 ''')
# conn.commit()

# cur.execute('''UPDATE moto_information1 SET stock_quantity = 3, showroom_quantity = 1 ''')
# conn.commit()
# Создаем ссылки для страниц
@app.route('/')
def index():
    return render_template('index_html/main.html')

@app.route('/catalog')
def catalog():
    return render_template('index_html/catalog.html')

@app.route('/contacts')
def contacts():
    return render_template('index_html/contacts.html')

@app.route('/services')
def services():
    return render_template('index_html/services.html')

@app.route('/sale')
def sale():
    return render_template('index_html/sale.html')

@app.route('/how_to_buy')
def how_to_buy():
    return render_template('index_html/how_to_buy.html')

@app.route('/basket')
def basket():
    return render_template('index_html/basket.html')

@app.route('/selected_products')
def selected_products():
    return render_template('index_html/selected_products.html')

@app.route('/cabinet')
def cabinet():
    return render_template('index_html/cabinet.html')

@app.route('/authorization')
def authorization():
    return render_template('index_html/authorization.html')

@app.route('/registration', methods=['GET'])
def registration_page():
    return render_template('index_html/registration.html')

@app.route('/making_an_order')
def making_an_order():
    return render_template('index_html/making_an_order.html')

@app.route('/profile')
def profile():
    return render_template('index_html/profile.html')


# Регистрация
@app.route('/registration', methods=['POST'])
def registration():
    try:
        data = request.get_json()
        print("Получены данные:", data)

        # ---- Валидация полей ----
        login = data.get('login', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password_hash', '')
        phone = data.get('phone_number', '').strip()
        privacy_agreed = data.get('privacy_agreed', False)
        # Проверка логина (латиница, цифры, _, от 3 до 20 символов)
        if not re.match(r'^[a-zA-Z0-9_]{3,20}$', login):
            return jsonify({'success': False, 'message': 'Логин должен содержать от 3 до 20 символов: латинские буквы, цифры или подчёркивание.'}), 400

        # Проверка email
        if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
            return jsonify({'success': False, 'message': 'Некорректный email.'}), 400

        # Проверка пароля (минимум 6 символов)
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Пароль должен содержать не менее 6 символов.'}), 400

        # Нормализация телефона
        phone_normalized = normalize_phone(phone)
        if not (10 <= len(phone_normalized) <= 15):
            return jsonify({'success': False, 'message': 'Телефон должен содержать от 10 до 15 цифр.'}), 400

        # Проверяем существование пользователя (по логину, email или телефону)
        cur.execute('''
            SELECT id FROM user_pro
            WHERE login = %s OR email = %s OR phone_number = %s
        ''', (login, email, phone_normalized))

        existing_user = cur.fetchone()
        if existing_user:
            return jsonify({
                'success': False,
                'message': 'Пользователь с таким логином, email или телефоном уже существует'
            }), 409

        # Хешируем пароль
        hashed_password = generate_password_hash(password)

        # Вставляем нового пользователя
        cur.execute('''
            INSERT INTO user_pro
            (username, last_name, date_of_birth, login, password_hash, email, phone_number, privacy_agreed)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        ''', (
            data.get('username'),
            data.get('last_name'),
            data.get('date_of_birth'),
            login,
            hashed_password,
            email,
            phone_normalized,
            privacy_agreed
        ))

        new_user_id = cur.fetchone()[0]

        #  ОТЛАДКА: параметры
        print(f"Параметры привязки: email='{email}', phone_normalized='{phone_normalized}'")

        # ОТЛАДКА: ищем все заказы с таким email или телефоном
        cur.execute('''
            SELECT id, order_number, phone, email, user_id 
            FROM orders 
            WHERE (LOWER(TRIM(email)) = LOWER(TRIM(%s)) OR phone = %s)
        ''', (email, phone_normalized))
        matching_orders = cur.fetchall()
        print(f"Найдено заказов по email или телефону (без учёта user_id): {len(matching_orders)}")
        for o in matching_orders:
            print(f"  - заказ #{o[1]}, phone='{o[2]}', email='{o[3]}', user_id={o[4]}")

        #  ОТЛАДКА: ищем заказы, которые должны обновиться (user_id IS NULL)
        cur.execute('''
            SELECT id, order_number, phone, email, user_id 
            FROM orders 
            WHERE (LOWER(TRIM(email)) = LOWER(TRIM(%s)) OR phone = %s) AND user_id IS NULL
        ''', (email, phone_normalized))
        orders_to_link = cur.fetchall()
        print(f"Найдено заказов для привязки (user_id IS NULL): {len(orders_to_link)}")
        for o in orders_to_link:
            print(f"  - заказ #{o[1]}, phone='{o[2]}', email='{o[3]}', user_id={o[4]}")

        # --- ПРИВЯЗКА СТАРЫХ ЗАКАЗОВ ---
        cur.execute('''
            UPDATE orders
            SET user_id = %s
            WHERE 
                (LOWER(TRIM(email)) = LOWER(TRIM(%s)) 
                 OR 
                 phone = %s)
                AND user_id IS NULL
        ''', (new_user_id, email, phone_normalized))

        affected_rows = cur.rowcount
        print(f"Привязано заказов: {affected_rows}")

        conn.commit()
        return jsonify({
            'success': True,
            'message': 'Регистрация прошла успешно!',
            'user_id': new_user_id
        }), 201

    except Exception as e:
        conn.rollback()
        print("Ошибка:", str(e))
        return jsonify({
            'success': False,
            'message': f'Ошибка сервера: {str(e)}'
        }), 500


@app.route('/test', methods=['GET'])
def test():
    return jsonify({'message': 'Сервер работает!'}), 200

# Авторизация
@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        print("данные получены", data)

        if not data or 'login' not in data or 'password' not in data:
            return jsonify({
                'success': False,
                'message': 'Необходимо указать логин и пароль'
            }), 400

        login_input = data['login'].strip()
        password = data['password']

        # Проверка логина на пустоту (необязательно, но можно)
        if not login_input:
            return jsonify({'success': False, 'message': 'Логин не может быть пустым'}), 400

        # Поиск пользователя по логину
        cur.execute('''
            SELECT id, username, email, password_hash FROM user_pro WHERE login = %s
        ''', (login_input,))
        user = cur.fetchone()

        if not user:
            return jsonify({'success': False, 'message': 'Пользователь не найден'}), 401

        user_id, username, email, password_hash = user

        # Проверка пароля через werkzeug
        if check_password_hash(password_hash, password):
            # Успешный вход
            return jsonify({
                'success': True,
                'message': 'Авторизация успешна!',
                'user': {
                    'id': user_id,
                    'name': username,
                    'email': email
                }
            }), 200
        else:
            return jsonify({'success': False, 'message': 'Неверный пароль!'}), 401

    except Exception as e:
        print(f"Ошибка при авторизации: {e}")
        return jsonify({
            'success': False,
            'message': 'Внутренняя ошибка сервера'
        }), 500

# Карточка товара для главной страницы
@app.route('/api/top', methods=['GET'])
def get_products():
    try:
        # Получаем все поля из таблицы с оригинальными именами
        cur.execute('''
            SELECT 
                id,
                image,
                brand,
                name,
                price,
                frame,
                engine_type,
                engine_capacity,
                cooling_system,
                max_power,
                max_torque,
                fuel_system,
                starting_system,
                transmission,
                drive,
                front_suspension,
                rear_suspension,
                brakes_front_rear,
                tires_front_rear,
                wheels_front_rear,
                dimensions_seat_height,
                wheelbase,
                dry_weight,
                fuel_capacity,
                description,
                discount,
                is_top,
                stock_quantity,
                showroom_quantity
            FROM moto_information1
            WHERE is_top = TRUE
        ''')

        rez = cur.fetchall()
        columns = [desc[0] for desc in cur.description]

        products = []
        for row in rez:
            product_dict = {}
            for i, column in enumerate(columns):
                value = row[i]

                # Преобразуем Decimal в float для JSON
                if column == 'price' and value is not None:
                    product_dict[column] = float(value)
                elif column == 'discount' and value is not None:
                    product_dict[column] = float(value)
                elif column == 'is_top':
                    product_dict[column] = bool(value)
                elif column in ['engine_capacity', 'wheelbase', 'dry_weight', 'fuel_capacity'] and value is not None:
                    product_dict[column] = int(value)
                else:
                    product_dict[column] = value

                    # Добавляем общее количество
                    product_dict['total_quantity'] = (product_dict.get('stock_quantity') or 0) + (
                            product_dict.get('showroom_quantity') or 0)

            # РАССЧИТЫВАЕМ ЦЕНУ СО СКИДКОЙ
            if 'discount' in product_dict and product_dict['discount'] > 0:
                product_dict['discountPrice'] = round(
                    product_dict['price'] * (1 - product_dict['discount'] / 100), 2
                )
            else:
                product_dict['discountPrice'] = product_dict['price']
                # Генерируем корректный URL для изображения
            if product_dict.get('image'):
                # Предполагаем, что в БД хранится путь относительно папки static
                product_dict['image_url'] = url_for('static', filename=product_dict['image'], _external=False)
            else:
                product_dict['image_url'] = url_for('static', filename='image/placeholder.jpg', _external=False)
            products.append(product_dict)
        return jsonify({
            'success': True,
            'data': products,
            'count': len(products)
        })
    except Exception as e:
        print(f"Ошибка в get_products: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500
# Оформление заказов
# Получение списка товаров для корзины/заказа
def get_products_list():
    try:
        cur.execute('''
            SELECT id, name, description, price, image 
            FROM moto_information1
        ''')
        products = cur.fetchall()
        result = []
        for product in products:
            # Генерируем URL изображения
            image_path = product[4]  # поле image
            if image_path:
                # Используем url_for для генерации полного URL
                image_url = url_for('static', filename=image_path, _external=False)
            else:
                image_url = url_for('static', filename='image/placeholder.jpg', _external=False)

            result.append({
                'id': product[0],
                'name': product[1],
                'description': product[2],
                'price': float(product[3]) if product[3] else 0,
                'image': image_path,  # оставляем исходный путь, если нужно
                'image_url': image_url  # добавляем готовый URL
            })

        return jsonify({
            'success': True,
            'data': result,
            'count': len(result)
        })

    except Exception as e:
        print(f"Ошибка: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
# 2. Сохранение заказа
@app.route('/api/orders', methods=['POST'])
def create_order():
    payment_method_map = {
        'cash': 'Наличными при получении',
        'card_courier': 'Картой курьеру',
        'installment': 'Безналичная оплата по счёту'
    }
    delivery_method_map = {
        'pickup': 'Самовывоз из магазина',
        'courier': 'Доставка курьером',
        'post': 'ПЭК, Деловые Линии, КИТ'
    }
    try:
        data = request.get_json()
        print("Получен заказ:", data)

        if not data:
            return jsonify({'success': False, 'error': 'Нет данных'}), 400

        # Генерируем номер заказа
        import random
        import string
        order_number = 'ORD-' + ''.join(random.choices(string.digits, k=6))

        current_time = datetime.now()

        # --- ИЗВЛЕКАЕМ user_id ИЗ ДАННЫХ (может быть None) ---
        user_id = data.get('userId')  # Если ключа нет, будет None

        #  ОЧИСТКА ТЕЛЕФОНА
        phone_raw = data.get('phone', '')
        phone_normalized = normalize_phone(phone_raw)

        # Вставка заказа с очищенным телефоном
        cur.execute('''
            INSERT INTO orders (
                order_number, full_name, phone, email, city, address,
                payment_method, delivery_method, comments, total_amount,
                items_count, status, created_at, agree_terms, subscribe, user_id
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        ''', (
            order_number,
            data.get('fullName', ''),
            phone_normalized,                              # ← используем очищенный
            data.get('email', '').strip(),
            data.get('city', ''),
            data.get('address', ''),
            data.get('paymentMethod', ''),
            data.get('deliveryMethod', ''),
            data.get('comments', ''),
            data.get('total', 0),
            data.get('itemsCount', 0),
            'new',
            current_time,
            data.get('agreeTerms', False),
            data.get('subscribe', False),
            user_id
        ))

        order_id = cur.fetchone()[0]

        # Сохраняем товары заказа (без изменений)
        items = data.get('items', [])
        items_list = []
        for item in items:
            cur.execute('''
                INSERT INTO order_items (
                    order_id, product_id, product_name, price, quantity, total_price
                ) VALUES (%s, %s, %s, %s, %s, %s)
            ''', (
                order_id,
                item.get('id', 0),
                item.get('name', ''),
                item.get('price', 0),
                item.get('quantity', 0),
                item.get('price', 0) * item.get('quantity', 0)
            ))
            items_list.append(f"- {item['name']}: {item['quantity']} шт. × {item['price']} ₽")

        conn.commit()
        cur.execute('''
            INSERT INTO order_status_history (order_id, status, comment)
            VALUES (%s, %s, %s)
        ''', (order_id, 'new', 'Заказ создан'))
        conn.commit()

        # Форматируем дату для ответа
        formatted_date = current_time.strftime('%d.%m.%Y %H:%M')
        payment_method_ru = payment_method_map.get(data.get('paymentMethod'), data.get('paymentMethod', 'не указан'))
        delivery_method_ru = delivery_method_map.get(data.get('deliveryMethod'),
                                                     data.get('deliveryMethod', 'не указан'))

        # 1. Отправляем письмо клиенту
        customer_email = data.get('email')
        if customer_email:
            customer_message = f"""
            Благодарим вас за заказ в нашем магазине!

            📋 Номер заказа: {order_number}
            📅 Дата: {formatted_date}

            🛒 Состав заказа:
            {'\n'.join(items_list)}

            💰 Итоговая сумма: {data.get('total')} ₽

            📦 Информация о доставке:
            Город: {data.get('city', 'не указан')}
            Адрес: {data.get('address', 'не указан')}
            Способ доставки: {delivery_method_ru}

            💳 Способ оплаты: {payment_method_ru}

            Мы обработаем ваш заказ в ближайшее время.
            С уважением, команда магазина.
            """
            send_simple_email(customer_email, f"Заказ #{order_number} принят", customer_message)

        # 2. Отправляем письмо администратору
        admin_message = f"""
        📦 НОВЫЙ ЗАКАЗ!

        Номер: {order_number}
        Дата: {formatted_date}

        Клиент: {data.get('fullName')}
        Телефон: {data.get('phone')}
        Email: {data.get('email')}

        🛒 Состав заказа:
            {'\n'.join(items_list)}

        Сумма: {data.get('total')} ₽
        
        📦 Информация о доставке:
        Город: {data.get('city', 'не указан')}
        Адрес: {data.get('address', 'не указан')}
        Способ доставки: {delivery_method_ru}
        💳 Способ оплаты: {payment_method_ru}
        """

        send_simple_email(
            "aleksandria1@mail.ru",  # ваша почта
            f"Новый заказ #{order_number}",
            admin_message
        )
        return jsonify({
            'success': True,
            'order_id': order_id,
            'order_number': order_number,
            'created_at': formatted_date,  # Возвращаем дату в ответе
            'message': 'Заказ успешно сохранен'
        })

    except Exception as e:
        print(f"Ошибка: {str(e)}")
        if conn:
            conn.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Для отправки писем на почту
def send_simple_email(to_email, subject, message):
    """Самая простая функция отправки email"""
    try:
        # Создаем сообщение
        msg = MIMEMultipart()
        msg['From'] = SMTP_USERNAME
        msg['To'] = to_email
        msg['Subject'] = subject

        # Текст письма
        msg.attach(MIMEText(message, 'plain', 'utf-8'))

        # Отправляем через SMTP
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.ehlo()  # Приветствие серверу
            server.starttls()  # Включаем шифрование TLS
            server.ehlo()  # Повторное приветствие после TLS

            # Логинимся с паролем приложения
            server.login(SMTP_USERNAME, SMTP_PASSWORD)

            # Отправляем письмо
            server.send_message(msg)

        print(f"✓ Письмо отправлено на {to_email}")
        return True

    except Exception as e:
        print(f"✗ Ошибка отправки письма: {e}")
        return False

# Страница "Личный кабинет" / "Мои заказы"
@app.route('/api/user/orders', methods=['GET'])
def get_user_orders():
    user_id = request.args.get('userId')
    if not user_id:
        return jsonify({'success': False, 'error': 'Missing user id'}), 400
    try:
        cur.execute('''
            SELECT id, order_number, total_amount, created_at, status
            FROM orders
            WHERE user_id = %s
            ORDER BY created_at DESC
        ''', (user_id,))
        rows = cur.fetchall()
        orders = []
        for row in rows:
            orders.append({
                'id': row[0],
                'order_number': row[1],
                'total': float(row[2]),
                'created_at': row[3].strftime('%d.%m.%Y %H:%M') if row[3] else '',
                'status': row[4]
            })
        return jsonify({'success': True, 'data': orders})
    except Exception as e:
        print(e)
        return jsonify({'success': False, 'error': str(e)}), 500

# "Детали заказа"
@app.route('/api/orders/<int:order_id>/items', methods=['GET'])
def get_order_items(order_id):
    try:
        cur.execute('''
            SELECT product_name, quantity, price, total_price
            FROM order_items
            WHERE order_id = %s
        ''', (order_id,))
        rows = cur.fetchall()
        items = []
        for row in rows:
            items.append({
                'product_name': row[0],
                'quantity': row[1],
                'price': float(row[2]),
                'total_price': float(row[3])
            })
        return jsonify({'success': True, 'data': items})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Для каталога
@app.route('/api/catalog', methods=['GET'])
def get_all_products():
    try:
        cur.execute('''
            SELECT 
                id,
                image,
                brand,
                name,
                price,
                frame,
                engine_type,
                engine_capacity,
                cooling_system,
                max_power,
                max_torque,
                fuel_system,
                starting_system,
                transmission,
                drive,
                front_suspension,
                rear_suspension,
                brakes_front_rear,
                tires_front_rear,
                wheels_front_rear,
                dimensions_seat_height,
                wheelbase,
                dry_weight,
                fuel_capacity,
                description,
                discount,
                is_top
            FROM moto_information1
            ORDER BY brand, name
        ''')

        rez = cur.fetchall()
        columns = [desc[0] for desc in cur.description]

        products = []
        for row in rez:
            product_dict = {}
            for i, column in enumerate(columns):
                value = row[i]

                if column == 'price' and value is not None:
                    product_dict[column] = float(value)
                elif column == 'discount' and value is not None:
                    product_dict[column] = float(value)
                elif column == 'is_top':
                    product_dict[column] = bool(value)
                elif column in ['engine_capacity', 'wheelbase', 'dry_weight', 'fuel_capacity'] and value is not None:
                    product_dict[column] = int(value) if float(value).is_integer() else float(value)
                else:
                    product_dict[column] = value

            if 'discount' in product_dict and product_dict['discount'] > 0:
                product_dict['discountPrice'] = round(
                    product_dict['price'] * (1 - product_dict['discount'] / 100), 2
                )
            else:
                product_dict['discountPrice'] = product_dict['price']

            # ДОБАВЛЯЕМ ГЕНЕРАЦИЮ ПУТИ К ИЗОБРАЖЕНИЮ
            if product_dict.get('image'):
                product_dict['image_url'] = url_for('static', filename=product_dict['image'], _external=False)
            else:
                product_dict['image_url'] = url_for('static', filename='image/placeholder.jpg', _external=False)

            products.append(product_dict)

        return jsonify({
            'success': True,
            'data': products,
            'count': len(products)
        })

    except Exception as e:
        print(f"Ошибка в get_all_products: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Акции и скидки
@app.route('/api/sale', methods=['GET'])
def get_sale_products():
    try:
        cur.execute('''
            SELECT 
                id,
                image,
                brand,
                name,
                price,
                frame,
                engine_type,
                engine_capacity,
                cooling_system,
                max_power,
                max_torque,
                fuel_system,
                starting_system,
                transmission,
                drive,
                front_suspension,
                rear_suspension,
                brakes_front_rear,
                tires_front_rear,
                wheels_front_rear,
                dimensions_seat_height,
                wheelbase,
                dry_weight,
                fuel_capacity,
                description,
                discount,
                is_top
            FROM moto_information1
            WHERE discount > 0
            ORDER BY discount DESC
        ''')

        rez = cur.fetchall()
        columns = [desc[0] for desc in cur.description]

        products = []
        for row in rez:
            product_dict = {}
            for i, column in enumerate(columns):
                value = row[i]

                if column == 'price' and value is not None:
                    product_dict[column] = float(value)
                elif column == 'discount' and value is not None:
                    product_dict[column] = float(value)
                elif column == 'is_top':
                    product_dict[column] = bool(value)
                elif column in ['engine_capacity', 'wheelbase', 'dry_weight', 'fuel_capacity'] and value is not None:
                    product_dict[column] = int(value) if float(value).is_integer() else float(value)
                else:
                    product_dict[column] = value

            product_dict['discountPrice'] = round(
                product_dict['price'] * (1 - product_dict['discount'] / 100), 2
            )
            # ДОБАВЛЯЕМ ГЕНЕРАЦИЮ ПУТИ К ИЗОБРАЖЕНИЮ
            if product_dict.get('image'):
                product_dict['image_url'] = url_for('static', filename=product_dict['image'], _external=False)
            else:
                product_dict['image_url'] = url_for('static', filename='image/placeholder.jpg', _external=False)

            products.append(product_dict)

        return jsonify({
            'success': True,
            'data': products,
            'count': len(products)
        })

    except Exception as e:
        print(f"Ошибка в get_sale_products: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Заказ звонка
@app.route('/api/call-request', methods=['POST'])
def call_request():
    try:
        data = request.get_json()
        name = data.get('name')
        phone = data.get('phone')
        agree_marketing = data.get('agree_marketing', False)
        agree_personal = data.get('agree_personal', False)

        if not name or not phone:
            return jsonify({'success': False, 'error': 'Имя и телефон обязательны'}), 400
        cur.execute('''
            INSERT INTO ordering_a_call (name, phone, agree_marketing, agree_personal)
            VALUES (%s, %s, %s, %s)
        ''', (name, phone, agree_marketing, agree_personal))
        conn.commit()

        # Форматируем дату для письма
        formatted_date = datetime.now().strftime('%d.%m.%Y %H:%M')

        # Отправляем письмо администратору
        admin_message = f"""
            Заказан звонок!

            Дата: {formatted_date}

            Клиент: {name}
            Телефон: {phone}
            """

        send_simple_email(
            "aleksandria1@mail.ru",  # email администратора
            "Заказ звонка",
            admin_message
        )

        return jsonify({
            'success': True,
            'message': 'Заявка принята',
            'created_at': formatted_date
        })
    except Exception as e:
        print(f"Ошибка: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500



# API для получения списка услуг
@app.route('/api/services', methods=['GET'])
def get_services():
    try:
        cur.execute('''
            SELECT id, title, description, icon, sort_order
            FROM services
            ORDER BY sort_order
        ''')
        rows = cur.fetchall()
        services = []
        for row in rows:
            services.append({
                'id': row[0],
                'title': row[1],
                'description': row[2],
                'icon': row[3],
                'sort_order': row[4]
            })
        return jsonify({'success': True, 'data': services})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# API для отправки заявки на сервисное обслуживание или ремонт
@app.route('/api/service-request', methods=['POST'])
def service_request():
    try:
        data = request.get_json()
        brand_model = data.get('brand_model')
        year = data.get('year')
        mileage = data.get('mileage')
        contact_person = data.get('contact_person')
        phone = data.get('phone')
        desired_date = data.get('desired_date')
        comments = data.get('comments', '')

        if not all([brand_model, contact_person, phone, desired_date]):
            return jsonify({'success': False, 'error': 'Заполните обязательные поля'}), 400

        # Вставка в БД
        cur.execute('''
            INSERT INTO service_requests
            (brand_model, year, mileage, contact_person, phone, desired_date, comments)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        ''', (brand_model, year, mileage, contact_person, phone, desired_date, comments))
        request_id = cur.fetchone()[0]
        conn.commit()

        # Формируем письмо администратору
        admin_message = f"""
        Новая заявка на сервисное обслуживание #{request_id}

        Модель: {brand_model}
        Год выпуска: {year if year else 'не указан'}
        Пробег: {mileage if mileage else 'не указан'}
        Контактное лицо: {contact_person}
        Телефон: {phone}
        Желаемая дата: {desired_date}
        Комментарий: {comments if comments else 'нет'}

        Дата заявки: {datetime.now().strftime('%d.%m.%Y %H:%M')}
        """

        send_simple_email(
            "aleksandria1@mail.ru",  # email администратора
            f"Заявка на сервис #{request_id}",
            admin_message
        )

        return jsonify({'success': True, 'message': 'Заявка отправлена', 'id': request_id})
    except Exception as e:
        print(f"Ошибка service_request: {e}")
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Для страницы как купить
@app.route('/api/how-to-buy', methods=['GET'])
def get_how_to_buy():
    try:
        cur.execute('''
            SELECT section_name, block_type, content, icon, sort_order
            FROM how_to_buy_content
            ORDER BY section_name, sort_order
        ''')
        rows = cur.fetchall()
        data = []
        for row in rows:
            data.append({
                'section': row[0],
                'type': row[1],
                'content': row[2],
                'icon': row[3],
                'order': row[4]
            })
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500




# Для админа. Декоратор проверки авторизации администратора
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# Маршруты для входа и выхода
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        cur.execute("SELECT id, password_hash FROM admin_users WHERE username = %s", (username,))
        admin = cur.fetchone()
        if admin and check_password_hash(admin[1], password):
            session['admin_logged_in'] = True
            session['admin_id'] = admin[0]
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin/login.html', error="Неверный логин или пароль")
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.pop('admin_id', None)
    return redirect(url_for('admin_login'))

# Главная панель администратора
@app.route('/admin')
@admin_required
def admin_dashboard():
    return render_template('admin/dashboard.html')

# Просмотр и редактирование мотоциклов (moto_information)
@app.route('/admin/moto')
@admin_required
def admin_moto_list():
    cur.execute("SELECT id, brand, name, price, discount FROM moto_information1 ORDER BY brand, name")
    items = cur.fetchall()
    return render_template('admin/moto_list.html', items=items)

# Добавление
@app.route('/admin/moto/new', methods=['GET', 'POST'])
@admin_required
def admin_moto_new():
    if request.method == 'POST':
        # Получаем данные из формы (все поля таблицы)
        # Здесь все поля, которые есть в moto_information

        data = (
            request.form['image'],
            request.form['brand'],
            request.form['name'],
            request.form['price'],
            request.form['frame'],
            request.form['engine_type'],
            request.form['engine_capacity'],
            request.form['cooling_system'],
            request.form['max_power'],
            request.form['max_torque'],
            request.form['fuel_system'],
            request.form['starting_system'],
            request.form['transmission'],
            request.form['drive'],
            request.form['front_suspension'],
            request.form['rear_suspension'],
            request.form['brakes_front_rear'],
            request.form['tires_front_rear'],
            request.form['wheels_front_rear'],
            request.form['dimensions_seat_height'],
            request.form['wheelbase'],
            request.form['dry_weight'],
            request.form['fuel_capacity'],
            request.form['description'],
            request.form['discount'],
            'is_top' in request.form,  # checkbox
            request.form.get('stock_quantity', 3),
            request.form.get('showroom_quantity', 1)
        )
        # Вставляем, не забывая про соответствие полей
        cur.execute('''
            INSERT INTO moto_information1 (
                image, brand, name, price, frame, engine_type, engine_capacity,
                cooling_system, max_power, max_torque, fuel_system, starting_system,
                transmission, drive, front_suspension, rear_suspension, brakes_front_rear,
                tires_front_rear, wheels_front_rear, dimensions_seat_height, wheelbase,
                dry_weight, fuel_capacity, description, discount, is_top, stock_quantity, showroom_quantity
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ''', data)
        conn.commit()
        return redirect(url_for('admin_moto_list'))
    return render_template('admin/moto_form.html', item=None)

# Редактирование
@app.route('/admin/moto/<int:id>/edit', methods=['GET', 'POST'])
@admin_required
def admin_moto_edit(id):
    if request.method == 'POST':
        # аналогично добавлению, но UPDATE
        cur.execute('''
            UPDATE moto_information1 SET
                image=%s, brand=%s, name=%s, price=%s, frame=%s, engine_type=%s,
                engine_capacity=%s, cooling_system=%s, max_power=%s, max_torque=%s,
                fuel_system=%s, starting_system=%s, transmission=%s, drive=%s,
                front_suspension=%s, rear_suspension=%s, brakes_front_rear=%s,
                tires_front_rear=%s, wheels_front_rear=%s, dimensions_seat_height=%s,
                wheelbase=%s, dry_weight=%s, fuel_capacity=%s, description=%s,
                discount=%s, is_top=%s, stock_quantity=%s, showroom_quantity=%s
            WHERE id = %s
        ''', (
            request.form['image'], request.form['brand'], request.form['name'],
            request.form['price'], request.form['frame'], request.form['engine_type'],
            request.form['engine_capacity'], request.form['cooling_system'],
            request.form['max_power'], request.form['max_torque'],
            request.form['fuel_system'], request.form['starting_system'],
            request.form['transmission'], request.form['drive'],
            request.form['front_suspension'], request.form['rear_suspension'],
            request.form['brakes_front_rear'], request.form['tires_front_rear'],
            request.form['wheels_front_rear'], request.form['dimensions_seat_height'],
            request.form['wheelbase'], request.form['dry_weight'],
            request.form['fuel_capacity'], request.form['description'],
            request.form['discount'], 'is_top' in request.form,
            request.form.get('stock_quantity', 3), request.form.get('showroom_quantity', 1),
            id
        ))
        conn.commit()
        return redirect(url_for('admin_moto_list'))
    cur.execute("SELECT * FROM moto_information1 WHERE id = %s", (id,))
    item = cur.fetchone()
    columns = [desc[0] for desc in cur.description]
    item_dict = dict(zip(columns, item))
    return render_template('admin/moto_form.html', item=item_dict)

# Удаление
@app.route('/admin/moto/<int:id>/delete', methods=['POST'])
@admin_required
def admin_moto_delete(id):
    cur.execute("DELETE FROM moto_information1 WHERE id = %s", (id,))
    conn.commit()
    return redirect(url_for('admin_moto_list'))

# Просмотр и редактирование услуг (services)
@app.route('/admin/services')
@admin_required
def admin_services_list():
    cur.execute("SELECT id, title, icon, sort_order FROM services ORDER BY sort_order")
    items = cur.fetchall()
    return render_template('admin/services_list.html', items=items)

# Добавление новой услуги
@app.route('/admin/services/new', methods=['GET', 'POST'])
@admin_required
def admin_services_new():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        icon = request.form.get('icon', '')
        sort_order = request.form.get('sort_order', 0)
        cur.execute('''
            INSERT INTO services (title, description, icon, sort_order)
            VALUES (%s, %s, %s, %s)
        ''', (title, description, icon, sort_order))
        conn.commit()
        return redirect(url_for('admin_services_list'))
    return render_template('admin/services_form.html', service=None)

# Редактирование услуги
@app.route('/admin/services/<int:id>/edit', methods=['GET', 'POST'])
@admin_required
def admin_services_edit(id):
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        icon = request.form.get('icon', '')
        sort_order = request.form.get('sort_order', 0)
        cur.execute('''
            UPDATE services
            SET title=%s, description=%s, icon=%s, sort_order=%s
            WHERE id=%s
        ''', (title, description, icon, sort_order, id))
        conn.commit()
        return redirect(url_for('admin_services_list'))
    # GET – показать форму с текущими данными
    cur.execute("SELECT id, title, description, icon, sort_order FROM services WHERE id = %s", (id,))
    service = cur.fetchone()
    if not service:
        abort(404)  # если запись не найдена
    columns = ['id', 'title', 'description', 'icon', 'sort_order']
    service_dict = dict(zip(columns, service))
    return render_template('admin/services_form.html', service=service_dict)

# Удаление услуги
@app.route('/admin/services/<int:id>/delete', methods=['POST'])
@admin_required
def admin_services_delete(id):
    cur.execute("DELETE FROM services WHERE id = %s", (id,))
    conn.commit()
    return redirect(url_for('admin_services_list'))

# Просмотр и редактирование контента страницы "Как купить"
@app.route('/admin/how_to_buy')
@admin_required
def admin_how_to_buy_list():
    try:
        cur.execute("SELECT id, section_name, block_type, content, icon, sort_order FROM how_to_buy_content ORDER BY section_name, sort_order")
        items = cur.fetchall()
        return render_template('admin/how_to_buy_list.html', items=items)
    except Exception as e:
        conn.rollback()
        print(f"Ошибка в admin_how_to_buy_list: {e}")
        return "Ошибка базы данных", 500
# Добавление
@app.route('/admin/how_to_buy/new', methods=['GET', 'POST'])
@admin_required
def admin_how_to_buy_new():
    if request.method == 'POST':
        cur.execute('''
            INSERT INTO how_to_buy_content (section_name, type, content, icon, sort_order)
            VALUES (%s, %s, %s, %s, %s)
        ''', (
            request.form['section'],
            request.form['type'],
            request.form['content'],
            request.form.get('icon', ''),
            request.form['sort_order']
        ))
        conn.commit()
        return redirect(url_for('admin_how_to_buy_list'))
    return render_template('admin/how_to_buy_form.html', item=None)

# Редактирование
@app.route('/admin/how_to_buy/<int:id>/edit', methods=['GET', 'POST'])
@admin_required
def admin_how_to_buy_edit(id):
    if request.method == 'POST':
        cur.execute('''
            UPDATE how_to_buy_content
            SET section=%s, type=%s, content=%s, icon=%s, sort_order=%s
            WHERE id=%s
        ''', (
            request.form['section_name'],
            request.form['type'],
            request.form['content'],
            request.form.get('icon', ''),
            request.form['sort_order'],
            id
        ))
        conn.commit()
        return redirect(url_for('admin_how_to_buy_list'))

    # GET: показать форму с данными
    cur.execute("SELECT id, section_name, type, content, icon, sort_order FROM how_to_buy_content WHERE id = %s", (id,))
    row = cur.fetchone()
    if not row:
        abort(404)  # если запись не найдена
    columns = ['id', 'section_name', 'type', 'content', 'icon', 'sort_order']
    item_dict = dict(zip(columns, row))
    return render_template('admin/how_to_buy_form.html', item=item_dict)

# Удаление
@app.route('/admin/how_to_buy/<int:id>/delete', methods=['POST'])
@admin_required
def admin_how_to_buy_delete(id):
    cur.execute("DELETE FROM how_to_buy_content WHERE id = %s", (id,))
    conn.commit()
    return redirect(url_for('admin_how_to_buy_list'))


# Просмотр таблиц только для чтения
# Заказы (orders) с деталями (order_items)
@app.route('/admin/orders')
@admin_required
def admin_orders_list():
    cur.execute('''
        SELECT id, order_number, full_name, phone, total_amount, created_at, status
        FROM orders ORDER BY created_at DESC
    ''')
    orders = cur.fetchall()
    return render_template('admin/orders_list.html', orders=orders)

@app.route('/admin/orders/<int:order_id>')
@admin_required
def admin_order_detail(order_id):
    cur.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
    order = cur.fetchone()
    columns = [desc[0] for desc in cur.description]
    order_dict = dict(zip(columns, order))
    cur.execute("SELECT product_name, quantity, price, total_price FROM order_items WHERE order_id = %s", (order_id,))
    items = cur.fetchall()
    return render_template('admin/order_detail.html', order=order_dict, items=items)

#  Добавление маршрутов для изменения статуса и удаления заказа
@app.route('/admin/orders/<int:order_id>/status', methods=['POST'])
@admin_required
def admin_order_update_status(order_id):
    new_status = request.form.get('status')
    if new_status not in ['new', 'processing', 'shipped', 'delivered', 'cancelled']:
        abort(400, description="Invalid status")
    cur.execute("UPDATE orders SET status = %s WHERE id = %s", (new_status, order_id))
    conn.commit()
    cur.execute('''
        INSERT INTO order_status_history (order_id, status, comment)
        VALUES (%s, %s, %s)
    ''', (order_id, new_status, None))
    conn.commit()
    return redirect(url_for('admin_order_detail', order_id=order_id))

@app.route('/admin/orders/<int:order_id>/delete', methods=['POST'])
@admin_required
def admin_order_delete(order_id):
    # Сначала удаляем связанные элементы заказа (order_items)
    cur.execute("DELETE FROM order_items WHERE order_id = %s", (order_id,))
    cur.execute("DELETE FROM orders WHERE id = %s", (order_id,))
    conn.commit()
    return redirect(url_for('admin_orders_list'))


@app.route('/api/order/<int:order_id>/track', methods=['GET'])
def track_order(order_id):
    try:
        # Получаем текущий статус заказа (для информации)
        cur.execute("SELECT status FROM orders WHERE id = %s", (order_id,))
        row = cur.fetchone()
        if not row:
            return jsonify({'success': False, 'error': 'Заказ не найден'}), 404
        current_status = row[0]

        # Получаем всю историю статусов для этого заказа
        cur.execute('''
            SELECT status, changed_at, comment
            FROM order_status_history
            WHERE order_id = %s
            ORDER BY changed_at ASC
        ''', (order_id,))
        history = cur.fetchall()

        updates = []
        for status, changed_at, comment in history:
            updates.append({
                'date': changed_at.strftime('%d.%m.%Y %H:%M'),
                'status': status,
                'description': comment or get_status_description(status)
            })

        return jsonify({
            'success': True,
            'tracking': {
                'current_status': current_status,
                'updates': updates
            }
        })
    except Exception as e:
        print(f"Error in track_order: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

def get_status_description(status):
    """Возвращает описание статуса по умолчанию, если комментарий не указан"""
    descriptions = {
        'new': 'Заказ принят и ожидает обработки',
        'processing': 'Заказ передан на склад',
        'shipped': 'Заказ передан в службу доставки',
        'delivered': 'Заказ получен клиентом',
        'cancelled': 'Заказ отменён'
    }
    return descriptions.get(status, 'Статус обновлён')

# Заявки на звонок (ordering_a_call)
@app.route('/admin/call_requests')
@admin_required
def admin_call_requests():
    cur.execute("SELECT id, name, phone, created_at FROM ordering_a_call ORDER BY created_at DESC")
    requests = cur.fetchall()
    return render_template('admin/call_requests.html', requests=requests)

# Заявки на сервис (service_requests)
@app.route('/admin/service_requests')
@admin_required
def admin_service_requests():
    cur.execute("SELECT id, brand_model, contact_person, phone, desired_date, created_at, status FROM service_requests ORDER BY created_at DESC")
    requests = cur.fetchall()
    return render_template('admin/service_requests.html', requests=requests)

@app.route('/admin/service_requests/<int:req_id>')
@admin_required
def admin_service_request_detail(req_id):
    cur.execute("SELECT * FROM service_requests WHERE id = %s", (req_id,))
    req = cur.fetchone()
    columns = [desc[0] for desc in cur.description]
    req_dict = dict(zip(columns, req))
    return render_template('admin/service_request_detail.html', req=req_dict)


if __name__ == '__main__':
    app.run(debug=True, port=5000)



