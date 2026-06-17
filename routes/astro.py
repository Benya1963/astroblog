from flask import Blueprint, request, jsonify, render_template_string
from services import calculate_astrology, send_report_email
from config import NAVBAR, DADATA_SCRIPT, LABELS

bp = Blueprint('astro', __name__)

FULL_FORM_TEMPLATE = """<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Полный прогноз</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<style>body{background:#f8f9fa}.form-card{max-width:600px;margin:auto}</style></head><body>""" + NAVBAR + """
<div class="container py-4"><div class="card shadow form-card p-4">
    <h3 class="text-center mb-4">Полный персональный прогноз</h3>
    {% if error %}<div class="alert alert-danger">{{ error }}</div>{% endif %}
    <form method="POST">
        <div class="mb-3"><input name="name" class="form-control" placeholder="Ваше имя" value="{{ data.get('name','') if data else '' }}" required></div>
        <div class="mb-3"><input type="email" name="email" class="form-control" placeholder="Email для отчета" value="{{ data.get('email','') if data else '' }}" required></div>
        <div class="row">
            <div class="col-6 mb-3"><label class="form-label">Дата рождения</label><input type="date" name="birth_date" class="form-control" value="{{ data.get('birth_date','') if data else '' }}" required></div>
            <div class="col-6 mb-3"><label class="form-label">Время</label><input type="time" name="birth_time" class="form-control" value="{{ data.get('birth_time','12:00') if data else '12:00' }}"></div>
        </div>
        <div class="mb-3"><input name="city" class="form-control" placeholder="Город рождения" value="{{ data.get('city','') if data else '' }}" required></div>
        <div class="mb-3"><select name="focus" class="form-select">
            <option value="both" {% if data and data.get('focus')=='both' %}selected{% endif %}>Полный (Здоровье + Финансы)</option>
            <option value="health" {% if data and data.get('focus')=='health' %}selected{% endif %}>Только Здоровье</option>
            <option value="finance" {% if data and data.get('focus')=='finance' %}selected{% endif %}>Только Финансы</option>
        </select></div>
        <div class="form-check mb-4">
            <input class="form-check-input" type="checkbox" name="consent" id="consent" required {% if data and data.get('consent') %}checked{% endif %}>
            <label class="form-check-label" for="consent">Я согласен на <a href="/privacy" target="_blank">обработку персональных данных</a> (ФЗ-152)</label>
        </div>
        <button type="submit" class="btn btn-primary w-100 btn-lg">Рассчитать и отправить на Email</button>
    </form>
</div></div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>""" + DADATA_SCRIPT + """</body></html>"""

@bp.route('/calc', methods=['POST'])
def calc_api():
    try:
        return jsonify(calculate_astrology(request.json)), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@bp.route('/full', methods=['GET', 'POST'])
def full_page():
    if request.method == 'POST':
        consent = request.form.get('consent')
        if not consent:
            form_dict = {k: v for k, v in request.form.items()}
            return render_template_string(FULL_FORM_TEMPLATE, error="Необходимо согласие на обработку персональных данных.", data=form_dict)

        try:
            form_dict = {k: v for k, v in request.form.items()}
            data = {
                "name": form_dict.get('name'),
                "birth_date": form_dict.get('birth_date'),
                "birth_time": form_dict.get('birth_time'),
                "city": form_dict.get('city'),
                "focus": form_dict.get('focus'),
                "email": form_dict.get('email')
            }
            result = calculate_astrology(data)
            send_report_email(data['email'], data['name'], result)

            return f"""<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>Успех!</title>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
</head><body class='bg-light'>{NAVBAR}
<div class='container py-5 text-center'><div class='card shadow p-5'>
<h1 class='text-success'>Готово!</h1>
<p class='lead'>Прогноз для <b>{result['name']}</b> отправлен на <b>{data['email']}</b></p>
<p>Проверьте почту (включая папку «Спам»).</p>
<a href='/full' class='btn btn-primary mt-3'>Заказать ещё</a>
<a href='/' class='btn btn-outline-secondary mt-3'>К блогу</a>
</div></div>
<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>
</body></html>"""
        except Exception as e:
            form_dict = {k: v for k, v in request.form.items()}
            return render_template_string(FULL_FORM_TEMPLATE, error=f"Ошибка: {str(e)}", data=form_dict)

    return render_template_string(FULL_FORM_TEMPLATE)