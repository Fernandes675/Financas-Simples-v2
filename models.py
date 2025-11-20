class Usuario:
    def __init__(self, id, login, senha_hash):
        self.id = id
        self.login = login
        self.senha_hash = senha_hash

class Categoria:
    def __init__(self, id, id_usuario, nome, tipo):
        self.id = id
        self.id_usuario = id_usuario
        self.nome = nome
        self.tipo = tipo

class Conta:
    def __init__(self, id, id_usuario, nome, saldo_inicial):
        self.id = id
        self.id_usuario = id_usuario
        self.nome = nome
        self.saldo_inicial = saldo_inicial

class Transacao:
    def __init__(self, id, id_usuario, id_conta, id_categoria, tipo, valor, data, descricao):
        self.id = id
        self.id_usuario = id_usuario
        self.id_conta = id_conta
        self.id_categoria = id_categoria
        self.tipo = tipo
        self.valor = valor
        self.data = data
        self.descricao = descricao