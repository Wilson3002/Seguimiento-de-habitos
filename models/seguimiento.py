from calendar import Calendar
from datetime import date, timedelta
import math

from time_utils import local_today


class Seguimiento:
    def __init__(self, database):
        self.database = database

    @staticmethod
    def normalize_day(day=None):
        if day is None:
            return local_today()
        if isinstance(day, date):
            return day
        try:
            return date.fromisoformat(str(day))
        except (TypeError, ValueError) as exc:
            raise ValueError("La fecha seleccionada no es válida.") from exc

    @staticmethod
    def _date_rows(db, user_id, day, include_archived=True):
        return db.execute("""SELECT h.id, h.userId, h.created_at, h.deleted_at,
                COALESCE(l.name_snapshot, h.name) AS name,
                COALESCE(l.target_snapshot, h.target) AS target,
                COALESCE(l.goal_type_snapshot, h.goalType) AS goalType,
                COALESCE(l.unit_snapshot, h.custom_unit) AS custom_unit,
                l.value, l.id AS log_id, l.date AS log_date
            FROM Habits h LEFT JOIN HabitLogs l ON l.habitId = h.id AND l.date = ?
            WHERE h.userId = ? AND h.created_at <= ?
              AND (h.deleted_at IS NULL OR h.deleted_at >= ?)
              AND (? OR h.deleted_at IS NULL)
            ORDER BY h.id""", (day.isoformat(), user_id, day.isoformat(), day.isoformat(), int(include_archived))).fetchall()

    def list_today(self, user_id, day=None):
        selected = self.normalize_day(day)
        with self.database.connect() as db:
            return self._date_rows(db, user_id, selected, include_archived=False)

    def list_for_date(self, user_id, day=None):
        selected = self.normalize_day(day)
        with self.database.connect() as db:
            return self._date_rows(db, user_id, selected)

    def record(self, user_id, habit, value, day=None):
        selected = self.normalize_day(day)
        value = self._valid_value(value)
        if selected > local_today():
            raise ValueError("No se puede registrar progreso en una fecha futura.")
        with self.database.connect() as db:
            owned = db.execute("SELECT * FROM Habits WHERE id=? AND userId=?", (habit["id"], user_id)).fetchone()
            self._validate_owned_date(owned, selected)
            db.execute("""INSERT INTO HabitLogs(habitId,date,value,target_snapshot,goal_type_snapshot,name_snapshot,unit_snapshot)
                VALUES(?,?,?,?,?,?,?) ON CONFLICT(habitId,date) DO UPDATE SET value=HabitLogs.value + excluded.value""",
                (owned["id"], selected.isoformat(), value, owned["target"], owned["goalType"], owned["name"], owned["custom_unit"]))

    def correct(self, user_id, habit, value, day=None):
        selected = self.normalize_day(day)
        value = self._valid_value(value)
        if selected > local_today():
            raise ValueError("No se puede registrar progreso en una fecha futura.")
        with self.database.connect() as db:
            owned = db.execute("SELECT * FROM Habits WHERE id=? AND userId=?", (habit["id"], user_id)).fetchone()
            self._validate_owned_date(owned, selected)
            db.execute("""INSERT INTO HabitLogs(habitId,date,value,target_snapshot,goal_type_snapshot,name_snapshot,unit_snapshot)
                VALUES(?,?,?,?,?,?,?) ON CONFLICT(habitId,date) DO UPDATE SET value=excluded.value""",
                (owned["id"], selected.isoformat(), value, owned["target"], owned["goalType"], owned["name"], owned["custom_unit"]))

    @staticmethod
    def _valid_value(value):
        try:
            result = float(value)
        except (ValueError, TypeError) as exc:
            raise ValueError("El progreso debe ser un número válido igual o mayor que cero.") from exc
        if not math.isfinite(result) or result < 0:
            raise ValueError("El progreso debe ser un número válido igual o mayor que cero.")
        return result

    @staticmethod
    def _validate_owned_date(owned, day):
        if not owned:
            raise ValueError("No se encontró el hábito.")
        if day.isoformat() < owned["created_at"] or (owned["deleted_at"] and day.isoformat() > owned["deleted_at"]):
            raise ValueError("El hábito no estaba activo en la fecha seleccionada.")

    def daily_summary(self, user_id, day=None):
        selected = self.normalize_day(day)
        with self.database.connect() as db:
            rows = self._date_rows(db, user_id, selected)
        habits = []
        completed = partial = unfulfilled = 0
        for row in rows:
            value = row["value"] or 0
            target = row["target"]
            if row["log_id"] is None:
                state = "Pendiente" if selected == local_today() else "Sin registro"
            elif value >= target:
                state = "Completado"
                completed += 1
            elif value > 0:
                state = "Parcial"
                partial += 1
            else:
                state = "Pendiente"
                unfulfilled += 1
            habits.append({**dict(row), "display_value": value, "remaining": max(0, target - value),
                           "percent": min(100, round(value * 100 / target)) if target else 0, "state": state})
        total = len(habits)
        unfulfilled += total - completed - partial - unfulfilled
        return {"habits": habits, "total": total, "completed": completed, "partial": partial,
                "unfulfilled": unfulfilled, "percent": round(completed * 100 / total) if total else 0,
                "date": selected}

    def history(self, user_id):
        with self.database.connect() as db:
            return db.execute("""SELECT l.*, h.userId FROM HabitLogs l JOIN Habits h ON h.id=l.habitId
                WHERE h.userId=? ORDER BY l.date DESC, l.id DESC""", (user_id,)).fetchall()

    def streaks(self, habit_id, target=None, today=None):
        today = self.normalize_day(today)
        with self.database.connect() as db:
            rows = db.execute("SELECT date,value,target_snapshot FROM HabitLogs WHERE habitId=? ORDER BY date", (habit_id,)).fetchall()
        by_day = {date.fromisoformat(row["date"]): row for row in rows}
        completed = {date.fromisoformat(r["date"]) for r in rows if r["value"] >= r["target_snapshot"]}
        best = run = 0
        previous = None
        for day in sorted(completed):
            run = run + 1 if previous and day == previous + timedelta(days=1) else 1
            best = max(best, run)
            previous = day
        current = 0
        cursor = today
        today_log = by_day.get(cursor)
        if today_log and today_log["value"] < today_log["target_snapshot"]:
            return 0, best, len(completed)
        if cursor not in completed:
            cursor -= timedelta(days=1)
        while cursor in completed:
            current += 1
            cursor -= timedelta(days=1)
        return current, best, len(completed)

    def weekly(self, user_id, today=None):
        today = self.normalize_day(today)
        start = today - timedelta(days=6)
        with self.database.connect() as db:
            rows = db.execute("""SELECT l.date, COUNT(*) total,
                SUM(CASE WHEN l.value >= l.target_snapshot THEN 1 ELSE 0 END) done
                FROM HabitLogs l JOIN Habits h ON h.id=l.habitId
                WHERE h.userId=? AND l.date BETWEEN ? AND ? GROUP BY l.date""",
                (user_id, start.isoformat(), today.isoformat())).fetchall()
        by_date = {r["date"]: r for r in rows}
        return [(start + timedelta(days=i), by_date.get((start + timedelta(days=i)).isoformat())) for i in range(7)]

    def weekly_stats(self, user_id, today=None):
        days = self.weekly(user_id, today)
        results = []
        with self.database.connect() as db:
            for day, row in days:
                total = db.execute("""SELECT COUNT(*) FROM Habits WHERE userId=? AND created_at<=?
                    AND (deleted_at IS NULL OR deleted_at>=?)""", (user_id, day.isoformat(), day.isoformat())).fetchone()[0]
                completed = row["done"] if row else 0
                results.append({"date": day, "completed": completed, "total": total,
                                "percent": completed * 100 / total if total else 0,
                                "has_logs": row is not None})
        return results

    def month_calendar(self, user_id, year, month, today=None):
        today = self.normalize_day(today)
        first = date(year, month, 1)
        last = date(year + (month == 12), month % 12 + 1, 1) - timedelta(days=1)
        with self.database.connect() as db:
            habits = db.execute("SELECT id, created_at, deleted_at FROM Habits WHERE userId=?", (user_id,)).fetchall()
            logs = db.execute("""SELECT l.date,l.habitId,l.value,l.target_snapshot FROM HabitLogs l
                JOIN Habits h ON h.id=l.habitId WHERE h.userId=? AND l.date BETWEEN ? AND ?""",
                (user_id, first.isoformat(), last.isoformat())).fetchall()
        active_by_id = {habit["id"]: (date.fromisoformat(habit["created_at"]),
                                       date.fromisoformat(habit["deleted_at"]) if habit["deleted_at"] else None)
                        for habit in habits}
        logs_by_date = {}
        for log in logs:
            logs_by_date.setdefault(log["date"], []).append(log)
        days = []
        tracked_days = completed_total = habit_days = full_days = 0
        best_day = None
        for day in (first + timedelta(days=i) for i in range((last - first).days + 1)):
            future = day > today
            active_count = sum(created <= day and (deleted is None or deleted >= day)
                               for created, deleted in active_by_id.values()) if not future else 0
            day_logs = logs_by_date.get(day.isoformat(), [])
            done = sum(log["value"] >= log["target_snapshot"] for log in day_logs)
            partial = sum(0 < log["value"] < log["target_snapshot"] for log in day_logs)
            percent = round(done * 100 / active_count) if active_count else 0
            if future:
                indicator = "future"
            elif not day_logs:
                indicator = "none"
            elif active_count and done == active_count:
                indicator = "complete"
            elif done:
                indicator = "partial"
            else:
                indicator = "empty"
            days.append({"date": day, "active_count": active_count, "logs_count": len(day_logs),
                         "completed": done, "partial": partial, "percent": percent,
                         "indicator": indicator, "is_today": day == today})
            if not future:
                habit_days += active_count
                completed_total += done
                if day_logs:
                    tracked_days += 1
                if active_count and done == active_count:
                    full_days += 1
                if active_count and day_logs and (best_day is None or (percent, done) > (best_day["percent"], best_day["completed"])):
                    best_day = {"date": day, "percent": percent, "completed": done}
        weeks = Calendar(firstweekday=0).monthdatescalendar(year, month)
        return {"days": days, "weeks": weeks, "last": last,
                "stats": {"tracked_days": tracked_days, "completed_habits": completed_total,
                          "percent": round(completed_total * 100 / habit_days) if habit_days else 0,
                          "best_day": best_day, "full_days": full_days}}
