import hashlib

class AuthManager:
    @staticmethod
    def hash_senha(senha: str) -> str:
        """Retorna o hash SHA-256 da senha."""
        return hashlib.sha256(senha.encode()).hexdigest()

    @staticmethod
    def verificar_senha(senha_digitada: str, senha_hash: str) -> bool:
        """Verifica se a senha digitada corresponde ao hash salvo."""
        hash_digitado = hashlib.sha256(senha_digitada.encode()).hexdigest()
        return hash_digitado == senha_hash