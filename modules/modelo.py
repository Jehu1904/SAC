from modules.persona import Persona # Importa la clase base para usar Herencia
import re

PATRON_NOMBRE = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ ]+$")


def validar_cedula(cedula: str):
    # La cédula debe tener 10 dígitos numéricos
    # .isdigit(): Comprueba que la cadena solo contenga números
    return isinstance(cedula, str) and cedula.isdigit() and len(cedula) == 10


def validar_nombre(nombre: str):
    #Nombre solo con letras, espacios y tildes
    return isinstance(nombre, str) and bool(PATRON_NOMBRE.match(nombre))


def validar_nota(nota):
    #La nota debe ser numérica y estar entre 0 y 1000
    try:
        nota = float(nota)
        return 0 <= nota <= 1000
    except:
        return False


def validar_cupos(cupos):
    #Los cupos deben ser enteros y >= 0
    return isinstance(cupos, int) and cupos >= 0

class Postulante(Persona):
    # Representa a un estudiante que postula a una carrera
    # Hereda atributos de Persona (cedula y nombre)
    def __init__(
        self,
        cedula: str,
        nombre: str,
        nota: float,
        carrera_elegida: str,
        pueblo_nacionalidad: str = "NINGUNO",
        genero: str = "NO ESPECIFICA",
        discapacidad: bool = False,
        prioridad_socioeconomica: bool = False
    ):

        if not validar_cedula(cedula):
            raise ValueError(f"Cédula inválida: {cedula}")

        if not validar_nombre(nombre):
            raise ValueError(f"Nombre inválido: {nombre}")

        if not validar_nota(nota):
            raise ValueError(f"Nota inválida: {nota}")

        if not isinstance(carrera_elegida, str) or carrera_elegida.strip() == "":
            raise ValueError(f"Carrera inválida: {carrera_elegida}")
        
        # super(): llama al constructor de la clase padre
        super().__init__(cedula, nombre)

        #CAMPOS PRINCIPALES
        # Variables de instancia (Atributos del postulante).
        self.nota = float(nota)
        self.carrera_elegida = carrera_elegida
        self.estado = None

        #CAMPOS SAC
        self.pueblo_nacionalidad = pueblo_nacionalidad.lower()#Normalización
        self.genero = genero.upper()# "M", "F", etc.
        self.discapacidad = bool(discapacidad)
        self.prioridad_socioeconomica = bool(prioridad_socioeconomica)

    def to_dict(self):
        #Convierte el objeto Postulante a un diccionario.
        #Esto es necesario para poder guardarlo en JSON.
        return {
            "cedula": self.cedula,
            "nombre": self.nombre,
            "nota": self.nota,
            "nota_total": getattr(self, "nota_total", self.nota),
            "carrera_elegida": self.carrera_elegida,
            "estado": self.estado,
            "pueblo_nacionalidad": self.pueblo_nacionalidad,
            "genero": self.genero,
            "discapacidad": self.discapacidad,
            "prioridad_socioeconomica": self.prioridad_socioeconomica
    }

    @staticmethod
    # @staticmethod significa que se puede llamar sin crear una instancia previa.
    def from_dict(d):
        #Crea un objeto Postulante a partir de un diccionario.
        p = Postulante(
            d["cedula"],
            d["nombre"],
            d["nota"],
            d["carrera_elegida"],
            d.get("pueblo_nacionalidad", "NINGUNO"),
            d.get("genero", "NO ESPECIFICA"),
            d.get("discapacidad", False),
            d.get("prioridad_socioeconomica", False)
        )
        p.estado = d.get("estado")
        return p
    
class Carrera:
    def __init__(self, nombre, cupos_totales, nota_minima):
        self.nombre = nombre
        self.cupos_totales = cupos_totales
        self.nota_minima = float(nota_minima)

    @classmethod
    def from_dict(cls, d):
        return cls(
            d["nombre"],
            d["cupos_totales"],
            d.get("nota_minima", 700)
        )

    def to_dict(self):
        return {
            "nombre": self.nombre,
            "cupos_totales": self.cupos_totales,
            "nota_minima": self.nota_minima
        }
