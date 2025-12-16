import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import os
import subprocess
import shutil
from PIL import Image, ImageTk
import bcrypt
import locale

# -------------------------------------------------
# PALETAS DE CORES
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

USERS_FILE = "users.json"

# -------------------------------------------------
# TRADUÇÕES
# -------------------------------------------------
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
    }
}

def get_system_language():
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
# CLASSE PRINCIPAL
# -------------------------------------------------
class GameLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Biblioteca de Jogos Visual Novel")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        self.current_user = None
        self.theme = "light"
        self.language = get_system_language()
        self.games = []
        self.all_games = []
        self.preview_photo = None

        self.users = self.load_users()
        self.show_splash_screen()

    def t(self, key, **kwargs):
        text = TRANSLATIONS.get(self.language, TRANSLATIONS["pt"]).get(key, key)
        return text.format(**kwargs)

    def get_theme(self):
        return DARK_THEME if self.theme == "dark" else LIGHT_THEME

    def toggle_theme(self):
        self.theme = "dark" if self.theme == "light" else "light"
        self.show_main_screen()

    def cycle_language(self):
        langs = ["pt", "en", "es"]
        current_idx = langs.index(self.language)
        self.language = langs[(current_idx + 1) % 3]
        self.show_main_screen()

    def get_library_file(self):
        if self.current_user:
            return f"{self.current_user}_library.json"
        return "library.json"

    def load_library(self):
        file = self.get_library_file()
        if os.path.exists(file):
            with open(file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_library(self):
        file = self.get_library_file()
        with open(file, "w", encoding="utf-8") as f:
            json.dump(self.games, f, ensure_ascii=False, indent=2)
        shutil.copy(file, file + ".backup")

    # -------------------------------------------------
    # SPLASH SCREEN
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
    # TELA DE LOGIN
    # -------------------------------------------------
    def show_login_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

        self.login_canvas = tk.Canvas(self.root, highlightthickness=0)
        self.login_canvas.pack(fill="both", expand=True)

        self.create_gradient()
        self.root.bind("<Configure>", self.on_resize_safe)

        self.login_frame = tk.Frame(
            self.login_canvas,
            bg=LIGHT_THEME["card_bg"],
            padx=45,
            pady=45,
            relief="raised",
            bd=4
        )
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(self.login_frame, text=self.t("welcome"), font=("Segoe UI", 22, "bold"),
                 bg=LIGHT_THEME["card_bg"], fg="#1E3A8A").pack(pady=(0, 25))

        tk.Label(self.login_frame, text=self.t("user"), font=("Segoe UI", 11), bg=LIGHT_THEME["card_bg"], fg="#1F2937").pack(anchor="w", pady=(10, 2))
        self.username_entry = tk.Entry(self.login_frame, font=("Segoe UI", 11), width=32, relief="solid", bd=1)
        self.username_entry.pack(pady=4)

        tk.Label(self.login_frame, text=self.t("password"), font=("Segoe UI", 11), bg=LIGHT_THEME["card_bg"], fg="#1F2937").pack(anchor="w", pady=(15, 2))
        self.password_entry = tk.Entry(self.login_frame, show="*", font=("Segoe UI", 11), width=32, relief="solid", bd=1)
        self.password_entry.pack(pady=4)

        tk.Button(self.login_frame, text=self.t("login"), width=24, bg="#3B82F6", fg="#FFFFFF",
                  font=("Segoe UI", 11, "bold"), command=self.login, relief="flat", cursor="hand2").pack(pady=(30, 10))
        tk.Button(self.login_frame, text=self.t("create_account"), width=24, bg="#60A5FA", fg="#FFFFFF",
                  font=("Segoe UI", 10), command=self.show_create_account, relief="flat", cursor="hand2").pack(pady=5)

    def create_gradient(self):
        width = self.login_canvas.winfo_width()
        height = self.login_canvas.winfo_height()
        if width <= 1 or height <= 1:
            return
        self.login_canvas.delete("gradient")
        for i in range(height):
            ratio = i / height
            r = int(int("#1E3A8A"[1:3], 16) * (1 - ratio) + int(LIGHT_THEME["bg"][1:3], 16) * ratio)
            g = int(int("#1E3A8A"[3:5], 16) * (1 - ratio) + int(LIGHT_THEME["bg"][3:5], 16) * ratio)
            b = int(int("#1E3A8A"[5:7], 16) * (1 - ratio) + int(LIGHT_THEME["bg"][5:7], 16) * ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.login_canvas.create_line(0, i, width, i, fill=color, tags="gradient")

    def on_resize_safe(self, event):
        if hasattr(self, 'login_canvas') and self.login_canvas.winfo_exists() and event.widget == self.root:
            self.create_gradient()

    # -------------------------------------------------
    # LOGIN / LOGOUT / CRIAR CONTA
    # -------------------------------------------------
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if username in self.users:
            stored = self.users[username].encode("utf-8")
            if bcrypt.checkpw(password.encode("utf-8"), stored):
                self.current_user = username
                self.root.unbind("<Configure>")
                self.games = self.load_library()
                self.all_games = self.games.copy()
                self.show_main_screen()
                return
            else:
                messagebox.showerror("Erro", self.t("error_wrong_password"))
        else:
            messagebox.showerror("Erro", self.t("error_user_not_found"))

    def logout(self):
        self.current_user = None
        self.games = []
        self.all_games = []
        self.root.unbind("<Configure>")
        self.show_login_screen()

    def show_create_account(self):
        win = tk.Toplevel(self.root)
        win.title(self.t("new_account"))
        win.geometry("340x280")
        win.transient(self.root)
        win.grab_set()

        theme = self.get_theme()
        win.configure(bg=theme["bg"])

        tk.Label(win, text=self.t("new_account"), font=("Segoe UI", 18, "bold"),
                 bg=theme["bg"], fg=theme["text"]).pack(pady=30)

        tk.Label(win, text=self.t("user"), bg=theme["bg"], fg=theme["text"]).pack(pady=(10, 5))
        user_entry = tk.Entry(win, width=30, bg=theme["entry_bg"], fg=theme["text"])
        user_entry.pack(pady=5)

        tk.Label(win, text=self.t("password"), bg=theme["bg"], fg=theme["text"]).pack(pady=(10, 5))
        pass_entry = tk.Entry(win, show="*", width=30, bg=theme["entry_bg"], fg=theme["text"])
        pass_entry.pack(pady=5)

        def create():
            username = user_entry.get().strip()
            password = pass_entry.get()
            if not username or not password:
                messagebox.showerror("Erro", "Usuário e senha são obrigatórios!", parent=win)
                return
            if username in self.users:
                messagebox.showerror("Erro", self.t("error_user_exists"), parent=win)
                return

            hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
            self.users[username] = hashed.decode("utf-8")
            self.save_users()
            shutil.copy(USERS_FILE, USERS_FILE + ".backup")
            messagebox.showinfo("Sucesso", self.t("success_account"), parent=win)
            win.destroy()

        tk.Button(win, text=self.t("create"), bg=theme["button_bg"], fg=theme["button_fg"],
                  font=("Segoe UI", 11, "bold"), command=create).pack(pady=20)

    def save_users(self):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.users, f, ensure_ascii=False, indent=2)
        shutil.copy(USERS_FILE, USERS_FILE + ".backup")

    # -------------------------------------------------
    # TELA PRINCIPAL
    # -------------------------------------------------
    def show_main_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

        theme = self.get_theme()

        header = tk.Frame(self.root, bg=theme["header_bg"])
        header.pack(fill="x", pady=(0, 10))

        # Estatísticas
        total_games = len(self.games)
        last_game = self.games[-1]["name"] if self.games else self.t("no_game")
        stats_label = tk.Label(header, text=self.t("games_count", count=total_games, last=last_game),
                               font=("Segoe UI", 11), bg=theme["header_bg"], fg=theme["header_text"])
        stats_label.pack(side="left", padx=20, pady=10)

        tk.Label(header, text=f"{self.t('user')} {self.current_user}", font=("Segoe UI", 11),
                 bg=theme["header_bg"], fg=theme["header_text"]).pack(side="left", padx=20, pady=10)

        # Busca
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.filter_games)
        search_entry = tk.Entry(header, textvariable=self.search_var, width=30, font=("Segoe UI", 10),
                                bg=theme["entry_bg"], fg=theme["text"])
        search_entry.insert(0, self.t("search"))
        search_entry.pack(side="left", padx=20, pady=8)

        # Botões
        lang_map = {"pt": "PT", "en": "EN", "es": "ES"}
        tk.Button(header, text=self.t("language", lang=lang_map[self.language]),
                  command=self.cycle_language, bg="#6B7280", fg="#FFFFFF", font=("Segoe UI", 10)).pack(side="right", padx=10, pady=8)
        tk.Button(header, text=self.t("theme", mode=self.t("dark") if self.theme == "light" else self.t("light")),
                  command=self.toggle_theme, bg="#6B7280", fg="#FFFFFF", font=("Segoe UI", 10)).pack(side="right", padx=10, pady=8)
        tk.Button(header, text=self.t("logout"), command=self.logout,
                  bg="#EF4444", fg="#FFFFFF", font=("Segoe UI", 10)).pack(side="right", padx=10, pady=8)
        tk.Button(header, text=self.t("add_game"), command=self.add_game,
                  bg=theme["button_bg"], fg=theme["button_fg"], font=("Segoe UI", 10, "bold")).pack(side="right", padx=20, pady=8)

        self.canvas = tk.Canvas(self.root, bg=theme["bg"])
        self.canvas.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        scrollbar.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.grid_frame = tk.Frame(self.canvas, bg=theme["bg"])
        self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        self.grid_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)

        self.refresh_grid()

    def filter_games(self, *args):
        query = self.search_var.get().lower()
        if query and query != self.t("search").lower():
            self.games = [g for g in self.all_games if query in g["name"].lower()]
        else:
            self.games = self.all_games[:]
        self.refresh_grid()

    def on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    # -------------------------------------------------
    # GRID COM PROTEÇÃO
    # -------------------------------------------------
    def refresh_grid(self):
        if not hasattr(self, 'grid_frame') or not self.grid_frame.winfo_exists():
            return  # Proteção: se grid_frame não existe, sai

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
    # ADICIONAR / EDITAR COM PRÉ-VISUALIZAÇÃO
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
                idx = self.games.index(game)
                self.games[idx] = new_game
            else:
                self.games.append(new_game)
            self.save_library()
            self.all_games = self.load_library()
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
        path = filedialog.askopenfilename(filetypes=[("Arquivos", filetype)])
        if path:
            entry.delete(0, tk.END)
            entry.insert(0, path)
            if name_entry and ".exe" in filetype:
                name = os.path.splitext(os.path.basename(path))[0]
                name_entry.delete(0, tk.END)
                name_entry.insert(0, name)

    # -------------------------------------------------
    # REMOVER / JOGAR
    # -------------------------------------------------
    def remove_game(self, game):
        if messagebox.askyesno("Remover", self.t("remove_confirm", name=game["name"])):
            self.games.remove(game)
            self.all_games = [g for g in self.all_games if g != game]
            self.save_library()
            self.filter_games()

    def launch_game(self, game):
        try:
            subprocess.Popen([game["exe_path"]])
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível iniciar o jogo:\n{e}")

    # -------------------------------------------------
    # DADOS
    # -------------------------------------------------
    def load_users(self):
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

if __name__ == "__main__":
    root = tk.Tk()
    app = GameLauncher(root)
    root.mainloop()
