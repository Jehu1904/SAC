from modules.sistema import SistemaSAC

def menu_admin():
    """
    Interfaz del administrador del Sistema SAC.
    Permite gestionar carreras y ejecutar procesos de asignación.
    """
    sistema = SistemaSAC()

    while True:
        print("\n===== PANEL DEL ADMINISTRADOR =====")
        print("1. Registrar nueva carrera")
        print("2. Actualizar carrera existente")
        print("3. Registrar postulante")
        print("4. Ejecutar asignación de cupos")
        print("5. Ver resultados")
        print("6. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            sistema.registrar_carrera()

        elif opcion == "2":
            sistema.actualizar_carrera()

        elif opcion == "3":
            sistema.registrar_postulante()

        elif opcion == "4":
            sistema.ejecutar_asignacion()

        elif opcion == "5":
            sistema.ver_resultados()

        elif opcion == "6":
            print("Cerrando sesión del administrador...")
            break

        else:
            print("Opción no válida, intente nuevamente.")


if __name__ == "__main__":
    menu_admin()
