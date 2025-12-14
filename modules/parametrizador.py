import json
import os

class Parametrizador:
    def __init__(self, ruta_parametros="data/parametros.json"):
        self.ruta = ruta_parametros
        self.parametros = self._cargar()

    def _cargar(self):
        if os.path.exists(self.ruta):
            with open(self.ruta, "r", encoding="utf-8") as f:
                return json.load(f)
        return {
            "nivelacion_global": 30,
            "primer_periodo_global": 70
        }

    def guardar(self):
        with open(self.ruta, "w", encoding="utf-8") as f:
            json.dump(self.parametros, f, indent=2, ensure_ascii=False)

    def configurar_porcentajes(self, nivelacion, primer_periodo):
        if nivelacion + primer_periodo != 100:
            raise ValueError("Los porcentajes deben sumar 100.")
        self.parametros["nivelacion_global"] = nivelacion
        self.parametros["primer_periodo_global"] = primer_periodo
        self.guardar()
        print("Parámetros globales actualizados correctamente.")

    def obtener_porcentajes(self):
        return (
            self.parametros["nivelacion_global"],
            self.parametros["primer_periodo_global"]
        )
