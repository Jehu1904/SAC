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

    # ADMINISTRACIÓN DE CARRERAS Y POSTULANTES
    # LO HACE EL ADMINISTRADOR

    def registrar_carrera(self):
        print("\n--- Registro de nueva carrera ---")

        nombre = input("Nombre (ej. Medicina): ").strip()

        # Validar formato del nombre
        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$", nombre):
            print("Nombre inválido. Solo se permiten letras, espacios y tildes.")
            return

        if not nombre:
            print("Nombre vacío. Operación cancelada.")
            return

        # Validar duplicado
        if any(c.nombre.lower() == nombre.lower() for c in self.carreras):
            print("Ya existe una carrera con ese nombre.")
            return

        # Validar cupos
        try:
            cupos = int(input("Número de cupos: ").strip())
            if cupos <= 0:
                print("El número de cupos debe ser mayor a 0.")
                return
        except ValueError:
            print("Cupos inválidos. Debe ser un número entero.")
            return

        nueva = Carrera(nombre, cupos)
        self.carreras.append(nueva)
        self.gestor.guardar_carreras(self.carreras)

        self.logger.registrar(f"Carrera registrada: {nombre} - cupos: {cupos}")
        print(f"Carrera '{nombre}' registrada correctamente.")

    def actualizar_carrera(self):
        print("\n--- Actualización de carrera ---")

        if not self.carreras:
            print("No hay carreras registradas.")
            return

        # Listado
        for i, c in enumerate(self.carreras, start=1):
            print(f"{i}) {c.nombre} — cupos: {c.cupos_totales}")

        sel = input("\nSeleccione carrera por número o nombre: ").strip()
        if not sel:
            print("Operación cancelada.")
            return

        carrera = None

        # Elegir por número
        if sel.isdigit():
            idx = int(sel) - 1
            if 0 <= idx < len(self.carreras):
                carrera = self.carreras[idx]
        else:
            # Elegir por nombre
            carrera = next((c for c in self.carreras
                            if c.nombre.lower() == sel.lower()), None)

        if not carrera:
            print("Carrera no encontrada.")
            return

        print(f"\nEditando: {carrera.nombre}")

        nuevo_nombre = input(f"Nuevo nombre [{carrera.nombre}]: ").strip()
        nuevo_cupos = input(f"Nuevos cupos [{carrera.cupos_totales}]: ").strip()

        # Validar y aplicar nombre
        if nuevo_nombre:
            if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúÑñ ]+$", nuevo_nombre):
                print("Nombre inválido. No se aplicó el cambio.")
            else:
                carrera.nombre = nuevo_nombre

        # Validar cupos
        if nuevo_cupos:
            try:
                n = int(nuevo_cupos)
                if n <= 0:
                    print("Cupos inválidos. Deben ser mayores a 0.")
                else:
                    carrera.cupos_totales = n
            except ValueError:
                print("Cupos inválidos. No se aplicó el cambio.")

        self.gestor.guardar_carreras(self.carreras)
        self.logger.registrar(f"Carrera actualizada: {carrera.nombre} - cupos: {carrera.cupos_totales}")

        print("Carrera actualizada correctamente.")

    def registrar_postulante(self):
        print("\n--- Registro de postulante ---")

        cedula = input("Cédula: ").strip()
        nombre = input("Nombre completo: ").strip()
        carrera_elegida = input("Carrera elegida (nombre exacto): ").strip()

        if not cedula or not nombre or not carrera_elegida:
            print("Campos obligatorios vacíos.")
            return

        # Validar duplicado
        if any(p.cedula == cedula for p in self.postulantes):
            print("Ya existe un postulante con esa cédula.")
            return

        # Buscar carrera válida
        carrera_obj = next((c for c in self.carreras
                            if c.nombre.lower() == carrera_elegida.lower()), None)

        if not carrera_obj:
            print("Carrera no encontrada.")
            return

        # Validar cupos
        if carrera_obj.cupos_totales <= 0:
            print(f"La carrera '{carrera_obj.nombre}' ya no tiene cupos.")
            return

        # Nota
        try:
            nota = float(input("Nota final (0 - 1000): ").strip())
            if nota < 0 or nota > 1000:
                print("Nota fuera de rango. Debe estar entre 0 y 1000.")
                return
        except ValueError:
            print("Nota inválida. Debe ser un número.")
            return

        if nota < 700:
            print("Nota insuficiente. Mínimo requerido: 700.")
            return

        # Crear postulante
        nuevo = Postulante(cedula, nombre, nota, carrera_obj.nombre)
        self.postulantes.append(nuevo)

        # Guardar
        self.gestor.guardar_postulantes(self.postulantes)

        self.logger.registrar(
            f"Postulante registrado: {nombre} ({cedula}) - {carrera_obj.nombre} | Nota: {nota}"
        )

        print(f"Postulante '{nombre}' registrado correctamente.")

    # ASIGNACIÓN DE CUPOS

    def ejecutar_asignacion(self):
        print("\n--- Ejecutando asignación de cupos ---")

        if not self.carreras or not self.postulantes:
            print("No hay suficientes datos.")
            return

        resultados = self.asignador.asignar_cupos(self.postulantes, self.carreras)
        self.gestor.guardar_resultados(resultados)

        self.logger.registrar(f"Asignación ejecutada: {len(resultados)} postulantes procesados.")
        print("Asignación completada. Revise los resultados.")

    def ver_resultados(self):
        print("\n--- Resultados de Asignación ---")
        resultados = self.gestor.cargar_resultados()

        if not resultados:
            print("No hay resultados disponibles.")
            return

        for r in resultados:
            print(f"{r['nombre']} -> {r['carrera_elegida']} ({r['estado']})")

    # LO QUE HACE EL POSTULANTE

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

    # MENU DEL POSTULANTE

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

    def mostrar_carreras(self):
        print("\n--- CARRERAS DISPONIBLES ---")

        if not self.carreras:
            print("No hay carreras registradas.")
            return

        for c in self.carreras:
            print(f"- {c.nombre} (Cupos: {c.cupos_totales})")
