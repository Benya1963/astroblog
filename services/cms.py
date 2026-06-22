# services/cms.py
import psycopg2
import psycopg2.extras
from datetime import datetime
from config import DATABASE_URL

def get_db():
    """Создаёт и возвращает подключение к базе данных."""
    return psycopg2.connect(DATABASE_URL)

def load_posts():
    """Загружает все посты из БД, сортируя по дате создания."""
    try:
        conn = get_db()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        # Форматируем дату на стороне SQL для удобства отображения
        cur.execute("""
            SELECT id, title, text, image_url, video_url, audio_url, 
                   to_char(created_at, 'YYYY-MM-DD HH24:MI') AS date 
            FROM posts 
            ORDER BY created_at ASC
        """)
        rows = [dict(r) for r in cur.fetchall()]
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        print('DB load error:', e)
        return []

def add_post(title, text, image_url="", video_url="", audio_url="", created_at=None):
    """
    Создаёт новый пост.
    :param created_at: Строка даты/времени (опционально). Если None — ставится текущее время.
    """
    conn = get_db()
    cur = conn.cursor()
    
    # Если дата не передана, используем текущую
    if not created_at:
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        
    cur.execute(
        """INSERT INTO posts (title, text, image_url, video_url, audio_url, created_at) 
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (title, text, image_url, video_url, audio_url, created_at)
    )
    conn.commit()
    cur.close()
    conn.close()

def delete_post_db(pid):
    """Удаляет пост по ID."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM posts WHERE id = %s", (pid,))
    conn.commit()
    cur.close()
    conn.close()