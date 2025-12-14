class Usuario:
    def __init__(self, cedula, nombre, rol, password):
        self.cedula = cedula
        self.nombre = nombre
        self.rol = rol  # 'admin'
        self.password = password

    def __str__(self):
        return f"{self.nombre} ({self.rol})"
