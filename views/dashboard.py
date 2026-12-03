from datetime import date
import customtkinter as ctk
from tkinter import messagebox

from time_utils import local_today

BG = "#0B1220"
SIDEBAR = "#111C2F"
PANEL = "#172338"
PANEL_ALT = "#1D2D45"
TEXT = "#F1F5F9"
MUTED = "#A3B2C7"
BLUE = "#4F8CFF"
GREEN = "#34D399"
ORANGE = "#FBBF24"
RED = "#FCA5A5"
TYPES = {"MINUTES": "Minutos", "HOURS": "Horas", "GLASSES": "Vasos", "PAGES": "Páginas", "TIMES": "Veces", "CUSTOM": "Personalizada"}
DEFAULTS = [
    ("Hacer ejercicio", "MINUTES", 30, ""), ("Cepillarse los dientes", "TIMES", 2, ""),
    ("Estudiar", "MINUTES", 60, ""), ("Beber suficiente agua", "GLASSES", 8, ""),
    ("Leer un libro", "PAGES", 10, ""), ("Dormir temprano", "HOURS", 8, ""),
    ("Comer saludable", "TIMES", 3, ""), ("Meditar", "MINUTES", 15, ""),
]
ICONS = {"MINUTES": "◷", "HOURS": "◴", "GLASSES": "◉", "PAGES": "▤", "TIMES": "↻", "CUSTOM": "✦"}


def unit_for(habit):
    return habit["custom_unit"] if habit["goalType"] == "CUSTOM" else TYPES.get(habit["goalType"], habit["goalType"].lower())


def label(parent, text, **kwargs):
    kwargs.setdefault("text_color", TEXT)
    return ctk.CTkLabel(parent, text=text, **kwargs)


class HabitDialog(ctk.CTkToplevel):
    def __init__(self, master, on_save, habit=None):
        super().__init__(master)
        self.title("Editar hábito" if habit else "Nuevo hábito")
        self.geometry("470x570")
        self.minsize(430, 540)
        self.configure(fg_color=BG)
        self.transient(master)
        self.grab_set()
        self.on_save = on_save
        panel = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=20)
        panel.pack(fill="both", expand=True, padx=18, pady=18)
        label(panel, "Editar hábito" if habit else "Crear hábito", font=ctk.CTkFont(size=25, weight="bold")).pack(anchor="w", padx=24, pady=(24, 4))
        label(panel, "Define una meta diaria sencilla de medir.", text_color=MUTED).pack(anchor="w", padx=24, pady=(0, 16))
        self.name = self.field(panel, "Nombre del hábito", "Ej. Hacer ejercicio")
        label(panel, "Tipo de objetivo", text_color=MUTED).pack(anchor="w", padx=24, pady=(9, 4))
        self.goal_type = ctk.CTkOptionMenu(panel, values=list(TYPES), height=40, fg_color=PANEL_ALT, button_color=BLUE,
                                           command=self.update_unit)
        self.goal_type.pack(fill="x", padx=24)
        self.target = self.field(panel, "Cantidad objetivo", "Ej. 30")
        self.unit_frame = ctk.CTkFrame(panel, fg_color="transparent")
        label(self.unit_frame, "Unidad personalizada", text_color=MUTED).pack(anchor="w", pady=(9, 4))
        self.unit = ctk.CTkEntry(self.unit_frame, height=40, placeholder_text="Ej. kilómetros", fg_color=PANEL_ALT, border_color="#3B4E69")
        self.unit.pack(fill="x")
        self.unit_frame.pack(fill="x", padx=24)
        self.error = label(panel, "", text_color=RED, wraplength=390, justify="left")
        self.error.pack(anchor="w", padx=24, pady=(9, 0))
        buttons = ctk.CTkFrame(panel, fg_color="transparent")
        buttons.pack(fill="x", padx=24, pady=(16, 22))
        ctk.CTkButton(buttons, text="Cancelar", height=42, fg_color="transparent", border_width=1,
                      border_color="#52647E", hover_color=PANEL_ALT, command=self.destroy).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ctk.CTkButton(buttons, text="Guardar", height=42, command=self.submit).pack(side="left", expand=True, fill="x", padx=(6, 0))
        if habit:
            self.habit_id = habit["id"]
            self.name.insert(0, habit["name"])
            self.goal_type.set(habit["goalType"])
            self.target.insert(0, f"{habit['target']:g}")
            self.unit.insert(0, habit["custom_unit"])
        else:
            self.habit_id = None
        self.update_unit(self.goal_type.get())

    @staticmethod
    def field(parent, title, placeholder):
        label(parent, title, text_color=MUTED).pack(anchor="w", padx=24, pady=(9, 4))
        entry = ctk.CTkEntry(parent, height=40, placeholder_text=placeholder, fg_color=PANEL_ALT, border_color="#3B4E69")
        entry.pack(fill="x", padx=24)
        return entry

    def update_unit(self, choice):
        if choice == "CUSTOM":
            self.unit_frame.pack(fill="x", padx=24, before=self.error)
        else:
            self.unit_frame.pack_forget()
            self.unit.delete(0, "end")

    def submit(self):
        try:
            target = float(self.target.get())
            if not target > 0 or target == float("inf"):
                raise ValueError
            saved = self.on_save(self.habit_id, self.name.get(), self.goal_type.get(), target, self.unit.get())
            if saved:
                self.destroy()
        except ValueError:
            self.error.configure(text="Ingresa un nombre y una cantidad numérica mayor que cero.")


class ProgressDialog(ctk.CTkToplevel):
    def __init__(self, master, habit, on_add, on_correct):
        super().__init__(master)
        self.title("Progreso del día")
        self.geometry("480x450")
        self.configure(fg_color=BG)
        self.transient(master)
        self.grab_set()
        self.habit, self.on_add, self.on_correct = habit, on_add, on_correct
        current = habit["value"] or 0
        panel = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=20)
        panel.pack(fill="both", expand=True, padx=18, pady=18)
        label(panel, habit["name"], font=ctk.CTkFont(size=23, weight="bold")).pack(anchor="w", padx=24, pady=(24, 4))
        label(panel, f"Meta diaria: {habit['target']:g} {unit_for(habit)}", text_color=MUTED).pack(anchor="w", padx=24)
        self.current_label = label(panel, f"Acumulado: {current:g} {unit_for(habit)}", font=ctk.CTkFont(size=17, weight="bold"), text_color=GREEN)
        self.current_label.pack(anchor="w", padx=24, pady=(18, 2))
        self.remaining_label = label(panel, "", text_color=MUTED)
        self.remaining_label.pack(anchor="w", padx=24)
        self.progress_bar = ctk.CTkProgressBar(panel, height=12, progress_color=GREEN)
        self.progress_bar.pack(fill="x", padx=24, pady=14)
        self.refresh_meter(current)
        self.mode = ctk.CTkSegmentedButton(panel, values=["Agregar progreso", "Corregir acumulado"], command=self.set_mode)
        self.mode.pack(fill="x", padx=24, pady=(4, 10))
        self.mode.set("Agregar progreso")
        self.value = ctk.CTkEntry(panel, height=42, placeholder_text="Cantidad que quieres agregar")
        self.value.pack(fill="x", padx=24, pady=4)
        self.error = label(panel, "", text_color=RED)
        self.error.pack(anchor="w", padx=24, pady=4)
        ctk.CTkButton(panel, text="Guardar", height=42, command=self.submit).pack(fill="x", padx=24, pady=(8, 22))

    def refresh_meter(self, value):
        target = self.habit["target"]
        pct = min(100, value / target * 100)
        remaining = max(0, target - value)
        self.current_label.configure(text=f"Acumulado: {value:g} {unit_for(self.habit)}  ·  {pct:.0f}%")
        self.remaining_label.configure(text=f"Restante: {remaining:g} {unit_for(self.habit)}")
        self.progress_bar.set(min(1, value / target))
        self.progress_bar.configure(progress_color=GREEN if value >= target else BLUE)

    def set_mode(self, mode):
        self.value.delete(0, "end")
        if mode == "Agregar progreso":
            self.value.configure(placeholder_text="Cantidad que quieres agregar")
        else:
            self.value.configure(placeholder_text="Nuevo valor acumulado")
            self.value.insert(0, f"{(self.habit['value'] or 0):g}")

    def submit(self):
        try:
            value = float(self.value.get())
            if value < 0 or value == float("inf") or value != value:
                raise ValueError
            if self.mode.get() == "Agregar progreso":
                self.on_add(value)
            else:
                self.on_correct(value)
            self.destroy()
        except ValueError as exc:
            self.error.configure(text=str(exc) or "Ingresa una cantidad válida igual o mayor que cero.")


class DashboardView(ctk.CTkFrame):
    NAV = [("Inicio", "home"), ("Mis hábitos", "habits"), ("Estadísticas", "stats"), ("Historial", "history")]

    def __init__(self, master, user, habits, tracking, on_logout):
        super().__init__(master, fg_color=BG)
        self.user, self.habits, self.tracking, self.on_logout = user, habits, tracking, on_logout
        self.page = "home"
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=SIDEBAR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        label(self.sidebar, "HabitTrack", font=ctk.CTkFont(size=24, weight="bold"), text_color=BLUE).pack(anchor="w", padx=22, pady=(28, 2))
        label(self.sidebar, "TU RUTINA, CON INTENCIÓN", font=ctk.CTkFont(size=10, weight="bold"), text_color="#71839D").pack(anchor="w", padx=23, pady=(0, 28))
        self.nav_buttons = {}
        for title, key in self.NAV:
            button = ctk.CTkButton(self.sidebar, text=f"   {title}", anchor="w", height=43, corner_radius=10,
                                   fg_color="transparent", hover_color="#253650", text_color=MUTED,
                                   command=lambda selected=key: self.navigate(selected))
            button.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[key] = button
        ctk.CTkFrame(self.sidebar, fg_color="transparent").pack(fill="both", expand=True)
        label(self.sidebar, f"Sesión de {user['username']}", text_color=MUTED, wraplength=175).pack(anchor="w", padx=20, pady=(0, 8))
        ctk.CTkButton(self.sidebar, text="Cerrar sesión", anchor="w", fg_color="#24344D", hover_color="#344966",
                      command=self.on_logout).pack(fill="x", padx=12, pady=(0, 20))
        self.content = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew", padx=(0, 14), pady=10)
        self.navigate("home")

    def navigate(self, page):
        self.page = page
        for key, button in self.nav_buttons.items():
            button.configure(fg_color="#243B5A" if key == page else "transparent",
                             text_color=TEXT if key == page else MUTED)
        self.render()

    def render(self):
        for child in self.content.winfo_children():
            child.destroy()
        habits_today = self.tracking.list_today(self.user["id"])
        if self.page == "home":
            self.render_home(habits_today)
        elif self.page == "habits":
            self.render_habits(habits_today)
        elif self.page == "stats":
            self.render_stats(habits_today)
        else:
            self.render_history()

    def header(self, title, subtitle):
        top = ctk.CTkFrame(self.content, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(12, 17))
        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left")
        label(left, title, font=ctk.CTkFont(size=27, weight="bold")).pack(anchor="w")
        label(left, subtitle, text_color=MUTED).pack(anchor="w", pady=(2, 0))
        ctk.CTkLabel(top, text=local_today().strftime("%A, %d %B %Y"), text_color=MUTED).pack(side="right", padx=6)

    def summary_cards(self, habits):
        count = len(habits)
        done = sum(h["value"] is not None and h["value"] >= h["target"] for h in habits)
        percent = round(done * 100 / count) if count else 0
        current_streaks = [self.tracking.streaks(h["id"], h["target"])[0] for h in habits]
        max_streak = max(current_streaks, default=0)
        stats = [("◉", "Hábitos", count, "en tu rutina", BLUE), ("✓", "Completados", done, "meta alcanzada", GREEN),
                 ("◷", "Pendientes", count-done, "por completar", ORANGE), ("％", "Cumplimiento", f"{percent}%", "del día", "#A78BFA"),
                 ("🔥", "Racha actual", f"{max_streak} días", "mejor racha activa", "#FB923C")]
        container = ctk.CTkFrame(self.content, fg_color="transparent")
        container.pack(fill="x", padx=8, pady=(0, 15))
        for col in range(5):
            container.grid_columnconfigure(col, weight=1, uniform="summary")
        for index, (icon, title, value, caption, color) in enumerate(stats):
            card = ctk.CTkFrame(container, fg_color=PANEL, corner_radius=16)
            card.grid(row=0, column=index, sticky="ew", padx=4)
            label(card, f"{icon}  {title}", text_color=MUTED, font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=13, pady=(14, 4))
            label(card, str(value), text_color=color, font=ctk.CTkFont(size=24, weight="bold")).pack(anchor="w", padx=13)
            label(card, caption, text_color="#8191A9", font=ctk.CTkFont(size=10)).pack(anchor="w", padx=13, pady=(0, 14))

    def render_home(self, habits):
        self.header(f"Buen día, {self.user['username']}", "Un pequeño avance de hoy suma a tu constancia.")
        self.summary_cards(habits)
        self.section_heading("Tu día", "Progreso acumulado de tus hábitos")
        self.render_habit_cards(habits[:4], compact=True)
        if len(habits) > 4:
            ctk.CTkButton(self.content, text="Ver todos mis hábitos", command=lambda: self.navigate("habits")).pack(anchor="e", padx=15, pady=(0, 12))
        self.draw_weekly()

    def render_habits(self, habits):
        self.header("Mis hábitos", "Registra avances y mantén el ritmo.")
        actions = ctk.CTkFrame(self.content, fg_color="transparent")
        actions.pack(fill="x", padx=12, pady=(0, 12))
        ctk.CTkButton(actions, text="＋  Crear hábito", height=40, command=self.new_habit).pack(side="right", padx=4)
        ctk.CTkButton(actions, text="Elegir sugeridos", height=40, fg_color=PANEL_ALT, hover_color="#30445F",
                      command=self.suggest_defaults).pack(side="right", padx=4)
        self.render_habit_cards(habits)

    def section_heading(self, title, subtitle=""):
        wrap = ctk.CTkFrame(self.content, fg_color="transparent")
        wrap.pack(fill="x", padx=12, pady=(8, 6))
        label(wrap, title, font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")
        if subtitle:
            label(wrap, subtitle, text_color=MUTED).pack(side="left", padx=10, pady=(5, 0))
        if self.page == "home":
            ctk.CTkButton(wrap, text="＋", width=38, command=self.new_habit).pack(side="right")

    def render_habit_cards(self, habits, compact=False):
        if not habits:
            card = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=16)
            card.pack(fill="x", padx=12, pady=8)
            label(card, "Aún no hay hábitos", font=ctk.CTkFont(size=19, weight="bold")).pack(pady=(25, 5))
            label(card, "Crea uno o selecciona hábitos sugeridos para comenzar tu seguimiento.", text_color=MUTED).pack(pady=(0, 15))
            ctk.CTkButton(card, text="Elegir hábitos sugeridos", command=self.suggest_defaults).pack(pady=(0, 22))
            return
        for habit in habits:
            self.habit_card(habit, compact)

    def habit_card(self, habit, compact=False):
        value = habit["value"] or 0
        target = habit["target"]
        pct = min(100, value / target * 100)
        completed = value >= target
        current, best, days = self.tracking.streaks(habit["id"], target)
        card = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=16)
        card.pack(fill="x", padx=12, pady=6)
        line = ctk.CTkFrame(card, fg_color="transparent")
        line.pack(fill="x", padx=16, pady=(13, 3))
        icon = ICONS.get(habit["goalType"], "✦")
        label(line, f"{icon}   {habit['name']}", font=ctk.CTkFont(size=17, weight="bold")).pack(side="left")
        state = "Completado" if completed else "Pendiente"
        ctk.CTkLabel(line, text=f"●  {state}", text_color=GREEN if completed else ORANGE).pack(side="right")
        label(card, f"Objetivo  {target:g} {unit_for(habit)}     ·     Acumulado  {value:g} {unit_for(habit)}     ·     Restante  {max(0, target-value):g}     ·     {pct:.0f}%",
              text_color=MUTED).pack(anchor="w", padx=18, pady=(4, 7))
        bar = ctk.CTkProgressBar(card, height=11, progress_color=GREEN if completed else BLUE, fg_color="#2A3B54")
        bar.pack(fill="x", padx=18, pady=(0, 8))
        bar.set(min(1, value / target))
        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.pack(fill="x", padx=12, pady=(0, 11))
        ctk.CTkButton(footer, text="＋  Agregar progreso", height=33,
                      command=lambda h=habit: self.edit_progress(h)).pack(side="left", padx=4)
        streak = ctk.CTkButton(footer, text=f"🔥 {current} actual  ·  mejor {best}  ·  {days} días", height=33,
                               fg_color="#2A2630", hover_color="#413142", text_color="#FDBA74",
                               command=lambda: self.show_streak(habit))
        streak.pack(side="left", padx=4)
        if not compact:
            ctk.CTkButton(footer, text="Editar", width=72, height=33, fg_color=PANEL_ALT, hover_color="#30445F",
                          command=lambda h=habit: self.edit_habit(h)).pack(side="right", padx=4)
            ctk.CTkButton(footer, text="Eliminar", width=82, height=33, fg_color="#452A35", hover_color="#653442",
                          text_color="#FCA5A5", command=lambda h=habit: self.delete_habit(h)).pack(side="right", padx=4)

    def render_stats(self, habits):
        self.header("Estadísticas", "Una mirada real a tu constancia de los últimos siete días.")
        self.summary_cards(habits)
        weekly = self.tracking.weekly_stats(self.user["id"])
        recorded = [day for day in weekly if day["has_logs"]]
        if not recorded:
            card = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=16)
            card.pack(fill="x", padx=12, pady=12)
            label(card, "Todavía no hay estadísticas", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(25, 5))
            label(card, "Registra el progreso de tus hábitos para ver aquí tu evolución semanal.", text_color=MUTED).pack(pady=(0, 25))
            return
        average = sum(day["percent"] for day in recorded) / len(recorded)
        best_day = max(recorded, key=lambda d: (d["percent"], d["completed"]))
        best_streak = max((self.tracking.streaks(h["id"], h["target"])[1] for h in habits), default=0)
        self.metric_row([("Promedio de días registrados", f"{average:.0f}%"),
                         ("Mejor día", best_day["date"].strftime("%A")), ("Mejor racha", f"{best_streak} días")])
        self.draw_weekly(weekly)

    def metric_row(self, metrics):
        row = ctk.CTkFrame(self.content, fg_color="transparent")
        row.pack(fill="x", padx=8, pady=8)
        for i, (title, value) in enumerate(metrics):
            row.grid_columnconfigure(i, weight=1)
            card = ctk.CTkFrame(row, fg_color=PANEL, corner_radius=15)
            card.grid(row=0, column=i, sticky="ew", padx=4)
            label(card, title, text_color=MUTED).pack(anchor="w", padx=16, pady=(14, 2))
            label(card, str(value), font=ctk.CTkFont(size=21, weight="bold"), text_color=BLUE).pack(anchor="w", padx=16, pady=(0, 14))

    def draw_weekly(self, weekly=None):
        weekly = weekly if weekly is not None else self.tracking.weekly_stats(self.user["id"])
        card = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=16)
        card.pack(fill="x", padx=12, pady=(12, 20))
        label(card, "Progreso semanal", font=ctk.CTkFont(size=19, weight="bold")).pack(anchor="w", padx=18, pady=(15, 0))
        label(card, "Hábitos completados y porcentaje diario", text_color=MUTED).pack(anchor="w", padx=18, pady=(2, 3))
        if not any(day["has_logs"] for day in weekly):
            label(card, "Sin registros todavía. Empieza a registrar tus hábitos para llenar la gráfica.", text_color=MUTED).pack(pady=32)
            return
        canvas = ctk.CTkCanvas(card, height=205, bg=PANEL, highlightthickness=0)
        canvas.pack(fill="x", padx=12, pady=(8, 14))
        canvas.update_idletasks()
        width = max(canvas.winfo_width(), 520)
        slot = width / 7
        bar_width = min(34, slot * .48)
        max_count = max((day["total"] for day in weekly), default=0) or 1
        for i, day in enumerate(weekly):
            x = slot * i + slot / 2
            pct = day["percent"]
            height = 92 * pct / 100 if day["has_logs"] else 2
            base = 132
            canvas.create_line(x-slot*.34, base, x+slot*.34, base, fill="#34445B")
            canvas.create_rectangle(x-bar_width/2, base-height, x+bar_width/2, base,
                                    fill=BLUE if day["has_logs"] else "#334155", outline="", width=0)
            canvas.create_text(x, base-height-13, text=f"{day['completed']}/{max_count}  ·  {pct:.0f}%" if day["has_logs"] else "—",
                               fill=TEXT if day["has_logs"] else MUTED, font=("Segoe UI", 9))
            canvas.create_text(x, 151, text=day["date"].strftime("%a"), fill=MUTED, font=("Segoe UI", 10))
            canvas.create_text(x, 169, text=day["date"].strftime("%d/%m"), fill="#8191A9", font=("Segoe UI", 9))

    def render_history(self):
        self.header("Historial", "Consulta los avances guardados de tus hábitos.")
        rows = self.tracking.history(self.user["id"])
        if not rows:
            card = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=16)
            card.pack(fill="x", padx=12, pady=12)
            label(card, "Aún no hay registros", text_color=MUTED).pack(pady=30)
            return
        table = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=15)
        table.pack(fill="x", padx=12, pady=8)
        headers = ("Fecha", "Hábito", "Objetivo", "Acumulado", "Progreso", "Estado")
        widths = [95, 190, 130, 125, 90, 105]
        for col, (title, width) in enumerate(zip(headers, widths)):
            table.grid_columnconfigure(col, minsize=width, weight=1)
            label(table, title, text_color=MUTED, font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=col, padx=8, pady=12, sticky="w")
        for index, row in enumerate(rows, 1):
            target, value = row["target_snapshot"], row["value"]
            pct = value / target * 100 if target else 0
            values = (row["date"], row["name_snapshot"], f"{target:g} {row['unit_snapshot'] or row['goal_type_snapshot'].lower()}",
                      f"{value:g}", f"{pct:.0f}%", "Completado" if pct >= 100 else "Pendiente")
            for col, val in enumerate(values):
                color = GREEN if col == 5 and pct >= 100 else ORANGE if col == 5 else TEXT
                label(table, val, text_color=color).grid(row=index, column=col, padx=8, pady=8, sticky="w")

    def show_streak(self, habit):
        current, best, days = self.tracking.streaks(habit["id"], habit["target"])
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Racha · {habit['name']}")
        dialog.geometry("420x330")
        dialog.configure(fg_color=BG)
        dialog.transient(self)
        card = ctk.CTkFrame(dialog, fg_color=PANEL, corner_radius=20)
        card.pack(fill="both", expand=True, padx=18, pady=18)
        label(card, "🔥", font=ctk.CTkFont(size=38)).pack(pady=(22, 0))
        label(card, f"{current} días consecutivos", font=ctk.CTkFont(size=23, weight="bold"), text_color="#FDBA74").pack(pady=5)
        label(card, "Racha actual", text_color=MUTED).pack()
        bar = ctk.CTkProgressBar(card, height=12, progress_color="#FB923C")
        bar.pack(fill="x", padx=30, pady=16)
        bar.set(min(1, current / best) if best else 0)
        label(card, f"Mejor racha: {best} días   ·   Días completados: {days}", text_color=MUTED).pack(pady=(0, 16))
        label(card, "La racha cuenta días con la meta alcanzada.", text_color="#8191A9").pack()

    def new_habit(self):
        HabitDialog(self, lambda hid, name, typ, target, unit: self.save_habit(hid, name, typ, target, unit))

    def edit_habit(self, habit):
        HabitDialog(self, lambda hid, name, typ, target, unit: self.save_habit(hid, name, typ, target, unit), habit)

    def save_habit(self, habit_id, name, typ, target, unit):
        try:
            self.habits.save(self.user["id"], name, typ, target, unit, habit_id)
            self.render()
            return True
        except ValueError as exc:
            messagebox.showerror("No se pudo guardar", str(exc), parent=self)
            return False

    def delete_habit(self, habit):
        if messagebox.askyesno("Eliminar hábito", f"¿Eliminar «{habit['name']}» y sus registros?", parent=self):
            self.habits.delete(self.user["id"], habit["id"])
            self.render()

    def edit_progress(self, habit):
        ProgressDialog(self, habit, lambda value: self.add_progress(habit, value),
                       lambda value: self.correct_progress(habit, value))

    def add_progress(self, habit, value):
        try:
            self.tracking.record(self.user["id"], habit, value)
            self.render()
        except ValueError as exc:
            messagebox.showerror("Progreso no guardado", str(exc), parent=self)
            raise

    def correct_progress(self, habit, value):
        try:
            self.tracking.correct(self.user["id"], habit, value)
            self.render()
        except ValueError as exc:
            messagebox.showerror("Progreso no corregido", str(exc), parent=self)
            raise

    def suggest_defaults(self):
        win = ctk.CTkToplevel(self)
        win.title("Hábitos sugeridos")
        win.geometry("500x700")
        win.minsize(460, 680)
        win.configure(fg_color=BG)
        win.transient(self)
        win.grab_set()
        panel = ctk.CTkFrame(win, fg_color=PANEL, corner_radius=20)
        panel.pack(fill="both", expand=True, padx=16, pady=16)
        label(panel, "Hábitos sugeridos", font=ctk.CTkFont(size=23, weight="bold")).pack(anchor="w", padx=22, pady=(22, 3))
        label(panel, "Elige uno o varios para agregarlos a tu rutina.", text_color=MUTED).pack(anchor="w", padx=22, pady=(0, 12))
        checks = []
        for name, typ, target, unit in DEFAULTS:
            row = ctk.CTkFrame(panel, fg_color=PANEL_ALT, corner_radius=11)
            row.pack(fill="x", padx=18, pady=4)
            var = ctk.BooleanVar(value=False)
            ctk.CTkCheckBox(row, text=f"{ICONS[typ]}   {name}   ·   {target:g} {unit or TYPES[typ].lower()}",
                            variable=var, text_color=TEXT, hover_color=BLUE).pack(anchor="w", padx=12, pady=11)
            checks.append((var, (name, typ, target, unit)))
        error = label(panel, "", text_color=RED)
        error.pack(anchor="w", padx=22, pady=(4, 0))
        buttons = ctk.CTkFrame(panel, fg_color="transparent")
        buttons.pack(fill="x", padx=18, pady=(8, 18))
        ctk.CTkButton(buttons, text="Cancelar", fg_color="transparent", border_width=1, border_color="#52647E",
                      hover_color=PANEL_ALT, command=win.destroy).pack(side="left", expand=True, fill="x", padx=4)
        def add_selected():
            selected = [item for var, item in checks if var.get()]
            if not selected:
                error.configure(text="Selecciona al menos un hábito.")
                return
            added, skipped = self.habits.add_defaults(self.user["id"], selected)
            win.destroy()
            self.render()
            message = f"Se agregaron {added} hábito(s)."
            if skipped:
                message += f" Se omitieron {skipped} que ya existían."
            messagebox.showinfo("Hábitos actualizados", message, parent=self)
        ctk.CTkButton(buttons, text="Agregar seleccionados", command=add_selected).pack(side="left", expand=True, fill="x", padx=4)
