# services/reactions.py
from .cms import get_db

def add_reaction(post_id, reaction_type, ip_address):
    """Добавляет реакцию (лайк). Защита от повторных лайков по IP."""
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO reactions (post_id, reaction_type, ip_address) VALUES (%s, %s, %s)",
            (post_id, reaction_type, ip_address)
        )
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        return False
    finally:
        cur.close()
        conn.close()

def get_reactions_count(post_id):
    """Получает количество реакций по типам для поста."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT reaction_type, COUNT(*) as count FROM reactions WHERE post_id = %s GROUP BY reaction_type",
        (post_id,)
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    # Обращаемся к кортежам по индексам: row[0] = reaction_type, row[1] = count
    return {row[0]: row[1] for row in rows}

def get_all_reactions():
    """Получает общую статистику реакций (для админки)."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """SELECT r.post_id, p.title as post_title, r.reaction_type, COUNT(*) as count 
           FROM reactions r
           JOIN posts p ON r.post_id = p.id
           GROUP BY r.post_id, p.title, r.reaction_type
           ORDER BY r.post_id, r.reaction_type"""
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    # Создаём словари из кортежей вручную
    return [{'post_id': row[0], 'post_title': row[1], 'reaction_type': row[2], 'count': row[3]} for row in rows]