import json # Librería para transformar diccionarios en texto .json y viceversa
import re  # Librería de Expresiones Regulares para validar formatos de texto

from modules.modelo import Postulante, Carrera # Importa las clases para convertir JSON en objetos

class GestorFicheros:
    #Clase encargada de la persistencia de datos.
    #Maneja la lectura y escritura de archivos JSON.
    def __init__(self):
        # Variables de instancia que guardan las rutas de los archivos de datos.
        self.ruta_postulantes = "data/postulantes.json"
        self.ruta_carreras = "data/carreras.json"
        self.ruta_resultados = "data/resultados.json"


    #  VALIDACIÓN DE ENTRADAS

    def _validar_nombre(self, nombre):
        #Nombre solo letras, espacios y tildes.
        return bool(re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ ]+$", nombre))

    #   POSTULANTES

    def cargar_postulantes(self):
        #Lee el archivo JSON de postulantes y los convierte en objetos.
        try:
            # open(): Abre el archivo. "r" es modo lectura. encoding="utf-8" permite tildes.
            with open(self.ruta_postulantes, "r", encoding="utf-8") as f:
                data = json.load(f)
        except:
            return []

        lista_valida = []

        for d in data:
            try:
                # .get(): Obtiene valor. Si falta la llave, usa el segundo parámetro (evita errores).
                # .strip(): Elimina espacios en blanco al inicio y al final.
                nombre = d.get("nombre", "").strip()
                nota = float(d.get("nota", 0))
                carrera = d.get("carrera_elegida", "").strip()

                # --- VALIDACIONES ---
                if not self._validar_nombre(nombre):
                    print(f"[ADVERTENCIA] Nombre inválido ignorado: {nombre}")
                    continue

                if not (0 <= nota <= 1000):
                    print(f"[ADVERTENCIA] Nota fuera de rango ignorada: {nota}")
                    continue

                if not carrera:
                    print(f"[ADVERTENCIA] Carrera vacía ignorada.")
                    continue
                # Si pasa todas las validaciones, crea el objeto Postulante
                # Postulante.from_dict(d): Método estático que crea el objeto desde los datos del JSON.
                lista_valida.append(Postulante.from_dict(d))

            except:
                continue  # Si algo falla, simplemente no lo carga

        return lista_valida

    def guardar_postulantes(self, postulantes):
        #Guarda la lista de postulantes procesados en un archivo JSON
        datos = [p.to_dict() for p in postulantes]
        
        # "w" es modo escritura (sobrescribe el archivo).
        with open(self.ruta_postulantes, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)

    #   CARRERAS

    def cargar_carreras(self):
        try:
            with open(self.ruta_carreras, "r", encoding="utf-8") as f:
                data = json.load(f)
        except:
            return []

        carreras_validas = []
        patron_nombre = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$")

        for d in data:
            nombre = d.get("nombre")
            cupos = d.get("cupos_totales")

            # Validación del nombre
            if not isinstance(nombre, str) or not patron_nombre.match(nombre):
                print(f"[ADVERTENCIA] Carrera ignorada por nombre inválido: {nombre}")
                continue

            # Validación del número de cupos
            if not isinstance(cupos, int) or cupos < 0:
                print(f"[ADVERTENCIA] Cupos inválidos para carrera '{nombre}': {cupos}")
                continue

            carreras_validas.append(Carrera.from_dict(d))

        return carreras_validas

    def guardar_carreras(self, carreras):
        with open(self.ruta_carreras, "w", encoding="utf-8") as f:
            json.dump([c.to_dict() for c in carreras], f, indent=2, ensure_ascii=False)

    def guardar_resultados(self, resultados):
        with open(self.ruta_resultados, "w", encoding="utf-8") as f:
            json.dump(resultados, f, indent=2, ensure_ascii=False)

    def cargar_resultados(self):
        try:
            with open(self.ruta_resultados, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
