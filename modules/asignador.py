class AsignadorCupos:
    """
    Clase encargada de la lógica de negocio del sistema SAC.
    Su responsabilidad es:
    - Calcular la nota final (nota + bonus).
    - Ordenar postulantes según criterios de prioridad.
    - Asignar cupos respetando nota mínima, cupos totales y cuotas especiales.
    """

    def __init__(self):
        pass

    def asignar_cupos(self, postulantes, carreras):
        #Método principal del sistema.
        #Ejecuta todo el proceso de asignación de cupos.
        """
        Parámetros:
        - postulantes: lista de objetos Postulante.
        - carreras: lista de objetos Carrera.

        Variables internas importantes:
        - carreras_dict: permite buscar carreras rápidamente por nombre.
        - cupos_ocupados: controla cuántos cupos se han asignado por carrera.
        - ocupados_discapacidad / ocupados_pueblos: controlan las cuotas reservadas.
        """
        resultados = [] # Lista final que se devolverá y se guardará en JSON

        # .nombre: Accede al atributo del objeto Carrera.
        # Permite acceso rápido sin recorrer listas
        carreras_dict = {c.nombre: c for c in carreras}

        # Diccionarios de control de cupos
        cupos_ocupados = {c.nombre: 0 for c in carreras}
        ocupados_discapacidad = {c.nombre: 0 for c in carreras}
        ocupados_pueblos = {c.nombre: 0 for c in carreras}

        # 1. Calcular nota total con bonus
        for p in postulantes:
            bonus = 0  # Acumulador de bonus

            if p.discapacidad:
                bonus += 10
            if p.prioridad_socioeconomica:
                bonus += 10
            # .lower() Convierte a minúsculas para comparar sin errores de escritura.
            if p.pueblo_nacionalidad.lower() in ["montubio", "afro", "indigena"]:
                bonus += 10
            # .upper() Convierte a mayúsculas para estandarizar género.
            if p.genero.upper() == "F":
                bonus += 5

            # Límite de bonus
            if bonus > 25:
                bonus = 25
            # Guarda la nota final con bonus aplicado
            p.nota_total = p.nota + bonus

        # Ordenar postulantes por prioridad SAC
        # sorted() Función de Python que crea una nueva lista ordenada.
        # key=self.prioridad_sac: Indica que el orden lo define el método de prioridades.
        postulantes_ordenados = sorted(postulantes, key=self.prioridad_sac)

        # Asignación de cupos (Simulación SIPU)
        for p in postulantes_ordenados:
            # .get(): busca la carrera en el diccionario
            # Si no existe, devuelve None y evita error
            carrera = carreras_dict.get(p.carrera_elegida)

            if not carrera:
                p.estado = "ERROR - CARRERA NO EXISTE"
                # .append(): Agrega el resultado a la lista final.
                resultados.append(p.to_dict())
                continue

            # getattr(): Obtiene el valor de 'nota_minima'. Si no existe en el objeto, usa 700 por defecto.
            nota_minima = getattr(carrera, "nota_minima", 700)

            # Validación de nota mínima
            if p.nota_total < nota_minima:
                p.estado = f"RECHAZADO - NOTA INSUFICIENTE ({p.nota_total})"
                resultados.append(p.to_dict())
                continue

            nombre_c = carrera.nombre

            limite_disc = int(carrera.cupos_totales * 0.05)
            limite_pueblos = int(carrera.cupos_totales * 0.10)

            asignado = False
              
            # Prioridad por discapacidad
            if p.discapacidad and ocupados_discapacidad[nombre_c] < limite_disc:
                p.estado = "ASIGNADO (CUPO DISCAPACIDAD)"
                ocupados_discapacidad[nombre_c] += 1
                asignado = True
            # Prioridad por pueblo o nacionalidad
            elif p.pueblo_nacionalidad.lower() in ["montubio", "afro", "indigena"] and ocupados_pueblos[nombre_c] < limite_pueblos:
                p.estado = f"ASIGNADO (CUPO PUEBLO: {p.pueblo_nacionalidad.upper()})"
                ocupados_pueblos[nombre_c] += 1
                asignado = True

            elif cupos_ocupados[nombre_c] < carrera.cupos_totales:
                p.estado = "ASIGNADO"
                asignado = True

            if asignado:
                cupos_ocupados[nombre_c] += 1
            else:
                p.estado = "NO ASIGNADO - SIN CUPOS DISPONIBLES"
            # .append(): agrega el resultado a la lista final
            resultados.append(p.to_dict())

        return resultados

    def prioridad_sac(self, p):
        # Define el orden de prioridad de los postulantes.
        # Retorna una tupla de criterios de menor a mayor prioridad.
        # Criterios:
        prio_disc = 0 if p.discapacidad else 1
        prio_pueblo = 0 if p.pueblo_nacionalidad.lower() in ["montubio", "afro", "indigena"] else 1
        prio_socio = 0 if p.prioridad_socioeconomica else 1
        prio_gen = 0 if p.genero.upper() == "F" else 1
        prio_nota = -p.nota_total

        return (prio_disc, prio_pueblo, prio_socio, prio_gen, prio_nota)
