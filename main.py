
from modules.sistema import SistemaSAC
from admin import menu_admin  # Panel(menú) del administrador
from modules.gestor_ficheros import GestorFicheros

def login_admin():
    #Verifica las credenciales del administrador contra el archivo usuarios.json.
    print("\n--- INICIO DE SESIÓN ADMINISTRADOR ---")
    gestor = GestorFicheros()
    
    # Cargar usuarios
    try:
        import json
        with open("data/usuarios.json", "r", encoding="utf-8") as f:
            usuarios = json.load(f)
    except:
        print("[ERROR] No se pudo cargar la lista de usuarios.")
        return False

    usuario_input = input("Usuario: ").strip()
    clave_input = input("Contraseña: ").strip()

    encontrado = next((u for u in usuarios if u["usuario"] == usuario_input and u["password"] == clave_input), None)

    if encontrado:
        print(f"Acceso concedido. Bienvenido {encontrado['nombre']}")
        return True
    else:
        print("Credenciales incorrectas.")
        return False

def menu_principal():
    
    # Menú inicial del SAC. Permite elegir si entrar como administrador o postulante.
    
    sistema = SistemaSAC()  # Instancia global del sistema SAC

    while True:
        print("\n===== SISTEMA DE ASIGNACIÓN DE CUPOS (SAC) =====")
        print("1. Ingresar como Administrador")
        print("2. Ingresar al Sistema de Postulación")
        print("3. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            if login_admin():
                menu_admin(sistema)

        elif opcion == "2":
            print("\n Ingresando al Sistema de Postulación...")
            sistema.iniciar()   # Aquí se llama al menú del postulante

        elif opcion == "3":
            print("\n Saliendo del sistema. Hasta pronto.")
            break

        else:
            print(" Opción no válida. Intente nuevamente.")


if __name__ == "__main__":
    menu_principal()
#ojo
#le dan prioridad a los montubios "por poblacion, grupo vulnerable y dependiendo del genero"
#si estan igual en pts seria darle por merito de la u a los montubios ver articulos del senecyt
