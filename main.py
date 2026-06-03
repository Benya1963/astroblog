import os, datetime, json, requests
from flask import Flask, request, jsonify, redirect  # <-- ИЗМЕНЕНО: добавлен redirect
import swisseph as swe
import pytz

app = Flask(__name__)

EPHE_PATH = os.path.join(os.getcwd(), "ephe")
os.makedirs(EPHE_PATH, exist_ok=True)
swe.set_ephe_path(EPHE_PATH)

CITIES = {
    "москва": (55.7558, 37.6173), 
    "санкт-петербург": (59.9343, 30.3351),
    "казань": (55.7887, 49.1221), 
    "новосибирск": (55.0084, 82.9357),
    "екатеринбург": (56.8380, 60.5975), 
    "краснодар": (45.0353, 38.9753)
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

DISCLAIMER = "Материал носит информационно-развлекательный характер."

# --- ФУНКЦИИ ДЛЯ ПОСТОВ ---
def load_posts():
    POSTS_FILE = 'posts.json'
    if not os.path.exists(POSTS_FILE):
        return []
    try:
        with open(POSTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_posts(posts):
    POSTS_FILE = 'posts.json'
    with open(POSTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---
def get_coords(city):
    city = city.strip().lower()
    if city in CITIES: 
        return CITIES[city]
    try:
        r = requests.get(f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1", headers={'User-Agent': 'AstroMVP/1.0'})
        if r.status_code == 200 and r.json():
            return float(r.json()[0]["lat"]), float(r.json()[0]["lon"])
    except: 
        pass
    return 55.75, 37.62

def get_zodiac(deg):
    signs = ["aries", "taurus", "gemini", "cancer", "leo", "virgo", "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces"]
    return signs[int(deg // 30)]

# --- МАРШРУТЫ ---

# 1. ЛЕНТА ПОСТОВ
@app.route('/feed', methods=['GET'])
def feed():
    posts = load_posts()
    return jsonify(list(reversed(posts))), 200

# 2. АДМИНКА (ОБНОВЛЕНА)
@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if request.method == 'POST':
        password = request.form.get('password')
        if password != 'admin123':
            return jsonify({"error": "Неверный пароль"}), 403
        
        title = request.form.get('title')
        text = request.form.get('text')
        image_url = request.form.get('image_url', '')
        video_url = request.form.get('video_url', '')
        
        if not title or not text:
            return jsonify({"error": "Заголовок и текст обязательны"}), 400
            
        posts = load_posts()
        new_post = {
            "id": len(posts) + 1,
            "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "title": title,
            "text": text,
            "image_url": image_url,
            "video_url": video_url
        }
        posts.append(new_post)
        save_posts(posts)
        return redirect('/admin') # Перенаправляем на список, чтобы увидеть результат
    
    # Если GET запрос - показываем форму И список постов
    posts = load_posts()
    posts_list_html = ""
    
    for post in posts:
        summary = (post['text'][:50] + "...") if len(post['text']) > 50 else post['text']
        posts_list_html += f"""
        <div style="border:1px solid #ddd; padding:10px; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center;">
            <div>
                <b>{post['title']}</b><br>
                <small style="color:#666">{post['date']}</small><br>
                <span style="font-size:0.9em">{summary}</span>
            </div>
            <a href="/admin/delete/{post['id']}" style="background:#ff4444; color:white; padding:5px 10px; text-decoration:none; border-radius:4px; font-size:14px;" onclick="return confirm('Удалить этот пост?');">Удалить</a>
        </div>
        """

    return f"""
    <html><head><style>body{{font-family:sans-serif;max-width:600px;margin:20px auto;}}input,textarea{{width:100%;margin-bottom:10px;padding:8px;}}.btn-add{{background:green;color:white;padding:10px;border:none;cursor:pointer;}}</style></head><body>
    <h2>Админка: Новый пост</h2>
    <form method="POST">
        <input type="password" name="password" placeholder="Пароль администратора"><br>
        <input type="text" name="title" placeholder="Заголовок поста" required><br>
        <textarea name="text" rows="5" placeholder="Текст поста" required></textarea><br>
        <input type="text" name="image_url" placeholder="Ссылка на картинку (.jpg/.png)"><br>
        <input type="text" name="video_url" placeholder="Ссылка на видео (YouTube Embed URL)"><br>
        <button type="submit" class="btn-add">Опубликовать</button>
    </form>
    
    <hr>
    <h3>Список постов</h3>
    {posts_list_html}
    </body></html>
    """

# 3. УДАЛЕНИЕ ПОСТА (НОВЫЙ)
@app.route('/admin/delete/<int:post_id>')
def delete_post(post_id):
    posts = load_posts()
    # Оставляем все посты, КРОМЕ того, у которого этот ID
    new_posts = [p for p in posts if p.get('id') != post_id]
    save_posts(new_posts)
    return redirect('/admin')

# 4. АСТРОЛОГИЯ
@app.route("/calc", methods=["POST"])
@app.route("/api/calc", methods=["POST"])
def calc():
    try:
        data = request.json
        name = data.get("name", "Гость")
        raw_date = data["birth_date"]
        
        birth_date = None
        for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
            try:
                birth_date = datetime.datetime.strptime(raw_date, fmt)
                break
            except ValueError:
                pass
        
        if not birth_date:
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
             "health": HEALTH_MATRIX.get(sun_sign, "Слушайте своё тело...") if focus in ["health", "both"] else "Доступно в полной версии.",
             "finance": FINANCE_MATRIX.get(moon_sign, "Планируйте траты...") if focus in ["finance", "both"] else "Доступно в полной версии.",
             "disclaimer": DISCLAIMER,
             "generated_at": datetime.datetime.now(tz).isoformat()
        }
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": "Ошибка расчёта", "details": str(e)}), 400

@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200

# 5. ГЛАВНАЯ СТРАНИЦА
@app.route("/")
def index():
    return """
    <html>
    <head>
        <title>AstroBlog</title>
        <style>
            body { font-family: sans-serif; max-width: 700px; margin: 0 auto; padding: 20px; background: #f4f4f9; }
            .post { background: white; padding: 20px; margin-bottom: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
            .post img { max-width: 100%; height: auto; border-radius: 4px; margin-top: 10px; }
            .post iframe { width: 100%; height: 315px; border: none; margin-top: 10px; }
            h1 { color: #333; }
            .date { color: #888; font-size: 0.9em; }
            .form-section { background: white; padding: 20px; border-radius: 8px; margin-top: 30px; }
            input, select { width: 100%; padding: 10px; margin-bottom: 10px; box-sizing: border-box; }
            button { background: #007bff; color: white; padding: 10px 20px; border: none; cursor: pointer; border-radius: 4px; }
        </style>
    </head>
    <body>
        <h1>🌟 AstroBlog</h1>
        <div id="feed">Загрузка ленты...</div>
        <hr>
        <div class="form-section">
            <h2>Заказать персональный прогноз</h2>
            <form id="astro-form">
                <input type="text" name="name" placeholder="Ваше имя" required><br><br>
                <label>Дата рождения:</label><input type="date" name="birth_date" required><br><br>
                <label>Время рождения:</label><input type="time" name="birth_time" value="12:00"><br><br>
                <label>Место рождения:</label><input type="text" name="city" placeholder="Например: Москва" required><br><br>
                <select name="focus">
                    <option value="both">Полный прогноз (Здоровье + Финансы)</option>
                    <option value="health">Только Здоровье</option>
                    <option value="finance">Только Финансы</option>
                </select><br><br>
                <input type="email" name="contact" placeholder="Email для получения результата" required><br><br>
                <button type="submit">Рассчитать прогноз</button>
            </form>
            <div id="result" style="margin-top:20px;"></div>
        </div>
        <script>
            fetch('/feed').then(r=>r.json()).then(posts=>{
                const div=document.getElementById('feed');
                if(!posts.length){div.innerHTML='<p>Пока нет постов.</p>';return;}
                div.innerHTML=posts.map(p=>{
                    let media='';
                    if(p.image_url) media+=`<img src="${p.image_url}" alt="Post Image">`;
                    if(p.video_url) media+=`<iframe src="${p.video_url}" allowfullscreen></iframe>`;
                    return `<div class="post"><div class="date">${p.date}</div><h3>${p.title}</h3><p>${p.text.replace(/\\n/g,'<br>')}</p>${media}</div>`;
                }).join('');
            });
            document.getElementById('astro-form').addEventListener('submit',async e=>{
                e.preventDefault();
                const data=Object.fromEntries(new FormData(e.target));
                const res=await fetch('/calc',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
                const result=await res.json();
                const div=document.getElementById('result');
                if(result.error){div.innerHTML=`<p style="color:red"><b>Ошибка:</b> ${result.details||result.error}</p>`;}
                else{div.innerHTML=`<h3>Прогноз для ${result.name}</h3><p><b>Солнце:</b> ${result.sun_sign}</p><p><b>Луна:</b> ${result.moon_sign}</p><p><b>Здоровье:</b> ${result.health}</p><p><b>Финансы:</b> ${result.finance}</p><small><i>${result.disclaimer}</i></small>`;}
            });
        </script>
    </body>
    </html>
    """

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)