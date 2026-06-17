from flask import Blueprint, request, jsonify, redirect
from services import load_posts, sanitize_post_urls
from config import NAVBAR

bp = Blueprint('blog', __name__)

@bp.route('/feed')
def feed():
    posts = [sanitize_post_urls(p) for p in load_posts()]
    return jsonify(list(reversed(posts))), 200

@bp.route('/post/<int:pid>')
def view_post(pid):
    posts = load_posts()
    post = next((p for p in posts if p.get('id') == pid), None)
    if not post:
        return redirect('/')

    html = f"""<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>{post['title']}</title>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
</head><body class='bg-light'>{NAVBAR}
<div class='container py-4'><div class='card shadow'><div class='card-body'>"""

    if post.get('image_url'):
        html += f"<img src='{post['image_url']}' class='img-fluid rounded mb-3' referrerpolicy='no-referrer'>"
    if post.get('video_url'):
        html += f"<div class='ratio ratio-16x9 mb-3'><iframe src='{post['video_url']}' allowfullscreen></iframe></div>"
    if post.get('audio_url'):
        html += f"<audio controls class='w-100 mb-3'><source src='{post['audio_url']}' type='audio/mpeg'></audio>"

    html += f"""<small class='text-muted'>{post['date']}</small>
<h1 class='mt-2'>{post['title']}</h1>
<p class='mt-3' style='white-space: pre-wrap;'>{post['text'].replace(chr(10), '<br>')}</p>
<a href='/' class='btn btn-outline-primary mt-4'>← Назад в блог</a>
</div></div></div>
<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>
</body></html>"""
    return html

@bp.route('/blog')
def blog():
    blog_js = """<script>
fetch('/feed').then(function(r){if (!r.ok) throw new Error('HTTP ' + r.status); return r.json();})
.then(function(posts){
    var d = document.getElementById('feed');
    if (!posts || posts.length === 0) { d.innerHTML = '<p class="text-center">Пока нет постов.</p>'; return; }
    var html = '';
    for (var i = 0; i < posts.length; i++) {
        var p = posts[i]; var media = '';
        if (p.image_url) media += '<img src="' + p.image_url + '" class="img-fluid rounded mt-2" referrerpolicy="no-referrer">';
        if (p.video_url) media += '<div class="ratio ratio-16x9 mt-3"><iframe src="' + p.video_url + '" allowfullscreen></iframe></div>';
        if (p.audio_url) media += '<audio controls class="w-100 mt-2"><source src="' + p.audio_url + '" type="audio/mpeg"></audio>';
        var txt = p.text ? p.text.replace(/\\n/g, '<br>') : '';
        html += '<a href="/post/' + p.id + '" class="text-decoration-none text-dark"><div class="card mb-3 shadow-sm">' + media + '<div class="card-body"><small class="text-muted">' + p.date + '</small><h4>' + p.title + '</h4><p>' + txt + '</p></div></div></a>';
    }
    d.innerHTML = html;
}).catch(function(err){
    console.error('Blog load error:', err);
    document.getElementById('feed').innerHTML = '<div class="alert alert-danger">Не удалось загрузить ленту.</div>';
});
</script>"""

    return f"""<!DOCTYPE html><html lang='ru'><head><meta charset='UTF-8'>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>Астроблог - ЗвездыПро</title>
<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
</head><body class='bg-light'>{NAVBAR}
<div class='container py-4'><h2 class='mb-4'>Астроблог</h2>
<div id='feed'><div class='text-center'><div class='spinner-border'></div></div></div></div>
<script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>
{blog_js}</body></html>"""