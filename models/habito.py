import math

from time_utils import local_today


class Habito:
    TYPES = {"MINUTES": "minutos", "HOURS": "horas", "GLASSES": "vasos", "PAGES": "páginas", "TIMES": "veces", "CUSTOM": "personalizada"}

    def __init__(self, database):
        self.database = database

    def list_for_user(self, user_id, include_archived=False):
        with self.database.connect() as db:
            if include_archived:
                return db.execute("SELECT * FROM Habits WHERE userId = ? ORDER BY id", (user_id,)).fetchall()
            return db.execute("SELECT * FROM Habits WHERE userId = ? AND deleted_at IS NULL ORDER BY id", (user_id,)).fetchall()

    def save(self, user_id, name, goal_type, target, custom_unit="", habit_id=None):
        name = name.strip()
        if not name or goal_type not in self.TYPES or not math.isfinite(target) or target <= 0:
            raise ValueError("Ingresa un nombre y un objetivo mayor que cero.")
        if goal_type == "CUSTOM" and not custom_unit.strip():
            raise ValueError("Indica la unidad personalizada.")
        with self.database.connect() as db:
            duplicate = db.execute("SELECT id FROM Habits WHERE userId = ? AND name = ? COLLATE NOCASE AND id != ?",
                                   (user_id, name, habit_id or -1)).fetchone()
            if duplicate:
                raise ValueError("Ya existe un hábito con ese nombre.")
            if habit_id:
                result = db.execute("UPDATE Habits SET name=?, goalType=?, target=?, custom_unit=? WHERE id=? AND userId=?",
                                    (name, goal_type, target, custom_unit.strip(), habit_id, user_id))
                if not result.rowcount:
                    raise ValueError("No se encontró el hábito.")
            else:
                db.execute("INSERT INTO Habits(userId,name,goalType,target,custom_unit,created_at) VALUES(?,?,?,?,?,?)",
                           (user_id, name, goal_type, target, custom_unit.strip(), local_today().isoformat()))

    def delete(self, user_id, habit_id):
        with self.database.connect() as db:
            db.execute("UPDATE Habits SET deleted_at=? WHERE id=? AND userId=? AND deleted_at IS NULL",
                       (local_today().isoformat(), habit_id, user_id))

    def add_defaults(self, user_id, choices):
        added = 0
        skipped = 0
        for name, goal_type, target, unit in choices:
            try:
                self.save(user_id, name, goal_type, target, unit)
            except ValueError:
                skipped += 1
            else:
                added += 1
        return added, skipped
