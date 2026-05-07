# auth.py

import json
import os
import bcrypt

USERS_FILE = "users.json"

def load_users():
    """Carrega o dicionário de usuários do arquivo JSON."""
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            # Retorna um dicionário vazio se o arquivo estiver corrompido
            return {}
    return {}

def save_users(users):
    """Salva o dicionário de usuários no arquivo JSON."""
    # Garante que o arquivo seja criado ou sobrescrito
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def hash_password(password):
    """Gera o hash da senha usando bcrypt."""
    # O salt é gerado automaticamente pelo gensalt()
    # O decode('utf-8') é necessário pois bcrypt retorna bytes
    # O cost (rounds) padrão é 12, que é um bom equilíbrio entre segurança e velocidade
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password, hashed_password):
    """Verifica se a senha fornecida corresponde ao hash."""
    # O encode('utf-8') é necessário para comparar a string com o hash em bytes
    # Adiciona um try-except para lidar com hashes inválidos ou corrompidos
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    except ValueError:
        # Retorna False se o hash for inválido (e.g., não é um hash bcrypt válido)
        return False

# Exemplo de uso (opcional, para testes)
if __name__ == "__main__":
    print("--- Teste do Módulo Auth ---")
    
    # 1. Teste de Hashing
    senha_original = "minhasenha123"
    hashed = hash_password(senha_original)
    print(f"Senha Original: {senha_original}")
    print(f"Senha Hashed: {hashed}")
    
    # 2. Teste de Verificação
    print(f"Verificação (Correta): {check_password(senha_original, hashed)}")
    print(f"Verificação (Incorreta): {check_password('senhaerrada', hashed)}")
    
    # 3. Teste de Salvamento/Carregamento
    test_users = {
        "usuario1": {"password": hashed},
        "usuario2": {"password": hash_password("outrasenha")}
    }
    save_users(test_users)
    print(f"\nUsuários salvos em {USERS_FILE}.")
    
    loaded_users = load_users()
    print(f"Usuários Carregados: {loaded_users}")
    
    # Limpeza (opcional)
    # os.remove(USERS_FILE)
    # print(f"Arquivo {USERS_FILE} removido.")
