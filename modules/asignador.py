import json

class AsignadorCupos:
    """
    Clase encargada de la lógica de negocio para la distribución de cupos
    basada en los criterios de vulnerabilidad y mérito académico.
    """
    
    def __init__(self, nota_minima=700):
        # La nota mínima podría venir del Parametrizador en el futuro
        self.NOTA_MINIMA = nota_minima

    def asignar_cupos(self, postulantes, carreras):
        """
        Procesa la lista de postulantes y asigna cupos según disponibilidad.
        """
        resultados = []
        # Diccionario para acceso rápido a objetos carrera
        carreras_dict = {c.nombre: c for c in carreras}
        
        # Diccionarios para controlar la ocupación actual por tipo de reserva
        cupos_ocupados = {c.nombre: 0 for c in carreras}
        ocupados_discapacidad = {c.nombre: 0 for c in carreras}
        ocupados_pueblos = {c.nombre: 0 for c in carreras}

        # 1. Filtrar solo aquellos que cumplen el puntaje mínimo de postulación
        postulantes_aptos = [p for p in postulantes if p.nota >= self.NOTA_MINIMA]
        
        # 2. Ordenar postulantes por los criterios de prioridad (Tupla de ordenamiento)
        postulantes_ordenados = sorted(postulantes_aptos, key=self.prioridad_sac)

        # 3. Proceso de asignación
        for p in postulantes_ordenados:
            carrera = carreras_dict.get(p.carrera_elegida)
            if not carrera:
                p.estado = "ERROR - CARRERA NO EXISTE"
                resultados.append(p.to_dict())
                continue

            nombre_c = carrera.nombre
            
            # Definición de porcentajes de reserva (ejemplo SENESCYT)
            limite_disc = int(carrera.cupos_totales * 0.05) # 5% Discapacidad
            limite_pueblos = int(carrera.cupos_totales * 0.10) # 10% Pueblos

            asignado = False

            # Prioridad 1: Reserva por Discapacidad
            if p.discapacidad and ocupados_discapacidad[nombre_c] < limite_disc:
                p.estado = "ASIGNADO (CUPO DISCAPACIDAD)"
                ocupados_discapacidad[nombre_c] += 1
                asignado = True

            # Prioridad 2: Reserva por Pueblos/Etnias (Montubios, Afro, etc.)
            elif p.pueblo_nacionalidad != "ninguno" and ocupados_pueblos[nombre_c] < limite_pueblos:
                p.estado = f"ASIGNADO (CUPO PUEBLO: {p.pueblo_nacionalidad.upper()})"
                ocupados_pueblos[nombre_c] += 1
                asignado = True

            # Prioridad 3: Cupo General (Mérito Académico)
            elif cupos_ocupados[nombre_c] < carrera.cupos_totales:
                p.estado = "ASIGNADO"
                asignado = True

            if asignado:
                cupos_ocupados[nombre_c] += 1
            else:
                p.estado = "NO ASIGNADO - SIN CUPOS DISPONIBLES"

            resultados.append(p.to_dict())

        # 4. Agregar a los no aptos al reporte final
        for p in postulantes:
            if p.nota < self.NOTA_MINIMA:
                p.estado = "RECHAZADO - NOTA INSUFICIENTE"
                resultados.append(p.to_dict())

        return resultados

    def prioridad_sac(self, p):
        """
        Define el orden de precedencia para la asignación.
        Python ordena de menor a mayor, por lo que usamos valores negativos para notas.
        """
        # Criterio 1: Discapacidad (True -> 0, False -> 1)
        prio_disc = 0 if p.discapacidad else 1
        
        # Criterio 2: Grupos vulnerables (Pueblos y Nacionalidades)
        pueblos_prioritarios = ["montubio", "afro", "indigena"]
        prio_pueblo = 0 if p.pueblo_nacionalidad.lower() in pueblos_prioritarios else 1
        
        # Criterio 3: Prioridad Socioeconómica (Nuevo campo usado)
        prio_socio = 0 if p.prioridad_socioeconomica else 1
        
        # Criterio 4: Género (Acción afirmativa)
        prio_gen = 0 if p.genero.upper() == "F" else 1
        
        # Criterio 5: Nota (Mérito Académico) - Invertido para que la nota más alta vaya primero
        prio_nota = -p.nota 

        return (prio_disc, prio_pueblo, prio_socio, prio_gen, prio_nota)