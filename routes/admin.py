# routes/admin.py
from flask import Blueprint, request, jsonify, redirect
from services import load_posts, add_post, delete_post_db, resolve_image_url
try:
    from services.comments import get_all_comments, approve_comment, delete_comment
    HAS_COMMENTS = True
except ImportError:
    HAS_COMMENTS = False
from config import NAVBAR

bp = Blueprint('admin', __name__)

@bp.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if request.method == 'POST':
        # Модерация комментариев
        if HAS_COMMENTS:
            if request.form.get('approve_comment'):
                approve_comment(int(request.form.get('approve_comment')))
                return redirect('/admin')
            if request.form.get('delete_comment'):
                delete_comment(int(request.form.get('delete_comment')))
                return redirect('/admin')

        if request.form.get('password') != 'admin123':
            return jsonify({"error": "Неверный пароль"}), 403

        title = request.form.get('title')
        text = request.form.get('text')
        if not title or not text:
            return jsonify({"error": "Заполните поля"}), 400

        # Получаем дату из формы, если она есть
        custom_date = request.form.get('post_date', '').strip()
        if not custom_date:
            custom_date = None
            
        add_post(
            title, text,
            resolve_image_url(request.form.get('image_url', '')),
            request.form.get('video_url', ''),
            request.form.get('audio_url', ''),
            created_at=custom_date
        )
        return redirect('/admin')

    posts = load_posts()
    comments = get_all_comments() if HAS_COMMENTS else []

    list_html = ""
    for p in reversed(posts):
        list_html += (
            '<div class="card mb-2"><div class="card-body d-flex justify-content-between align-items-center">'
            '<div><b>' + p["title"] + '</b><br><small class="text-muted">' + str(p["date"]) + '</small></div>'
            '<a href="/admin/delete/' + str(p["id"]) + '" class="btn btn-sm btn-danger" onclick="return confirm(\'Удалить?\')">X</a>'
            '</div></div>'
        )

    comments_html = ""
    if HAS_COMMENTS and comments:
        comments_html = '<h5 class="mt-4">Комментарии:</h5>'
        for c in comments:
            badge = '<span class="badge bg-success">Одобрен</span>' if c['is_approved'] else '<span class="badge bg-warning">Ожидает</span>'
            comments_html += (
                '<div class="card mb-2"><div class="card-body"><div class="d-flex justify-content-between">'
                '<div><b>' + str(c.get('author_name','')) + '</b> к "' + str(c.get('post_title','')) + '" ' + badge + '<br>'
                '<small>' + str(c.get('text',''))[:100] + '</small></div>'
                '<div>'
                '<form method="POST" style="display:inline"><input type="hidden" name="approve_comment" value="' + str(c['id']) + '">'
                '<button class="btn btn-sm btn-success">OK</button></form> '
                '<form method="POST" style="display:inline"><input type="hidden" name="delete_comment" value="' + str(c['id']) + '">'
                '<button class="btn btn-sm btn-danger">X</button></form>'
                '</div></div></div></div>'
            )

    return """<!DOCTYPE html>
<html lang='ru'>
<head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>Админка</title>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
</head><body class='bg-light'>""" + NAVBAR + """
<div class='container py-4'><div class='card shadow'>
<div class='card-header bg-primary text-white'><h4 class='mb-0'>Админка</h4></div>
<div class='card-body'>
<form method="POST">
<div class="mb-3"><input name="password" class="form-control" placeholder="Пароль" required></div>
<div class="mb-3"><input name="title" class="form-control" placeholder="Заголовок" required></div>
<div class="mb-3"><textarea name="text" class="form-control" rows="4" placeholder="Текст" required></textarea></div>
<!-- НОВОЕ ПОЛЕ ДЛЯ ДАТЫ -->
<div class="mb-3">
    <label class="form-label">Дата публикации (необязательно)</label>
    <input type="datetime-local" name="post_date" class="form-control">
    <small class="text-muted">Оставьте пустым для установки текущей даты</small>
</div>
<div class="mb-3"><input name="image_url" class="form-control" placeholder="🖼️ Ссылка на картинку"></div>
<div class="mb-3"><input name="video_url" class="form-control" placeholder="🎥 Ссылка на видео"></div>
<div class="mb-3"><input name="audio_url" class="form-control" placeholder="🎵 Ссылка на аудио"></div>
<button class="btn btn-success w-100">Опубликовать</button>
</form><hr><h5>Посты:</h5>""" + list_html + """<hr>""" + comments_html + """
</div></div></div>
<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>
</body></html>"""

@bp.route('/admin/delete/<int:pid>')
def delete_post(pid):
    delete_post_db(pid)
    return redirect('/admin')