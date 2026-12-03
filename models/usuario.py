import hashlib
import hmac
import os
import sqlite3


ITERATIONS = 310_000


def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password, stored):
    try:
        algorithm, iterations, salt_hex, digest_hex = stored.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations))
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


class Usuario:
    def __init__(self, database):
        self.database = database

    def authenticate(self, username, password):
        with self.database.connect() as db:
            row = db.execute("""SELECT u.id, u.username, u.password, COALESCE(p.theme, 'light') AS theme
                FROM Users u LEFT JOIN UserPreferences p ON p.userId = u.id WHERE u.username = ?""",
                             (username.strip(),)).fetchone()
        if row and verify_password(password, row["password"]):
            return {"id": row["id"], "username": row["username"], "theme": row["theme"]}
        return None

    def register(self, username, password):
        username = username.strip()
        if not username or not password:
            raise ValueError("Completa el nombre de usuario y la contraseña.")
        if len(username) > 40:
            raise ValueError("El nombre de usuario no puede superar 40 caracteres.")
        try:
            with self.database.connect() as db:
                cursor = db.execute("INSERT INTO Users(username, password) VALUES(?, ?)",
                                    (username, hash_password(password)))
                db.execute("INSERT INTO UserPreferences(userId, theme) VALUES(?, 'light')", (cursor.lastrowid,))
                return {"id": cursor.lastrowid, "username": username, "theme": "light"}
        except sqlite3.IntegrityError as exc:
            raise ValueError("El nombre de usuario ya existe.") from exc

    def get_theme(self, user_id):
        with self.database.connect() as db:
            row = db.execute("SELECT theme FROM UserPreferences WHERE userId = ?", (user_id,)).fetchone()
        return row["theme"] if row else "light"

    def set_theme(self, user_id, theme):
        if theme not in {"light", "dark"}:
            raise ValueError("Selecciona un tema válido.")
        with self.database.connect() as db:
            db.execute("""INSERT INTO UserPreferences(userId, theme) VALUES(?, ?)
                ON CONFLICT(userId) DO UPDATE SET theme = excluded.theme""", (user_id, theme))
