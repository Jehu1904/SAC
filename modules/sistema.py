import re
from modules.gestor_ficheros import GestorFicheros
from modules.asignador import AsignadorCupos
from modules.modelo import Carrera, Postulante
from modules.registro import Logger

class SistemaSAC:
    def __init__(self):
        self.logger = Logger()
        self.gestor = GestorFicheros()
        self.asignador = AsignadorCupos()
        self.carreras = self.gestor.cargar_carreras()
        self.postulantes = self.gestor.cargar_postulantes()

    # ---------------- REGISTRAR CARRERA ----------------
    def registrar_carrera(self):
        print("\n--- Registro de Carrera ---")
        nombre = input("Nombre de la carrera: ").strip()
        if not nombre:
            print("Nombre vacío.")
            return

        if any(c.nombre.lower() == nombre.lower() for c in self.carreras):
            print("Ya existe una carrera con ese nombre.")
            return

        try:
            cupos = int(input("Número de cupos: ").strip())
            if cupos < 0:
                print("Cupos no pueden ser negativos.")
                return
        except ValueError:
            print("Número de cupos inválido.")
            return

        nueva = Carrera(nombre=nombre, cupos_totales=cupos)
        self.carreras.append(nueva)
        self.gestor.guardar_carreras(self.carreras)
        self.logger.registrar(f"Carrera registrada: {nombre} | Cupos: {cupos}")
        print(f"Carrera '{nombre}' registrada con {cupos} cupos.")

    # ---------------- ACTUALIZAR CARRERA ----------------
    def actualizar_carrera(self):
        print("\n--- Actualizar Carrera ---")
        nombre = input("Nombre de la carrera a actualizar: ").strip()
        carrera = next((c for c in self.carreras if c.nombre.lower() == nombre.lower()), None)
        if not carrera:
            print("Carrera no encontrada.")
            return

        try:
            nuevos_cupos = int(input(f"Nuevos cupos para {carrera.nombre}: ").strip())
            if nuevos_cupos < 0:
                print("Cupos no pueden ser negativos.")
                return
        except ValueError:
            print("Número de cupos inválido.")
            return

        carrera.cupos_totales = nuevos_cupos
        self.gestor.guardar_carreras(self.carreras)
        self.logger.registrar(f"Cupos actualizados: {carrera.nombre} -> {nuevos_cupos}")
        print(f"Cupos de '{carrera.nombre}' actualizados a {nuevos_cupos}.")

    # ---------------- REGISTRAR POSTULANTE ----------------
    def registrar_postulante(self):
        print("\n--- Registro de postulante ---")
        cedula = input("Cédula: ").strip()
        nombre = input("Nombre completo: ").strip()
        carrera_elegida = input("Carrera elegida (nombre exacto): ").strip()

        if not cedula or not nombre or not carrera_elegida:
            print("Campos obligatorios vacíos.")
            return

        if any(p.cedula == cedula for p in self.postulantes):
            print("Ya existe un postulante con esa cédula.")
            return

        carrera_obj = next((c for c in self.carreras
                            if c.nombre.lower() == carrera_elegida.lower()), None)
        if not carrera_obj:
            print("Carrera no encontrada.")
            return

        try:
            nota = float(input("Nota final (0 - 1000): ").strip())
            if nota < 0 or nota > 1000:
                print("Nota fuera de rango. Debe estar entre 0 y 1000.")
                return
        except ValueError:
            print("Nota inválida. Debe ser un número.")
            return

        # Nuevos campos SAC
        genero = input("Género (M/F): ").strip().upper()
        if genero not in ["M", "F"]:
            genero = "NO ESPECIFICA"

        pueblo = input("Pueblo / Nacionalidad (montubio, afro, indigena, ninguno): ").strip().lower()
        if pueblo not in ["montubio", "afro", "indigena"]:
            pueblo = "NINGUNO"

        discapacidad = input("¿Tiene discapacidad? (S/N): ").strip().upper()
        discapacidad = True if discapacidad == "S" else False

        socio = input("Prioridad socioeconómica? (S/N): ").strip().upper()
        prioridad_socio = True if socio == "S" else False

        # Crear postulante
        nuevo = Postulante(
            cedula=cedula,
            nombre=nombre,
            nota=nota,
            carrera_elegida=carrera_obj.nombre,
            pueblo_nacionalidad=pueblo,
            genero=genero,
            discapacidad=discapacidad,
            prioridad_socioeconomica=prioridad_socio
        )

        self.postulantes.append(nuevo)
        self.gestor.guardar_postulantes(self.postulantes)

        self.logger.registrar(
            f"Postulante registrado: {nombre} ({cedula}) - {carrera_obj.nombre} | Nota: {nota} | Pueblo: {pueblo} | Género: {genero} | Discapacidad: {discapacidad} | Socioeconómico: {prioridad_socio}"
        )

        print(f"Postulante '{nombre}' registrado correctamente.")

    # ---------------- EJECUTAR ASIGNACIÓN ----------------
    def ejecutar_asignacion(self):
        print("\n--- Ejecutando asignación de cupos ---")
        if not self.carreras or not self.postulantes:
            print("No hay suficientes datos para ejecutar asignación.")
            return

        resultados = self.asignador.asignar_cupos(self.postulantes, self.carreras)
        self.gestor.guardar_resultados(resultados)
        self.logger.registrar(f"Asignación ejecutada: {len(resultados)} postulantes procesados.")
        print("Asignación completada. Revise los resultados.")

    # ---------------- VER RESULTADOS ----------------
    def ver_resultados(self):
        print("\n--- Resultados de Asignación ---")
        resultados = self.gestor.cargar_resultados()
        if not resultados:
            print("No hay resultados disponibles.")
            return

        for r in resultados:
            print(f"{r['nombre']} -> {r['carrera_elegida']} ({r['estado']})")

    # ---------------- MENÚ POSTULANTE ----------------
    def menu_postulante(self):
        print("\n--- CONSULTA DE RESULTADOS (Postulante) ---")
        cedula = input("Ingrese su cédula: ").strip()

        resultados = self.gestor.cargar_resultados()
        encontrado = next((r for r in resultados if r.get("cedula") == cedula), None)

        if not encontrado:
            print("No se encontró ningún resultado con esa cédula.")
        else:
            print(f"\nNombre: {encontrado['nombre']}")
            print(f"Carrera: {encontrado['carrera_elegida']}")
            print(f"Estado: {encontrado['estado']}")

    # ---------------- MENÚ POSTULACIÓN ----------------
    def iniciar(self):
        while True:
            print("\n SISTEMA DE POSTULACIÓN ")
            print("1. Ver carreras disponibles")
            print("2. Registrarse como postulante")
            print("3. Consultar resultados")
            print("4. Regresar al menú principal")

            op = input("Seleccione una opción: ").strip()

            if op == "1":
                self.mostrar_carreras()
            elif op == "2":
                self.registrar_postulante()
            elif op == "3":
                self.menu_postulante()
            elif op == "4":
                print("Regresando al menú principal...")
                break
            else:
                print("Opción inválida.")

    # ---------------- MOSTRAR CARRERAS ----------------
    def mostrar_carreras(self):
        print("\n--- CARRERAS DISPONIBLES ---")
        if not self.carreras:
            print("No hay carreras registradas.")
            return

        for c in self.carreras:
            print(f"- {c.nombre} (Cupos: {c.cupos_totales})")
