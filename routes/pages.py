from flask import Blueprint, jsonify, Response
from config import NAVBAR, DADATA_SCRIPT, PRIVACY_TEXT
from services import load_posts

bp = Blueprint('pages', __name__)

@bp.route('/health')
def health():
    return jsonify({"status": "ok"})

@bp.route('/yandex_aca192f6f19037db.html')
def yandex_verify():
    return '''<html>
    <head>
        <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    </head>
    <body>Verification: aca192f6f19037db</body>
</html>''', 200, {'Content-Type': 'text/html; charset=utf-8'}

@bp.route('/privacy')
def privacy():
    return f"""<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'>
<title>Политика конфиденциальности</title>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
</head><body class='bg-light'>{NAVBAR}
<div class='container py-5'><div class='card p-4'>
<h1>Политика конфиденциальности</h1>
<p class='lead'>{PRIVACY_TEXT}</p>
<p>Мы используем данные исключительно для генерации астрологических рекомендаций. Cookies и трекеры не применяются.</p>
<a href='/full' class='btn btn-outline-primary mt-3'>Вернуться к форме</a>
</div></div></body></html>"""

@bp.route('/about')
def about():
    return f"""<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>О нас</title>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
</head><body class='bg-light'>{NAVBAR}
<div class="container py-5"><div class="row justify-content-center"><div class="col-md-8">
<div class="card shadow"><div class="card-body text-center p-5">
<h1 class="display-4 mb-4">О проекте ЗвездыПро</h1>
<p class="lead text-muted">Астроблог. Персональные астрологические рекомендации. Научно, но не скучно!</p>
<hr class="my-4">
<p class="text-start">Мы объединили точные астрономические расчеты (эфемериды Swiss Ephemeris) с современными психологическими трактовками.</p>
<a href="/full" class="btn btn-primary btn-lg mt-4">Получить свой прогноз</a>
</div></div></div></div></div>
<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>
</body></html>"""

@bp.route('/express')
def express():
    return f"""<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>Экспресс-прогноз</title>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
<style>body{{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);min-height:100vh}}.hero{{background:rgba(255,255,255,0.95);border-radius:15px;padding:2rem}}</style>
</head><body>{NAVBAR}
<div class="container py-4">
<div class="text-center mb-4"><h1 class="display-5 text-white fw-bold">Экспресс-прогноз</h1>
<p class="text-white-50">Узнайте свой знак и получите совет прямо сейчас</p></div>
<div class="hero shadow mb-4"><h3 class="text-center mb-3">Быстрый расчёт</h3>
<form id="f" class="row g-3">
<div class="col-md-6"><input name="name" class="form-control" placeholder="Имя" required></div>
<div class="col-md-6"><input type="date" name="birth_date" class="form-control" required></div>
<div class="col-md-6"><input type="time" name="birth_time" class="form-control" value="12:00"></div>
<div class="col-md-6"><input name="city" class="form-control" placeholder="Город (с подсказкой)" required></div>
<div class="col-12"><select name="focus" class="form-select">
<option value="both">Полный</option><option value="health">Здоровье</option><option value="finance">Финансы</option>
</select></div>
<div class="col-12"><button type="submit" class="btn btn-primary w-100">Рассчитать</button></div>
</form><div id="res" class="mt-3"></div></div>
<div id="feed" class="text-center text-white"><div class="spinner-border"></div></div></div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
{DADATA_SCRIPT}
<script>
document.getElementById('f').addEventListener('submit', function(e) {{
    e.preventDefault();
    var btn = e.target.querySelector('button');
    btn.disabled = true; btn.textContent = 'Считаем...';
    var formData = new FormData(e.target); var data = {{}};
    formData.forEach(function(value, key) {{ data[key] = value; }});
    fetch('/calc', {{method: 'POST', headers: {{'Content-Type': 'application/json'}}, body: JSON.stringify(data)}})
    .then(function(r) {{ return r.json(); }})
    .then(function(j) {{
        var res = document.getElementById('res');
        if (j.error) {{ res.innerHTML = '<div class="alert alert-danger">' + j.error + '</div>'; }}
        else {{ res.innerHTML = '<div class="alert alert-success"><h4>' + j.name + '</h4>' +
            '<p><b>Солнце:</b> ' + j.sun_symbol + ' ' + j.sun_sign_ru + '</p>' +
            '<p><b>Луна:</b> ' + j.moon_symbol + ' ' + j.moon_sign_ru + '</p>' +
            '<p><b>Здоровье:</b> ' + j.health + '</p>' +
            '<p><b>Финансы:</b> ' + j.finance + '</p></div>'; }}
    }}).catch(function(err) {{ document.getElementById('res').innerHTML = '<div class="alert alert-danger">Ошибка сети</div>'; }})
    .finally(function() {{ btn.disabled = false; btn.textContent = 'Рассчитать'; }});
}});
fetch('/feed').then(function(r){{ if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }})
.then(function(p){{
    var d = document.getElementById('feed');
    if (!p || p.length === 0) {{ d.innerHTML = '<p class="mt-3">Лента пуста</p>'; return; }}
    var html = '';
    for (var i = 0; i < Math.min(2, p.length); i++) {{
        var x = p[i];
        html += '<a href="/post/' + x.id + '" class="text-decoration-none text-dark"><div class="card mb-2 text-start p-3"><small class="text-muted">' + x.date + '</small><h5>' + x.title + '</h5><p>' + (x.text ? x.text.slice(0,100) + '...' : '') + '</p></div></a>';
    }}
    d.innerHTML = html;
}}).catch(function(err){{
    console.error('Express feed error:', err);
    document.getElementById('feed').innerHTML = '<p class="mt-3 text-danger">Ошибка загрузки ленты</p>';
}});
</script></body></html>"""

@bp.route('/search')
def search():
    return f"""<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>Поиск - ЗвездыПро</title>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
</head><body class='bg-light'>{NAVBAR}
<div class='container py-5'>
    <div class='row justify-content-center'>
        <div class='col-md-8'>
            <div class='card shadow'>
                <div class='card-body text-center p-5'>
                    <h1 class='mb-4'>🔍 Поиск по сайту</h1>
                    <div class='ya-site-form ya-site-form_inited_no' data-bem='{{"action":"https://yandex.ru/search/site/","arrow":false,"bg":"transparent","fontsize":12,"fg":"#000000","language":"ru","logo":"rb","publicname":"Поиск по zvezdypro.ru","suggest":true,"target":"_self","tld":"ru","type":2,"usebigdictionary":true,"searchid":15142207,"input_fg":"#000000","input_bg":"#FFFFFF","input_fontStyle":"normal","input_fontWeight":"normal","input_placeholder":null,"input_placeholderColor":"#000000","input_borderColor":"#7F9DB9"}}'>
                        <form action='https://yandex.ru/search/site/' method='get' target='_self' accept-charset='utf-8'>
                            <input type='hidden' name='searchid' value='15142207'/>
                            <input type='hidden' name='l10n' value='ru'/>
                            <input type='hidden' name='reqenc' value=''/>
                            <input type='search' name='text' value='' class='form-control form-control-lg mb-3'/>
                            <input type='submit' value='Найти' class='btn btn-primary w-100'/>
                        </form>
                    </div>
                    <style type='text/css'>.ya-page_js_yes .ya-site-form_inited_no {{ display: none; }}</style>
                    <script type='text/javascript'>(function(w,d,c){{var s=d.createElement('script'),h=d.getElementsByTagName('script')[0],e=d.documentElement;if((' '+e.className+' ').indexOf(' ya-page_js_yes ')===-1){{e.className+=' ya-page_js_yes';}}s.type='text/javascript';s.async=true;s.charset='utf-8';s.src=(d.location.protocol==='https:'?'https:':'http:')+'//site.yandex.net/v2.0/js/all.js';h.parentNode.insertBefore(s,h);(w[c]||(w[c]=[])).push(function(){{Ya.Site.Form.init()}})}})(window,document,'yandex_site_callbacks');</script>
                    <p class='text-muted mt-4'>Поиск осуществляется через Яндекс по сайту zvezdypro.ru</p>
                </div>
            </div>
        </div>
    </div>
</div>
<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>
</body></html>"""

@bp.route('/robots.txt')
def robots():
    content = """User-agent: *
Allow: /

Sitemap: https://zvezdypro.ru/sitemap.xml
"""
    return Response(content, mimetype='text/plain')

@bp.route('/sitemap.xml')
def sitemap():
    posts = load_posts()
    base = 'https://zvezdypro.ru'

    static_pages = [
        ('/', '1.0', 'daily'),
        ('/blog', '0.9', 'daily'),
        ('/about', '0.7', 'monthly'),
        ('/search', '0.5', 'monthly'),
    ]

    urls = []
    for path, priority, freq in static_pages:
        urls.append(f"""  <url>
    <loc>{base}{path}</loc>
    <changefreq>{freq}</changefreq>
    <priority>{priority}</priority>
  </url>""")

    for post in reversed(posts):
        pid = post.get('id')
        date = post.get('date', '')[:10]
        lastmod = f'\n    <lastmod>{date}</lastmod>' if date else ''
        urls.append(f"""  <url>
    <loc>{base}/post/{pid}</loc>{lastmod}
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>""")

    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += '\n'.join(urls)
    xml += '\n</urlset>'

    return Response(xml, mimetype='application/xml')