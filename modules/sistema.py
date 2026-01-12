from modules.gestor_ficheros import GestorFicheros # Para guardar/cargar archivos.
from modules.asignador import AsignadorCupos # Para procesar los cupos.
from modules.modelo import Carrera, Postulante # Para crear nuevos datos.
from modules.registro import Logger # Para guardar el historial de acciones.


class SistemaSAC:
    """
    Clase controladora del sistema.
    Coordina la interacción entre:
    - Gestor de archivos
    - Asignador de cupos
    - Usuario
    """
    def __init__(self):
        self.logger = Logger()
        self.gestor = GestorFicheros()
        self.asignador = AsignadorCupos()
        self.carreras = self.gestor.cargar_carreras()
        self.postulantes = self.gestor.cargar_postulantes()

    #REGISTRAR CARRERA
    def registrar_carrera(self):
        print("\n--- Registro de Carrera ---")
        nombre = input("Nombre de la carrera: ").strip()

        if not nombre:
            print("Nombre vacío.")
            return
        # any() Devuelve True si encuentra al menos un elemento que cumpla la condición.
        if any(c.nombre.lower() == nombre.lower() for c in self.carreras):
            print("Ya existe una carrera con ese nombre.")
            return

        try:
            cupos = int(input("Número de cupos: ").strip())
            nota_minima = float(input("Nota mínima de postulación: ").strip())

            if cupos < 0 or not (0 <= nota_minima <= 1000):
                print("Datos fuera de rango.")
                return
        except ValueError:
            print("Datos inválidos.")
            return

        nueva = Carrera(nombre, cupos, nota_minima)
        self.carreras.append(nueva)
        self.gestor.guardar_carreras(self.carreras)
        self.logger.registrar(f"Carrera registrada: {nombre} | Cupos: {cupos} | Nota mínima: {nota_minima}")
        print(f"Carrera '{nombre}' registrada correctamente.")

    #ACTUALIZAR CARRERA
    def actualizar_carrera(self):
        print("\n--- Actualizar carrera existente ---")

        if not self.carreras:
            print("No hay carreras registradas.")
            return

        for c in self.carreras:
            print(f"- {c.nombre} | Cupos: {c.cupos_totales} | Nota mínima: {c.nota_minima}")

        nombre = input("Nombre exacto de la carrera: ").strip()
        carrera = next((c for c in self.carreras if c.nombre.lower() == nombre.lower()), None)

        if not carrera:
            print("Carrera no encontrada.")
            return

        nuevos_cupos = input(f"Nuevos cupos ({carrera.cupos_totales}): ").strip()
        if nuevos_cupos.isdigit():
            carrera.cupos_totales = int(nuevos_cupos)

        nueva_nota = input(f"Nueva nota mínima ({carrera.nota_minima}): ").strip()
        if nueva_nota:
            try:
                nota = float(nueva_nota)
                if 0 <= nota <= 1000:
                    carrera.nota_minima = nota
            except ValueError:
                pass

        self.gestor.guardar_carreras(self.carreras)
        self.logger.registrar(f"Carrera actualizada: {carrera.nombre}")
        print("Carrera actualizada correctamente.")

    #REGISTRAR POSTULANTE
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
        # next(): Busca el primer elemento que coincida con la carrera buscada.
        carrera = next((c for c in self.carreras if c.nombre.lower() == carrera_elegida.lower()), None)
        if not carrera:
            print("Carrera no encontrada.")
            return

        try:
            nota = float(input("Nota final (0 - 1000): ").strip())
            if not 0 <= nota <= 1000:
                print("Nota fuera de rango.")
                return
        except ValueError:
            print("Nota inválida.")
            return

        genero = input("Género (M/F): ").strip().upper()
        if genero not in ["M", "F"]:
            genero = "NO ESPECIFICA"

        pueblo = input("Pueblo / Nacionalidad (montubio, afro, indigena, ninguno): ").strip().lower()
        if pueblo not in ["montubio", "afro", "indigena"]:
            pueblo = "ninguno"

        discapacidad = input("¿Tiene discapacidad? (S/N): ").strip().upper() == "S"
        prioridad_socio = input("Prioridad socioeconómica? (S/N): ").strip().upper() == "S"

        nuevo = Postulante(
            cedula, nombre, nota, carrera.nombre,
            pueblo, genero, discapacidad, prioridad_socio
        )

        self.postulantes.append(nuevo)
        # .guardar_postulantes(): Escribe la lista actualizada en el archivo JSON.
        self.gestor.guardar_postulantes(self.postulantes)
        # .registrar(): Escribe la acción en el log_sistema.txt.
        self.logger.registrar(f"Postulante registrado: {nombre} ({cedula})")
        print("Postulante registrado correctamente.")

    #ELIMINAR POSTULANTE
    def eliminar_postulante(self):
        print("\n--- Eliminar postulante ---")
        cedula = input("Cédula del postulante a eliminar: ").strip()

        postulante = next((p for p in self.postulantes if p.cedula == cedula), None)
        if not postulante:
            print("Postulante no encontrado.")
            return

        self.postulantes.remove(postulante)
        self.gestor.guardar_postulantes(self.postulantes)
        self.logger.registrar(f"Postulante eliminado: {postulante.nombre} ({cedula})")
        print(f"Postulante '{postulante.nombre}' eliminado correctamente.")

    #ASIGNACIÓN
    #Ejecuta todo el proceso SAC.
    def ejecutar_asignacion(self):
        #Llama al asignador para procesar a todos los postulantes.
        print("\n--- Ejecutando asignación de cupos ---")
        # resultados: Guarda la lista de diccionarios con los estados actualizados.
        resultados = self.asignador.asignar_cupos(self.postulantes, self.carreras)
        self.gestor.guardar_resultados(resultados)
        print("Asignación completada.")

    #MOSTRAR CARRERAS
    def mostrar_carreras(self):
        print("\n--- CARRERAS DISPONIBLES ---")
        for c in self.carreras:
            print(f"- {c.nombre} | Cupos: {c.cupos_totales} | Nota mínima: {c.nota_minima}")

    #CONSULTA POSTULANTE
    def menu_postulante(self):
        print("\n--- CONSULTA DE RESULTADOS ---")
        cedula = input("Ingrese su cédula: ").strip()

        resultados = self.gestor.cargar_resultados()
        r = next((x for x in resultados if x.get("cedula") == cedula), None)

        if not r:
            print("No se encontraron resultados.")
            return

        print(f"\nNombre: {r['nombre']}")
        print(f"Carrera: {r['carrera_elegida']}")
        print(f"Estado: {r['estado']}")

    #MENÚ POSTULACIÓN
    def iniciar(self):
        while True:
            print("\n--- SISTEMA DE POSTULACIÓN ---")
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
                break
            else:
                print("Opción inválida.")

    # VER RESULTADOS (ADMIN)
    def ver_resultados(self):
        print("\n--- Resultados de Asignación ---")
        resultados = self.gestor.cargar_resultados()
        for r in resultados:
            print(
                f"{r['nombre']} -> {r['carrera_elegida']} | "
                f"Nota: {r['nota']} | Nota final: {r.get('nota_total', r['nota'])} "
                f"({r['estado']})"
            )
