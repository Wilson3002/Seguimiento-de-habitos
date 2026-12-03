class LoginController:
    def __init__(self, users):
        self.users = users

    def login(self, username, password):
        if not username.strip() or not password:
            raise ValueError("Completa el usuario y la contraseña.")
        user = self.users.authenticate(username, password)
        if not user:
            raise ValueError("Usuario o contraseña incorrectos.")
        return user

    def register(self, username, password, confirmation):
        if not username.strip() or not password or not confirmation:
            raise ValueError("Completa todos los campos.")
        if password != confirmation:
            raise ValueError("Las contraseñas no coinciden.")
        return self.users.register(username, password)
