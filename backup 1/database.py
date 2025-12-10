import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "midii_system.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # 1. Tabela de Usuários
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT DEFAULT 'editor'
    )''')
    
    # 2. Histórico de Conteúdo
    c.execute('''CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, title TEXT, 
        content_generated TEXT, original_type TEXT, status TEXT DEFAULT 'aprovado', 
        date_created DATETIME, FOREIGN KEY(user_id) REFERENCES users(id)
    )''')

    # 3. Identidade Visual (Brand Kit)
    c.execute('''CREATE TABLE IF NOT EXISTS brand_kit (
        user_id INTEGER PRIMARY KEY, church_name TEXT, primary_color TEXT, 
        secondary_color TEXT, logo_data BLOB, FOREIGN KEY(user_id) REFERENCES users(id)
    )''')

    # 4. Kanban (Tarefas) - Com suporte a atualizações (Migração)
    c.execute('''CREATE TABLE IF NOT EXISTS kanban (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, task_text TEXT, 
        column_status TEXT, created_at DATETIME,
        priority TEXT DEFAULT 'Média', 
        due_date TEXT
    )''')
    # Tenta adicionar colunas novas caso a tabela já exista (evita erro em bancos antigos)
    try: c.execute("ALTER TABLE kanban ADD COLUMN priority TEXT DEFAULT 'Média'")
    except: pass
    try: c.execute("ALTER TABLE kanban ADD COLUMN due_date TEXT")
    except: pass

    # 5. Escala de Voluntários - Com suporte a eventos
    c.execute('''CREATE TABLE IF NOT EXISTS volunteers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        name TEXT,
        role_type TEXT, 
        date_scheduled TEXT,
        event_name TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')
    try: c.execute("ALTER TABLE volunteers ADD COLUMN event_name TEXT")
    except: pass
    
    # 6. Redes Sociais - Calendário
    c.execute('''CREATE TABLE IF NOT EXISTS social_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        post_date TEXT,
        platform TEXT,
        content TEXT,
        status TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')

    # 7. Redes Sociais - Banco de Legendas
    c.execute('''CREATE TABLE IF NOT EXISTS social_captions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT,
        content TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')

    # Criar Admin Padrão (se não existir)
    try:
        c.execute("INSERT INTO users (email, password, role) VALUES (?, ?, ?)", 
                  ("admin", hashlib.sha256("123".encode()).hexdigest(), "admin"))
        conn.commit()
    except: pass
    
    conn.close()

# --- AUTENTICAÇÃO E BRANDING ---
def login_user(e, p):
    conn=sqlite3.connect(DB_NAME); c=conn.cursor()
    c.execute("SELECT id, email, role FROM users WHERE email=? AND password=?", (e, hashlib.sha256(p.encode()).hexdigest()))
    u=c.fetchone(); conn.close(); return u

def register_user(e, p, r='editor'):
    conn=sqlite3.connect(DB_NAME); c=conn.cursor()
    try: c.execute("INSERT INTO users (email, password, role) VALUES (?,?,?)", (e, hashlib.sha256(p.encode()).hexdigest(), r)); conn.commit(); conn.close(); return True
    except: conn.close(); return False

def save_brand_kit(uid, n, p, s, l=None):
    conn=sqlite3.connect(DB_NAME); c=conn.cursor()
    if l is None: 
        c.execute("SELECT logo_data FROM brand_kit WHERE user_id=?", (uid,)); old=c.fetchone()
        if old: l=old[0]
    c.execute("REPLACE INTO brand_kit (user_id, church_name, primary_color, secondary_color, logo_data) VALUES (?,?,?,?,?)", (uid, n, p, s, l)); conn.commit(); conn.close()

def get_brand_kit(uid): conn=sqlite3.connect(DB_NAME); c=conn.cursor(); c.execute("SELECT church_name, primary_color, secondary_color, logo_data FROM brand_kit WHERE user_id=?", (uid,)); d=c.fetchone(); conn.close(); return d

# --- HISTÓRICO ---
def save_pack_history(uid, t, c, o, s='aprovado'):
    conn=sqlite3.connect(DB_NAME); cursor=conn.cursor()
    cursor.execute("INSERT INTO history (user_id, title, content_generated, original_type, status, date_created) VALUES (?,?,?,?,?,?)", (uid, t, c, o, s, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))); conn.commit(); conn.close()

# --- KANBAN (TAREFAS) ---
def add_kanban_task(uid, text, prio, due):
    conn=sqlite3.connect(DB_NAME); c=conn.cursor()
    c.execute("INSERT INTO kanban (user_id, task_text, column_status, created_at, priority, due_date) VALUES (?,?,'todo',?,?,?)", 
              (uid, text, datetime.now(), prio, str(due)))
    conn.commit(); conn.close()

def get_kanban_tasks(uid):
    conn=sqlite3.connect(DB_NAME); c=conn.cursor()
    # Ordena: Alta > Média > Baixa
    c.execute("SELECT id, task_text, column_status, priority, due_date FROM kanban WHERE user_id=? ORDER BY CASE priority WHEN 'Alta' THEN 1 WHEN 'Média' THEN 2 ELSE 3 END", (uid,))
    data=c.fetchall(); conn.close(); return data

def update_kanban_status(tid, s): 
    conn=sqlite3.connect(DB_NAME); c=conn.cursor()
    c.execute("DELETE FROM kanban WHERE id=?", (tid,)) if s=='delete' else c.execute("UPDATE kanban SET column_status=? WHERE id=?", (s, tid)); conn.commit(); conn.close()

# --- ESCALAS (VOLUNTÁRIOS) ---
def add_volunteer(uid, name, role, date, event):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("INSERT INTO volunteers (user_id, name, role_type, date_scheduled, event_name) VALUES (?, ?, ?, ?, ?)", 
              (uid, name, role, date, event))
    conn.commit(); conn.close()

def get_volunteers(uid):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("SELECT id, name, role_type, date_scheduled, event_name FROM volunteers WHERE user_id = ? ORDER BY date_scheduled, event_name", (uid,))
    data = c.fetchall(); conn.close(); return data

def update_volunteer_role(vid, new_role):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("UPDATE volunteers SET role_type = ? WHERE id = ?", (new_role, vid))
    conn.commit(); conn.close()

def delete_volunteer(vid):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("DELETE FROM volunteers WHERE id = ?", (vid,))
    conn.commit(); conn.close()

# --- REDES SOCIAIS ---
def add_social_post(uid, date, platform, content, status):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("INSERT INTO social_posts (user_id, post_date, platform, content, status) VALUES (?, ?, ?, ?, ?)", 
              (uid, str(date), platform, content, status))
    conn.commit(); conn.close()

def get_social_posts(uid):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("SELECT id, post_date, platform, content, status FROM social_posts WHERE user_id = ? ORDER BY post_date ASC", (uid,))
    data = c.fetchall(); conn.close(); return data

def delete_social_post(pid):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("DELETE FROM social_posts WHERE id = ?", (pid,))
    conn.commit(); conn.close()

def update_social_post_status(pid, new_status):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("UPDATE social_posts SET status = ? WHERE id = ?", (new_status, pid))
    conn.commit(); conn.close()

def add_caption(uid, title, content):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("INSERT INTO social_captions (user_id, title, content) VALUES (?, ?, ?)", (uid, title, content))
    conn.commit(); conn.close()

def get_captions(uid):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("SELECT id, title, content FROM social_captions WHERE user_id = ?", (uid,))
    data = c.fetchall(); conn.close(); return data

def delete_caption(cid):
    conn = sqlite3.connect(DB_NAME); c = conn.cursor()
    c.execute("DELETE FROM social_captions WHERE id = ?", (cid,))
    conn.commit(); conn.close()

# Inicializa o banco ao importar
init_db()