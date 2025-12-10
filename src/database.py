import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "midii_system.db"

def init_db():
    """Inicializa o banco de dados e cria as tabelas necessárias."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Tabela de Usuários
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    ''')
    
    # Tabela de Histórico (Biblioteca Inteligente)
    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            content_generated TEXT,
            original_type TEXT,
            date_created DATETIME,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    # Criar admin padrão se não existir
    try:
        c.execute("INSERT INTO users (email, password, role) VALUES (?, ?, ?)", 
                  ("admin", hashlib.sha256("123".encode()).hexdigest(), "admin"))
        conn.commit()
    except:
        pass # Admin já existe
        
    conn.commit()
    conn.close()

def register_user(email, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    try:
        c.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, hashed_pw))
        conn.commit()
        conn.close()
        return True
    except:
        conn.close()
        return False

def login_user(email, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    c.execute("SELECT id, email, role FROM users WHERE email = ? AND password = ?", (email, hashed_pw))
    user = c.fetchone()
    conn.close()
    return user # Retorna (id, email, role) ou None

def save_pack_history(user_id, title, content, org_type):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO history (user_id, title, content_generated, original_type, date_created) VALUES (?, ?, ?, ?, ?)",
              (user_id, title, content, org_type, date))
    conn.commit()
    conn.close()

def get_user_history(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT title, date_created, content_generated, original_type FROM history WHERE user_id = ? ORDER BY date_created DESC", (user_id,))
    data = c.fetchall()
    conn.close()
    return data

# Inicializa ao importar
init_db()