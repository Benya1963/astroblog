from .cms import get_db

def add_comment(post_id, author_name, text):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO comments (post_id, author_name, author_email, text) VALUES (%s, %s, %s, %s)",
        (post_id, author_name, '', text)
    )
    conn.commit()
    cur.close()
    conn.close()

def get_comments(post_id, approved_only=True):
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
    return [{'id': r[0], 'author_name': r[1], 'text': r[2], 'created_at': r[3]} for r in rows]

def get_all_comments():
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
    return [{'id': r[0], 'post_id': r[1], 'post_title': r[2], 'author_name': r[3],
             'text': r[4], 'created_at': r[5], 'is_approved': r[6]} for r in rows]

def approve_comment(comment_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE comments SET is_approved = TRUE WHERE id = %s", (comment_id,))
    conn.commit()
    cur.close()
    conn.close()

def delete_comment(comment_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM comments WHERE id = %s", (comment_id,))
    conn.commit()
    cur.close()
    conn.close()
