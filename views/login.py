import customtkinter as ctk
from tkinter import messagebox

BG = "#0B1220"
CARD = "#172338"
TEXT = "#F1F5F9"
MUTED = "#A3B2C7"
BLUE = "#4F8CFF"


class LoginView(ctk.CTkFrame):
    def __init__(self, master, on_login, on_register):
        super().__init__(master, fg_color=BG)
        self.on_login, self.on_register = on_login, on_register
        self.render_login()

    def render_login(self, username=""):
        for widget in self.winfo_children():
            widget.destroy()
        panel = ctk.CTkFrame(self, width=430, corner_radius=24, fg_color=CARD)
        panel.place(relx=.5, rely=.5, anchor="center")
        ctk.CTkLabel(panel, text="HabitTrack", font=ctk.CTkFont(size=34, weight="bold"), text_color=BLUE).pack(padx=52, pady=(38, 4))
        ctk.CTkLabel(panel, text="Construye constancia, un día a la vez", text_color=MUTED).pack(pady=(0, 25))
        self.username = ctk.CTkEntry(panel, width=320, height=44, placeholder_text="Nombre de usuario")
        self.username.pack(padx=52, pady=7)
        self.username.insert(0, username)
        self.password = ctk.CTkEntry(panel, width=320, height=44, placeholder_text="Contraseña", show="●")
        self.password.pack(padx=52, pady=7)
        self.error = ctk.CTkLabel(panel, text="", text_color="#FCA5A5", wraplength=320)
        self.error.pack(pady=(5, 0))
        ctk.CTkButton(panel, text="Iniciar sesión", width=320, height=44, command=self.submit).pack(padx=52, pady=(12, 9))
        ctk.CTkLabel(panel, text="¿No tienes una cuenta?", text_color=MUTED).pack(pady=(8, 0))
        ctk.CTkButton(panel, text="Crear cuenta", width=320, height=38, fg_color="transparent", border_width=1,
                      border_color="#52647E", hover_color="#24344D", command=self.render_register).pack(padx=52, pady=(5, 25))
        self.password.bind("<Return>", lambda _event: self.submit())
        self.username.bind("<Return>", lambda _event: self.password.focus())
        self.username.focus()

    def render_register(self):
        for widget in self.winfo_children():
            widget.destroy()
        panel = ctk.CTkFrame(self, width=450, corner_radius=24, fg_color=CARD)
        panel.place(relx=.5, rely=.5, anchor="center")
        ctk.CTkLabel(panel, text="Crear cuenta", font=ctk.CTkFont(size=28, weight="bold"), text_color=TEXT).pack(padx=48, pady=(32, 8))
        ctk.CTkLabel(panel, text="Tus hábitos y estadísticas serán privados", text_color=MUTED).pack(pady=(0, 18))
        self.username = ctk.CTkEntry(panel, width=330, height=44, placeholder_text="Nombre de usuario")
        self.username.pack(padx=48, pady=7)
        self.password = ctk.CTkEntry(panel, width=330, height=44, placeholder_text="Contraseña", show="●")
        self.password.pack(padx=48, pady=7)
        self.confirmation = ctk.CTkEntry(panel, width=330, height=44, placeholder_text="Confirmar contraseña", show="●")
        self.confirmation.pack(padx=48, pady=7)
        self.error = ctk.CTkLabel(panel, text="", text_color="#FCA5A5", wraplength=330)
        self.error.pack(pady=(5, 0))
        ctk.CTkButton(panel, text="Registrarse", width=330, height=44, command=self.submit_registration).pack(padx=48, pady=(12, 6))
        ctk.CTkButton(panel, text="Volver al Login", width=330, height=38, fg_color="transparent", border_width=1,
                      border_color="#52647E", hover_color="#24344D", command=self.render_login).pack(padx=48, pady=(2, 26))

    def submit(self):
        try:
            self.on_login(self.username.get(), self.password.get())
        except ValueError as exc:
            self.error.configure(text=str(exc))

    def submit_registration(self):
        username = self.username.get()
        try:
            self.on_register(username, self.password.get(), self.confirmation.get())
            messagebox.showinfo("Cuenta creada", "Tu cuenta ya está lista. Inicia sesión con tus credenciales.", parent=self)
            self.render_login(username.strip())
        except ValueError as exc:
            self.error.configure(text=str(exc))
