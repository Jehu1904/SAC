import datetime #from datetime import datetime
import traceback
import os

class Logger:
    def __init__(self):
        self.ruta = "data/log_sistema.txt"

        # Crear carpeta data si no existe
        os.makedirs("data", exist_ok=True)

    def registrar(self, mensaje):
        #Registra un mensaje normal en el log.
        try:
            fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(self.ruta, "a", encoding="utf-8") as f:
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
