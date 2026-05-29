import os
import datetime
import json
import requests
from flask import Flask, request, jsonify
import swisseph as swe
import pytz

app = Flask(__name__)
app.json.ensure_ascii = False  # Отдавать русские буквы как есть, не в \uXXXX

# Настройка пути к эфемеридам
EPHE_PATH = os.path.join(os.getcwd(), "ephe")
os.makedirs(EPHE_PATH, exist_ok=True)
swe.set_ephe_path(EPHE_PATH)

# База городов (широта, долгота)
CITIES = {
    "москва": (55.7558, 37.6173),
    "санкт-петербург": (59.9343, 30.3351),
    "казань": (55.7887, 49.1221),
    "новосибирск": (55.0084, 82.9357),
    "екатеринбург": (56.8380, 60.5975),
    "краснодар": (45.0353, 38.9753),
    "барнаул": (53.3467, 83.7798),
    "томск": (56.4846, 84.9482),
    "алматы": (43.2220, 76.8512)
}

# Рекомендации по здоровью (ключи должны совпадать со знаками зодиака)
HEALTH_MATRIX = {
    "aries": "Начни день с 10-минутной разминки. Избегай резких нагрузок на спину. Пей воду до еды.",
    "taurus": "Удели внимание шее и горлу. Тёплые компрессы, лёгкий массаж. Сократи кофеин.",
    "gemini": "Дыши глубоко: 4 сек вдох, 6 сек выдох. Проветри помещение перед сном.",
    "cancer": "Щади желудок: тёплая пища, без острой еды. Лёгкая прогулка после ужина.",
    "leo": "Следи за осанкой и зрением. Делай перерывы в экране каждые 40 мин.",
    "virgo": "Режим питания по часам. Добавь клетчатку, исключи перекусы на бегу.",
    "libra": "Баланс нагрузки: чередуй активность и отдых. Йога или растяжка перед сном.",
    "scorpio": "Контролируй стресс: медитация 5 мин, тёплая ванна. Избегай конфликтов вечером.",
    "sagittarius": "Береги бёдра и печень. Лёгкие кардио-нагрузки, избегай алкоголя.",
    "capricorn": "Внимание на колени и кожу. Увлажнение, растяжка, тёплые носки.",
    "aquarius": "Нервная система: магний, тёплый чай, отказ от гаджетов за 1 ч до сна.",
    "pisces": "Иммунитет: витамин D, проветривание, контрастный душ утром."
}

# Рекомендации по финансам
FINANCE_MATRIX = {
    "aries": "Не принимай финансовых решений на эмоциях. Проверь счёт перед крупной тратой.",
    "taurus": "Аудит подписок. Отключи неиспользуемые сервисы. Веди учёт расходов 3 дня.",
    "gemini": "Сравни предложения перед покупкой. Не верь «горящим» акциям без проверки.",
    "cancer": "Сохрани 10% дохода на подушку. Избегай импульсивных покупок для «уютного дома».",
    "leo": "Не одалживай деньги на эмоциях. Составь чёткий бюджет на неделю.",
    "virgo": "Оптимизируй траты: сравни цены, используй кэшбэк. Проверь тарифы связи.",
    "libra": "Избегай совместных покупок «на доверии». Чётко фиксируй условия.",
    "scorpio": "Не инвестируй в непонятные схемы. Проверяй легальность проектов.",
    "sagittarius": "Отложи крупные траты на завтра. Сегодня анализируй бюджет.",
    "capricorn": "Планируй долгосрочно: откладывай 5-10% ежемесячно. Избегай кредитов.",
    "aquarius": "Не спеши менять источники дохода. Тестируй идеи на малых суммах.",
    "pisces": "Избегай покупок «для настроения». Составь список необходимого заранее."
}

DISCLAIMER = "Материал носит информационно-развлекательный характер. Не является медицинской, финансовой или юридической консультацией. Принимайте решения, консультируясь с профильными специалистами."

KNOWN_FIELDS = ["name", "birth_date", "birth_time", "city", "period", "focus", "contact"]

def normalize_data(data):
    """
    Albato иногда присылает ключи как полные строки шаблона:
      '"birth_date": "{{дата_рождения}}",' → '1963-06-09'
    Эта функция вытаскивает нужные поля по подстроке имени.
    """
    if not data:
        return {}
    # Если ключи уже чистые — возвращаем как есть
    if any(f in data for f in KNOWN_FIELDS):
        return data
    # Иначе ищем знакомые поля внутри ключей
    result = {}
    for key, value in data.items():
        for field in KNOWN_FIELDS:
            if field in key and field not in result:
                result[field] = value
                break
    return result if result else data

def get_coords(city_name):
    """Возвращает кортеж (lat, lon). Если город не найден, возвращает координаты Москвы."""
    if not city_name:
        return CITIES["москва"]
        
    city_key = city_name.strip().lower()
    
    # 1. Поиск в локальной базе
    for key, coords in CITIES.items():
        if key in city_key or city_key in key:
            return coords
            
    # 2. Поиск через Nominatim (OpenStreetMap)
    try:
        url = f"https://nominatim.openstreetmap.org/search?q={city_name}&format=json&limit=1"
        headers = {'User-Agent': 'AstroBot/1.0'}
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200 and response.json():
            lat = float(response.json()[0]["lat"])
            lon = float(response.json()[0]["lon"])
            return lat, lon
    except Exception:
        pass
        
    # 3. Запасной вариант (Москва)
    return CITIES["москва"]

def get_zodiac_sign(longitude):
    """Определяет знак зодиака по эклиптической долготе (0-360)."""
    signs = [
        "aries", "taurus", "gemini", "cancer", 
        "leo", "virgo", "libra", "scorpio", 
        "sagittarius", "capricorn", "aquarius", "pisces"
    ]
    # Долгота может быть отрицательной или > 360, нормализуем её
    normalized_lon = longitude % 360
    index = int(normalized_lon // 30)
    return signs[index]

@app.route("/echo", methods=["POST", "GET"])
def echo():
    """Отладочный эндпоинт — возвращает всё что пришло от клиента."""
    return jsonify({
        "content_type": request.content_type,
        "raw_body": request.get_data(as_text=True)[:2000],
        "json": request.get_json(force=True, silent=True),
        "form": dict(request.form),
        "args": dict(request.args),
    }), 200

@app.route("/calc", methods=["POST"])
def calc():
    try:
        raw_body = request.get_data(as_text=True)
        print(f"[DEBUG] Content-Type: {request.content_type}")
        print(f"[DEBUG] Raw body: {raw_body[:500]}")

        data = request.get_json(force=True, silent=True)
        if not data:
            data = request.form.to_dict() or {}
        if not data:
            return jsonify({"error": "Нет данных в запросе"}), 400

        data = normalize_data(data)
        print(f"[DEBUG] Normalized data: {data}")

        name = data.get("name", "Гость")
        raw_date = data.get("birth_date")
        raw_time = data.get("birth_time", "12:00") # По умолчанию полдень
        city = data.get("city", "Москва")
        focus = data.get("focus", "both").lower() # health, finance, both
        period = data.get("period", "week")

        if not raw_date:
            return jsonify({"error": "Дата рождения обязательна"}), 400

        # --- БЛОК ПАРСИНГА ДАТЫ ---
        birth_datetime = None
        # Форматы: YYYY-MM-DD (Яндекс API) и DD.MM.YYYY (ввод пользователя)
        for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
            try:
                birth_datetime = datetime.datetime.strptime(raw_date, fmt)
                break
            except ValueError:
                continue
        
        if not birth_datetime:
            return jsonify({"error": f"Неверный формат даты: {raw_date}. Ожидается ГГГГ-ММ-ДД или ДД.ММ.ГГГГ"}), 400

        # --- БЛОК ОБРАБОТКИ ВРЕМЕНИ ---
        hour, minute = 12, 0 # Дефолт
        if raw_time and str(raw_time).strip():
            try:
                time_obj = datetime.datetime.strptime(str(raw_time), "%H:%M")
                hour, minute = time_obj.hour, time_obj.minute
            except ValueError:
                pass # Если время неверное, остаётся 12:00

        # --- ГЕОКОДИНГ И ЧАСОВОЙ ПОЯС ---
        lat, lon = get_coords(city)
        
        # Для простоты используем фиксированный пояс Европы/Москвы для всех расчётов,
        # так как точный таймзон по городу требует сложной логики.
        # В идеале нужно определять tz по координатам, но для MVP хватит Moscow.
        tz = pytz.timezone("Europe/Moscow")
        
        # Создаем локализованную дату
        dt_naive = datetime.datetime(birth_datetime.year, birth_datetime.month, birth_datetime.day, hour, minute)
        dt_local = tz.localize(dt_naive)

        # --- АСТРОЛОГИЧЕСКИЙ РАСЧЁТ ---
        # Переводим в Юлианскую дату (UT)
        # swe.julday принимает год, месяц, день, час (в десятичном формате)
        ut_hour = dt_local.hour + dt_local.minute / 60.0
        jd = swe.julday(dt_local.year, dt_local.month, dt_local.day, ut_hour)
        
        # Рассчитываем позиции Солнца и Луны
        # swe.calc_ut возвращает кортеж: ((долгота, широта, расстояние, скорость), флаг)
        sun_pos = swe.calc_ut(jd, swe.SUN)[0][0]
        moon_pos = swe.calc_ut(jd, swe.MOON)[0][0]

        sun_sign = get_zodiac_sign(sun_pos)
        moon_sign = get_zodiac_sign(moon_pos)

        # --- ФОРМИРОВАНИЕ ОТВЕТА ---
        # Выбираем рекомендации в зависимости от фокуса
        health_rec = HEALTH_MATRIX.get(sun_sign, "Слушайте своё тело, пейте воду, спите 7-8 часов.")
        finance_rec = FINANCE_MATRIX.get(moon_sign, "Планируйте траты заранее, избегайте импульсивных покупок.")

        result_health = health_rec if focus in ["health", "both", "здоровье"] else "Доступно в полной версии прогноза."
        result_finance = finance_rec if focus in ["finance", "both", "финансы"] else "Доступно в полной версии прогноза."

        result = {
            "name": name,
            "sun_sign": sun_sign,
            "moon_sign": moon_sign,
            "health": result_health,
            "finance": result_finance,
            "disclaimer": DISCLAIMER,
            "generated_at": datetime.datetime.now(tz).isoformat()
        }
        
        return jsonify(result), 200

    except Exception as e:
        # Логируем ошибку в консоль Replit для отладки
        print(f"ERROR in /calc: {str(e)}")
        return jsonify({"error": "Ошибка расчёта", "details": str(e)}), 500

@app.route("/health")
def health_check():
    return jsonify({"status": "ok"}), 200

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)