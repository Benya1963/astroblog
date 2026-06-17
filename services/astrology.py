# services/astrology.py
import requests, swisseph as swe, pytz
from datetime import datetime
from constants import CITIES, ZODIAC_RU, ZODIAC_SYMBOLS, ZODIAC_ORDER, HEALTH_MATRIX, FINANCE_MATRIX

def get_coordinates(city):
    city = city.strip().lower()
    if city in CITIES: return CITIES[city]
    try:
        r = requests.get(f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1", 
                         headers={'User-Agent': 'AstroBot/1.0'}, timeout=5)
        if r.status_code == 200 and r.json():
            return float(r.json()[0]["lat"]), float(r.json()[0]["lon"])
    except: pass
    return 55.75, 37.62

def calculate_astrology(data):
    name = data.get("name", "Гость")
    raw_date = data.get("birth_date", "").strip()
    birth_date = None
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            birth_date = datetime.strptime(raw_date, fmt)
            break
        except ValueError: pass
    if not birth_date: raise ValueError("Неверный формат даты")
    
    h, m = map(int, data.get("birth_time", "12:00").split(":"))
    lat, lon = get_coordinates(data.get("city", "Москва"))
    tz = pytz.timezone("Europe/Moscow")
    
    dt_local = tz.localize(datetime(birth_date.year, birth_date.month, birth_date.day, h, m))
    jd = swe.julday(dt_local.year, dt_local.month, dt_local.day, dt_local.hour + dt_local.minute/60.0)
    
    sun_lon = swe.calc_ut(jd, swe.SUN)[0][0]
    moon_lon = swe.calc_ut(jd, swe.MOON)[0][0]
    
    sun_sign = ZODIAC_ORDER[int(sun_lon % 360 // 30)]
    moon_sign = ZODIAC_ORDER[int(moon_lon % 360 // 30)]
    
    focus = data.get("focus", "both")
    
    return {
        "name": name, "sun_sign": sun_sign, "sun_sign_ru": ZODIAC_RU.get(sun_sign, sun_sign), "sun_symbol": ZODIAC_SYMBOLS.get(sun_sign, ""),
        "moon_sign": moon_sign, "moon_sign_ru": ZODIAC_RU.get(moon_sign, moon_sign), "moon_symbol": ZODIAC_SYMBOLS.get(moon_sign, ""),
        "health": HEALTH_MATRIX.get(sun_sign, "...") if focus in ["health", "both"] else "Доступно в полной версии.",
        "finance": FINANCE_MATRIX.get(moon_sign, "...") if focus in ["finance", "both"] else "Доступно в полной версии.",
        "disclaimer": "", "generated_at": datetime.now(tz).isoformat()
    }