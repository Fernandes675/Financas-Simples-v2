import sqlite3

class DBManager:
    def __init__(self, db_path: str = "financas.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
        # Habilita chaves estrangeiras no SQLite
        self.conn.execute("PRAGMA foreign_keys = ON")

    def _create_tables(self):
        cur = self.conn.cursor()
        
        # Tabela de Usuários
        cur.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL
            )
        """)

        # Tabela de Categorias (Ligada ao usuário)
        # UNIQUE(id_usuario, nome) permite que usuários diferentes tenham categorias com mesmo nome
        cur.execute("""
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_usuario INTEGER NOT NULL,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL CHECK(tipo IN ('receita', 'despesa')),
                FOREIGN KEY(id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE,
                UNIQUE(id_usuario, nome)
            )
        """)

        # Tabela de Contas (Ligada ao usuário)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS contas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_usuario INTEGER NOT NULL,
                nome TEXT NOT NULL,
                saldo_inicial REAL NOT NULL DEFAULT 0,
                FOREIGN KEY(id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE,
                UNIQUE(id_usuario, nome)
            )
        """)

        # Tabela de Transações (Ligada ao usuário)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS transacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_usuario INTEGER NOT NULL,
                id_conta INTEGER NOT NULL,
                id_categoria INTEGER NOT NULL,
                tipo TEXT NOT NULL CHECK(tipo IN ('receita', 'despesa')),
                valor REAL NOT NULL,
                data TEXT NOT NULL,
                descricao TEXT,
                FOREIGN KEY(id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE,
                FOREIGN KEY(id_conta) REFERENCES contas(id) ON DELETE CASCADE,
                FOREIGN KEY(id_categoria) REFERENCES categorias(id) ON DELETE CASCADE
            )
        """)
        self.conn.commit()

    # =============================
    # Métodos Genéricos
    # =============================
    def execute(self, query: str, params: tuple = ()):
        cur = self.conn.cursor()
        try:
            cur.execute(query, params)
            self.conn.commit()
            return cur
        except sqlite3.Error as e:
            print(f"Erro SQL: {e}")
            raise e

    def fetchall(self, query: str, params: tuple = ()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchall()

    def fetchone(self, query: str, params: tuple = ()):
        cur = self.conn.cursor()
        cur.execute(query, params)
        return cur.fetchone()

    # =============================
    # Gestão de Usuários (Auth)
    # =============================
    def add_usuario(self, login, senha_hash):
        self.execute("INSERT INTO usuarios (login, senha_hash) VALUES (?, ?)", (login, senha_hash))

    def get_usuario_por_login(self, login):
        return self.fetchone("SELECT * FROM usuarios WHERE login = ?", (login,))

    # =============================
    # Categorias (Isoladas por Usuário)
    # =============================
    def add_categoria(self, user_id, nome, tipo):
        self.execute("INSERT OR IGNORE INTO categorias (id_usuario, nome, tipo) VALUES (?, ?, ?)", (user_id, nome, tipo))

    def delete_categoria(self, user_id, id_categoria):
        # Garante que só deleta se pertencer ao usuário
        self.execute("DELETE FROM categorias WHERE id = ? AND id_usuario = ?", (id_categoria, user_id))

    def get_categorias(self, user_id):
        return self.fetchall("SELECT * FROM categorias WHERE id_usuario = ? ORDER BY nome", (user_id,))

    # =============================
    # Contas (Isoladas por Usuário)
    # =============================
    def add_conta(self, user_id, nome, saldo_inicial):
        self.execute("INSERT OR IGNORE INTO contas (id_usuario, nome, saldo_inicial) VALUES (?, ?, ?)", (user_id, nome, saldo_inicial))

    def delete_conta(self, user_id, id_conta):
        self.execute("DELETE FROM contas WHERE id = ? AND id_usuario = ?", (id_conta, user_id))

    def get_contas(self, user_id):
        return self.fetchall("SELECT * FROM contas WHERE id_usuario = ? ORDER BY nome", (user_id,))

    # =============================
    # Transações (Isoladas por Usuário)
    # =============================
    def insert_transacao(self, user_id, id_conta, id_categoria, tipo, valor, data, descricao):
        self.execute("""
            INSERT INTO transacoes (id_usuario, id_conta, id_categoria, tipo, valor, data, descricao)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, id_conta, id_categoria, tipo, valor, data, descricao))

    def get_transacoes(self, user_id):
        return self.fetchall("""
            SELECT t.id, c.nome AS conta, cat.nome AS categoria, t.tipo, t.valor, t.data, t.descricao
            FROM transacoes t
            JOIN contas c ON t.id_conta = c.id
            JOIN categorias cat ON t.id_categoria = cat.id
            WHERE t.id_usuario = ?
            ORDER BY t.data DESC
        """, (user_id,))

    # =============================
    # Relatórios (Isolados por Usuário)
    # =============================
    def get_total_por_tipo(self, user_id, tipo: str) -> float:
        r = self.fetchone("SELECT SUM(valor) as total FROM transacoes WHERE id_usuario = ? AND tipo = ?", (user_id, tipo))
        return r["total"] if r and r["total"] else 0.0

    def get_saldo_total(self, user_id) -> float:
        receitas = self.get_total_por_tipo(user_id, "receita")
        despesas = self.get_total_por_tipo(user_id, "despesa")
        return receitas - despesas

    def get_dados_fluxo_caixa(self, user_id):
        return self.fetchall("""
            SELECT data, 
                SUM(CASE WHEN tipo='receita' THEN valor ELSE -valor END) AS saldo_dia
            FROM transacoes
            WHERE id_usuario = ?
            GROUP BY data
            ORDER BY data
        """, (user_id,))

    def get_despesas_por_categoria(self, user_id):
        return self.fetchall("""
            SELECT cat.nome, SUM(t.valor) as total
            FROM transacoes t
            JOIN categorias cat ON cat.id = t.id_categoria
            WHERE t.id_usuario = ? AND t.tipo = 'despesa'
            GROUP BY cat.nome
            ORDER BY total DESC
        """, (user_id,))

    def get_transacoes_por_categoria(self, user_id, id_categoria):
        return self.fetchall("""
            SELECT t.id, c.nome AS conta, cat.nome AS categoria, t.tipo, t.valor, t.data, t.descricao
            FROM transacoes t
            JOIN contas c ON t.id_conta = c.id
            JOIN categorias cat ON t.id_categoria = cat.id
            WHERE t.id_usuario = ? AND t.id_categoria = ?
            ORDER BY t.data DESC
        """, (user_id, id_categoria))

    def close(self):
        if self.conn:
            self.conn.close()