# services/cms.py
import psycopg2, psycopg2.extras
from config import DATABASE_URL

def get_db():
    return psycopg2.connect(DATABASE_URL)

def load_posts():
    try:
        conn = get_db()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT id, title, text, image_url, video_url, audio_url, to_char(created_at, 'YYYY-MM-DD HH24:MI') AS date FROM posts ORDER BY created_at ASC")
        rows = [dict(r) for r in cur.fetchall()]
        cur.close(); conn.close()
        return rows
    except Exception as e:
        print('DB load error:', e)
        return []

def add_post(title, text, image_url, video_url, audio_url):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO posts (title, text, image_url, video_url, audio_url) VALUES (%s, %s, %s, %s, %s)",
                (title, text, image_url, video_url, audio_url))
    conn.commit(); cur.close(); conn.close()

def delete_post_db(pid):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM posts WHERE id = %s", (pid,))
    conn.commit(); cur.close(); conn.close()