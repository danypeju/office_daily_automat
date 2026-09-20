import os
import sys
import re
import math
import PyPDF2
import tkinter as tk
from tkinter import filedialog, messagebox

# --- FUNCIÓN PARA EL ÍCONO EN EL EMPAQUETADO ---
def recurso_path(relative_path):
    """ Obtiene la ruta absoluta al recurso, funciona para dev y para PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --- FUNCIONES DE LÓGICA ---

def limpiar_nombre_archivo(nombre):
    """Elimina caracteres prohibidos en Windows para evitar errores al guardar."""
    return re.sub(r'[\\/*?:"<>|]', "", nombre)

def contar_paginas_pdf(ruta):
    try:
        with open(ruta, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            return len(reader.pages)
    except:
        return 0

def obtener_nombres_txt(ruta):
    """Lee un .txt con un nombre por línea (cada línea = un PDF de salida)."""
    lineas = []
    # utf-8-sig descarta el BOM que agrega el Bloc de notas; latin-1 como respaldo
    for codificacion in ('utf-8-sig', 'latin-1'):
        try:
            with open(ruta, mode='r', encoding=codificacion) as f:
                lineas = f.read().splitlines()
            break
        except UnicodeDecodeError:
            continue
        except OSError:
            return []

    nombres = []
    for linea in lineas:
        linea = linea.strip()
        if linea:
            nombre = limpiar_nombre_archivo(linea)
            if not nombre.lower().endswith('.pdf'):
                nombre += '.pdf'
            nombres.append(nombre)
    return nombres

# --- CLASE PRINCIPAL DE LA INTERFAZ ---

class Slicer:
    def __init__(self, root):
        self.root = root
        self.root.title("Slicer")
        
        # Ajuste del ícono para que no se pierda
        try:
            ruta_icono = recurso_path("slice.ico")
            self.root.iconbitmap(ruta_icono)
        except:
            pass
            
        self.root.geometry("450x450")
        self.root.resizable(False, False)
        
        self.ruta_pdf = ""
        self.ruta_csv = ""
        self.paginas_totales = 0
        
        # --- UI: Selección de Archivos ---
        tk.Label(root, text="Archivo Maestro PDF:", font=('Arial', 10, 'bold')).pack(pady=5)
        self.btn_pdf = tk.Button(root, text="Cargar PDF", command=self.cargar_pdf)
        self.btn_pdf.pack()
        self.lbl_pdf_nombre = tk.Label(root, text="No seleccionado", fg="gray")
        self.lbl_pdf_nombre.pack()

        # --- UI: Slice Slider ---
        tk.Label(root, text="Elija la cantidad de slice:", font=('Arial', 10, 'bold')).pack(pady=10)
        self.slider = tk.Scale(root, from_=0, to=20, resolution=1, orient=tk.HORIZONTAL, 
                               length=200, command=lambda x: self.validar())
        self.slider.set(0)
        self.slider.pack()
        self.lbl_num_pdf = tk.Label(root, text="0", font=('Arial', 12, 'bold'), fg="orange")
        self.lbl_num_pdf.place(x=380, y=105) 

        # --- UI: Archivo CSV ---
        tk.Label(root, text="Archivo txt:", font=('Arial', 10, 'bold')).pack(pady=10)
        self.btn_csv = tk.Button(root, text="Cargar Nombres", command=self.cargar_csv)
        self.btn_csv.pack()
        self.lbl_csv_nombre = tk.Label(root, text="No seleccionado", fg="gray")
        self.lbl_csv_nombre.pack()
        self.lbl_num_csv = tk.Label(root, text="0", font=('Arial', 12, 'bold'), fg="orange")
        self.lbl_num_csv.place(x=380, y=195)

        # --- UI: Mensaje de Alerta ---
        self.lbl_alerta = tk.Label(root, text="", font=('Arial', 9, 'italic'))
        self.lbl_alerta.pack(pady=20)

        # --- UI: Botón Procesar ---
        self.btn_procesar = tk.Button(root, text="Procesar", width=15, height=2, 
                                      command=self.procesar, state="disabled")
        self.btn_procesar.pack(side="bottom", pady=20)

    def cargar_pdf(self):
        self.ruta_pdf = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if self.ruta_pdf:
            self.lbl_pdf_nombre.config(text=os.path.basename(self.ruta_pdf), fg="black")
            self.paginas_totales = contar_paginas_pdf(self.ruta_pdf)
            self.validar()

    def cargar_csv(self):
        self.ruta_csv = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if self.ruta_csv:
            self.lbl_csv_nombre.config(text=os.path.basename(self.ruta_csv), fg="black")
            self.validar()

    def validar(self, *args):
        cant_slice = self.slider.get()
        archivos_esperados_pdf = 0
        if cant_slice > 0 and self.paginas_totales > 0:
            archivos_esperados_pdf = math.ceil(self.paginas_totales / cant_slice)
        
        self.lbl_num_pdf.config(text=str(archivos_esperados_pdf))

        nombres = obtener_nombres_txt(self.ruta_csv) if self.ruta_csv else []
        archivos_en_csv = len(nombres)
        self.lbl_num_csv.config(text=str(archivos_en_csv))

        if archivos_esperados_pdf == archivos_en_csv and archivos_esperados_pdf > 0:
            self.lbl_num_pdf.config(fg="green")
            self.lbl_num_csv.config(fg="green")
            self.lbl_alerta.config(text="", fg="green")
            self.btn_procesar.config(state="normal")
        else:
            self.lbl_num_pdf.config(fg="#ff8c00") 
            self.lbl_num_csv.config(fg="#ff8c00")
            if self.ruta_pdf and self.ruta_csv:
                self.lbl_alerta.config(text="Atención: no coincide la cantidad", fg="#ff8c00")
            self.btn_procesar.config(state="disabled")

    def limpiar_interfaz(self):
        """Reset de la interfaz para una nueva tanda"""
        self.ruta_pdf = ""
        self.ruta_csv = ""
        self.paginas_totales = 0
        self.lbl_pdf_nombre.config(text="No seleccionado", fg="gray")
        self.lbl_csv_nombre.config(text="No seleccionado", fg="gray")
        self.slider.set(0)
        self.lbl_num_pdf.config(text="0", fg="orange")
        self.lbl_num_csv.config(text="0", fg="orange")
        self.lbl_alerta.config(text="")
        self.btn_procesar.config(state="disabled")

    def procesar(self):
        destino = filedialog.askdirectory(title="Elija carpeta de salida")
        if not destino: return

        nombres = obtener_nombres_txt(self.ruta_csv)
        cant_slice = self.slider.get()

        try:
            with open(self.ruta_pdf, 'rb') as infile:
                reader = PyPDF2.PdfReader(infile)
                indice_nombre = 0
                
                for i in range(0, self.paginas_totales, cant_slice):
                    writer = PyPDF2.PdfWriter()
                    for j in range(i, min(i + cant_slice, self.paginas_totales)):
                        writer.add_page(reader.pages[j])
                    
                    nombre_final = nombres[indice_nombre] if indice_nombre < len(nombres) else f"extra_{indice_nombre}.pdf"
                    ruta_final = os.path.join(destino, nombre_final)
                    
                    with open(ruta_final, 'wb') as out:
                        writer.write(out)
                    indice_nombre += 1

            messagebox.showinfo("Éxito", f"¡Proceso completado!\nSe crearon {indice_nombre} archivos.")
            # LLAMADA AL RESET
            self.limpiar_interfaz()
            
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un problema: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = Slicer(root)
    root.mainloop()