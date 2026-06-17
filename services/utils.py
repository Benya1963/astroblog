# services/utils.py
import requests

def resolve_image_url(url):
    if not url: return url
    if url.startswith('http://'): url = 'https://' + url[7:]
    if 'disk.yandex.ru' in url or 'yadi.sk' in url:
        try:
            api = 'https://cloud-api.yandex.net/v1/disk/public/resources/download'
            r = requests.get(api, params={'public_key': url}, timeout=5)
            if r.status_code == 200: return r.json().get('href', url)
        except Exception: pass
    return url

def sanitize_post_urls(post):
    for field in ('image_url', 'video_url', 'audio_url'):
        if post.get(field, '').startswith('http://'):
            post[field] = 'https://' + post[field][7:]
    return post