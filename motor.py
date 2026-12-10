import sys
import os
import random
import tkinter as tk
from tkinter import messagebox

VERSION = "Blein 1.2.0"
MARCA_PAYLOAD = b"\n###BLEIN_PAYLOAD_START###\n"
variables = {}
ventana_actual = None
entradas_ui = {}
uso_gui = False

def mostrar_ayuda():
    print(f"""
=== {VERSION} - Comandos disponibles ===
  blein iniciar <archivo.bln>    Ejecuta un programa Blein
  blein compilar <archivo.bln>   Convierte tu código en un .exe independiente
  blein crear <archivo.bln>      Crea un archivo nuevo listo para programar
  blein revisar <archivo.bln>    Comprueba que el archivo sea válido
  blein version                  Muestra la versión del lenguaje
  blein ayuda                    Muestra este menú
  
  (En la consola interactiva escribe comandos, código directo o 'salir')
""")

def sincronizar_entradas():
    for nombre_var, widget in entradas_ui.items():
        val = widget.get()
        variables[nombre_var] = int(val) if val.isdigit() else val

# ==========================================
# MOTOR DE EJECUCIÓN DE LÍNEAS
# ==========================================
def ejecutar_linea(linea, num_linea):
    global ventana_actual, uso_gui
    if not linea or linea.startswith("//"):
        return

    sincronizar_entradas()

    # Pedir datos en consola: preguntar nombre "¿Cómo te llamas?"
    if linea.startswith("preguntar "):
        partes = linea[10:].strip().split(" ", 1)
        nombre_var = partes[0]
        mensaje = eval(partes[1], {}, variables) if len(partes) > 1 else ""
        respuesta = input(str(mensaje) + " ")
        variables[nombre_var] = int(respuesta) if respuesta.isdigit() else respuesta

    # Imprimir en consola: decir "Hola"
    elif linea.startswith("decir "):
        expresion = linea[6:].strip()
        try:
            print(eval(expresion, {}, variables))
        except Exception:
            print(f"[Error línea {num_linea}]: No pude evaluar '{expresion}'")

    # Número al azar: azar x entre 1 y 10
    elif linea.startswith("azar "):
        try:
            partes = linea.split(" ")
            variables[partes[1]] = random.randint(int(partes[3]), int(partes[5]))
        except Exception:
            print(f"[Error línea {num_linea}]: Usa -> azar variable entre 1 y 10")

    # Ventana gráfica: ventana "Mi App"
    elif linea.startswith("ventana "):
        titulo = eval(linea[8:].strip(), {}, variables)
        ventana_actual = tk.Tk()
        ventana_actual.title(str(titulo))
        ventana_actual.geometry("380x280")
        ventana_actual.configure(bg="#1e293b", padx=20, pady=20)
        uso_gui = True

    # Etiqueta de texto en ventana: texto "Hola"
    elif linea.startswith("texto "):
        if ventana_actual:
            contenido = eval(linea[6:].strip(), {}, variables)
            lbl = tk.Label(
                ventana_actual,
                text=str(contenido),
                bg="#1e293b",
                fg="#f8fafc",
                font=("Segoe UI", 11)
            )
            lbl.pack(pady=6)

    # Caja de texto en ventana: entrada nombre
    elif linea.startswith("entrada "):
        if ventana_actual:
            nombre_var = linea[8:].strip()
            variables[nombre_var] = ""
            caja = tk.Entry(
                ventana_actual,
                font=("Segoe UI", 11),
                bg="#0f172a",
                fg="#f8fafc",
                insertbackground="white",
                relief="flat"
            )
            caja.pack(pady=6, ipady=4, fill="x")
            entradas_ui[nombre_var] = caja

    # Botón en ventana: boton "Clic" -> alerta "Hola"
    elif linea.startswith("boton ") and "->" in linea:
        if ventana_actual:
            texto_btn, accion_btn = linea[6:].split("->", 1)
            etiqueta = eval(texto_btn.strip(), {}, variables)
            btn = tk.Button(
                ventana_actual,
                text=str(etiqueta),
                bg="#38bdf8",
                fg="#0f172a",
                activebackground="#0284c7",
                activeforeground="white",
                font=("Segoe UI", 10, "bold"),
                relief="flat",
                padx=14,
                pady=6,
                cursor="hand2",
                command=lambda cmd=accion_btn.strip(): ejecutar_linea(cmd, num_linea)
            )
            btn.pack(pady=8)

    # Ventana emergente: alerta "Mensaje"
    elif linea.startswith("alerta "):
        try:
            msg = eval(linea[7:].strip(), {}, variables)
            messagebox.showinfo("Blein", str(msg))
        except Exception:
            print(f"[Error línea {num_linea}]: No pude mostrar alerta")

    # Condicional: si x > 5 entonces decir "Mayor"
    elif linea.startswith("si ") and " entonces " in linea:
        condicion_part, accion_part = linea[3:].split(" entonces ", 1)
        try:
            if eval(condicion_part.strip(), {}, variables):
                ejecutar_linea(accion_part.strip(), num_linea)
        except Exception:
            print(f"[Error línea {num_linea}]: Condición inválida '{condicion_part}'")

    # Bucle: repetir 3 veces decir "Blein!"
    elif linea.startswith("repetir ") and " veces " in linea:
        cantidad_part, accion_part = linea[8:].split(" veces ", 1)
        try:
            veces = int(eval(cantidad_part.strip(), {}, variables))
            for _ in range(veces):
                ejecutar_linea(accion_part.strip(), num_linea)
        except Exception:
            print(f"[Error línea {num_linea}]: No pude repetir '{cantidad_part}'")

    # Variables: x = 10
    elif "=" in linea:
        nombre, valor = linea.split("=", 1)
        try:
            variables[nombre.strip()] = eval(valor.strip(), {}, variables)
        except Exception:
            print(f"[Error línea {num_linea}]: No pude guardar '{nombre.strip()}'")

    else:
        print(f"[Error línea {num_linea}]: No reconozco -> '{linea}'")

def ejecutar_codigo_texto(texto_codigo):
    global ventana_actual, uso_gui
    uso_gui = False
    entradas_ui.clear()
    lineas = [l.strip() for l in texto_codigo.splitlines()]
    for i, linea in enumerate(lineas, start=1):
        ejecutar_linea(linea, i)
    
    if ventana_actual is not None:
        ventana_actual.mainloop()
        ventana_actual = None

def ejecutar_archivo(nombre_archivo):
    if not nombre_archivo.endswith(".bln"):
        print(f"Error: '{nombre_archivo}' debe terminar en .bln")
        return
    if not os.path.exists(nombre_archivo):
        print(f"Error: No se encontró '{nombre_archivo}'")
        return

    with open(nombre_archivo, "r", encoding="utf-8") as archivo:
        ejecutar_codigo_texto(archivo.read())

# ==========================================
# COMPILADOR INSTANTÁNEO (.BLN -> .EXE)
# ==========================================
def compilar_archivo(nombre_archivo):
    if not nombre_archivo.endswith(".bln"):
        print(f"Error: '{nombre_archivo}' debe terminar en .bln")
        return
    if not os.path.exists(nombre_archivo):
        print(f"Error: No se encontró '{nombre_archivo}'")
        return

    if not getattr(sys, 'frozen', False):
        print("Nota: Para compilar a .exe debes ejecutar este comando desde 'blein.exe'.")
        return

    nombre_base = os.path.splitext(os.path.basename(nombre_archivo))[0]
    ejecutable_salida = f"{nombre_base}.exe"

    try:
        with open(nombre_archivo, "r", encoding="utf-8") as f:
            codigo_bln = f.read().encode("utf-8")

        with open(sys.executable, "rb") as exe_actual:
            datos_exe = exe_actual.read()
            if MARCA_PAYLOAD in datos_exe:
                datos_exe = datos_exe.split(MARCA_PAYLOAD)[0]

        with open(ejecutable_salida, "wb") as exe_nuevo:
            exe_nuevo.write(datos_exe)
            exe_nuevo.write(MARCA_PAYLOAD)
            exe_nuevo.write(codigo_bln)

        print(f"✅ ¡Compilación instantánea exitosa! Se creó '{ejecutable_salida}'.")
    except Exception as e:
        print(f"❌ Error al compilar: {e}")

# ==========================================
# DETECCIÓN DE PROGRAMA COMPILADO INCRUSTADO
# ==========================================
if getattr(sys, 'frozen', False):
    try:
        with open(sys.executable, "rb") as f:
            contenido_binario = f.read()
        if MARCA_PAYLOAD in contenido_binario:
            codigo_incrustado = contenido_binario.split(MARCA_PAYLOAD, 1)[1].decode("utf-8")
            ejecutar_codigo_texto(codigo_incrustado)
            if not uso_gui:
                input("\n[Programa finalizado. Presiona Enter para salir...]")
            sys.exit(0)
    except Exception as e:
        print(f"Error al iniciar el programa compilado: {e}")
        input("\nPresiona Enter para salir...")
        sys.exit(1)

# ==========================================
# MODO 1: DOBLE CLIC EN blein.exe (CONSOLA EN VIVO)
# ==========================================
if len(sys.argv) < 2:
    print(f"=== {VERSION} - Consola Interactiva ===")
    print("Escribe comandos (ej: iniciar app.bln, compilar app.bln, crear nuevo.bln) o código directo.\n")
    while True:
        try:
            entrada = input("blein> ").strip()
            if not entrada:
                continue
            
            partes = entrada.split(" ", 1)
            cmd = partes[0].lower()

            if cmd == "salir":
                break
            elif cmd == "ayuda":
                mostrar_ayuda()
            elif cmd == "version":
                print(VERSION)
            elif cmd == "limpiar":
                os.system("cls" if os.name == "nt" else "clear")
            elif cmd == "reiniciar":
                variables.clear()
                print("Memoria de variables reiniciada.")
            elif cmd == "iniciar" and len(partes) > 1:
                ejecutar_archivo(partes[1].strip())
            elif cmd == "compilar" and len(partes) > 1:
                compilar_archivo(partes[1].strip())
                       elif cmd == "revisar" and len(partes) > 1:
                archivo_rev = partes[1].strip()
                if archivo_rev.endswith(".bln") and os.path.exists(archivo_rev):
                    print(f"'{archivo_rev}' es válido y listo para ejecutarse.")
                else:
                    print(f"Error: '{archivo_rev}' no existe o no termina en .bln")
            elif cmd == "crear" and len(partes) > 1:
                nuevo = partes[1].strip()
                if not nuevo.endswith(".bln"):
                    nuevo += ".bln"
                if os.path.exists(nuevo):
                    print(f"Error: '{nuevo}' ya existe.")
                else:
                    with open(nuevo, "w", encoding="utf-8") as f:
                        f.write('// Nuevo programa en Blein\ndecir "Hola desde ' + nuevo + '"\n')
                    print(f"Archivo '{nuevo}' creado con éxito.")
            else:
                ejecutar_linea(entrada, 1)
                if ventana_actual is not None:
                    ventana_actual.mainloop()
                    ventana_actual = None
        except (KeyboardInterrupt, EOFError):
            break
    sys.exit(0)

# ==========================================
# MODO 2: EJECUCIÓN DESDE TERMINAL O ARCHIVO
# ==========================================
primer_arg = sys.argv[1]

if primer_arg.endswith(".bln"):
    ejecutar_archivo(primer_arg)
    if not uso_gui:
        input("\n[Programa finalizado. Presiona Enter para salir...]")
    sys.exit(0)

accion = primer_arg.lower()

if accion == "version":
    print(VERSION)

elif accion == "ayuda":
    mostrar_ayuda()

elif accion == "crear":
    if len(sys.argv) < 3:
        print("Error: Indica el nombre del archivo. Ejemplo: blein crear prueba.bln")
        sys.exit(1)
    nuevo_archivo = sys.argv[2]
    if not nuevo_archivo.endswith(".bln"):
        nuevo_archivo += ".bln"
    if os.path.exists(nuevo_archivo):
        print(f"Error: El archivo '{nuevo_archivo}' ya existe.")
        sys.exit(1)
    with open(nuevo_archivo, "w", encoding="utf-8") as f:
        f.write('// Nuevo programa en Blein\ndecir "Hola desde ' + nuevo_archivo + '"\n')
    print(f"Archivo '{nuevo_archivo}' creado con éxito.")

elif accion == "compilar":
    if len(sys.argv) < 3:
        print("Error: Indica el archivo. Ejemplo: blein compilar juego.bln")
        sys.exit(1)
    compilar_archivo(sys.argv[2])

elif accion in ("iniciar", "revisar"):
    if len(sys.argv) < 3:
        print(f"Error: Falta el archivo. Ejemplo: blein {accion} blein.bln")
        sys.exit(1)

    nombre_archivo = sys.argv[2]

    if accion == "revisar":
        if nombre_archivo.endswith(".bln") and os.path.exists(nombre_archivo):
            print(f"'{nombre_archivo}' es un archivo Blein válido y listo para ejecutarse.")
        else:
            print(f"Error: '{nombre_archivo}' no existe o no termina en .bln")
    else:
        ejecutar_archivo(nombre_archivo)

else:
    print(f"Comando desconocido: 'blein {accion}'. Escribe 'blein ayuda' para ver opciones.")
