import customtkinter as ctk
from database.conexion import Database
from models.usuario import Usuario, hash_password
from models.habito import Habito
from models.seguimiento import Seguimiento
from controllers.login_controller import LoginController
from controllers.habito_controller import HabitoController
from controllers.seguimiento_controller import SeguimientoController
from views.login import LoginView
from views.dashboard import DashboardView


class HabitTrackApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("HabitTrack · Seguimiento de hábitos")
        self.geometry("1280x850")
        self.minsize(1000, 680)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.configure(fg_color="#0B1220")
        self.database = Database()
        self.database.seed_default_user("admin", hash_password("habittrack"))
        self.login_controller = LoginController(Usuario(self.database))
        self.habit_controller = HabitoController(Habito(self.database))
        self.tracking_controller = SeguimientoController(Seguimiento(self.database))
        self.show_login()

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear()
        self.login_view = LoginView(self, self.login, self.register)
        self.login_view.pack(fill="both", expand=True)

    def login(self, username, password):
        user = self.login_controller.login(username, password)
        self.show_dashboard(user)

    def register(self, username, password, confirmation):
        return self.login_controller.register(username, password, confirmation)

    def show_dashboard(self, user):
        self.clear()
        self.dashboard = DashboardView(self, user, self.habit_controller, self.tracking_controller, self.show_login)
        self.dashboard.pack(fill="both", expand=True)


if __name__ == "__main__":
    HabitTrackApp().mainloop()
