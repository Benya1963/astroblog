# routes/blog.py
from flask import Blueprint, request, jsonify, redirect  # <--- ДОБАВЛЕНО jsonify
from services import load_posts, sanitize_post_urls
try:
    from services.comments import add_comment, get_comments
    from services.reactions import add_reaction, get_reactions_count
    HAS_COMMENTS = True
except ImportError:
    HAS_COMMENTS = False
from config import NAVBAR

bp = Blueprint('blog', __name__)


@bp.route('/feed')
def feed():
    """API: возвращает список постов в формате JSON."""
    posts = [sanitize_post_urls(p) for p in load_posts()]
    return jsonify(list(reversed(posts))), 200


@bp.route('/post/<int:pid>', methods=['GET', 'POST'])
def view_post(pid):
    """Страница одного поста с комментариями и реакциями."""

    # Обработка отправки комментария
    if request.method == 'POST' and 'comment_text' in request.form:
        name = request.form.get('author_name', '').strip()
        email = request.form.get('author_email', '').strip()
        text = request.form.get('comment_text', '').strip()

        if name and email and text and HAS_COMMENTS:
            try:
                add_comment(pid, name, email, text)
                return redirect('/post/' + str(pid) + '?comment_added=1')
            except Exception as e:
                print('Comment error:', e)
                return redirect('/post/' + str(pid) + '?error=1')

    # Обработка реакции (лайка) через форму
    if request.method == 'POST' and 'reaction_type' in request.form:
        reaction_type = request.form.get('reaction_type')
        ip_address = request.remote_addr

        if HAS_COMMENTS:
            try:
                success = add_reaction(pid, reaction_type, ip_address)
                if success:
                    return redirect('/post/' + str(pid))
                else:
                    # Пользователь уже голосовал
                    return redirect('/post/' + str(pid) + '?already_voted=1')
            except Exception as e:
                print('Reaction error:', e)
                return redirect('/post/' + str(pid) + '?already_voted=1')
        else:
            return redirect('/post/' + str(pid))

    posts = load_posts()
    post = next((p for p in posts if p.get('id') == pid), None)
    if not post:
        return redirect('/')

    comments = get_comments(pid, approved_only=True) if HAS_COMMENTS else []
    reactions = get_reactions_count(pid) if HAS_COMMENTS else {}

    # Начало HTML
    html = (
        '<!DOCTYPE html><html lang="ru"><head>'
        '<meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        '<title>' + post['title'] + '</title>'
        '<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">'
        '</head><body class="bg-light">'
        + NAVBAR +
        '<div class="container py-4"><div class="card shadow"><div class="card-body">'
    )

    # Медиа контента
    if post.get('image_url'):
        html += '<img src="' + post['image_url'] + '" class="img-fluid rounded mb-3" referrerpolicy="no-referrer">'
    if post.get('video_url'):
        html += '<div class="ratio ratio-16x9 mb-3"><iframe src="' + post['video_url'] + '" allowfullscreen></iframe></div>'
    if post.get('audio_url'):
        html += '<audio controls class="w-100 mb-3"><source src="' + post['audio_url'] + '" type="audio/mpeg">Ваш браузер не поддерживает аудио.</audio>'

    # Контент поста
    html += '<small class="text-muted">' + post['date'] + '</small>'
    html += '<h1 class="mt-2">' + post['title'] + '</h1>'
    html += '<p class="mt-3" style="white-space: pre-wrap;">' + post['text'].replace('\n', '<br>') + '</p>'
    html += '<a href="/" class="btn btn-outline-primary mt-4">&larr; Назад в блог</a>'
    html += '</div></div>'

    # === Блок реакций (через формы, без AJAX) ===
    if HAS_COMMENTS:
        html += '<div class="card shadow mt-4"><div class="card-body">'
        html += '<h5 class="mb-3">Ваша реакция:</h5>'

        # Показываем сообщение, если пользователь уже голосовал
        if request.args.get('already_voted'):
            html += '<div class="alert alert-info">Вы уже поставили эту реакцию. Можно проголосовать только один раз за пост.</div>'

        html += '<div class="d-flex gap-2 flex-wrap">'

        reaction_types = [
            ('like', '\U0001F44D'),
            ('love', '\u2764\uFE0F'),
            ('wow', '\U0001F62E'),
            ('fire', '\U0001F525'),
            ('lightning', '\u26A1')
        ]

        for rtype, emoji in reaction_types:
            count = str(reactions.get(rtype, 0))
            # Каждая реакция — это отдельная форма
            html += (
                '<form method="POST" action="/post/' + str(pid) + '" style="display:inline;">'
                '<input type="hidden" name="reaction_type" value="' + rtype + '">'
                '<button type="submit" class="btn btn-outline-primary">'
                + emoji + ' <span class="badge bg-primary">' + count + '</span>'
                '</button>'
                '</form>'
            )

        html += '</div></div></div>'

    # === Блок комментариев ===
    if HAS_COMMENTS:
        html += '<div class="card shadow mt-4"><div class="card-body"><h3 class="mb-4">Комментарии</h3>'

        if request.args.get('comment_added'):
            html += '<div class="alert alert-success">Комментарий добавлен и ожидает модерации.</div>'
        if request.args.get('error'):
            html += '<div class="alert alert-danger">Произошла ошибка при добавлении комментария.</div>'

        # Форма комментария
        html += (
            '<form method="POST" class="mt-4"><h5>Оставить комментарий</h5>'
            '<div class="mb-3"><input name="author_name" class="form-control" placeholder="Ваше имя" required></div>'
            '<div class="mb-3"><input type="email" name="author_email" class="form-control" placeholder="Email (не публикуется)" required></div>'
            '<div class="mb-3"><textarea name="comment_text" class="form-control" rows="3" placeholder="Комментарий" required></textarea></div>'
            '<button type="submit" class="btn btn-primary">Отправить</button>'
            '</form>'
        )

        # Список комментариев
        if comments:
            html += '<h5 class="mt-4">Комментарии (' + str(len(comments)) + ')</h5>'
            for c in comments:
                html += (
                    '<div class="card mb-2 mt-2"><div class="card-body">'
                    '<b>' + str(c.get('author_name', '')) + '</b>'
                    '<p>' + str(c.get('text', '')) + '</p>'
                    '<small class="text-muted">' + str(c.get('created_at', '')) + '</small>'
                    '</div></div>'
                )
        else:
            html += '<p class="text-muted mt-4">Пока нет комментариев. Будьте первым!</p>'

        html += '</div></div>'

    # Завершение HTML
    html += (
        '</div>'
        '<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>'
        '</body></html>'
    )

    return html


@bp.route('/blog')
@bp.route('/')
def blog():
    """Главная страница с лентой постов."""
    blog_js = (
        '<script>'
        'fetch("/feed")'
        '.then(function(r){if(!r.ok) throw new Error("HTTP "+r.status); return r.json();})'
        '.then(function(posts){'
        '  var d=document.getElementById("feed"), html="";'
        '  if(!posts||posts.length===0){d.innerHTML="<p>Пока нет постов.</p>"; return;}'
        '  posts.forEach(function(p){'
        '    var media="";'
        '    if(p.image_url) media+=\'<img src="\'+p.image_url+\'" class="img-fluid rounded mt-2" referrerpolicy="no-referrer">\';'
        '    if(p.video_url) media+=\'<div class="ratio ratio-16x9 mt-3"><iframe src="\'+p.video_url+\'" allowfullscreen></iframe></div>\';'
        '    if(p.audio_url) media+=\'<audio controls class="w-100 mt-2"><source src="\'+p.audio_url+\'"></audio>\';'
        '    var txt=p.text?p.text.slice(0,150)+"...":"";'
        '    html+=\'<a href="/post/\'+p.id+\'" class="text-decoration-none text-dark"><div class="card mb-3 shadow-sm">\'+media+\'<div class="card-body"><small class="text-muted">\'+p.date+\'</small><h4>\'+p.title+\'</h4><p>\'+txt+\'</p></div></div></a>\';'
        '  });'
        '  d.innerHTML=html;'
        '})'
        '.catch(function(){document.getElementById("feed").innerHTML=\'<p class="text-danger">Ошибка загрузки ленты. Попробуйте обновить страницу.</p>\';});'
        '</script>'
    )

    return (
        '<!DOCTYPE html><html lang="ru"><head>'
        '<meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        '<title>Астроблог - ЗвездыПро</title>'
        '<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">'
        '</head><body class="bg-light">'
        + NAVBAR +
        '<div class="container py-4">'
        '<h2 class="mb-4">Астроблог</h2>'
        '<div id="feed"><div class="text-center"><div class="spinner-border"></div></div></div>'
        '</div>'
        '<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>'
        + blog_js +
        '</body></html>'
    )