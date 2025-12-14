class AsignadorCupos:
    NOTA_MINIMA = 700

    def asignar_cupos(self, postulantes, carreras):

        resultados = []

        # Convertir lista de carreras en mapa
        carreras_dict = {c.nombre: c for c in carreras}

        # CUPOS BASE
        cupos_ocupados = {c.nombre: 0 for c in carreras}

        # CUPOS PREFERENTES
        cupos_discapacidad = {c.nombre: int(c.cupos_totales * 0.06) for c in carreras}
        cupos_pueblos = {c.nombre: int(c.cupos_totales * 0.15) for c in carreras}

        ocupados_discapacidad = {c.nombre: 0 for c in carreras}
        ocupados_pueblos = {c.nombre: 0 for c in carreras}

        # FILTRAR APTOS
        postulantes_aptos = [p for p in postulantes if p.nota >= self.NOTA_MINIMA]

        # ORDEN SEGÚN REGLAS SENESCYT
        postulantes_ordenados = sorted(postulantes_aptos, key=self.prioridad_sac)

        # ASIGNACIÓN PRINCIPAL
        for p in postulantes_ordenados:

            carrera = carreras_dict.get(p.carrera_elegida)

            if not carrera:
                p.estado = "NO ASIGNADO - CARRERA NO EXISTE"
                resultados.append(p.to_dict())
                continue

            nombre = carrera.nombre

            # 1) CUPOS PARA DISCAPACITADOS
            if p.discapacidad and ocupados_discapacidad[nombre] < cupos_discapacidad[nombre]:
                p.estado = "ASIGNADO (DISCAPACIDAD)"
                ocupados_discapacidad[nombre] += 1
                cupos_ocupados[nombre] += 1
                resultados.append(p.to_dict())
                continue

            # 2) CUPOS PARA PUEBLOS / NACIONALIDADES
            pueblos_prioritarios = ["montubio", "afro", "indigena"]
            if p.pueblo_nacionalidad.lower() in pueblos_prioritarios:
                if ocupados_pueblos[nombre] < cupos_pueblos[nombre]:
                    p.estado = "ASIGNADO (PUEBLO)"
                    ocupados_pueblos[nombre] += 1
                    cupos_ocupados[nombre] += 1
                    resultados.append(p.to_dict())
                    continue

            # 3) CUPOS GENERALES (resto)
            if cupos_ocupados[nombre] < carrera.cupos_totales:
                p.estado = "ASIGNADO"
                cupos_ocupados[nombre] += 1
            else:
                p.estado = "NO ASIGNADO - SIN CUPOS"

            resultados.append(p.to_dict())

        # NO APTOS AL FINAL
        for p in postulantes:
            if p.nota < self.NOTA_MINIMA:
                p.estado = "NO ASIGNADO - BAJA NOTA"
                resultados.append(p.to_dict())

        return resultados

    def prioridad_sac(self, p):
        # 1. Discapacidad
        prioridad_discapacidad = 0 if p.discapacidad else 1

        # 2. Pueblos prioritarios
        pueblos_prioritarios = ["montubio", "afro", "indigena"]
        prioridad_pueblo = 0 if p.pueblo_nacionalidad.lower() in pueblos_prioritarios else 1

        # 3. Género (opcional, pero lo dejamos listo)
        prioridad_genero = 0 if p.genero.upper() == "F" else 1

        # 4. Nota (descendente)
        prioridad_nota = -p.nota

        return (
            prioridad_discapacidad,
            prioridad_pueblo,
            prioridad_genero,
            prioridad_nota
        )
