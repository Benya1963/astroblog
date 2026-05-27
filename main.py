import os, datetime, json, requests
from flask import Flask, request, jsonify
import swisseph as swe
import pytz

app = Flask(__name__)

EPHE_PATH = os.path.join(os.getcwd(), "ephe")
os.makedirs(EPHE_PATH, exist_ok=True)
swe.set_ephe_path(EPHE_PATH)

CITIES = {
    "москва": (55.7558, 37.6173), "санкт-петербург": (59.9343, 30.3351),
    "казань": (55.7887, 49.1221), "новосибирск": (55.0084, 82.9357),
    "екатеринбург": (56.8380, 60.5975), "краснодар": (45.0353, 38.9753)
}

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

def get_coords(city):
    city = city.strip().lower()
    if city in CITIES: return CITIES[city]
    try:
        r = requests.get(f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1", headers={'User-Agent': 'AstroMVP/1.0'})
        if r.status_code == 200 and r.json():
            return float(r.json()[0]["lat"]), float(r.json()[0]["lon"])
    except: pass
    return 55.75, 37.62

def get_zodiac(deg):
    signs = ["aries","taurus","gemini","cancer","leo","virgo","libra","scorpio","sagittarius","capricorn","aquarius","pisces"]
    return signs[int(deg // 30)]

@app.route("/calc", methods=["POST"])
@app.route("/api/calc", methods=["POST"])
def calc():
    try:
        data = request.json
        name = data.get("name", "Гость")
        raw_date = data["birth_date"]
        for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
            try:
                birth_date = datetime.datetime.strptime(raw_date, fmt)
                break
            except ValueError:
                pass
        else:
            raise ValueError(f"Unrecognised date format: {raw_date}")
        birth_time = data.get("birth_time", "12:00")
        h, m = map(int, birth_time.split(":"))
        lat, lon = get_coords(data.get("city", "Москва"))
        tz = pytz.timezone("Europe/Moscow")
        dt_local = tz.localize(datetime.datetime(birth_date.year, birth_date.month, birth_date.day, h, m))
        jd = swe.julday(dt_local.year, dt_local.month, dt_local.day, dt_local.hour + dt_local.minute/60.0)

        sun_lon = swe.calc_ut(jd, swe.SUN)[0][0]
        moon_lon = swe.calc_ut(jd, swe.MOON)[0][0]

        sun_sign = get_zodiac(sun_lon)
        moon_sign = get_zodiac(moon_lon)
        focus = data.get("focus", "both")

        result = {
            "name": name,
            "period": data.get("period", "week"),
            "sun_sign": sun_sign,
            "moon_sign": moon_sign,
            "health": HEALTH_MATRIX.get(sun_sign, "Слушайте своё тело, пейте воду, спите 7-8 часов.") if focus in ["health", "both"] else "Доступно в полной версии.",
            "finance": FINANCE_MATRIX.get(moon_sign, "Планируйте траты заранее, избегайте импульсивных покупок.") if focus in ["finance", "both"] else "Доступно в полной версии.",
            "disclaimer": DISCLAIMER,
            "generated_at": datetime.datetime.now(tz).isoformat()
        }
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": "Ошибка расчёта", "details": str(e)}), 400

@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
