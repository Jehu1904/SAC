import datetime # Módulo para manejar fechas y horas
import traceback # Módulo para capturar el detalle exacto de un error (en qué línea falló)
import os # Módulo para interactuar con el sistema de archivos (crear carpetas).

class Logger:
    def __init__(self):
        self.ruta = "data/log_sistema.txt"

        # os.makedirs(): Crea la carpeta 'data' si no existe.
        # exist_ok=True: Evita que el programa falle si la carpeta ya estaba creada.
        os.makedirs("data", exist_ok=True)

    def registrar(self, mensaje):
        #Escribe una línea en el archivo de texto con la fecha actual.
        try:
            # .now(): Obtiene fecha y hora actual.
            # .strftime(): Formatea la fecha en un texto legible (Año-Mes-Día Hora:Min:Seg).
            fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(self.ruta, "a", encoding="utf-8") as f:
                #write(): Escribe el texto en el archivo
                f.write(f"[{fecha}] {mensaje}\n")
        except Exception as e:
            print(f"[ERROR] No se pudo escribir en el log: {e}")

    def registrar_error(self, error):
        #Registra errores completos con traceback para depuración.
        try:
            fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            detalle = traceback.format_exc()

            with open(self.ruta, "a", encoding="utf-8") as f:
                f.write(f"\n[{fecha}] ERROR DETECTADO:\n{error}\nDetalle:\n{detalle}\n")
        except:
            print("[ERROR] No se pudo registrar un error en el log.")
