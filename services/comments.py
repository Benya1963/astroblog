# services/comments.py
from .cms import get_db

def add_comment(post_id, author_name, author_email, text):
    """Добавляет новый комментарий (требует модерации)."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO comments (post_id, author_name, author_email, text) VALUES (%s, %s, %s, %s)",
        (post_id, author_name, author_email, text)
    )
    conn.commit()
    cur.close()
    conn.close()

def get_comments(post_id, approved_only=True):
    """Получает комментарии для поста."""
    conn = get_db()
    cur = conn.cursor()
    query = "SELECT id, author_name, text, created_at FROM comments WHERE post_id = %s"
    if approved_only:
        query += " AND is_approved = TRUE"
    query += " ORDER BY created_at ASC"
    cur.execute(query, (post_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    # Создаём словари из кортежей вручную
    return [{'id': row[0], 'author_name': row[1], 'text': row[2], 'created_at': row[3]} for row in rows]

def get_all_comments():
    """Получает все комментарии (для админки)."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.id, c.post_id, p.title as post_title, c.author_name, c.text, c.created_at, c.is_approved 
        FROM comments c
        JOIN posts p ON c.post_id = p.id
        ORDER BY c.created_at DESC
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    # Создаём словари из кортежей вручную
    return [{'id': row[0], 'post_id': row[1], 'post_title': row[2], 'author_name': row[3], 
             'text': row[4], 'created_at': row[5], 'is_approved': row[6]} for row in rows]

def approve_comment(comment_id):
    """Одобряет комментарий."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE comments SET is_approved = TRUE WHERE id = %s", (comment_id,))
    conn.commit()
    cur.close()
    conn.close()

def delete_comment(comment_id):
    """Удаляет комментарий."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM comments WHERE id = %s", (comment_id,))
    conn.commit()
    cur.close()
    conn.close()