from flask import Blueprint, request, jsonify, redirect
from services import load_posts, add_post, delete_post_db, resolve_image_url
from config import NAVBAR

bp = Blueprint('admin', __name__)

@bp.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if request.method == 'POST':
        if request.form.get('password') != 'admin123':
            return jsonify({"error": "Неверный пароль"}), 403

        title = request.form.get('title')
        text = request.form.get('text')

        if not title or not text:
            return jsonify({"error": "Заполните поля"}), 400

        add_post(
            title, text,
            resolve_image_url(request.form.get('image_url', '')),
            request.form.get('video_url', ''),
            request.form.get('audio_url', '')
        )
        return redirect('/admin')

    posts = load_posts()
    list_html = ""
    for p in reversed(posts):
        list_html += f'<div class="card mb-2"><div class="card-body d-flex justify-content-between align-items-center"><div><b>{p["title"]}</b><br><small class="text-muted">{p["date"]}</small></div><a href="/admin/delete/{p["id"]}" class="btn btn-sm btn-danger" onclick="return confirm(\'Удалить?\')">X</a></div></div>'

    return f"""<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>Админка</title>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
</head><body class='bg-light'>{NAVBAR}
<div class="container py-4"><div class="card shadow">
<div class="card-header bg-primary text-white"><h4 class="mb-0">Админка</h4></div>
<div class="card-body"><form method="POST">
<div class="mb-3"><input name="password" class="form-control" placeholder="Пароль" required></div>
<div class="mb-3"><input name="title" class="form-control" placeholder="Заголовок" required></div>
<div class="mb-3"><textarea name="text" class="form-control" rows="4" placeholder="Текст" required></textarea></div>
<div class="mb-3"><input name="image_url" class="form-control" placeholder="️ Ссылка на картинку"></div>
<div class="mb-3"><input name="video_url" class="form-control" placeholder="🎥 Ссылка на видео"></div>
<div class="mb-3"><input name="audio_url" class="form-control" placeholder="🎵 Ссылка на аудио"></div>
<button class="btn btn-success w-100">Опубликовать</button></form>
<hr><h5>Посты:</h5>{list_html}
</div></div></div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body></html>"""

@bp.route('/admin/delete/<int:pid>')
def delete_post(pid):
    delete_post_db(pid)
    return redirect('/admin')