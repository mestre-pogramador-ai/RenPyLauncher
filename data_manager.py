# data_manager.py

import json
import os
import shutil

def get_library_file(current_user):
    """
    Retorna o nome do arquivo da biblioteca baseado no usuário atual.
    Se não houver usuário logado, retorna um nome de arquivo padrão.
    """
    if current_user:
        return f"{current_user}_library.json"
    return "library.json"

def load_library(current_user):
    """
    Carrega a biblioteca de jogos do arquivo JSON do usuário.
    Retorna a lista de jogos e um dicionário com o tempo de jogo.
    """
    file = get_library_file(current_user)
    games = []
    play_time = {}
    
    if os.path.exists(file):
        try:
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)
                
                # Carrega tempo jogado se existir e separa os dados
                for game in data:
                    name = game["name"]
                    # Remove o play_time do dicionário do jogo para manter a biblioteca limpa
                    time_played = game.pop("play_time", 0) 
                    play_time[name] = time_played
                    games.append(game)
                    
        except json.JSONDecodeError:
            # Trata o caso de arquivo corrompido
            print(f"Aviso: Arquivo de biblioteca '{file}' corrompido. Criando novo.")
            
    return games, play_time

def save_library(games, current_user, play_time):
    """
    Salva a biblioteca de jogos no arquivo JSON do usuário, incluindo o tempo de jogo.
    Cria um backup do arquivo antes de salvar.
    """
    file = get_library_file(current_user)
    
    # Cria uma cópia da lista de jogos para incluir o tempo de jogo antes de salvar
    data_to_save = []
    for game in games:
        game_copy = game.copy()
        name = game_copy["name"]
        # Adiciona o tempo jogado ao dicionário do jogo
        game_copy["play_time"] = play_time.get(name, 0)
        data_to_save.append(game_copy)
        
    try:
        # Cria um backup antes de salvar
        if os.path.exists(file):
            shutil.copy(file, file + ".backup")
            
        with open(file, "w", encoding="utf-8") as f:
            json.dump(data_to_save, f, ensure_ascii=False, indent=2)
            
    except Exception as e:
        print(f"Erro ao salvar a biblioteca: {e}")
        # Em caso de erro, tenta restaurar do backup
        if os.path.exists(file + ".backup"):
            shutil.copy(file + ".backup", file)
            print("Biblioteca restaurada a partir do backup.")

# Exemplo de uso (opcional, para testes)
if __name__ == "__main__":
    # Simulação de usuário e dados
    user = "teste_user"
    
    # 1. Teste de Salvamento
    mock_games = [
        {"name": "VN A", "exe_path": "/path/a.exe", "cover_path": ""},
        {"name": "VN B", "exe_path": "/path/b.exe", "cover_path": ""}
    ]
    mock_play_time = {
        "VN A": 3600, # 1 hora
        "VN B": 7200  # 2 horas
    }
    
    print(f"Salvando biblioteca para o usuário: {user}")
    save_library(mock_games, user, mock_play_time)
    
    # 2. Teste de Carregamento
    print(f"Carregando biblioteca para o usuário: {user}")
    loaded_games, loaded_play_time = load_library(user)
    
    print("\nJogos Carregados:")
    print(loaded_games)
    print("\nTempo de Jogo Carregado:")
    print(loaded_play_time)
    
    # 3. Teste de Atualização
    mock_play_time["VN A"] += 1800 # + 30 minutos
    print("\nAtualizando tempo de jogo e salvando novamente...")
    save_library(loaded_games, user, mock_play_time)
    
    # Limpeza (opcional)
    # os.remove(get_library_file(user))
    # os.remove(get_library_file(user) + ".backup")
    # print(f"Arquivos de teste removidos.")
