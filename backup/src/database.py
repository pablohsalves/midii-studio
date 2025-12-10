import sqlite3
import hashlib

class Database:
    def __init__(self, db_name="midii.db"):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.criar_tabelas()

    def criar_tabelas(self):
        # Tabela de Usuários
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE,
                senha_hash TEXT
            )
        ''')
        # Tabela de Projetos (Packs)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS projetos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                titulo TEXT,
                conteudo_original TEXT,
                resultado_json TEXT,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES usuarios(id)
            )
        ''')
        self.conn.commit()
        # Cria usuário admin padrão se não existir
        self.criar_usuario("admin", "midii123")

    def hash_senha(self, senha):
        return hashlib.sha256(senha.encode()).hexdigest()

    def criar_usuario(self, email, senha):
        try:
            self.cursor.execute("INSERT INTO usuarios (email, senha_hash) VALUES (?, ?)", 
                               (email, self.hash_senha(senha)))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False # Usuário já existe

    def verificar_login(self, email, senha):
        self.cursor.execute("SELECT id FROM usuarios WHERE email = ? AND senha_hash = ?", 
                           (email, self.hash_senha(senha)))
        usuario = self.cursor.fetchone()
        return usuario[0] if usuario else None

    def salvar_projeto(self, user_id, titulo, conteudo_original, resultado_json):
        self.cursor.execute("INSERT INTO projetos (user_id, titulo, conteudo_original, resultado_json) VALUES (?, ?, ?, ?)",
                           (user_id, titulo, conteudo_original, resultado_json))
        self.conn.commit()

    def listar_projetos(self, user_id):
        self.cursor.execute("SELECT id, titulo, data_criacao, resultado_json FROM projetos WHERE user_id = ? ORDER BY data_criacao DESC", (user_id,))
        return self.cursor.fetchall()