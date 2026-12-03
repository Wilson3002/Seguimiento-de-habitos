class HabitoController:
    def __init__(self, habits):
        self.habits = habits

    def list(self, user_id):
        return self.habits.list_for_user(user_id)

    def save(self, *args, **kwargs):
        return self.habits.save(*args, **kwargs)

    def delete(self, *args):
        return self.habits.delete(*args)

    def add_defaults(self, *args):
        return self.habits.add_defaults(*args)
