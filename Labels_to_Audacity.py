def convertir_a_audacity(texto_entrada):
    """
    Convierte una lista de canciones con formato HH:MM:SS 
    al formato de etiquetas de Audacity.
    """
    lineas = texto_entrada.strip().split('\n')
    resultado = []
    
    for linea in lineas:
        # Separar el tiempo del nombre de la pista por el primer espacio
        partes = linea.split(' ', 1)
        if len(partes) < 2:
            continue
            
        tiempo_str, titulo = partes
        
        # Separar horas, minutos y segundos para calcular el total
        h, m, s = map(int, tiempo_str.split(':'))
        segundos_totales = (h * 3600) + (m * 60) + s
        
        # Formatear usando tabulaciones (\t) con 6 decimales de precisión
        linea_audacity = f"{segundos_totales:.6f}\t{segundos_totales:.6f}\t{titulo}"
        resultado.append(linea_audacity)
        
    return '\n'.join(resultado)

# Prueba del script con tu texto
texto_original = """00:00:00 Ready Steady Go
00:04:03 Blue Highway
00:09:21 White Wedding
00:17:02 Flesh For Fantasy
00:24:56 (Do Not) Stand In The Shadows
00:29:02 Rebel Yell
00:34:59 Dancing With Myself
00:40:43 Hot In The City
00:45:17 Mony Mony"""

texto_convertido = convertir_a_audacity(texto_original)

# Puedes guardar esto en un archivo .txt
with open("etiquetas_audacity.txt", "w", encoding="utf-8") as archivo:
    archivo.write(texto_convertido)

print("¡Archivo generado con éxito!")