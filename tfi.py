"""
Punto de entrada exclusivo del Trabajo Final Integrador (TFI).
Curso: Iniciacion a la programacion con Python - Talento Tech
Docente: Leandro Fazio

Coordina la inicializacion de la base de datos, la ejecucion del bucle
principal de la aplicacion y el cierre seguro de recursos al finalizar.
"""

import os
import sqlite3
import sys

# Garantiza que el directorio de trabajo sea la carpeta donde reside tfi.py
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import mod_backend
import mod_frontend


def main():
    """
    Funcion principal del sistema de gestion de inventario.

    Abre la conexion a 'inventario.db', verifica la existencia de la tabla
    'productos', ejecuta el bucle interactivo principal y garantiza el cierre
    seguro de la conexion al salir o ante interrupciones.
    """
    conexion = None
    try:
        conexion = mod_backend.conectar_db()
        exito_init, mensaje_init = mod_backend.inicializar_db(conexion)
        if not exito_init:
            print(f"[FATAL] {mensaje_init}")
            sys.exit(1)

        ejecutando = True
        while ejecutando:
            opcion = mod_frontend.mostrar_menu()
            ejecutando = mod_frontend.procesar_opcion_menu(conexion, opcion)

    except sqlite3.Error as error_db:
        print(f"\n[FATAL] Error inesperado de base de datos: {error_db}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n[INFO] Interrupcion detectada por teclado (Ctrl+C).")
    finally:
        mod_backend.cerrar_conexion(conexion)
        print("[OK] Conexion a 'inventario.db' cerrada correctamente.")
        print("Gracias por utilizar el Sistema de Gestion de Inventario. Hasta pronto!")


if __name__ == "__main__":
    main()
