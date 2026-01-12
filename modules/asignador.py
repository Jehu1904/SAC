class AsignadorCupos:
    """
    Clase encargada de la lógica de negocio para la distribución de cupos
    basada en los criterios de vulnerabilidad y mérito académico.
    """

    def __init__(self):
        pass    

    def asignar_cupos(self, postulantes, carreras):

        resultados = []

        # Diccionario para acceso rápido a objetos carrera
        carreras_dict = {c.nombre: c for c in carreras}

        # Control de cupos
        cupos_ocupados = {c.nombre: 0 for c in carreras}
        ocupados_discapacidad = {c.nombre: 0 for c in carreras}
        ocupados_pueblos = {c.nombre: 0 for c in carreras}

        # 1. Calcular nota total con bonus
        for p in postulantes:
            bonus = 0

            if p.discapacidad:
                bonus += 10
            if p.prioridad_socioeconomica:
                bonus += 10
            if p.pueblo_nacionalidad.lower() in ["montubio", "afro", "indigena"]:
                bonus += 10
            if p.genero.upper() == "F":
                bonus += 5

            # Límite de bonus
            if bonus > 25:
                bonus = 25

            p.nota_total = p.nota + bonus

        # 2. Ordenar postulantes por prioridad SAC
        postulantes_ordenados = sorted(postulantes, key=self.prioridad_sac)

        # 3. Asignación de cupos
        for p in postulantes_ordenados:
            carrera = carreras_dict.get(p.carrera_elegida)

            if not carrera:
                p.estado = "ERROR - CARRERA NO EXISTE"
                resultados.append(p.to_dict())
                continue

            nota_minima = getattr(carrera, "nota_minima", 700)

            if p.nota_total < nota_minima:
                p.estado = f"RECHAZADO - NOTA INSUFICIENTE ({p.nota_total})"
                resultados.append(p.to_dict())
                continue

            nombre_c = carrera.nombre

            limite_disc = int(carrera.cupos_totales * 0.05)
            limite_pueblos = int(carrera.cupos_totales * 0.10)

            asignado = False

            if p.discapacidad and ocupados_discapacidad[nombre_c] < limite_disc:
                p.estado = "ASIGNADO (CUPO DISCAPACIDAD)"
                ocupados_discapacidad[nombre_c] += 1
                asignado = True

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

            resultados.append(p.to_dict())

        return resultados

    def prioridad_sac(self, p):

        prio_disc = 0 if p.discapacidad else 1
        prio_pueblo = 0 if p.pueblo_nacionalidad.lower() in ["montubio", "afro", "indigena"] else 1
        prio_socio = 0 if p.prioridad_socioeconomica else 1
        prio_gen = 0 if p.genero.upper() == "F" else 1
        prio_nota = -p.nota_total

        return (prio_disc, prio_pueblo, prio_socio, prio_gen, prio_nota)
