import tkinter as tk
# Importa a classe principal da interface gráfica
# Certifique-se de que gui.py, auth.py e data_manager.py estão no mesmo diretório
from gui import GameLauncher

if __name__ == "__main__":
    # Cria a janela principal do Tkinter
    root = tk.Tk()
    
    # Inicializa a aplicação GameLauncher
    app = GameLauncher(root)
    
    # Inicia o loop principal do Tkinter
    root.mainloop()
