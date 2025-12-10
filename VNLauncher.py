import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import os
import subprocess
from PIL import Image, ImageTk
import bcrypt

# -------------------------------------------------
# PALETA DE CORES (AZUL MODERNO E ELEGANTE)
# -------------------------------------------------
PRIMARY   = "#1E3A8A"  # Azul escuro
SECONDARY = "#3B82F6"  # Azul principal
ACCENT    = "#60A5FA"  # Azul claro
LIGHT     = "#E0F2FE"  # Fundo claro
TEXT      = "#FFFFFF"  # Texto branco
DARK_TEXT = "#1F2937"  # Texto escuro

# Arquivos
LIBRARY_FILE = "game_library.json"
USERS_FILE   = "users.json"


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

        self.users = self.load_users()
        self.show_splash_screen()

    # -----------------------------------------------------------------
    # SPLASH SCREEN (3 segundos)
    # -----------------------------------------------------------------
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
        self.splash.configure(bg=PRIMARY)
        self.splash.resizable(False, False)
        self.splash.overrideredirect(True)

        tk.Label(self.splash, text="Biblioteca de Jogos", font=("Segoe UI", 24, "bold"),
                 fg=TEXT, bg=PRIMARY).pack(pady=(70, 10))
        tk.Label(self.splash, text="Visual Novels & Ren'Py", font=("Segoe UI", 11),
                 fg=ACCENT, bg=PRIMARY).pack(pady=(0, 30))

        self.loading_lbl = tk.Label(self.splash, text="Carregando", font=("Segoe UI", 14),
                                    fg=TEXT, bg=PRIMARY)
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

    # -----------------------------------------------------------------
    # TELA DE LOGIN (GRADIENTE CORRIGIDO – PREENCHE TUDO)
    # -----------------------------------------------------------------
    def show_login_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

        self.login_canvas = tk.Canvas(self.root, highlightthickness=0)
        self.login_canvas.pack(fill="both", expand=True)

        self.create_gradient()
        self.root.bind("<Configure>", self.on_resize_safe)

        self.login_frame = tk.Frame(
            self.login_canvas,
            bg=LIGHT,
            padx=45,
            pady=45,
            relief="raised",
            bd=4
        )
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(self.login_frame, text="BEM-VINDO", font=("Segoe UI", 22, "bold"),
                 bg=LIGHT, fg=PRIMARY).pack(pady=(0, 25))

        tk.Label(self.login_frame, text="Usuário:", font=("Segoe UI", 11), bg=LIGHT, fg=DARK_TEXT).pack(anchor="w", pady=(10, 2))
        self.username_entry = tk.Entry(self.login_frame, font=("Segoe UI", 11), width=32, relief="solid", bd=1)
        self.username_entry.pack(pady=4)

        tk.Label(self.login_frame, text="Senha:", font=("Segoe UI", 11), bg=LIGHT, fg=DARK_TEXT).pack(anchor="w", pady=(15, 2))
        self.password_entry = tk.Entry(self.login_frame, show="*", font=("Segoe UI", 11), width=32, relief="solid", bd=1)
        self.password_entry.pack(pady=4)

        tk.Button(self.login_frame, text="Entrar", width=24, bg=SECONDARY, fg=TEXT,
                  font=("Segoe UI", 11, "bold"), command=self.login, relief="flat", cursor="hand2").pack(pady=(30, 10))
        tk.Button(self.login_frame, text="Criar Conta", width=24, bg=ACCENT, fg=TEXT,
                  font=("Segoe UI", 10), command=self.show_create_account, relief="flat", cursor="hand2").pack(pady=5)

    def create_gradient(self):
        width = self.login_canvas.winfo_width()
        height = self.login_canvas.winfo_height()
        if width <= 1 or height <= 1:
            return
        self.login_canvas.delete("gradient")
        for i in range(height):
            ratio = i / height
            r = int(int(PRIMARY[1:3], 16) * (1 - ratio) + int(LIGHT[1:3], 16) * ratio)
            g = int(int(PRIMARY[3:5], 16) * (1 - ratio) + int(LIGHT[3:5], 16) * ratio)
            b = int(int(PRIMARY[5:7], 16) * (1 - ratio) + int(LIGHT[5:7], 16) * ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.login_canvas.create_line(0, i, width, i, fill=color, tags="gradient")

    def on_resize_safe(self, event):
        if (hasattr(self, 'login_canvas') and
            self.login_canvas.winfo_exists() and
            event.widget == self.root):
            self.create_gradient()

    # -----------------------------------------------------------------
    # LOGIN (REMOVE BINDING ANTES DE MUDAR DE TELA)
    # -----------------------------------------------------------------
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if username in self.users:
            stored = self.users[username].encode("utf-8")
            if bcrypt.checkpw(password.encode("utf-8"), stored):
                self.current_user = username
                self.root.unbind("<Configure>")  # CORREÇÃO CRÍTICA
                self.show_main_screen()
                return
            else:
                messagebox.showerror("Erro", "Senha incorreta.")
        else:
            messagebox.showerror("Erro", "Usuário não encontrado.")

    # -----------------------------------------------------------------
    # CRIAR CONTA
    # -----------------------------------------------------------------
    def show_create_account(self):
        win = tk.Toplevel(self.root)
        win.title("Criar Conta")
        win.geometry("340x260")
        win.transient(self.root)
        win.grab_set()
        win.configure(bg=LIGHT)

        tk.Label(win, text="Nova Conta", font=("Segoe UI", 18, "bold"), bg=LIGHT, fg=PRIMARY).pack(pady=25)

        tk.Label(win, text="Usuário:", bg=LIGHT, fg=DARK_TEXT).pack(pady=(10, 2))
        user_e = tk.Entry(win, width=30)
        user_e.pack(pady=4)

        tk.Label(win, text="Senha:", bg=LIGHT, fg=DARK_TEXT).pack(pady=(15, 2))
        pass_e = tk.Entry(win, show="*", width=30)
        pass_e.pack(pady=4)

        tk.Button(win, text="Criar Conta", bg=SECONDARY, fg=TEXT,
                  command=lambda: self.create_account(win, user_e.get().strip(), pass_e.get())).pack(pady=25)

    def create_account(self, win, username, password):
        if not username or not password:
            messagebox.showerror("Erro", "Preencha usuário e senha.", parent=win)
            return
        if username in self.users:
            messagebox.showerror("Erro", "Usuário já existe.", parent=win)
            return
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        self.users[username] = hashed.decode("utf-8")
        self.save_users()
        messagebox.showinfo("Sucesso", "Conta criada com sucesso!", parent=win)
        win.destroy()

    # -----------------------------------------------------------------
    # TELA PRINCIPAL (GRID COM CAPAS CORRIGIDAS)
    # -----------------------------------------------------------------
    def show_main_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

        header = tk.Frame(self.root, bg=PRIMARY)
        header.pack(fill="x", pady=(0, 10))

        tk.Label(header, text=f"Usuário: {self.current_user}", font=("Segoe UI", 11),
                 bg=PRIMARY, fg=TEXT).pack(side="left", padx=20, pady=10)

        tk.Button(header, text="+ Adicionar Jogo", command=self.add_game,
                  bg=SECONDARY, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(side="right", padx=20, pady=8)

        self.canvas = tk.Canvas(self.root, bg=LIGHT)
        self.canvas.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        scrollbar.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.grid_frame = tk.Frame(self.canvas, bg=LIGHT)
        self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        self.grid_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)

        self.games = self.load_library()
        self.refresh_grid()

    def on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def refresh_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        cols = 4
        for idx, game in enumerate(self.games):
            row = idx // cols
            col = idx % cols

            frame = tk.Frame(self.grid_frame, bg="white", relief="solid", bd=1)
            frame.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")

            cover_path = game.get("cover_path", "")
            photo = None
            if cover_path and os.path.exists(cover_path):
                try:
                    img = Image.open(cover_path)
                    img = img.resize((190, 107), Image.Resampling.LANCZOS)  # 16:9 exato
                    photo = ImageTk.PhotoImage(img)
                except Exception as e:
                    print(f"Erro na capa {cover_path}: {e}")
                    photo = self.get_placeholder()
            else:
                photo = self.get_placeholder()

            lbl_img = tk.Label(frame, image=photo, bg="white")
            lbl_img.image = photo  # Mantém referência para não ser deletada
            lbl_img.pack(pady=(12, 6))

            tk.Label(frame, text=game["name"], font=("Segoe UI", 11, "bold"),
                     bg="white", wraplength=190, justify="center").pack(pady=(0, 10))

            btns = tk.Frame(frame, bg="white")
            btns.pack(pady=5)
            tk.Button(btns, text="JOGAR", width=9, bg=SECONDARY, fg=TEXT,
                      command=lambda g=game: self.launch_game(g)).pack(side="left", padx=3)
            tk.Button(btns, text="EDITAR", width=9, bg="#f59e0b", fg=TEXT,
                      command=lambda g=game: self.edit_game(g)).pack(side="left", padx=3)
            tk.Button(btns, text="REMOVER", width=9, bg="#ef4444", fg=TEXT,
                      command=lambda g=game: self.remove_game(g)).pack(side="left", padx=3)

        for i in range(cols):
            self.grid_frame.grid_columnconfigure(i, weight=1)

    def get_placeholder(self):
        img = Image.new('RGB', (190, 107), color=(230, 230, 230))
        return ImageTk.PhotoImage(img)

    # -----------------------------------------------------------------
    # ADICIONAR / EDITAR
    # -----------------------------------------------------------------
    def add_game(self):
        self.open_edit_window(None)

    def edit_game(self, game):
        self.open_edit_window(game)

    def open_edit_window(self, game=None):
        win = tk.Toplevel(self.root)
        win.title("Adicionar Jogo" if game is None else "Editar Jogo")
        win.geometry("520x460")
        win.transient(self.root)
        win.grab_set()
        win.configure(bg=LIGHT)

        is_edit = game is not None
        name_var = tk.StringVar(value=game["name"] if is_edit else "")
        exe_var = tk.StringVar(value=game["exe_path"] if is_edit else "")
        cover_var = tk.StringVar(value=game.get("cover_path", "") if is_edit else "")

        tk.Label(win, text="Nome do Jogo:", font=("Segoe UI", 11), bg=LIGHT, fg=DARK_TEXT).pack(pady=(25, 5), anchor="w", padx=35)
        name_e = tk.Entry(win, textvariable=name_var, width=52)
        name_e.pack(pady=4, padx=35, fill="x")

        tk.Label(win, text="Caminho do EXE:", font=("Segoe UI", 11), bg=LIGHT, fg=DARK_TEXT).pack(pady=(20, 5), anchor="w", padx=35)
        exe_e = tk.Entry(win, textvariable=exe_var, width=52)
        exe_e.pack(pady=4, padx=35, fill="x")
        tk.Button(win, text="Procurar EXE", bg=SECONDARY, fg=TEXT,
                  command=lambda: self.select_file(exe_e, name_e, "*.exe")).pack(pady=6)

        tk.Label(win, text="Capa (16:9):", font=("Segoe UI", 11), bg=LIGHT, fg=DARK_TEXT).pack(pady=(20, 5), anchor="w", padx=35)
        cover_e = tk.Entry(win, textvariable=cover_var, width=52)
        cover_e.pack(pady=4, padx=35, fill="x")
        tk.Button(win, text="Procurar Imagem", bg=ACCENT, fg=TEXT,
                  command=lambda: self.select_file(cover_e, None, "*.jpg *.png *.jpeg")).pack(pady=6)

        def save():
            name = name_var.get().strip()
            exe = exe_var.get().strip()
            cover = cover_var.get().strip()
            if not name or not exe:
                messagebox.showerror("Erro", "Nome e EXE são obrigatórios.", parent=win)
                return
            new_game = {"name": name, "exe_path": exe, "cover_path": cover or ""}
            if is_edit:
                idx = self.games.index(game)
                self.games[idx] = new_game
            else:
                self.games.append(new_game)
            self.save_library()
            self.refresh_grid()
            win.destroy()

        tk.Button(win, text="Salvar Jogo", width=24, bg=SECONDARY, fg=TEXT,
                  font=("Segoe UI", 11, "bold"), command=save).pack(pady=35)

    def select_file(self, entry, name_entry, filetype):
        path = filedialog.askopenfilename(parent=entry.winfo_toplevel(),
                                          filetypes=[("Arquivos", filetype)])
        if path:
            entry.delete(0, tk.END)
            entry.insert(0, path)
            if name_entry and ".exe" in filetype:
                name = os.path.splitext(os.path.basename(path))[0]
                name_entry.delete(0, tk.END)
                name_entry.insert(0, name)

    # -----------------------------------------------------------------
    # REMOVER / JOGAR
    # -----------------------------------------------------------------
    def remove_game(self, game):
        if messagebox.askyesno("Remover", f"Remover '{game['name']}' da biblioteca?"):
            self.games.remove(game)
            self.save_library()
            self.refresh_grid()

    def launch_game(self, game):
        try:
            subprocess.Popen([game["exe_path"]])
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível iniciar o jogo:\n{e}")

    # -----------------------------------------------------------------
    # DADOS
    # -----------------------------------------------------------------
    def load_users(self):
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save_users(self):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.users, f, ensure_ascii=False, indent=2)

    def load_library(self):
        if os.path.exists(LIBRARY_FILE):
            with open(LIBRARY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_library(self):
        with open(LIBRARY_FILE, "w", encoding="utf-8") as f:
            json.dump(self.games, f, ensure_ascii=False, indent=2)


# -------------------------------------------------
# INICIAR
# -------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = GameLauncher(root)
    root.mainloop()
