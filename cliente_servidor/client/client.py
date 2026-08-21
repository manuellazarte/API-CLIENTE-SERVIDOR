import requests
import os
import sys
import getpass

BASE_URL = "http://192.168.0.105:8000"

AUTH = ("admin", "tuia2026")

def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

def solicitar_credenciales():
    """Pide las credenciales en el momento sin guardar estado."""
    print("\n--- Autenticación Requerida ---")
    user = input("Usuario: ")
    password = getpass.getpass("Contraseña: ")
    return (user, password)

def listar_archivos():
    try:
        response = requests.get(f"{BASE_URL}/files")
        if response.status_code == 200:
            data = response.json()
            print(f"\nTotal de archivos: {data['total']}")
            for f in data['files']:
                print(f"[{f['id']}] {f['original_name']} -> {f['md_name']} (Estado: {f['status']})")
        elif response.status_code == 429:
             print("\nError: Demasiadas peticiones al servidor (Rate Limit).")
        else:
            print(f"\nError al consultar: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("\nError: No se pudo conectar al servidor. ¿Está encendido?")

def ver_detalle_archivo():

    file_id = input("\nIngrese el ID del archivo a consultar: ")

    try:
        response = requests.get(f"{BASE_URL}/files/{file_id}")
        
        if response.status_code == 200:
            file_data = response.json()
            print("\n--- Detalle del Archivo ---")
            for key, value in file_data.items():
                print(f"{key.capitalize()}: {value}")
        elif response.status_code == 404:
            print("\nArchivo no encontrado.")
        else:
            print(f"\nError: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("\nError: No se pudo conectar al servidor. ¿Está encendido?")



def subir_archivo():
    filepath = input("\nIngrese la ruta local del archivo a subir (ej. ../documento.pdf): ")
    if not os.path.exists(filepath):
        print("El archivo local no existe.")
        return
    
    credenciales = solicitar_credenciales()

    print("Subiendo y convirtiendo... por favor espere.")
    try:
        with open(filepath, 'rb') as f:
            # FastAPI espera que el campo del formulario se llame "file"
            files = {'file': (os.path.basename(filepath), f)}
            response = requests.post(f"{BASE_URL}/upload", files=files, auth=credenciales)

        if response.status_code == 200:
            data = response.json()
            print("\n¡Archivo procesado con éxito!")
            print(f"Nuevo ID: {data['data']['id']}, Archivo MD: {data['data']['md_name']}")
        elif response.status_code == 401:
            print("\nError: No autorizado. Credenciales inválidas.")
        else:
            print(f"\nError en el servidor: {response.status_code} - {response.text}")
    except requests.exceptions.ConnectionError:
        print("\n Servicio No Disponible: No se pudo conectar al servidor. ¿Está encendido?")

def renombrar_archivo():
    file_id = input("\nIngrese el ID del archivo a modificar: ")
    new_name = input("Ingrese el nuevo nombre: ")
    
    try:
        response = requests.put(f"{BASE_URL}/files/{file_id}", params={"new_name": new_name})
        
        if response.status_code == 200:
            print("\n¡Nombre actualizado correctamente!")
        elif response.status_code == 404:
            print("\nArchivo no encontrado.")
        else:
            print(f"\nError: {response.status_code}")
    except:
        print("\n Servicio No Disponible: No se pudo conectar al servidor. ¿Está encendido?")

def eliminar_archivo():
    file_id = input("\nIngrese el ID del archivo a ELIMINAR: ")
    confirmacion = input(f"¿Está seguro de eliminar el registro {file_id}? (s/n): ")
    
    if confirmacion.lower() == 's':

        credenciales = solicitar_credenciales()

        try:
            response = requests.delete(f"{BASE_URL}/files/{file_id}", auth=credenciales)
            if response.status_code == 200:
                print("\n¡Archivo eliminado con éxito!")
            elif response.status_code == 401:
                print("\nError: No autorizado. Credenciales inválidas.")
            elif response.status_code == 404:
                print("\nArchivo no encontrado.")
            else:
                print(f"\nError: {response.status_code}")
        except:
            print("\n Servicio No Disponible: No se pudo conectar al servidor. ¿Está encendido?")
        

def main():

    while True:

        clear_console()

        print("\n" + "="*35)
        print("   CLIENTE API MARKITDOWN - TUIA")
        print("="*35)
        print("1. Listar todos los archivos")
        print("2. Ver detalle de un archivo")
        print("3. Subir y convertir un archivo (POST)")
        print("4. Actualizar nombre del archivo convertido (PUT)")
        print("5. Eliminar un archivo (DELETE)")
        print("6. Salir")
        print("="*35)
        
        opcion = input("Seleccione una opción: ")
        
        if opcion == '1':
            listar_archivos()
        elif opcion == '2':
            ver_detalle_archivo()
        elif opcion == '3':
            subir_archivo()
        elif opcion == '4':
            renombrar_archivo()
        elif opcion == '5':
            eliminar_archivo()
        elif opcion == '6':
            print("Saliendo...")
            sys.exit(0)
        else:
            print("Opción no válida.")

        input("\nPresione ENTER para continuar...")

if __name__ == "__main__":
    main()