class Persona:
    #Clase base que representa una persona.
    #Sirve como clase padre para Postulante.

    def __init__(self, cedula, nombre):
        self.cedula = cedula
        self.nombre = nombre

    def __str__(self):
        #Define cómo se verá el objeto si hacemos un 'print(persona)
        return f"{self.nombre} ({self.cedula})"
