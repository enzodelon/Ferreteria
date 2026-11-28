"""
Modulo de interfaz de usuario en consola (Frontend).

Gestiona la visualizacion del menu interactivo, captura de entradas por teclado,
limpieza portable de pantalla, pausas de lectura y presentacion de tablas
formateadas mediante f-strings en texto plano ASCII.
"""

import os
import mod_backend


def limpiar_pantalla():
    """Limpia la consola de forma portable en sistemas Windows y Unix/Linux/macOS."""
    os.system('cls' if os.name == 'nt' else 'clear')


def pausar_pantalla():
    """Detiene temporalmente la ejecucion hasta que el usuario presione ENTER."""
    input("\nPresione ENTER para volver al menu principal...")


def mostrar_encabezado(titulo):
    """
    Imprime un encabezado estandarizado en texto plano ASCII.

    Args:
        titulo (str): Texto del titulo de la seccion actual.
    """
    linea = "=" * 78
    print(linea)
    print(f"{titulo:^78}")
    print(linea)


def ajustar_texto(texto, ancho):
    """
    Normaliza y recorta una cadena para que no supere el ancho de columna asignado.

    Args:
        texto (str | None): Cadena original a formatear.
        ancho (int): Cantidad maxima de caracteres permitidos en la columna.

    Returns:
        str: Cadena ajustada y segura para imprimir en tabla.
    """
    valor = "-" if texto is None or texto.strip() == "" else texto.strip()
    if len(valor) > ancho:
        return f"{valor[:ancho - 3]}..."
    return valor


def mostrar_tabla_productos(lista_productos):
    """
    Imprime una tabla alineada de productos utilizando exclusivamente f-strings.

    Args:
        lista_productos (list[tuple]): Lista de tuplas (id, nombre, descripcion,
            cantidad, precio, categoria).
    """
    if not lista_productos:
        print("\n[INFO] No hay productos para mostrar con el criterio solicitado.")
        return

    separador = (
        f"+{'-' * 6}+{'-' * 24}+{'-' * 26}+{'-' * 10}+{'-' * 14}+{'-' * 16}+"
    )
    encabezado = (
        f"| {'ID':>4} "
        f"| {'NOMBRE':<22} "
        f"| {'DESCRIPCION':<24} "
        f"| {'CANTIDAD':>8} "
        f"| {'PRECIO':>12} "
        f"| {'CATEGORIA':<14} |"
    )

    print()
    print(separador)
    print(encabezado)
    print(separador)

    for prod_id, nombre, descripcion, cantidad, precio, categoria in lista_productos:
        col_nombre = ajustar_texto(nombre, 22)
        col_desc = ajustar_texto(descripcion, 24)
        col_cat = ajustar_texto(categoria, 14)
        col_precio = f"$ {precio:>10.2f}"

        fila = (
            f"| {prod_id:>4} "
            f"| {col_nombre:<22} "
            f"| {col_desc:<24} "
            f"| {cantidad:>8} "
            f"| {col_precio:>12} "
            f"| {col_cat:<14} |"
        )
        print(fila)

    print(separador)
    print(f"Total de registros listados: {len(lista_productos)}")


def mostrar_menu():
    """
    Limpia la pantalla, despliega el menu principal y retorna la opcion elegida.

    Returns:
        str: Opcion ingresada por el usuario sin espacios laterales.
    """
    limpiar_pantalla()
    mostrar_encabezado("SISTEMA DE GESTION DE INVENTARIO - TALENTO TECH (TFI)")
    print("  1. Agregar producto")
    print("  2. Consultar listado de productos")
    print("  3. Buscar producto")
    print("  4. Modificar producto")
    print("  5. Eliminar producto")
    print("  6. Reporte de bajo stock")
    print("  7. Salir")
    print("-" * 78)
    return input("Seleccione una opcion (1-7): ").strip()


def vista_agregar_producto(conexion):
    """
    Solicita los datos de un nuevo producto y delega su alta al backend.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
    """
    limpiar_pantalla()
    mostrar_encabezado("1. AGREGAR NUEVO PRODUCTO")
    print("Ingrese los datos del producto:")
    print("(Nota: Nombre hasta 30 caracteres iniciando con letra/numero; decimales con punto)\n")

    nombre = input("  Nombre      : ").strip()
    descripcion = input("  Descripcion : ").strip()
    cantidad = input("  Cantidad    : ").strip()
    precio = input("  Precio      : ").strip()
    categoria = input("  Categoria   : ").strip()

    exito, mensaje = mod_backend.agregar_producto(
        conexion, nombre, descripcion, cantidad, precio, categoria
    )
    prefijo = "[OK]" if exito else "[ERROR]"
    print(f"\n{prefijo} {mensaje}")
    pausar_pantalla()


def vista_consultar_productos(conexion):
    """
    Recupera y muestra en pantalla el inventario completo de productos.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
    """
    limpiar_pantalla()
    mostrar_encabezado("2. LISTADO GENERAL DE PRODUCTOS")

    exito, resultado = mod_backend.obtener_productos(conexion)
    if exito:
        mostrar_tabla_productos(resultado)
    else:
        print(f"\n[ERROR] {resultado}")

    pausar_pantalla()


def vista_buscar_producto(conexion):
    """
    Permite buscar productos por ID exacto o por coincidencia parcial en el nombre.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
    """
    limpiar_pantalla()
    mostrar_encabezado("3. BUSCAR PRODUCTO")
    print("Seleccione el criterio de busqueda:")
    print("  1. Buscar por ID exacto")
    print("  2. Buscar por coincidencia en el nombre")
    print("-" * 78)

    sub_opcion = input("Opcion de busqueda (1-2): ").strip()

    match sub_opcion:
        case "1":
            entrada_id = input("\nIngrese el ID numerico del producto: ").strip()
            try:
                producto_id = int(entrada_id)
            except ValueError:
                print("\n[ERROR] El ID debe ser un numero entero valido.")
                pausar_pantalla()
                return

            exito, resultado = mod_backend.buscar_producto_por_id(conexion, producto_id)
            if not exito:
                print(f"\n[ERROR] {resultado}")
            elif resultado is None:
                print(f"\n[INFO] No se encontro ningun producto con el ID {producto_id}.")
            else:
                mostrar_tabla_productos([resultado])

        case "2":
            termino = input("\nIngrese el texto a buscar en el nombre: ").strip()
            if termino == "":
                print("\n[ERROR] Debe ingresar al menos un caracter para realizar la busqueda.")
                pausar_pantalla()
                return

            exito, resultado = mod_backend.buscar_productos_por_nombre(conexion, termino)
            if exito:
                mostrar_tabla_productos(resultado)
            else:
                print(f"\n[ERROR] {resultado}")

        case _:
            print("\n[ERROR] Criterio de busqueda no valido. Seleccione 1 o 2.")

    pausar_pantalla()


def vista_modificar_producto(conexion):
    """
    Solicita un ID existente y permite actualizar su cantidad y su precio.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
    """
    limpiar_pantalla()
    mostrar_encabezado("4. MODIFICAR PRODUCTO (CANTIDAD Y PRECIO)")

    entrada_id = input("Ingrese el ID del producto a modificar: ").strip()
    try:
        producto_id = int(entrada_id)
    except ValueError:
        print("\n[ERROR] El ID debe ser un numero entero valido.")
        pausar_pantalla()
        return

    exito_busqueda, producto = mod_backend.buscar_producto_por_id(conexion, producto_id)
    if not exito_busqueda:
        print(f"\n[ERROR] {producto}")
        pausar_pantalla()
        return

    if producto is None:
        print(f"\n[ERROR] No existe ningun producto registrado con el ID {producto_id}.")
        pausar_pantalla()
        return

    print("\nRegistro actual seleccionado:")
    mostrar_tabla_productos([producto])

    print("\nIngrese los nuevos valores:")
    nueva_cantidad = input("  Nueva cantidad : ").strip()
    nuevo_precio = input("  Nuevo precio   : ").strip()

    exito_mod, mensaje = mod_backend.modificar_producto(
        conexion, producto_id, nueva_cantidad, nuevo_precio
    )
    prefijo = "[OK]" if exito_mod else "[ERROR]"
    print(f"\n{prefijo} {mensaje}")
    pausar_pantalla()


def vista_eliminar_producto(conexion):
    """
    Solicita un ID, muestra el registro afectado y pide confirmacion 's/n' antes de borrar.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
    """
    limpiar_pantalla()
    mostrar_encabezado("5. ELIMINAR PRODUCTO")

    entrada_id = input("Ingrese el ID del producto a eliminar: ").strip()
    try:
        producto_id = int(entrada_id)
    except ValueError:
        print("\n[ERROR] El ID debe ser un numero entero valido.")
        pausar_pantalla()
        return

    exito_busqueda, producto = mod_backend.buscar_producto_por_id(conexion, producto_id)
    if not exito_busqueda:
        print(f"\n[ERROR] {producto}")
        pausar_pantalla()
        return

    if producto is None:
        print(f"\n[ERROR] No existe ningun producto registrado con el ID {producto_id}.")
        pausar_pantalla()
        return

    print("\nProducto seleccionado para eliminar:")
    mostrar_tabla_productos([producto])

    confirmacion = input(
        f"\nConfirma que desea eliminar el producto con ID {producto_id}? (s/n): "
    ).strip().lower()

    match confirmacion:
        case "s":
            exito_del, mensaje = mod_backend.eliminar_producto(conexion, producto_id)
            prefijo = "[OK]" if exito_del else "[ERROR]"
            print(f"\n{prefijo} {mensaje}")
        case "n":
            print("\n[INFO] Operacion cancelada por el usuario. No se realizaron cambios.")
        case _:
            print("\n[ERROR] Respuesta invalida (debe ingresar 's' o 'n'). Operacion cancelada.")

    pausar_pantalla()


def vista_reporte_bajo_stock(conexion):
    """
    Solicita un umbral numerico y lista los productos con cantidad menor o igual a dicho valor.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
    """
    limpiar_pantalla()
    mostrar_encabezado("6. REPORTE DE BAJO STOCK")

    entrada_umbral = input(
        "Ingrese el umbral maximo de stock a consultar (cantidad <= umbral): "
    ).strip()
    try:
        umbral = int(entrada_umbral)
    except ValueError:
        print("\n[ERROR] El umbral debe ser un numero entero valido.")
        pausar_pantalla()
        return

    if umbral < 0:
        print("\n[ERROR] El umbral de stock no puede ser un numero negativo.")
        pausar_pantalla()
        return

    exito, resultado = mod_backend.obtener_productos_bajo_stock(conexion, umbral)
    if exito:
        print(f"\nProductos con stock menor o igual a {umbral} unidades:")
        mostrar_tabla_productos(resultado)
    else:
        print(f"\n[ERROR] {resultado}")

    pausar_pantalla()


def procesar_opcion_menu(conexion, opcion):
    """
    Evalua la opcion seleccionada en el menu principal mediante estructura match-case.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
        opcion (str): Opcion ingresada por el usuario.

    Returns:
        bool: True para mantener activo el bucle principal; False para finalizar el programa.
    """
    match opcion:
        case "1":
            vista_agregar_producto(conexion)
            return True
        case "2":
            vista_consultar_productos(conexion)
            return True
        case "3":
            vista_buscar_producto(conexion)
            return True
        case "4":
            vista_modificar_producto(conexion)
            return True
        case "5":
            vista_eliminar_producto(conexion)
            return True
        case "6":
            vista_reporte_bajo_stock(conexion)
            return True
        case "7":
            limpiar_pantalla()
            mostrar_encabezado("7. SALIDA DEL SISTEMA")
            print("\nCerrando recursos de base de datos de forma segura...")
            return False
        case _:
            print("\n[ERROR] Opcion invalida. Por favor, ingrese un numero del 1 al 7.")
            pausar_pantalla()
            return True
