# db.py
import psycopg2
from config import DB_CONFIG

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def init_db():
    """Создает таблицы, если их нет."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL
        );
        CREATE TABLE IF NOT EXISTS game_sessions (
            id SERIAL PRIMARY KEY,
            player_id INTEGER REFERENCES players(id),
            score INTEGER NOT NULL,
            level_reached INTEGER NOT NULL,
            played_at TIMESTAMP DEFAULT NOW()
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

def get_or_create_player(username):
    """Возвращает ID игрока, создавая его при необходимости."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM players WHERE username = %s;", (username,))
    result = cur.fetchone()
    
    if result:
        player_id = result[0]
    else:
        cur.execute("INSERT INTO players (username) VALUES (%s) RETURNING id;", (username,))
        player_id = cur.fetchone()[0]
    
    conn.commit()
    cur.close()
    conn.close()
    return player_id

def save_score(username, score, level):
    """Сохраняет результат сессии."""
    player_id = get_or_create_player(username)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO game_sessions (player_id, score, level_reached) 
        VALUES (%s, %s, %s);
    """, (player_id, score, level))
    conn.commit()
    cur.close()
    conn.close()

def get_top_10():
    """Возвращает ТОП-10 рекордов."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.username, s.score, s.level_reached, s.played_at::date
        FROM game_sessions s
        JOIN players p ON s.player_id = p.id
        ORDER BY s.score DESC, s.played_at DESC
        LIMIT 10;
    """)
    top_10 = cur.fetchall()
    cur.close()
    conn.close()
    return top_10

def get_personal_best(username):
    """Возвращает лучший счет конкретного игрока."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT MAX(s.score) FROM game_sessions s
        JOIN players p ON s.player_id = p.id
        WHERE p.username = %s;
    """, (username,))
    result = cur.fetchone()
    cur.close()
    conn.close()
    return result[0] if result[0] is not None else 0