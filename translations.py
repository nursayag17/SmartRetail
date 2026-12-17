"""Request-local language and UI copy. Database keys stay in English."""

from contextvars import ContextVar

languages = {"kk": "ҚАЗ", "ru": "РУС", "en": "ENG"}
language = ContextVar("language", default="en")

_COPY = """Email|Электронная почта|Электрондық пошта
Create account|Создать аккаунт|Тіркелу
Sign in|Войти|Кіру
Sign out|Выйти|Шығу
Name|Имя|Аты-жөніңіз
Password|Пароль|Құпиясөз
Email or username|Почта или логин|Электрондық пошта немесе логин
Already registered?|Уже есть аккаунт?|Тіркелдіңіз бе?
New here?|Впервые здесь?|Алғаш рет кірдіңіз бе?
Demo only. Use fictional data.|Демоверсия. Используйте вымышленные данные.|Демонұсқа. Ойдан шығарылған деректерді қолданыңыз.
Fresh food for every day|Свежие продукты на каждый день|Күн сайын жаңа өнімдер
Choose groceries and track your delivery in one place.|Выбирайте продукты и отслеживайте доставку в одном месте.|Өнімдерді таңдап, жеткізу барысын осы жерден бақылаңыз.
Enter your name.|Введите имя.|Атыңызды енгізіңіз.
Enter a valid email.|Проверьте адрес почты.|Пошта мекенжайын тексеріңіз.
Use 8 to 128 characters.|От 8 до 128 символов.|8–128 таңба енгізіңіз.
Email already registered.|Эта почта уже зарегистрирована.|Бұл пошта тіркелген.
Incorrect username or password.|Неверный логин или пароль.|Логин немесе құпиясөз қате.
Catalog|Каталог|Каталог
Cart|Корзина|Себет
My orders|Мои заказы|Тапсырыстарым
Customer|Покупатель|Сатып алушы
Staff|Сотрудник|Қызметкер
Manager|Менеджер|Менеджер
Fulfillment|Обработка заказов|Тапсырыстарды өңдеу
Inventory|Склад|Қойма
Supply chain|Поставки|Жеткізілімдер
Overview|Обзор|Шолу
AI forecast|ИИ-прогноз|ЖИ болжамы
Orders|Заказы|Тапсырыстар
FBIS final project|Итоговый проект FBIS|FBIS қорытынды жобасы
Independent academic prototype · Synthetic data · Test payments only|Учебный проект · Условные данные · Только тестовые платежи|Оқу жобасы · Жасанды деректер · Тек сынақ төлемдері
Error|Ошибка|Қате
Notice|Уведомление|Хабарлама
Use the navigation to return to your workspace.|Вернитесь в нужный раздел через меню.|Мәзір арқылы қажетті бөлімге оралыңыз.
Access denied|Доступ запрещён|Кіруге рұқсат жоқ
Page not found|Страница не найдена|Бет табылмады
Invalid form token. Reload the page.|Обновите страницу и повторите попытку.|Бетті жаңартып, қайталап көріңіз.
Invalid quantity or insufficient stock.|Проверьте количество и остаток товара.|Тауар санын және қорын тексеріңіз.
Cart updated|Корзина обновлена|Себет жаңартылды
Test payment approved. Order placed.|Тестовый платёж прошёл. Заказ оформлен.|Сынақ төлемі қабылданды. Тапсырыс берілді.
Order status updated|Статус заказа обновлён|Тапсырыс күйі жаңартылды
Purchase order created|Заказ поставщику создан|Жеткізушіге тапсырыс берілді
Stock replenished|Запасы пополнены|Қор толықтырылды
Invalid cart item.|Ошибка в корзине.|Себетте қате бар.
Enter a delivery address and add products.|Укажите адрес и добавьте товары.|Мекенжайды енгізіп, тауарларды қосыңыз.
Not enough stock|Недостаточно товара|Қор жеткіліксіз
No next status.|Заказ завершён.|Тапсырыс аяқталды.
This product is not low in stock.|Товара достаточно.|Тауар жеткілікті.
Reorder already pending.|Заказ уже в пути.|Тапсырыс жолда.
Purchase order already received or missing.|Поставка уже принята или не найдена.|Жеткізілім қабылданған немесе табылмады.
Search groceries|Найти продукты|Өнімдерді іздеу
Search|Найти|Іздеу
All|Все категории|Барлық санаттар
Add to cart|В корзину|Себетке қосу
Sold out|Нет в наличии|Таусылды
In stock|В наличии|Қолда бар
10% loyalty discount|Скидка 10%|10% жеңілдік
Automatically applied at checkout for Loyal customers.|Для постоянных покупателей скидка применяется автоматически.|Тұрақты сатып алушыларға жеңілдік автоматты түрде беріледі.
Fresh groceries, simple checkout|Свежие продукты с доставкой|Жаңа өнімдерді жеткізу
Your customer segment|Ваш сегмент|Сіздің санатыңыз
New|Новый|Жаңа
Regular|Обычный|Қалыпты
Loyal|Постоянный|Тұрақты
Products|Товары|Тауарлар
No products found|Ничего не найдено|Ештеңе табылмады
Dairy|Молочные продукты|Сүт өнімдері
Produce|Овощи и фрукты|Көкөністер мен жемістер
Bakery|Выпечка|Нан өнімдері
Pantry|Бакалея|Бакалея
Drinks|Напитки|Сусындар
Meat|Мясо|Ет
Snacks|Перекусы|Тіскебасарлар
Quantity|Количество|Саны
Update|Обновить|Жаңарту
Remove|Удалить|Өшіру
Customer / Checkout|Покупки / Оформление|Сатып алу / Рәсімдеу
Your cart|Ваша корзина|Себетіңіз
Review your order. Payment is a simulation; no real card data is collected.|Проверьте заказ. Оплата тестовая, данные карты не нужны.|Тапсырысты тексеріңіз. Сынақ төлеміне карта деректері қажет емес.
Your cart is empty|Ваша корзина пуста|Себетіңіз бос
Browse products|Перейти в каталог|Каталогқа өту
Delivery address|Адрес доставки|Жеткізу мекенжайы
Demo address, Almaty|Пример адреса, Алматы|Мекенжай үлгісі, Алматы
Payment method: TEST gateway · Always simulates approval for valid stock.|Тестовая оплата пройдёт, если все товары есть в наличии.|Барлық тауар қолда болса, сынақ төлемі қабылданады.
Pay in test mode|Оплатить в тестовом режиме|Сынақ төлемін жасау
Items|Товары|Тауарлар
Product|Товар|Тауар
Price|Цена|Баға
Amount|Сумма|Сома
Order summary|Ваш заказ|Тапсырыс қорытындысы
Subtotal|Без скидки|Жеңілдіксіз
Loyalty discount|Скидка за лояльность|Тұрақты клиент жеңілдігі
Total|Итого|Барлығы
Customer / History|Покупки / История|Сатып алу / Тарих
Track delivery and review your purchases.|Следите за доставкой и просматривайте покупки.|Жеткізу барысын бақылап, сатып алған тауарларды қараңыз.
Order history|История заказов|Тапсырыстар тарихы
Order|Заказ|Тапсырыс
Date|Дата|Күні
Status|Статус|Күйі
Track →|Отследить →|Бақылау →
Order not found|Заказ не найден|Тапсырыс табылмады
Track order|Отследить заказ|Тапсырысты бақылау
Orders / Tracking|Заказы / Отслеживание|Тапсырыстар / Бақылау
Current status|Текущий статус|Қазіргі күйі
Delivery progress|Этапы доставки|Жеткізу кезеңдері
Event|Событие|Оқиға
Recorded at|Время|Уақыты
Order details|Детали заказа|Тапсырыс мәліметтері
Qty|Кол-во|Саны
Unit price|Цена за единицу|Бірлік бағасы
Delivery|Доставка|Жеткізу
Discount|Скидка|Жеңілдік
Test payment reference|Номер тестового платежа|Сынақ төлемінің нөмірі
Placed|Оформлен|Рәсімделді
Paid|Оплачен|Төленді
Packing|Сборка|Жиналуда
Out for delivery|В пути|Жолда
Delivered|Доставлен|Жеткізілді
Mark Packing|Начать сборку|Жинауды бастау
Mark Out for delivery|Передать курьеру|Курьерге беру
Mark Delivered|Подтвердить доставку|Жеткізуді растау
Operations / Orders|Операции / Заказы|Операциялар / Тапсырыстар
Fulfillment queue|Очередь заказов|Тапсырыстар кезегі
Move paid orders through packing, dispatch and delivery.|Отмечайте сборку, отправку и доставку оплаченных заказов.|Төленген тапсырыстардың жиналуын, жөнелтілуін және жеткізілуін белгілеңіз.
Active orders|Активные заказы|Белсенді тапсырыстар
Next step|Следующий шаг|Келесі қадам
No active orders. Create a new customer order to demonstrate fulfillment.|Нет активных заказов. Оформите заказ как покупатель.|Белсенді тапсырыс жоқ. Сатып алушы ретінде тапсырыс беріңіз.
Delivered orders|Доставленные заказы|Жеткізілген тапсырыстар
ERP / Inventory|ERP / Склад|ERP / Қойма
Stock control|Остатки на складе|Қоймадағы қор
Live quantities from the shared database. Each successful checkout reduces stock.|Остатки обновляются после каждого заказа.|Әр тапсырыстан кейін қор жаңарады.
Products and stock|Товары и остатки|Тауарлар мен қор
Category|Категория|Санат
On hand|Остаток|Қалдық
Threshold|Порог|Шекті мән
State|Состояние|Күйі
Low|Мало|Аз
Healthy|Достаточно|Жеткілікті
Suggested reorder|К закупке|Ұсынылатын көлем
Supplier / lead time|Поставщик / срок|Жеткізуші / мерзімі
Action|Действие|Әрекет
units|шт.|дана
days|дн.|күн
Pending|В ожидании|Күтілуде
Create reorder|Заказать|Тапсырыс беру
Manager approval required|Нужно одобрение менеджера|Менеджердің рұқсаты қажет
All products are above their reorder thresholds.|Все товары в достаточном количестве.|Барлық тауар жеткілікті.
Operations / Procurement|Операции / Закупки|Операциялар / Сатып алу
Reorder low-stock items to target stock; receive approved orders to replenish inventory.|Заказывайте недостающие товары и отмечайте поступления.|Жетіспейтін тауарларға тапсырыс беріп, кірісті белгілеңіз.
Low-stock alerts|Заканчиваются|Қоры аз тауарлар
Purchase orders|Заказы поставщикам|Жеткізушілерге тапсырыстар
PO|Заказ|Тапсырыс
Expected|Ожидается|Күтілетін күн
Receive stock|Принять товар|Қабылдау
Ordered|Заказано|Тапсырыс берілді
Received|Принято|Қабылданды
Supplier directory|Поставщики|Жеткізушілер
Supplier|Поставщик|Жеткізуші
Lead time|Срок поставки|Жеткізу мерзімі
Contact|Контакт|Байланыс
Manager / Customer intelligence|Менеджер / Клиенты|Менеджер / Клиенттер
Customer relationships|Работа с клиентами|Клиенттермен жұмыс
Segments are predefined demo data. Loyal customers receive an automatic 10% discount on every checkout.|Постоянные покупатели автоматически получают скидку 10% на каждый заказ.|Тұрақты сатып алушыларға әр тапсырысқа автоматты түрде 10% жеңілдік беріледі.
10% automatic promotion|Автоматическая скидка 10%|Автоматты 10% жеңілдік
Standard pricing|Стандартные цены|Стандартты бағалар
Customer directory|Список клиентов|Клиенттер тізімі
Segment|Сегмент|Санат
Total spend|Сумма покупок|Сатып алу сомасы
History →|История →|Тарих →
Unknown customer|Неизвестный клиент|Белгісіз клиент
Paid sales|Выручка|Түсім
Plan revenue and promotions|Планирование выручки и акций|Түсім мен акцияларды жоспарлау
Paid orders|Оплаченные заказы|Төленген тапсырыстар
Allocate fulfillment staff|Загрузка сотрудников|Қызметкерлер жүктемесі
Units sold|Продано единиц|Сатылған тауар саны
Plan inventory demand|Планирование запасов|Қорды жоспарлау
Low-stock SKUs|Товары с низким остатком|Қоры аз тауарлар
Prioritize supplier reorders|Приоритетные закупки|Басым сатып алулар
Dashboard|Панель управления|Басқару тақтасы
Manager / Business intelligence|Менеджер / Аналитика|Менеджер / Талдау
Retail overview|Обзор магазина|Дүкен көрсеткіштері
All-time paid sales and current inventory, calculated live from the shared database.|Оплаченные продажи за всё время и текущие остатки.|Барлық кезеңдегі төленген сатылымдар мен ағымдағы қор.
Top products by units sold|Лидеры продаж по количеству|Ең көп сатылған тауарлар
Decision center|Планирование|Жоспарлау
Use stock alerts to prioritize replenishment and AI demand forecasts to prepare next week’s inventory.|Проверяйте остатки и прогноз спроса для закупок на следующую неделю.|Келесі аптаға тауар алу үшін қор мен сұраныс болжамын тексеріңіз.
Open supply chain →|Перейти к поставкам →|Жеткізілімдерге өту →
Open AI forecast →|Открыть прогноз →|Болжамды ашу →
Unknown product|Неизвестный товар|Белгісіз тауар
Day|День|Күн
Run forecast|Рассчитать прогноз|Болжамды есептеу
Manager / Machine learning|Менеджер / Машинное обучение|Менеджер / Машиналық оқыту
Demand forecast|Прогноз спроса|Сұраныс болжамы
A real ordinary least squares regression fitted on the last 28 complete days of paid order quantities.|Линейная регрессия методом наименьших квадратов по оплаченным заказам за последние 28 полных дней.|Соңғы 28 толық күндегі төленген тапсырыстар бойынша ең кіші квадраттар әдісімен есептелген сызықтық регрессия.
7-day forecast|Прогноз на 7 дней|7 күндік болжам
Estimated demand|Ожидаемый спрос|Болжамды сұраныс
Current inventory|Текущий остаток|Ағымдағы қор
Training MAE|Ошибка обучения MAE|Оқыту қатесі MAE
In-sample error, not validation|Ошибка на обучающих данных|Оқыту деректеріндегі қате
sales history and forecast|история продаж и прогноз|сатылым тарихы мен болжамы
■ 28 historical days|■ Прошедшие 28 дней|■ Өткен 28 күн
■ 7 forecast days|■ Прогноз на 7 дней|■ 7 күндік болжам
Forecast day|День прогноза|Болжам күні
Expected units|Ожидаемое количество|Күтілетін сан
Decision|Рекомендация|Ұсыныс
Review replenishment before next week.|Пополните запасы до следующей недели.|Келесі аптаға дейін қорды толықтырыңыз.
Current stock covers estimated next-week demand.|Запасов должно хватить на следующую неделю.|Қор келесі аптаға жетеді деп күтілуде.
Forecast uses synthetic history; no accuracy guarantee.|Прогноз основан на условных данных. Точность не гарантируется.|Болжам жасанды деректерге негізделген. Дәлдікке кепілдік берілмейді."""

_catalog = {
    en: {"ru": ru, "kk": kk}
    for en, ru, kk in (line.split("|") for line in _COPY.splitlines())
}


# Use the original database names as keys, including for existing installations.
_PRODUCTS = """Whole milk 1 L|Whole milk 1 L · Хуторок|Цельное молоко 1 л · Хуторок|Қаймағы алынбаған сүт 1 л · Хуторок
Greek yogurt 400 g|Food Master Greek yogurt 300 g|Греческий йогурт Food Master 300 г|Food Master грек йогурты 300 г
Cheddar 200 g|Cheddar 200 g · Брест-Литовск|Сыр чеддер 200 г · Брест-Литовск|Чеддер ірімшігі 200 г · Брест-Литовск
Eggs 10 pcs|Eggs 10 pcs · Сары-Булак|Яйца 10 шт. · Сары-Булак|Жұмыртқа 10 дана · Сары-Булак
Bananas 1 kg|Bananas 1 kg|Бананы 1 кг|Банан 1 кг
Apples 1 kg|Apples 1 kg · Fuji|Яблоки 1 кг · Fuji|Алма 1 кг · Fuji
Tomatoes 1 kg|Tomatoes 1 kg|Помидоры 1 кг|Қызанақ 1 кг
Carrots 1 kg|Carrots 1 kg|Морковь 1 кг|Сәбіз 1 кг
Potatoes 1 kg|Potatoes 1 kg|Картофель 1 кг|Картоп 1 кг
Oranges 1 kg|Oranges 1 kg|Апельсины 1 кг|Апельсин 1 кг
White bread 500 g|White bread 500 g|Белый хлеб 500 г|Ақ нан 500 г
Croissant 2 pcs|Croissant 2 pcs · Arbuz Select|Круассаны 2 шт. · Arbuz Select|Круассан 2 дана · Arbuz Select
Oats 500 g|Oats 500 g · Nordic|Овсянка 500 г · Nordic|Сұлы 500 г · Nordic
Rice 1 kg|Rice 1 kg · Camolino|Рис 1 кг · Camolino|Күріш 1 кг · Camolino
Pasta 500 g|Pasta 500 g · De Cecco|Макароны 500 г · De Cecco|Макарон 500 г · De Cecco
Sunflower oil 1 L|Sunflower oil 1 L · Заречное|Подсолнечное масло 1 л · Заречное|Күнбағыс майы 1 л · Заречное
Green tea 25 bags|Green tea 25 bags · Greenfield|Зелёный чай 25 пакетиков · Greenfield|Көк шай 25 қалташа · Greenfield
Coffee 200 g|Coffee 200 g · Maxwell House|Кофе 200 г · Maxwell House|Кофе 200 г · Maxwell House
Orange juice 1 L|DaDa orange juice 950 ml|Апельсиновый сок DaDa 950 мл|DaDa апельсин шырыны 950 мл
Mineral water 1.5 L|Samal still water 1.5 L|Вода Samal (Самал) без газа 1,5 л|Samal (Самал) газсыз суы 1,5 л
Chicken breast 1 kg|Chicken breast 1 kg · Chickodelli|Куриная грудка 1 кг · Chickodelli|Тауықтың төс еті 1 кг · Chickodelli
Beef mince 500 g|Beef mince 500 g · QAZ ET|Говяжий фарш 500 г · QAZ ET|Тартылған сиыр еті 500 г · QAZ ET
Dark chocolate 90 g|Rakhat dark chocolate 70%|Тёмный шоколад Рахат 70%|Рахат қара шоколады 70%
Almonds 200 g|beOk almonds 2 × 100 g|Миндаль beOk 2 × 100 г|beOk бадамы 2 × 100 г"""
_catalog.update(
    {
        key: {"en": en, "ru": ru, "kk": kk}
        for key, en, ru, kk in (line.split("|") for line in _PRODUCTS.splitlines())
    }
)


def t(key):
    return _catalog.get(key, {}).get(language.get(), key)


def product_names(key):
    return tuple(_catalog.get(key, {"en": key}).values())
