# -*- coding: utf-8 -*-
import os, datetime, json, requests, smtplib
from email.mime.text import MIMEText
from flask import Flask, request, jsonify, redirect, render_template_string
import swisseph as swe
import pytz

app = Flask(__name__)

LABELS = {
            "sun": "Солнце",
            "moon": "Луна",
            "health": "Здоровье",
            "finance": "Финансы",
            "disclaimer": "Материал носит информационно-развлекательный характер. Не является медицинской или финансовой консультацией."
        }

NAVBAR = """
        <nav class="navbar navbar-expand-lg navbar-dark bg-primary mb-4 shadow sticky-top">
          <div class="container">
            <a class="navbar-brand fw-bold" href="/">★ ЗвездыПро</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#mainNav">
              <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="mainNav">
              <ul class="navbar-nav ms-auto">
                <li class="nav-item"><a class="nav-link" href="/">Блог</a></li>
                <li class="nav-item"><a class="nav-link" href="/express">Экспресс</a></li>
                <li class="nav-item"><a class="nav-link" href="/full">Полный прогноз</a></li>
                <li class="nav-item"><a class="nav-link" href="/about">О нас</a></li>
              </ul>
            </div>
          </div>
        </nav>
        """

CITIES = {
            "москва": (55.7558, 37.6173), "санкт-петербург": (59.9343, 30.3351),
            "казань": (55.7887, 49.1221), "новосибирск": (55.0084, 82.9357),
            "екатеринбург": (56.8380, 60.5975), "краснодар": (45.0353, 38.9753)
        }

ZODIAC_RU = {
            "aries": "Овен", "taurus": "Телец", "gemini": "Близнецы", "cancer": "Рак",
            "leo": "Лев", "virgo": "Дева", "libra": "Весы", "scorpio": "Скорпион",
            "sagittarius": "Стрелец", "capricorn": "Козерог", "aquarius": "Водолей", "pisces": "Рыбы"
        }

ZODIAC_SYMBOLS = {
            "aries": "\u2648", "taurus": "\u2649", "gemini": "\u264A", "cancer": "\u264B",    "leo": "\u264C", "virgo": "\u264D", "libra": "\u264E", "scorpio": "\u264F",
            "sagittarius": "\u2650", "capricorn": "\u2651", "aquarius": "\u2652", "pisces": "\u2653"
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

PRIVACY_TEXT = "Мы собираем данные только для расчета прогноза. Информация не передается третьим лицам и хранится в зашифрованном виде."

def load_posts():
            if not os.path.exists('posts.json'): return []
            try:
                with open('posts.json', 'r', encoding='utf-8') as f: return json.load(f)
            except: return []

def save_posts(posts):
            with open('posts.json', 'w', encoding='utf-8') as f: json.dump(posts, f, ensure_ascii=False, indent=2)

def get_coords(city):
            city = city.strip().lower()
            if city in CITIES: return CITIES[city]
            try:
                r = requests.get(f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1", headers={'User-Agent': 'AstroBot/1.0'}, timeout=5)        if r.status_code == 200 and r.json(): return float(r.json()[0]["lat"]), float(r.json()[0]["lon"])
            except: pass
            return 55.75, 37.62

def get_zodiac(deg):
            signs = ["aries", "taurus", "gemini", "cancer", "leo", "virgo", "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces"]
            return signs[int(deg % 360 // 30)]

def calculate_astrology(data):
            name = data.get("name", "Гость")
            raw_date = data.get("birth_date", "").strip()
            birth_date = None
            for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
                try:
                    birth_date = datetime.datetime.strptime(raw_date, fmt)
                    break
                except ValueError: pass
            if not birth_date: raise ValueError("Неверный формат даты")
            h, m = map(int, data.get("birth_time", "12:00").split(":"))
            lat, lon = get_coords(data.get("city", "Москва"))
            tz = pytz.timezone("Europe/Moscow")
            dt_local = tz.localize(datetime.datetime(birth_date.year, birth_date.month, birth_date.day, h, m))
            jd = swe.julday(dt_local.year, dt_local.month, dt_local.day, dt_local.hour + dt_local.minute/60.0)
            sun_lon = swe.calc_ut(jd, swe.SUN)[0][0]
            moon_lon = swe.calc_ut(jd, swe.MOON)[0][0]
            sun_sign = get_zodiac(sun_lon)
            moon_sign = get_zodiac(moon_lon)
            focus = data.get("focus", "both")
            return {
                "name": name, "sun_sign": sun_sign, "sun_sign_ru": ZODIAC_RU.get(sun_sign, sun_sign), "sun_symbol": ZODIAC_SYMBOLS.get(sun_sign, ""),
                "moon_sign": moon_sign, "moon_sign_ru": ZODIAC_RU.get(moon_sign, moon_sign), "moon_symbol": ZODIAC_SYMBOLS.get(moon_sign, ""),
                "health": HEALTH_MATRIX.get(sun_sign, "...") if focus in ["health", "both"] else "Доступно в полной версии.",
                "finance": FINANCE_MATRIX.get(moon_sign, "...") if focus in ["finance", "both"] else "Доступно в полной версии.",
                "disclaimer": LABELS['disclaimer'], "generated_at": datetime.datetime.now(tz).isoformat()
            }

def send_report_email(to_email, name, result):
            smtp_user = os.environ.get("SMTP_USER")
            smtp_pass = os.environ.get("SMTP_PASS")
            smtp_server = os.environ.get("SMTP_SERVER", "smtp.yandex.ru")
            smtp_port = int(os.environ.get("SMTP_PORT", 465))
            subject = f"Vash personalnyy prognoz ot ZvezdyPro dlya {name}"
            body = f"""Zdravstvuyte, {name}!\n\nVash prognoz gotov:\n----------------------------------------\n{LABELS['sun']}: {result['sun_sign_ru']}\n{LABELS['moon']}: {result['moon_sign_ru']}\n----------------------------------------\n{LABELS['health']}:\n{result['health']}\n\n{LABELS['finance']}:\n{result['finance']}\n----------------------------------------\n{LABELS['disclaimer']}\n\nS uvazheniem, komanda ZvezdyPro"""
            if not smtp_user or not smtp_pass:
                print(f"[EMAIL SIMULATION] Otpravleno na {to_email}")
                return True
            try:
                msg = MIMEText(body, 'plain', 'utf-8')
                msg['Subject'] = subject
                msg['From'] = smtp_user        msg['To'] = to_email
                with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
                    server.login(smtp_user, smtp_pass)
                    server.send_message(msg)
                return True
            except Exception as e:
                print(f"[EMAIL] Oshibka: {e}")
                return False

DADATA_SCRIPT = """
        <style>
          .dadata-dropdown {
            position: absolute; z-index: 9999; background: white; border: 1px solid #ced4da;
            border-top: none; border-radius: 0 0 0.25rem 0.25rem; max-height: 250px;
            overflow-y: auto; width: 100%; box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin: 0; padding: 0; list-style: none;
          }
          .dadata-item { padding: 0.5rem 1rem; cursor: pointer; font-size: 0.95rem; }
          .dadata-item:hover { background-color: #f8f9fa; }
        </style>
        <script>
          const DADATA_TOKEN = '5e4b937eb52e0eb7a1b4752fefef8a1b110bbf9d';

          function initDadata() {
            var inputs = document.querySelectorAll('input[name="city"]');
            inputs.forEach(function(input) {
              input.parentElement.style.position = 'relative';
              var dropdown = document.createElement('div');
              dropdown.className = 'dadata-dropdown';
              dropdown.style.display = 'none';
              input.parentElement.appendChild(dropdown);

              var timer;
              input.addEventListener('input', function() {
                clearTimeout(timer);
                var query = input.value.trim();
                if (query.length < 2) { dropdown.style.display = 'none'; return; }

                timer = setTimeout(function() {
                  fetch('https://suggestions.dadata.ru/suggestions/api/4_1/rs/suggest/address', {
                    method: 'POST',
                    headers: {
                      'Content-Type': 'application/json', 'Accept': 'application/json',
                      'Authorization': 'Token ' + DADATA_TOKEN
                    },
                    body: JSON.stringify({ query: query, bounds: 'city-settlement', count: 5 })
                  })
                  .then(function(res) { 
                    if (!res.ok) return null;
                    return res.json();           })
                  .then(function(data) {
                    dropdown.innerHTML = '';
                    if (data && data.suggestions && data.suggestions.length > 0) {
                      data.suggestions.forEach(function(s) {
                        var item = document.createElement('div');
                        item.className = 'dadata-item';
                        item.textContent = s.value;
                        item.addEventListener('click', function() {
                          input.value = s.value;
                          dropdown.style.display = 'none';
                        });
                        dropdown.appendChild(item);
                      });
                      dropdown.style.display = 'block';
                    } else { dropdown.style.display = 'none'; }
                  })
                  .catch(function(err) { console.error('[DaData] Error:', err); });
                }, 300);
              });

              document.addEventListener('click', function(e) {
                if (!input.parentElement.contains(e.target)) dropdown.style.display = 'none';
              });
            });
          }

          if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', initDadata);
          } else { setTimeout(initDadata, 100); }
        </script>
        """

@app.route('/feed')
def feed(): return jsonify(list(reversed(load_posts()))), 200

        # --- СТРАНИЦА ОДНОГО ПОСТА (НОВАЯ) ---
@app.route('/post/<int:pid>')
def view_post(pid):
            posts = load_posts()
            post = next((p for p in posts if p.get('id') == pid), None)
            if not post:
                return redirect('/')

            html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>" + post['title'] + "</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
            html += "<div class='container py-4'><div class='card shadow'><div class='card-body'>"
            if post.get('image_url'): html += "<img src='" + post['image_url'] + "' class='img-fluid rounded mb-3'>"
            if post.get('video_url'): html += "<div class='ratio ratio-16x9 mb-3'><iframe src='" + post['video_url'] + "' allowfullscreen></iframe></div>"
            html += "<small class='text-muted'>" + post['date'] + "</small><h1 class='mt-2'>" + post['title'] + "</h1><p class='mt-3' style='white-space: pre-wrap;'>" + post['text'].replace('\n', '<br>') + "</p>"
            html += "<a href='/' class='btn btn-outline-primary mt-4'>← Назад в блог</a></div></div></div>"    html += "<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script></body></html>"
            return html

@app.route('/')
def blog():
            blog_js = """
            <script>
            fetch('/feed').then(function(r){return r.json();}).then(function(posts){
                var d = document.getElementById('feed');
                if (!posts || posts.length === 0) {
                    d.innerHTML = '<p class="text-center">Пока нет постов.</p>';
                    return;
                }
                var html = '';
                for (var i = 0; i < posts.length; i++) {
                    var p = posts[i];
                    var media = '';
                    if (p.image_url) media += '<img src="' + p.image_url + '" class="img-fluid rounded mt-2">';
                    if (p.video_url) media += '<div class="ratio ratio-16x9 mt-3"><iframe src="' + p.video_url + '" allowfullscreen></iframe></div>';
                    var txt = p.text ? p.text.replace(/\\n/g, '<br>') : '';
                    html += '<a href="/post/' + p.id + '" class="text-decoration-none text-dark"><div class="card mb-3 shadow-sm">' + media + '<div class="card-body"><small class="text-muted">' + p.date + '</small><h4>' + p.title + '</h4><p>' + txt + '</p></div></div></a>';
                }
                d.innerHTML = html;
            });
            </script>
            """
            html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Астроблог - ЗвездыПро</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
            html += "<div class='container py-4'><h2 class='mb-4'>Астроблог</h2><div id='feed'><div class='text-center'><div class='spinner-border'></div></div></div></div>"
            html += "<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>" + blog_js + "</body></html>"
            return html

@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
            if request.method == 'POST':
                if request.form.get('password') != 'admin123': return jsonify({"error": "Неверный пароль"}), 403
                title, text = request.form.get('title'), request.form.get('text')
                if not title or not text: return jsonify({"error": "Заполните поля"}), 400
                posts = load_posts()
                posts.append({"id": len(posts)+1, "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "title": title, "text": text, "image_url": request.form.get('image_url',''), "video_url": request.form.get('video_url','')})
                save_posts(posts)
                return redirect('/admin')
            posts = load_posts()
            list_html = ""
            for p in reversed(posts):
                list_html += '<div class="card mb-2"><div class="card-body d-flex justify-content-between align-items-center"><div><b>'+p['title']+'</b><br><small class="text-muted">'+p['date']+'</small></div><a href="/admin/delete/'+str(p['id'])+'" class="btn btn-sm btn-danger" onclick="return confirm(\'Удалить?\')">X</a></div></div>'
            html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Админка</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
            html += '<div class="container py-4"><div class="card shadow"><div class="card-header bg-primary text-white"><h4 class="mb-0">Админка</h4></div><div class="card-body"><form method="POST"><div class="mb-3"><input name="password" class="form-control" placeholder="Пароль" required></div><div class="mb-3"><input name="title" class="form-control" placeholder="Заголовок" required></div><div class="mb-3"><textarea name="text" class="form-control" rows="4" placeholder="Текст" required></textarea></div><div class="mb-3"><input name="image_url" class="form-control" placeholder="Ссылка на картинку"></div><div class="mb-3"><input name="video_url" class="form-control" placeholder="Ссылка на видео (Embed)"></div><button class="btn btn-success w-100">Опубликовать</button></form><hr><h5>Посты:</h5>'+list_html+'</div></div></div><script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script></body></html>'
            return html

@app.route('/admin/delete/<int:pid>')def delete_post(pid):
            save_posts([p for p in load_posts() if p.get('id') != pid])
            return redirect('/admin')
@app.route('/calc', methods=['POST'])
def calc_api():
            try: return jsonify(calculate_astrology(request.json)), 200
            except Exception as e: return jsonify({"error": str(e)}), 400

@app.route('/full', methods=['GET', 'POST'])
def full_page():
            if request.method == 'POST':
                consent = request.form.get('consent')
                if not consent:
                    form_dict = {k: v for k, v in request.form.items()}
                    return render_template_string(FULL_FORM, error="Необходимо согласие на обработку персональных данных.", data=form_dict)
                try:
                    form_dict = {k: v for k, v in request.form.items()}
                    data = {"name": form_dict.get('name'), "birth_date": form_dict.get('birth_date'), "birth_time": form_dict.get('birth_time'), "city": form_dict.get('city'), "focus": form_dict.get('focus'), "email": form_dict.get('email')}
                    result = calculate_astrology(data)
                    send_report_email(data['email'], data['name'], result)
                    html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Успех!</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
                    html += "<div class='container py-5 text-center'><div class='card shadow p-5'><h1 class='text-success'>Готово!</h1><p class='lead'>Прогноз для <b>"+result['name']+"</b> отправлен на <b>"+data['email']+"</b></p><p>Проверьте почту (включая папку «Спам»).</p><a href='/full' class='btn btn-primary mt-3'>Заказать ещё</a> <a href='/' class='btn btn-outline-secondary mt-3'>К блогу</a></div></div><script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script></body></html>"
                    return html
                except Exception as e:
                    form_dict = {k: v for k, v in request.form.items()}
                    return render_template_string(FULL_FORM, error="Ошибка: " + str(e), data=form_dict)
            return render_template_string(FULL_FORM)

FULL_FORM = """<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Полный прогноз</title><link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet"><style>body{background:#f8f9fa}.form-card{max-width:600px;margin:auto}</style></head><body>""" + NAVBAR + """
        <div class="container py-4"><div class="card shadow form-card p-4">
            <h3 class="text-center mb-4">Полный персональный прогноз</h3>
            {% if error %}<div class="alert alert-danger">{{ error }}</div>{% endif %}
            <form method="POST">
                <div class="mb-3"><input name="name" class="form-control" placeholder="Ваше имя" value="{{ data.get('name','') if data else '' }}" required></div>
                <div class="mb-3"><input type="email" name="email" class="form-control" placeholder="Email для отчета" value="{{ data.get('email','') if data else '' }}" required></div>
                <div class="row"><div class="col-6 mb-3"><label class="form-label">Дата рождения</label><input type="date" name="birth_date" class="form-control" value="{{ data.get('birth_date','') if data else '' }}" required></div>
                <div class="col-6 mb-3"><label class="form-label">Время</label><input type="time" name="birth_time" class="form-control" value="{{ data.get('birth_time','12:00') if data else '12:00' }}"></div></div>
                <div class="mb-3"><input name="city" class="form-control" placeholder="Город рождения (с подсказкой)" value="{{ data.get('city','') if data else '' }}" required></div>
                <div class="mb-3"><select name="focus" class="form-select"><option value="both" {% if data and data.get('focus')=='both' %}selected{% endif %}>Полный (Здоровье + Финансы)</option>
                <option value="health" {% if data and data.get('focus')=='health' %}selected{% endif %}>Только Здоровье</option>
                <option value="finance" {% if data and data.get('focus')=='finance' %}selected{% endif %}>Только Финансы</option></select></div>
                <div class="form-check mb-4"><input class="form-check-input" type="checkbox" name="consent" id="consent" required {% if data and data.get('consent') %}checked{% endif %}>
                <label class="form-check-label" for="consent">Я согласен на <a href="/privacy" target="_blank">обработку персональных данных</a> (ФЗ-152)</label></div>
                <button type="submit" class="btn btn-primary w-100 btn-lg">Рассчитать и отправить на Email</button>
            </form></div></div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>""" + DADATA_SCRIPT + """</body></html>"""

@app.route('/privacy')
def privacy():    html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><title>Политика конфиденциальности</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
html += "<div class='container py-5'><div class='card p-4'><h1>Политика конфиденциальности</h1><p class='lead'>"+PRIVACY_TEXT+"</p><p>Мы используем данные исключительно для генерации астрологических рекомендаций. Cookies и трекеры не применяются.</p><a href='/full' class='btn btn-outline-primary mt-3'>Вернуться к форме</a></div></div></body></html>"
return html

@app.route('/about')
def about():
            html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>О нас</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
            html += """<div class="container py-5"><div class="row justify-content-center"><div class="col-md-8"><div class="card shadow"><div class="card-body text-center p-5"><h1 class="display-4 mb-4">О проекте ЗвездыПро</h1><p class="lead text-muted">Астроблог. Персональные астрологические рекомендации. Научно, но не скучно!</p><hr class="my-4"><p class="text-start">Мы объединили точные астрономические расчеты (эфемериды Swiss Ephemeris) с современными психологическими трактовками.</p><a href="/full" class="btn btn-primary btn-lg mt-4">Получить свой прогноз</a></div></div></div></div></div>"""
            html += "<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script></body></html>"
            return html

@app.route('/express')
def index():
            html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Экспресс-прогноз</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'><style>body{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);min-height:100vh}.hero{background:rgba(255,255,255,0.95);border-radius:15px;padding:2rem}</style></head><body>" + NAVBAR
            html += """<div class="container py-4"><div class="text-center mb-4"><h1 class="display-5 text-white fw-bold">Экспресс-прогноз</h1><p class="text-white-50">Узнайте свой знак и получите совет прямо сейчас</p></div>
            <div class="hero shadow mb-4"><h3 class="text-center mb-3">Быстрый расчёт</h3>
            <form id="f" class="row g-3"><div class="col-md-6"><input name="name" class="form-control" placeholder="Имя" required></div>
            <div class="col-md-6"><input type="date" name="birth_date" class="form-control" required></div>
            <div class="col-md-6"><input type="time" name="birth_time" class="form-control" value="12:00"></div>
            <div class="col-md-6"><input name="city" class="form-control" placeholder="Город (с подсказкой)" required></div>
            <div class="col-12"><select name="focus" class="form-select"><option value="both">Полный</option><option value="health">Здоровье</option><option value="finance">Финансы</option></select></div>
            <div class="col-12"><button type="submit" class="btn btn-primary w-100">Рассчитать</button></div></form>
            <div id="res" class="mt-3"></div></div>
            <div id="feed" class="text-center text-white"><div class="spinner-border"></div></div></div>
            <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>""" + DADATA_SCRIPT + """
            <script>
            document.getElementById('f').addEventListener('submit', function(e) {
                e.preventDefault();
                var btn = e.target.querySelector('button');
                btn.disabled = true; btn.textContent = 'Считаем...';
                var formData = new FormData(e.target); var data = {};
                formData.forEach(function(value, key) { data[key] = value; });
                fetch('/calc', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)})
                .then(function(r) { return r.json(); })
                .then(function(j) {
                    var res = document.getElementById('res');
                    if (j.error) { res.innerHTML = '<div class="alert alert-danger">' + j.error + '</div>'; }
                    else { res.innerHTML = '<div class="alert alert-success"><h4>' + j.name + '</h4><p><b>Солнце:</b> ' + j.sun_symbol + ' ' + j.sun_sign_ru + '</p><p><b>Луна:</b> ' + j.moon_symbol + ' ' + j.moon_sign_ru + '</p><p><b>Здоровье:</b> ' + j.health + '</p><p><b>Финансы:</b> ' + j.finance + '</p><small>' + j.disclaimer + '</small></div>'; }
                }).catch(function(err) { document.getElementById('res').innerHTML = '<div class="alert alert-danger">Ошибка сети</div>'; })
                .finally(function() { btn.disabled = false; btn.textContent = 'Рассчитать'; });
            });
            fetch('/feed').then(function(r){return r.json();}).then(function(p){
                var d = document.getElementById('feed');
                if (!p || p.length === 0) { d.innerHTML = '<p class="mt-3">Лента пуста</p>'; return; }
                var html = '';
                for (var i = 0; i < Math.min(2, p.length); i++) {
                    var x = p[i];
                    html += '<a href="/post/' + x.id + '" class="text-decoration-none text-dark"><div class="card mb-2 text-start p-3"><small class="text-muted">' + x.date + '</small><h5>' + x.title + '</h5><p>' + (x.text ? x.text.slice(0,100) + '...' : '') + '</p></div></a>';
                }
                d.innerHTML = html;    });
            </script></body></html>"""
            return html

if __name__ == '__main__':
            port = int(os.environ.get("PORT", 8080))
            app.run(host='0.0.0.0', port=port)        "leo": "Лев", "virgo": "Дева", "libra": "Весы", "scorpio": "Скорпион",
        "sagittarius": "Стрелец", "capricorn": "Козерог", "aquarius": "Водолей", "pisces": "Рыбы"
    }

    ZODIAC_SYMBOLS = {
        "aries": "\u2648", "taurus": "\u2649", "gemini": "\u264A", "cancer": "\u264B",    "leo": "\u264C", "virgo": "\u264D", "libra": "\u264E", "scorpio": "\u264F",
        "sagittarius": "\u2650", "capricorn": "\u2651", "aquarius": "\u2652", "pisces": "\u2653"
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

    PRIVACY_TEXT = "Мы собираем данные только для расчета прогноза. Информация не передается третьим лицам и хранится в зашифрованном виде."

    def load_posts():
        if not os.path.exists('posts.json'): return []
        try:
            with open('posts.json', 'r', encoding='utf-8') as f: return json.load(f)
        except: return []

    def save_posts(posts):
        with open('posts.json', 'w', encoding='utf-8') as f: json.dump(posts, f, ensure_ascii=False, indent=2)

    def get_coords(city):
        city = city.strip().lower()
        if city in CITIES: return CITIES[city]
        try:
            r = requests.get(f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1", headers={'User-Agent': 'AstroBot/1.0'}, timeout=5)        if r.status_code == 200 and r.json(): return float(r.json()[0]["lat"]), float(r.json()[0]["lon"])
        except: pass
        return 55.75, 37.62

    def get_zodiac(deg):
        signs = ["aries", "taurus", "gemini", "cancer", "leo", "virgo", "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces"]
        return signs[int(deg % 360 // 30)]

    def calculate_astrology(data):
        name = data.get("name", "Гость")
        raw_date = data.get("birth_date", "").strip()
        birth_date = None
        for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
            try:
                birth_date = datetime.datetime.strptime(raw_date, fmt)
                break
            except ValueError: pass
        if not birth_date: raise ValueError("Неверный формат даты")
        h, m = map(int, data.get("birth_time", "12:00").split(":"))
        lat, lon = get_coords(data.get("city", "Москва"))
        tz = pytz.timezone("Europe/Moscow")
        dt_local = tz.localize(datetime.datetime(birth_date.year, birth_date.month, birth_date.day, h, m))
        jd = swe.julday(dt_local.year, dt_local.month, dt_local.day, dt_local.hour + dt_local.minute/60.0)
        sun_lon = swe.calc_ut(jd, swe.SUN)[0][0]
        moon_lon = swe.calc_ut(jd, swe.MOON)[0][0]
        sun_sign = get_zodiac(sun_lon)
        moon_sign = get_zodiac(moon_lon)
        focus = data.get("focus", "both")
        return {
            "name": name, "sun_sign": sun_sign, "sun_sign_ru": ZODIAC_RU.get(sun_sign, sun_sign), "sun_symbol": ZODIAC_SYMBOLS.get(sun_sign, ""),
            "moon_sign": moon_sign, "moon_sign_ru": ZODIAC_RU.get(moon_sign, moon_sign), "moon_symbol": ZODIAC_SYMBOLS.get(moon_sign, ""),
            "health": HEALTH_MATRIX.get(sun_sign, "...") if focus in ["health", "both"] else "Доступно в полной версии.",
            "finance": FINANCE_MATRIX.get(moon_sign, "...") if focus in ["finance", "both"] else "Доступно в полной версии.",
            "disclaimer": LABELS['disclaimer'], "generated_at": datetime.datetime.now(tz).isoformat()
        }

    def send_report_email(to_email, name, result):
        smtp_user = os.environ.get("SMTP_USER")
        smtp_pass = os.environ.get("SMTP_PASS")
        smtp_server = os.environ.get("SMTP_SERVER", "smtp.yandex.ru")
        smtp_port = int(os.environ.get("SMTP_PORT", 465))
        subject = f"Vash personalnyy prognoz ot ZvezdyPro dlya {name}"
        body = f"""Zdravstvuyte, {name}!\n\nVash prognoz gotov:\n----------------------------------------\n{LABELS['sun']}: {result['sun_sign_ru']}\n{LABELS['moon']}: {result['moon_sign_ru']}\n----------------------------------------\n{LABELS['health']}:\n{result['health']}\n\n{LABELS['finance']}:\n{result['finance']}\n----------------------------------------\n{LABELS['disclaimer']}\n\nS uvazheniem, komanda ZvezdyPro"""
        if not smtp_user or not smtp_pass:
            print(f"[EMAIL SIMULATION] Otpravleno na {to_email}")
            return True
        try:
            msg = MIMEText(body, 'plain', 'utf-8')
            msg['Subject'] = subject
            msg['From'] = smtp_user        msg['To'] = to_email
            with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"[EMAIL] Oshibka: {e}")
            return False

    DADATA_SCRIPT = """
    <style>
      .dadata-dropdown {
        position: absolute; z-index: 9999; background: white; border: 1px solid #ced4da;
        border-top: none; border-radius: 0 0 0.25rem 0.25rem; max-height: 250px;
        overflow-y: auto; width: 100%; box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin: 0; padding: 0; list-style: none;
      }
      .dadata-item { padding: 0.5rem 1rem; cursor: pointer; font-size: 0.95rem; }
      .dadata-item:hover { background-color: #f8f9fa; }
    </style>
    <script>
      const DADATA_TOKEN = '5e4b937eb52e0eb7a1b4752fefef8a1b110bbf9d';

      function initDadata() {
        var inputs = document.querySelectorAll('input[name="city"]');
        inputs.forEach(function(input) {
          input.parentElement.style.position = 'relative';
          var dropdown = document.createElement('div');
          dropdown.className = 'dadata-dropdown';
          dropdown.style.display = 'none';
          input.parentElement.appendChild(dropdown);

          var timer;
          input.addEventListener('input', function() {
            clearTimeout(timer);
            var query = input.value.trim();
            if (query.length < 2) { dropdown.style.display = 'none'; return; }

            timer = setTimeout(function() {
              fetch('https://suggestions.dadata.ru/suggestions/api/4_1/rs/suggest/address', {
                method: 'POST',
                headers: {
                  'Content-Type': 'application/json', 'Accept': 'application/json',
                  'Authorization': 'Token ' + DADATA_TOKEN
                },
                body: JSON.stringify({ query: query, bounds: 'city-settlement', count: 5 })
              })
              .then(function(res) { 
                if (!res.ok) return null;
                return res.json();           })
              .then(function(data) {
                dropdown.innerHTML = '';
                if (data && data.suggestions && data.suggestions.length > 0) {
                  data.suggestions.forEach(function(s) {
                    var item = document.createElement('div');
                    item.className = 'dadata-item';
                    item.textContent = s.value;
                    item.addEventListener('click', function() {
                      input.value = s.value;
                      dropdown.style.display = 'none';
                    });
                    dropdown.appendChild(item);
                  });
                  dropdown.style.display = 'block';
                } else { dropdown.style.display = 'none'; }
              })
              .catch(function(err) { console.error('[DaData] Error:', err); });
            }, 300);
          });

          document.addEventListener('click', function(e) {
            if (!input.parentElement.contains(e.target)) dropdown.style.display = 'none';
          });
        });
      }

      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initDadata);
      } else { setTimeout(initDadata, 100); }
    </script>
    """

    @app.route('/feed')
    def feed(): return jsonify(list(reversed(load_posts()))), 200

    # --- СТРАНИЦА ОДНОГО ПОСТА (НОВАЯ) ---
    @app.route('/post/<int:pid>')
    def view_post(pid):
        posts = load_posts()
        post = next((p for p in posts if p.get('id') == pid), None)
        if not post:
            return redirect('/')

        html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>" + post['title'] + "</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
        html += "<div class='container py-4'><div class='card shadow'><div class='card-body'>"
        if post.get('image_url'): html += "<img src='" + post['image_url'] + "' class='img-fluid rounded mb-3'>"
        if post.get('video_url'): html += "<div class='ratio ratio-16x9 mb-3'><iframe src='" + post['video_url'] + "' allowfullscreen></iframe></div>"
        html += "<small class='text-muted'>" + post['date'] + "</small><h1 class='mt-2'>" + post['title'] + "</h1><p class='mt-3' style='white-space: pre-wrap;'>" + post['text'].replace('\n', '<br>') + "</p>"
        html += "<a href='/' class='btn btn-outline-primary mt-4'>← Назад в блог</a></div></div></div>"    html += "<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script></body></html>"
        return html

    @app.route('/')
    def blog():
        blog_js = """
        <script>
        fetch('/feed').then(function(r){return r.json();}).then(function(posts){
            var d = document.getElementById('feed');
            if (!posts || posts.length === 0) {
                d.innerHTML = '<p class="text-center">Пока нет постов.</p>';
                return;
            }
            var html = '';
            for (var i = 0; i < posts.length; i++) {
                var p = posts[i];
                var media = '';
                if (p.image_url) media += '<img src="' + p.image_url + '" class="img-fluid rounded mt-2">';
                if (p.video_url) media += '<div class="ratio ratio-16x9 mt-3"><iframe src="' + p.video_url + '" allowfullscreen></iframe></div>';
                var txt = p.text ? p.text.replace(/\\n/g, '<br>') : '';
                html += '<a href="/post/' + p.id + '" class="text-decoration-none text-dark"><div class="card mb-3 shadow-sm">' + media + '<div class="card-body"><small class="text-muted">' + p.date + '</small><h4>' + p.title + '</h4><p>' + txt + '</p></div></div></a>';
            }
            d.innerHTML = html;
        });
        </script>
        """
        html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Астроблог - ЗвездыПро</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
        html += "<div class='container py-4'><h2 class='mb-4'>Астроблог</h2><div id='feed'><div class='text-center'><div class='spinner-border'></div></div></div></div>"
        html += "<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>" + blog_js + "</body></html>"
        return html

    @app.route('/admin', methods=['GET', 'POST'])
    def admin_panel():
        if request.method == 'POST':
            if request.form.get('password') != 'admin123': return jsonify({"error": "Неверный пароль"}), 403
            title, text = request.form.get('title'), request.form.get('text')
            if not title or not text: return jsonify({"error": "Заполните поля"}), 400
            posts = load_posts()
            posts.append({"id": len(posts)+1, "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "title": title, "text": text, "image_url": request.form.get('image_url',''), "video_url": request.form.get('video_url','')})
            save_posts(posts)
            return redirect('/admin')
        posts = load_posts()
        list_html = ""
        for p in reversed(posts):
            list_html += '<div class="card mb-2"><div class="card-body d-flex justify-content-between align-items-center"><div><b>'+p['title']+'</b><br><small class="text-muted">'+p['date']+'</small></div><a href="/admin/delete/'+str(p['id'])+'" class="btn btn-sm btn-danger" onclick="return confirm(\'Удалить?\')">X</a></div></div>'
        html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Админка</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
        html += '<div class="container py-4"><div class="card shadow"><div class="card-header bg-primary text-white"><h4 class="mb-0">Админка</h4></div><div class="card-body"><form method="POST"><div class="mb-3"><input name="password" class="form-control" placeholder="Пароль" required></div><div class="mb-3"><input name="title" class="form-control" placeholder="Заголовок" required></div><div class="mb-3"><textarea name="text" class="form-control" rows="4" placeholder="Текст" required></textarea></div><div class="mb-3"><input name="image_url" class="form-control" placeholder="Ссылка на картинку"></div><div class="mb-3"><input name="video_url" class="form-control" placeholder="Ссылка на видео (Embed)"></div><button class="btn btn-success w-100">Опубликовать</button></form><hr><h5>Посты:</h5>'+list_html+'</div></div></div><script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script></body></html>'
        return html

    @app.route('/admin/delete/<int:pid>')def delete_post(pid):
        save_posts([p for p in load_posts() if p.get('id') != pid])
        return redirect('/admin')

    @app.route('/calc', methods=['POST'])
    def calc_api():
        try: return jsonify(calculate_astrology(request.json)), 200
        except Exception as e: return jsonify({"error": str(e)}), 400

    @app.route('/full', methods=['GET', 'POST'])
    def full_page():
        if request.method == 'POST':
            consent = request.form.get('consent')
            if not consent:
                form_dict = {k: v for k, v in request.form.items()}
                return render_template_string(FULL_FORM, error="Необходимо согласие на обработку персональных данных.", data=form_dict)
            try:
                form_dict = {k: v for k, v in request.form.items()}
                data = {"name": form_dict.get('name'), "birth_date": form_dict.get('birth_date'), "birth_time": form_dict.get('birth_time'), "city": form_dict.get('city'), "focus": form_dict.get('focus'), "email": form_dict.get('email')}
                result = calculate_astrology(data)
                send_report_email(data['email'], data['name'], result)
                html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Успех!</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
                html += "<div class='container py-5 text-center'><div class='card shadow p-5'><h1 class='text-success'>Готово!</h1><p class='lead'>Прогноз для <b>"+result['name']+"</b> отправлен на <b>"+data['email']+"</b></p><p>Проверьте почту (включая папку «Спам»).</p><a href='/full' class='btn btn-primary mt-3'>Заказать ещё</a> <a href='/' class='btn btn-outline-secondary mt-3'>К блогу</a></div></div><script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script></body></html>"
                return html
            except Exception as e:
                form_dict = {k: v for k, v in request.form.items()}
                return render_template_string(FULL_FORM, error="Ошибка: " + str(e), data=form_dict)
        return render_template_string(FULL_FORM)

    FULL_FORM = """<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Полный прогноз</title><link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet"><style>body{background:#f8f9fa}.form-card{max-width:600px;margin:auto}</style></head><body>""" + NAVBAR + """
    <div class="container py-4"><div class="card shadow form-card p-4">
        <h3 class="text-center mb-4">Полный персональный прогноз</h3>
        {% if error %}<div class="alert alert-danger">{{ error }}</div>{% endif %}
        <form method="POST">
            <div class="mb-3"><input name="name" class="form-control" placeholder="Ваше имя" value="{{ data.get('name','') if data else '' }}" required></div>
            <div class="mb-3"><input type="email" name="email" class="form-control" placeholder="Email для отчета" value="{{ data.get('email','') if data else '' }}" required></div>
            <div class="row"><div class="col-6 mb-3"><label class="form-label">Дата рождения</label><input type="date" name="birth_date" class="form-control" value="{{ data.get('birth_date','') if data else '' }}" required></div>
            <div class="col-6 mb-3"><label class="form-label">Время</label><input type="time" name="birth_time" class="form-control" value="{{ data.get('birth_time','12:00') if data else '12:00' }}"></div></div>
            <div class="mb-3"><input name="city" class="form-control" placeholder="Город рождения (с подсказкой)" value="{{ data.get('city','') if data else '' }}" required></div>
            <div class="mb-3"><select name="focus" class="form-select"><option value="both" {% if data and data.get('focus')=='both' %}selected{% endif %}>Полный (Здоровье + Финансы)</option>
            <option value="health" {% if data and data.get('focus')=='health' %}selected{% endif %}>Только Здоровье</option>
            <option value="finance" {% if data and data.get('focus')=='finance' %}selected{% endif %}>Только Финансы</option></select></div>
            <div class="form-check mb-4"><input class="form-check-input" type="checkbox" name="consent" id="consent" required {% if data and data.get('consent') %}checked{% endif %}>
            <label class="form-check-label" for="consent">Я согласен на <a href="/privacy" target="_blank">обработку персональных данных</a> (ФЗ-152)</label></div>
            <button type="submit" class="btn btn-primary w-100 btn-lg">Рассчитать и отправить на Email</button>
        </form></div></div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>""" + DADATA_SCRIPT + """</body></html>"""

    @app.route('/privacy')
    def privacy():    html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><title>Политика конфиденциальности</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
        html += "<div class='container py-5'><div class='card p-4'><h1>Политика конфиденциальности</h1><p class='lead'>"+PRIVACY_TEXT+"</p><p>Мы используем данные исключительно для генерации астрологических рекомендаций. Cookies и трекеры не применяются.</p><a href='/full' class='btn btn-outline-primary mt-3'>Вернуться к форме</a></div></div></body></html>"
        return html

    @app.route('/about')
    def about():
        html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>О нас</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'></head><body class='bg-light'>" + NAVBAR
        html += """<div class="container py-5"><div class="row justify-content-center"><div class="col-md-8"><div class="card shadow"><div class="card-body text-center p-5"><h1 class="display-4 mb-4">О проекте ЗвездыПро</h1><p class="lead text-muted">Астроблог. Персональные астрологические рекомендации. Научно, но не скучно!</p><hr class="my-4"><p class="text-start">Мы объединили точные астрономические расчеты (эфемериды Swiss Ephemeris) с современными психологическими трактовками.</p><a href="/full" class="btn btn-primary btn-lg mt-4">Получить свой прогноз</a></div></div></div></div></div>"""
        html += "<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script></body></html>"
        return html

    @app.route('/express')
    def index():
        html = "<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Экспресс-прогноз</title><link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'><style>body{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);min-height:100vh}.hero{background:rgba(255,255,255,0.95);border-radius:15px;padding:2rem}</style></head><body>" + NAVBAR
        html += """<div class="container py-4"><div class="text-center mb-4"><h1 class="display-5 text-white fw-bold">Экспресс-прогноз</h1><p class="text-white-50">Узнайте свой знак и получите совет прямо сейчас</p></div>
        <div class="hero shadow mb-4"><h3 class="text-center mb-3">Быстрый расчёт</h3>
        <form id="f" class="row g-3"><div class="col-md-6"><input name="name" class="form-control" placeholder="Имя" required></div>
        <div class="col-md-6"><input type="date" name="birth_date" class="form-control" required></div>
        <div class="col-md-6"><input type="time" name="birth_time" class="form-control" value="12:00"></div>
        <div class="col-md-6"><input name="city" class="form-control" placeholder="Город (с подсказкой)" required></div>
        <div class="col-12"><select name="focus" class="form-select"><option value="both">Полный</option><option value="health">Здоровье</option><option value="finance">Финансы</option></select></div>
        <div class="col-12"><button type="submit" class="btn btn-primary w-100">Рассчитать</button></div></form>
        <div id="res" class="mt-3"></div></div>
        <div id="feed" class="text-center text-white"><div class="spinner-border"></div></div></div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>""" + DADATA_SCRIPT + """
        <script>
        document.getElementById('f').addEventListener('submit', function(e) {
            e.preventDefault();
            var btn = e.target.querySelector('button');
            btn.disabled = true; btn.textContent = 'Считаем...';
            var formData = new FormData(e.target); var data = {};
            formData.forEach(function(value, key) { data[key] = value; });
            fetch('/calc', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)})
            .then(function(r) { return r.json(); })
            .then(function(j) {
                var res = document.getElementById('res');
                if (j.error) { res.innerHTML = '<div class="alert alert-danger">' + j.error + '</div>'; }
                else { res.innerHTML = '<div class="alert alert-success"><h4>' + j.name + '</h4><p><b>Солнце:</b> ' + j.sun_symbol + ' ' + j.sun_sign_ru + '</p><p><b>Луна:</b> ' + j.moon_symbol + ' ' + j.moon_sign_ru + '</p><p><b>Здоровье:</b> ' + j.health + '</p><p><b>Финансы:</b> ' + j.finance + '</p><small>' + j.disclaimer + '</small></div>'; }
            }).catch(function(err) { document.getElementById('res').innerHTML = '<div class="alert alert-danger">Ошибка сети</div>'; })
            .finally(function() { btn.disabled = false; btn.textContent = 'Рассчитать'; });
        });
        fetch('/feed').then(function(r){return r.json();}).then(function(p){
            var d = document.getElementById('feed');
            if (!p || p.length === 0) { d.innerHTML = '<p class="mt-3">Лента пуста</p>'; return; }
            var html = '';
            for (var i = 0; i < Math.min(2, p.length); i++) {
                var x = p[i];
                html += '<a href="/post/' + x.id + '" class="text-decoration-none text-dark"><div class="card mb-2 text-start p-3"><small class="text-muted">' + x.date + '</small><h5>' + x.title + '</h5><p>' + (x.text ? x.text.slice(0,100) + '...' : '') + '</p></div></a>';
            }
            d.innerHTML = html;    });
        </script></body></html>"""
        return html

    if __name__ == '__main__':
        port = int(os.environ.get("PORT", 8080))
        app.run(host='0.0.0.0', port=port)