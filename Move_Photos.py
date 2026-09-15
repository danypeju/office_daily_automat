import os
import shutil
from tkinter import filedialog, Tk

def organizar_fotos():
    # Configuramos una ventana oculta para usar el selector de carpetas
    root = Tk()
    root.withdraw()
    root.attributes('-topmost', True) # Para que la ventana aparezca al frente

    print("--- Organizador de Fotos ---")
    
    # 1. Seleccionar Carpeta de Origen (Donde están las subcarpetas 100APPLE, etc.)
    print("Selecciona la carpeta de ORIGEN...")
    ruta_origen = filedialog.askdirectory(title="Seleccionar Carpeta con Subcarpetas")
    if not ruta_origen:
        print("Operación cancelada.")
        return

    # 2. Seleccionar Carpeta de Destino (Donde quieres todas las fotos juntas)
    print("Selecciona la carpeta de DESTINO...")
    ruta_destino = filedialog.askdirectory(title="Seleccionar Carpeta de Salida")
    if not ruta_destino:
        print("Operación cancelada.")
        return

    # Crear la carpeta de destino si no existe
    if not os.path.exists(ruta_destino):
        os.makedirs(ruta_destino)

    conteo_total = 0
    conteo_duplicados = 0

    # 3. Recorrer todas las subcarpetas con os.walk
    for carpeta_actual, subcarpetas, archivos in os.walk(ruta_origen):
        # Evitamos entrar en la carpeta de destino si está dentro del origen
        if os.path.abspath(carpeta_actual) == os.path.abspath(ruta_destino):
            continue
            
        for nombre_archivo in archivos:
            # Filtramos imágenes y videos (puedes agregar más extensiones si hace falta)
            if nombre_archivo.lower().endswith(('.jpg', '.jpeg', '.png', '.heic', '.mov', '.mp4')):
                
                ruta_full_origen = os.path.join(carpeta_actual, nombre_archivo)
                nombre_base, extension = os.path.splitext(nombre_archivo)
                
                # Definimos la ruta de destino inicial
                ruta_full_destino = os.path.join(ruta_destino, nombre_archivo)
                
                # LOGICA PARA REPETIDOS: Si el nombre ya existe en el destino...
                contador = 1
                while os.path.exists(ruta_full_destino):
                    # Creamos un nuevo nombre tipo: IMG_4962_1.JPG
                    nuevo_nombre = f"{nombre_base}_{contador}{extension}"
                    ruta_full_destino = os.path.join(ruta_destino, nuevo_nombre)
                    contador += 1
                    conteo_duplicados += 1
                
                # Movemos el archivo
                try:
                    shutil.move(ruta_full_origen, ruta_full_destino)
                    conteo_total += 1
                    print(f"Movido: {nombre_archivo}")
                except Exception as e:
                    print(f"Error con {nombre_archivo}: {e}")

    print("\n" + "="*30)
    print(f"¡PROCESO COMPLETADO!")
    print(f"Total de archivos movidos: {conteo_total}")
    print(f"Conflictos de nombres resueltos: {conteo_duplicados}")
    print(f"Carpeta final: {ruta_destino}")
    print("="*30)

if __name__ == "__main__":
    organizar_fotos()