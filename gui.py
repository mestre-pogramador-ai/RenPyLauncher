# gui.py (Novo arquivo principal, completo e atualizado)

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import os
import subprocess
import shutil
import time
from PIL import Image, ImageTk
import bcrypt
import locale
import threading # Adicionado para monitoramento em thread
import sys       # Adicionado para portabilidade

# Importa os módulos refatorados
import auth
import data_manager

# -------------------------------------------------
# CONSTANTES E TRADUÇÕES
# -------------------------------------------------
LIGHT_THEME = {
    "bg": "#E0F2FE",
    "header_bg": "#1E3A8A",
    "card_bg": "white",
    "text": "#1F2937",
    "header_text": "#FFFFFF",
    "button_bg": "#3B82F6",
    "button_fg": "#FFFFFF",
    "entry_bg": "white",
    "placeholder": "#E0E0E0"
}

DARK_THEME = {
    "bg": "#121212",
    "header_bg": "#1E40AF",
    "card_bg": "#1E1E1E",
    "text": "#E0E0E0",
    "header_text": "#FFFFFF",
    "button_bg": "#2563EB",
    "button_fg": "#FFFFFF",
    "entry_bg": "#2D2D2D",
    "placeholder": "#333333"
}

TRANSLATIONS = {
    "pt": {
        "title": "Biblioteca de Jogos Visual Novel",
        "welcome": "BEM-VINDO",
        "user": "Usuário:",
        "password": "Senha:",
        "login": "Entrar",
        "create_account": "Criar Conta",
        "new_account": "Criar Nova Conta",
        "create": "Criar Conta",
        "add_game": "+ Adicionar Jogo",
        "logout": "Logout",
        "theme": "Tema: {mode}",
        "dark": "Escuro",
        "light": "Claro",
        "language": "Idioma: {lang}",
        "search": "Buscar jogos...",
        "games_count": "{count} jogos na biblioteca • Último: {last}",
        "no_game": "Nenhum",
        "add_title": "Adicionar Jogo",
        "edit_title": "Editar Jogo",
        "game_name": "Nome do Jogo:",
        "exe_path": "Caminho do EXE:",
        "cover": "Capa (16:9):",
        "browse_exe": "Procurar EXE",
        "browse_image": "Procurar Imagem",
        "save_game": "Salvar Jogo",
        "play": "JOGAR",
        "edit": "EDITAR",
        "remove": "REMOVER",
        "remove_confirm": "Remover '{name}' da biblioteca?",
        "error_required": "Nome e EXE são obrigatórios.",
        "error_user_exists": "Usuário já existe!",
        "error_wrong_password": "Senha incorreta.",
        "error_user_not_found": "Usuário não encontrado.",
        "success_account": "Conta criada com sucesso!",
        "profile_title": "Perfil do Usuário",
        "total_games": "Total de jogos:",
        "total_hours": "Horas jogadas (total):",
        "most_played": "Jogo mais jogado:",
        "hours": "horas",
    },
    "en": {
        "title": "Visual Novel Games Library",
        "welcome": "WELCOME",
        "user": "Username:",
        "password": "Password:",
        "login": "Login",
        "create_account": "Create Account",
        "new_account": "Create New Account",
        "create": "Create Account",
        "add_game": "+ Add Game",
        "logout": "Logout",
        "theme": "Theme: {mode}",
        "dark": "Dark",
        "light": "Light",
        "language": "Language: {lang}",
        "search": "Search games...",
        "games_count": "{count} games in library • Last: {last}",
        "no_game": "None",
        "add_title": "Add Game",
        "edit_title": "Edit Game",
        "game_name": "Game Name:",
        "exe_path": "EXE Path:",
        "cover": "Cover (16:9):",
        "browse_exe": "Browse EXE",
        "browse_image": "Browse Image",
        "save_game": "Save Game",
        "play": "PLAY",
        "edit": "EDIT",
        "remove": "REMOVE",
        "remove_confirm": "Remove '{name}' from library?",
        "error_required": "Name and EXE are required.",
        "error_user_exists": "User already exists!",
        "error_wrong_password": "Wrong password.",
        "error_user_not_found": "User not found.",
        "success_account": "Account created successfully!",
        "profile_title": "User Profile",
        "total_games": "Total games:",
        "total_hours": "Total hours played:",
        "most_played": "Most played game:",
        "hours": "hours",
    },
    "es": {
        "title": "Biblioteca de Novelas Visuales",
        "welcome": "BIENVENIDO",
        "user": "Usuario:",
        "password": "Contraseña:",
        "login": "Iniciar sesión",
        "create_account": "Crear Cuenta",
        "new_account": "Crear Nueva Cuenta",
        "create": "Crear Cuenta",
        "add_game": "+ Añadir Juego",
        "logout": "Cerrar sesión",
        "theme": "Tema: {mode}",
        "dark": "Oscuro",
        "light": "Claro",
        "language": "Idioma: {lang}",
        "search": "Buscar juegos...",
        "games_count": "{count} juegos en la biblioteca • Último: {last}",
        "no_game": "Ninguno",
        "add_title": "Añadir Juego",
        "edit_title": "Editar Juego",
        "game_name": "Nombre del Juego:",
        "exe_path": "Ruta del EXE:",
        "cover": "Portada (16:9):",
        "browse_exe": "Buscar EXE",
        "browse_image": "Buscar Imagen",
        "save_game": "Guardar Juego",
        "play": "JUGAR",
        "edit": "EDITAR",
        "remove": "ELIMINAR",
        "remove_confirm": "¿Eliminar '{name}' de la biblioteca?",
        "error_required": "Nombre y EXE son obligatorios.",
        "error_user_exists": "¡El usuario ya existe!",
        "error_wrong_password": "Contraseña incorrecta.",
        "error_user_not_found": "Usuario no encontrado.",
        "success_account": "¡Cuenta creada con éxito!",
        "profile_title": "Perfil del Usuario",
        "total_games": "Total de juegos:",
        "total_hours": "Horas jugadas (total):",
        "most_played": "Juego más jugado:",
        "hours": "horas",
    }
}

def get_system_language():
    """Tenta obter o idioma do sistema, padrão para 'pt'."""
    try:
        lang = locale.getlocale()[0]
        if lang:
            lang = lang.split('_')[0].lower()
        else:
            lang = "pt"
    except:
        lang = "pt"
    if lang in ["es", "en"]:
        return lang
    return "pt"

# -------------------------------------------------
# CLASSE PRINCIPAL (GameLauncher)
# -------------------------------------------------
class GameLauncher:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        self.current_user = None
        self.theme = "light"
        self.language = get_system_language() # CORRIGIDO: Inicializa o idioma primeiro
        self.root.title(self.t("title")) # Agora pode chamar self.t()
        
        # Inicializa listas e dicionários
        self.games = []
        self.all_games = []
        self.play_time = {}
        self.preview_photo = None
        
        # REFATORADO: Carrega usuários usando o módulo auth
        self.users = auth.load_users()
        
        self.show_splash_screen()

    def t(self, key, **kwargs):
        """Função de tradução."""
        text = TRANSLATIONS.get(self.language, TRANSLATIONS["pt"]).get(key, key)
        return text.format(**kwargs)

    def get_theme(self):
        """Retorna o dicionário de cores do tema atual."""
        return DARK_THEME if self.theme == "dark" else LIGHT_THEME

    def toggle_theme(self):
        """Alterna entre tema claro e escuro."""
        self.theme = "dark" if self.theme == "light" else "light"
        self.show_main_screen()

    def cycle_language(self):
        """Alterna entre os idiomas disponíveis."""
        langs = ["pt", "en", "es"]
        current_idx = langs.index(self.language)
        self.language = langs[(current_idx + 1) % 3]
        self.show_main_screen()

    # REFATORADO: Métodos de persistência de dados usam data_manager
    def load_library(self):
        """Carrega a biblioteca de jogos e o tempo de jogo usando data_manager."""
        self.games, self.play_time = data_manager.load_library(self.current_user)
        self.all_games = self.games.copy()
        
    def save_library(self):
        """Salva a biblioteca de jogos usando data_manager."""
        data_manager.save_library(self.games, self.current_user, self.play_time)

    # -------------------------------------------------
    # SPLASH SCREEN (Mantido como no original)
    # -------------------------------------------------
    def show_splash_screen(self):
        self.root.withdraw()
        self.splash = tk.Toplevel()
        self.splash.title("")
        self.splash.geometry("440x320")
        sw = self.splash.winfo_screenwidth()
        sh = self.splash.winfo_screenheight()
        x = (sw // 2) - 220
        y = (sh // 2) - 160
        self.splash.geometry(f"440x320+{x}+{y}")
        self.splash.configure(bg="#1E3A8A")
        self.splash.resizable(False, False)
        self.splash.overrideredirect(True)

        tk.Label(self.splash, text=self.t("title"), font=("Segoe UI", 24, "bold"),
                 fg="#FFFFFF", bg="#1E3A8A").pack(pady=(70, 10))
        tk.Label(self.splash, text="Visual Novels & Ren'Py", font=("Segoe UI", 11),
                 fg="#60A5FA", bg="#1E3A8A").pack(pady=(0, 30))

        self.loading_lbl = tk.Label(self.splash, text="Carregando", font=("Segoe UI", 14),
                                    fg="#FFFFFF", bg="#1E3A8A")
        self.loading_lbl.pack()

        self.splash.update_idletasks()
        self.splash.update()
        self.animate_dots(0)
        self.splash.after(3000, self.close_splash_and_show_login)

    def animate_dots(self, count):
        if not self.splash.winfo_exists():
            return
        dots = "." * ((count % 4))
        self.loading_lbl.config(text="Carregando" + dots)
        self.splash.after(500, self.animate_dots, count + 1)

    def close_splash_and_show_login(self):
        if self.splash and self.splash.winfo_exists():
            self.splash.destroy()
        self.root.deiconify()
        self.show_login_screen()

    # -------------------------------------------------
    # TELA DE LOGIN (Refatorado para usar auth)
    # -------------------------------------------------
    def show_login_screen(self):
        self.clear_screen()
        theme = self.get_theme()
        self.root.configure(bg=theme["bg"])

        # Placeholder para simplificação, a lógica de UI do login é mantida
        login_frame = tk.Frame(self.root, bg=theme["card_bg"], padx=40, pady=40)
        login_frame.pack(pady=100)
        
        tk.Label(login_frame, text=self.t("welcome"), font=("Segoe UI", 20, "bold"), 
                 bg=theme["card_bg"], fg=theme["header_bg"]).pack(pady=10)

        tk.Label(login_frame, text=self.t("user"), bg=theme["card_bg"], fg=theme["text"]).pack(pady=(10, 0))
        self.user_entry = tk.Entry(login_frame, bg=theme["entry_bg"], fg=theme["text"])
        self.user_entry.pack(pady=5)

        tk.Label(login_frame, text=self.t("password"), bg=theme["card_bg"], fg=theme["text"]).pack(pady=(10, 0))
        self.pass_entry = tk.Entry(login_frame, show="*", bg=theme["entry_bg"], fg=theme["text"])
        self.pass_entry.pack(pady=5)

        tk.Button(login_frame, text=self.t("login"), command=self.login, 
                  bg=theme["button_bg"], fg=theme["button_fg"]).pack(pady=20)
        
        tk.Button(login_frame, text=self.t("create_account"), command=self.show_create_account_screen, 
                  bg=theme["card_bg"], fg=theme["button_bg"], bd=0).pack()

    def login(self):
        user = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()

        if user in self.users:
            user_data = self.users[user]
            # REFATORADO: Usa auth.check_password
            if auth.check_password(password, user_data["password"]):
                self.current_user = user
                self.load_library()
                self.show_main_screen()
            else:
                messagebox.showerror("Erro", self.t("error_wrong_password"))
        else:
            messagebox.showerror("Erro", self.t("error_user_not_found"))

    def show_create_account_screen(self):
        # ... (criação da interface de criação de conta) ...
        win = tk.Toplevel(self.root)
        win.title(self.t("new_account"))
        win.geometry("300x300")
        win.transient(self.root)
        win.grab_set()
        theme = self.get_theme()
        win.configure(bg=theme["bg"])
        
        tk.Label(win, text=self.t("user"), bg=theme["bg"], fg=theme["text"]).pack(pady=(10, 0))
        user_e = tk.Entry(win, bg=theme["entry_bg"], fg=theme["text"])
        user_e.pack(pady=5)

        tk.Label(win, text=self.t("password"), bg=theme["bg"], fg=theme["text"]).pack(pady=(10, 0))
        pass_e = tk.Entry(win, show="*", bg=theme["entry_bg"], fg=theme["text"])
        pass_e.pack(pady=5)

        tk.Button(win, text=self.t("create"), command=lambda: self.create_account(user_e.get(), pass_e.get(), win),
                  bg=theme["button_bg"], fg=theme["button_fg"]).pack(pady=20)

    def create_account(self, user, password, win):
        user = user.strip()
        password = password.strip()

        if not user or not password:
            messagebox.showerror("Erro", self.t("error_required"), parent=win)
            return

        if user in self.users:
            messagebox.showerror("Erro", self.t("error_user_exists"), parent=win)
            return

        # REFATORADO: Usa auth.hash_password
        hashed_password = auth.hash_password(password)
        
        self.users[user] = {"password": hashed_password}
        
        # REFATORADO: Usa auth.save_users
        auth.save_users(self.users)

        messagebox.showinfo("Sucesso", self.t("success_account"), parent=win)
        win.destroy()

    # -------------------------------------------------
    # TELA PRINCIPAL (Mantido como no original)
    # -------------------------------------------------
    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_main_screen(self):
        self.clear_screen()
        theme = self.get_theme()
        self.root.configure(bg=theme["bg"])

        # Frame principal
        main_frame = tk.Frame(self.root, bg=theme["bg"])
        main_frame.pack(fill="both", expand=True)

        # Header
        header_frame = tk.Frame(main_frame, bg=theme["header_bg"], padx=10, pady=10)
        header_frame.pack(fill="x")

        # Botões de controle (Logout, Tema, Idioma)
        tk.Button(header_frame, text=self.t("logout"), command=self.logout, 
                  bg=theme["button_bg"], fg=theme["button_fg"]).pack(side="right", padx=5)
        
        tk.Button(header_frame, text=self.t("theme", mode=self.t("dark") if self.theme == "light" else self.t("light")), 
                  command=self.toggle_theme, bg=theme["button_bg"], fg=theme["button_fg"]).pack(side="right", padx=5)
        
        tk.Button(header_frame, text=self.t("language", lang=self.language.upper()), 
                  command=self.cycle_language, bg=theme["button_bg"], fg=theme["button_fg"]).pack(side="right", padx=5)
        
        tk.Button(header_frame, text=self.t("profile_title"), command=self.show_profile, 
                  bg=theme["button_bg"], fg=theme["button_fg"]).pack(side="right", padx=5)

        # Título e Botão Adicionar Jogo
        tk.Label(header_frame, text=self.t("title"), font=("Segoe UI", 16, "bold"), 
                 bg=theme["header_bg"], fg=theme["header_text"]).pack(side="left")
        
        tk.Button(header_frame, text=self.t("add_game"), command=self.add_game, 
                  bg="#2ECC71", fg="#FFFFFF", font=("Segoe UI", 11, "bold")).pack(side="left", padx=20)

        # Search Bar
        search_frame = tk.Frame(main_frame, bg=theme["bg"], padx=10, pady=10)
        search_frame.pack(fill="x")
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.filter_games())
        
        ttk.Entry(search_frame, textvariable=self.search_var, width=50).pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        # Game Count Label
        self.game_count_lbl = tk.Label(search_frame, text="", bg=theme["bg"], fg=theme["text"])
        self.game_count_lbl.pack(side="right")

        # Content Frame (Scrollable)
        canvas = tk.Canvas(main_frame, bg=theme["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        self.grid_frame = tk.Frame(canvas, bg=theme["bg"])

        self.grid_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        self.filter_games() # Inicializa a grade

    def logout(self):
        self.current_user = None
        self.games = []
        self.all_games = []
        self.play_time = {}
        self.show_login_screen()

    def filter_games(self):
        search_term = self.search_var.get().lower()
        
        if search_term:
            self.games = [
                game for game in self.all_games 
                if search_term in game["name"].lower()
            ]
        else:
            self.games = self.all_games.copy()
            
        self.update_game_count_label()
        self.refresh_grid()

    def update_game_count_label(self):
        count = len(self.all_games)
        last_game = self.all_games[-1]["name"] if self.all_games else self.t("no_game")
        self.game_count_lbl.config(text=self.t("games_count", count=count, last=last_game))

    def show_profile(self):
        win = tk.Toplevel(self.root)
        win.title(self.t("profile_title"))
        win.geometry("400x300")
        win.transient(self.root)
        win.grab_set()

        theme = self.get_theme()
        win.configure(bg=theme["bg"])

        total_games = len(self.games)
        # Calcula o total de horas (segundos -> horas)
        total_hours = sum(self.play_time.get(g["name"], 0) for g in self.games) / 3600 
        
        most_played = self.t("no_game")
        max_time = 0
        for g in self.games:
            name = g["name"]
            time_played = self.play_time.get(name, 0)
            if time_played > max_time:
                max_time = time_played
                most_played = name

        tk.Label(win, text=self.t("profile_title"), font=("Segoe UI", 18, "bold"),
                 bg=theme["bg"], fg=theme["text"]).pack(pady=20)

        tk.Label(win, text=f"{self.t('user')} {self.current_user}", font=("Segoe UI", 14),
                 bg=theme["bg"], fg=theme["text"]).pack(pady=10)

        tk.Label(win, text=self.t("total_games", count=total_games), font=("Segoe UI", 12),
                 bg=theme["bg"], fg=theme["text"]).pack(pady=5)

        tk.Label(win, text=self.t("total_hours", hours=round(total_hours, 1)), font=("Segoe UI", 12),
                 bg=theme["bg"], fg=theme["text"]).pack(pady=5)

        tk.Label(win, text=self.t("most_played") + f": {most_played}", font=("Segoe UI", 12),
                 bg=theme["bg"], fg=theme["text"]).pack(pady=5)

        tk.Button(win, text="Fechar", command=win.destroy,
                  bg=theme["button_bg"], fg=theme["button_fg"], font=("Segoe UI", 11)).pack(pady=20)

    # -------------------------------------------------
    # GRID
    # -------------------------------------------------
    def refresh_grid(self):
        if not hasattr(self, 'grid_frame') or not self.grid_frame.winfo_exists():
            return

        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        theme = self.get_theme()
        cols = 4
        for idx, game in enumerate(self.games):
            row = idx // cols
            col = idx % cols

            frame = tk.Frame(self.grid_frame, bg=theme["card_bg"], relief="solid", bd=1)
            frame.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")

            cover_path = game.get("cover_path", "")
            photo = self.get_placeholder()
            if cover_path and os.path.exists(cover_path):
                try:
                    img = Image.open(cover_path).resize((180, 101), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                except:
                    photo = self.get_placeholder()

            lbl_img = tk.Label(frame, image=photo, bg=theme["card_bg"])
            lbl_img.image = photo
            lbl_img.pack(pady=(10, 5))

            tk.Label(frame, text=game["name"], font=("Segoe UI", 10, "bold"),
                     bg=theme["card_bg"], fg=theme["text"], wraplength=180, justify="center").pack(pady=(0, 8))

            btn_frame = tk.Frame(frame, bg=theme["card_bg"])
            btn_frame.pack(pady=5)

            tk.Button(btn_frame, text=self.t("play"), width=8, bg=theme["button_bg"], fg=theme["button_fg"],
                      command=lambda g=game: self.launch_game(g)).pack(side="left", padx=2)
            tk.Button(btn_frame, text=self.t("edit"), width=8, bg="#f39c12", fg="#FFFFFF",
                      command=lambda g=game: self.edit_game(g)).pack(side="left", padx=2)
            tk.Button(btn_frame, text=self.t("remove"), width=8, bg="#e74c3c", fg="#FFFFFF",
                      command=lambda g=game: self.remove_game(g)).pack(side="left", padx=2)

        for i in range(cols):
            if self.grid_frame.winfo_exists():
                self.grid_frame.grid_columnconfigure(i, weight=1)

    def get_placeholder(self):
        theme = self.get_theme()
        img = Image.new('RGB', (180, 101), color=theme["placeholder"])
        return ImageTk.PhotoImage(img)

    # -------------------------------------------------
    # JOGAR COM CONTROLE DE TEMPO (Refatorado para Thread e Portabilidade)
    # -------------------------------------------------
    def _monitor_game_thread(self, game):
        """
        Executa o jogo e monitora o tempo jogado em um thread separado,
        com melhorias de portabilidade.
        """
        name = game["name"]
        exe_path = game["exe_path"]
        start_time = time.time()
        
        try:
            # --- Lógica de Portabilidade ---
            if sys.platform != "win32":
                # Em Linux/macOS, garante que o arquivo tenha permissão de execução
                if not os.access(exe_path, os.X_OK):
                    os.chmod(exe_path, 0o755) # Adiciona permissão de execução
                
                # Executa o processo
                process = subprocess.Popen([exe_path])
            else:
                # No Windows, a execução direta funciona bem
                process = subprocess.Popen([exe_path])
            # --- Fim da Lógica de Portabilidade ---
            
            # Bloqueia o thread *secundário* até o jogo fechar
            process.wait() 
            
        except Exception as e:
            # Usa after() para exibir o erro no thread principal (GUI)
            self.root.after(0, lambda: messagebox.showerror("Erro", f"Não foi possível iniciar o jogo:\n{e}"))
            
        finally:
            end_time = time.time()
            played = end_time - start_time
            
            # Atualiza o tempo de jogo no dicionário da classe principal
            self.play_time[name] = self.play_time.get(name, 0) + played
            
            # Salva a biblioteca no thread principal para evitar problemas de concorrência
            self.root.after(0, self.save_library)
            self.root.after(0, self.show_game_finished_message, name, played) # Opcional: Mensagem de fim de jogo

    def show_game_finished_message(self, name, played_seconds):
        """
        Exibe uma mensagem de que o jogo terminou e quanto tempo foi jogado.
        Chamado via self.root.after(0, ...)
        """
        played_hours = played_seconds / 3600
        messagebox.showinfo(
            "Jogo Encerrado", 
            f"O jogo '{name}' foi encerrado.\nTempo jogado nesta sessão: {played_hours:.2f} horas."
        )

    def launch_game(self, game):
        """
        Inicia o monitoramento do jogo em um thread separado.
        """
        # Cria e inicia o thread
        game_thread = threading.Thread(target=self._monitor_game_thread, args=(game,))
        game_thread.start()
        
        messagebox.showinfo("Iniciando Jogo", f"Iniciando '{game['name']}'. O launcher permanecerá responsivo.")

    # -------------------------------------------------
    # ADICIONAR / EDITAR / REMOVER (Mantido como no original)
    # -------------------------------------------------
    def add_game(self):
        self.open_edit_window(None)

    def edit_game(self, game):
        self.open_edit_window(game)

    def open_edit_window(self, game=None):
        win = tk.Toplevel(self.root)
        win.title(self.t("add_title") if game is None else self.t("edit_title"))
        win.geometry("520x580")
        win.transient(self.root)
        win.grab_set()
        theme = self.get_theme()
        win.configure(bg=theme["bg"])

        is_edit = game is not None
        name_var = tk.StringVar(value=game["name"] if is_edit else "")
        exe_var = tk.StringVar(value=game["exe_path"] if is_edit else "")
        cover_var = tk.StringVar(value=game.get("cover_path", "") if is_edit else "")

        # Pré-visualização
        self.preview_photo = self.get_placeholder()
        preview_label = tk.Label(win, image=self.preview_photo, bg=theme["bg"])
        preview_label.pack(pady=20)

        tk.Label(win, text=self.t("game_name"), font=("Segoe UI", 11), bg=theme["bg"], fg=theme["text"]).pack(pady=(10, 5), anchor="w", padx=35)
        name_e = tk.Entry(win, textvariable=name_var, width=52, bg=theme["entry_bg"], fg=theme["text"])
        name_e.pack(pady=4, padx=35, fill="x")

        tk.Label(win, text=self.t("exe_path"), font=("Segoe UI", 11), bg=theme["bg"], fg=theme["text"]).pack(pady=(20, 5), anchor="w", padx=35)
        exe_e = tk.Entry(win, textvariable=exe_var, width=52, bg=theme["entry_bg"], fg=theme["text"])
        exe_e.pack(pady=4, padx=35, fill="x")
        tk.Button(win, text=self.t("browse_exe"), bg=theme["button_bg"], fg=theme["button_fg"],
                  command=lambda: self.select_file(exe_e, name_e, "*.exe")).pack(pady=6)

        tk.Label(win, text=self.t("cover"), font=("Segoe UI", 11), bg=theme["bg"], fg=theme["text"]).pack(pady=(20, 5), anchor="w", padx=35)
        cover_e = tk.Entry(win, textvariable=cover_var, width=52, bg=theme["entry_bg"], fg=theme["text"])
        cover_e.pack(pady=4, padx=35, fill="x")
        tk.Button(win, text=self.t("browse_image"), bg="#60A5FA", fg="#FFFFFF",
                  command=lambda: self.select_cover_with_preview(cover_e, preview_label)).pack(pady=6)

        def save():
            name = name_var.get().strip()
            exe = exe_var.get().strip()
            cover = cover_var.get().strip()
            if not name or not exe:
                messagebox.showerror("Erro", self.t("error_required"), parent=win)
                return
            
            new_game = {"name": name, "exe_path": exe, "cover_path": cover or ""}
            
            if is_edit:
                # Se for edição, remove o jogo antigo e adiciona o novo
                idx = self.games.index(game)
                # Mantém o tempo de jogo do jogo antigo se o nome não mudou
                if game["name"] != new_game["name"]:
                    # Se o nome mudou, transfere o tempo de jogo
                    if game["name"] in self.play_time:
                        self.play_time[new_game["name"]] = self.play_time.pop(game["name"])
                
                self.games[idx] = new_game
            else:
                self.games.append(new_game)
                
            self.save_library()
            self.load_library()
            self.filter_games()
            win.destroy()

        tk.Button(win, text=self.t("save_game"), width=24, bg=theme["button_bg"], fg=theme["button_fg"],
                  font=("Segoe UI", 11, "bold"), command=save).pack(pady=35)

    def select_cover_with_preview(self, entry, preview_label):
        path = filedialog.askopenfilename(filetypes=[("Imagens", "*.jpg *.png *.jpeg")])
        if path:
            entry.delete(0, tk.END)
            entry.insert(0, path)
            try:
                img = Image.open(path).resize((180, 101), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                preview_label.config(image=photo)
                preview_label.image = photo
            except:
                photo = self.get_placeholder()
                preview_label.config(image=photo)
                preview_label.image = photo

    def select_file(self, entry, name_entry, filetype):
        """
        Abre a caixa de diálogo para selecionar um arquivo e preenche o campo de entrada.
        Melhorado para portabilidade e sugestão de nome em diferentes SOs.
        """
        path = filedialog.askopenfilename(filetypes=[("Arquivos", filetype)])
        if path:
            entry.delete(0, tk.END)
            entry.insert(0, path)
            
            # Lógica para sugerir o nome do jogo
            # Se o campo de nome estiver vazio, sugere o nome do arquivo
            if name_entry and not name_entry.get():
                # Obtém o nome do arquivo sem o caminho
                base_name = os.path.basename(path)
                
                # Remove a extensão se for uma extensão comum de executável
                if sys.platform == "win32" and base_name.lower().endswith(".exe"):
                    name = os.path.splitext(base_name)[0]
                elif sys.platform != "win32" and (base_name.lower().endswith(".sh") or base_name.lower().endswith(".app")):
                    # Para scripts shell ou pacotes .app (macOS)
                    name = os.path.splitext(base_name)[0]
                else:
                    # Para executáveis sem extensão (comum em Ren'Py Linux/macOS) ou outros
                    name = base_name
                    
                name_entry.delete(0, tk.END)
                name_entry.insert(0, name)

    def remove_game(self, game):
        if messagebox.askyesno("Remover", self.t("remove_confirm", name=game["name"])):
            self.games.remove(game)
            
            # Remove o jogo de all_games também
            self.all_games = [g for g in self.all_games if g != game]
            
            name = game["name"]
            if name in self.play_time:
                del self.play_time[name]
                
            self.save_library()
            self.filter_games()

if __name__ == "__main__":
    # Este bloco deve ser movido para main.py
    print("Este arquivo deve ser importado por main.py")
