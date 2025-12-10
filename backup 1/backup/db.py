import sqlite3

# Nome do ficheiro da base de dados
NOME_BANCO = "midii.db"

def criar_tabelas():
    """Cria as tabelas necessárias se não existirem."""
    conn = sqlite3.connect(NOME_BANCO)
    c = conn.cursor()
    
    # Tabela de utilizadores
    c.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            nome TEXT
        )
    ''')
    
    # Tabela de projetos/histórico
    c.execute('''
        CREATE TABLE IF NOT EXISTS projetos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            titulo TEXT,
            conteudo TEXT,
            data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES usuarios(id)
        )
    ''')
    
    conn.commit()
    conn.close()

# --- Funções que o app.py provavelmente vai usar a seguir ---

def verificar_usuario(usuario, senha):
    """Verifica se o usuário e senha existem no banco."""
    conn = sqlite3.connect(NOME_BANCO)
    c = conn.cursor()
    c.execute("SELECT id, nome FROM usuarios WHERE usuario = ? AND senha = ?", (usuario, senha))
    dados = c.fetchone()
    conn.close()
    return dados # Retorna None se não achar, ou uma tupla (id, nome) se achar

def criar_usuario(usuario, senha, nome):
    """Cria um novo usuário."""
    try:
        conn = sqlite3.connect(NOME_BANCO)
        c = conn.cursor()
        c.execute("INSERT INTO usuarios (usuario, senha, nome) VALUES (?, ?, ?)", (usuario, senha, nome))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False # Usuário já existe

def salvar_projeto(user_id, titulo, conteudo):
    """Salva um estudo gerado."""
    conn = sqlite3.connect(NOME_BANCO)
    c = conn.cursor()
    c.execute("INSERT INTO projetos (user_id, titulo, conteudo) VALUES (?, ?, ?)", (user_id, titulo, conteudo))
    conn.commit()
    conn.close()

def salvar_projeto(user_id, titulo, conteudo):
    """Salva um novo projeto no banco de dados."""
    conn = sqlite3.connect(NOME_BANCO)
    c = conn.cursor()
    c.execute("INSERT INTO projetos (user_id, titulo, conteudo) VALUES (?, ?, ?)", 
              (user_id, titulo, conteudo))
    conn.commit()
    conn.close()

def listar_projetos(user_id):
    """Lista os projetos de um utilizador específico."""
    conn = sqlite3.connect(NOME_BANCO)
    c = conn.cursor()
    # Retorna: id, titulo, conteudo, data
    c.execute("SELECT id, titulo, conteudo, data_criacao FROM projetos WHERE user_id = ? ORDER BY data_criacao DESC", (user_id,))
    dados = c.fetchall()
    conn.close()
    return dados