class SeguimientoController:
    def __init__(self, tracking):
        self.tracking = tracking

    def __getattr__(self, name):
        return getattr(self.tracking, name)
