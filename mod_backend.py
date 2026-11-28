"""
Modulo de logica de datos y persistencia (Backend).

Gestiona la conexion a la base de datos SQLite 'inventario.db', la creacion
de la tabla 'productos' bajo modo STRICT y todas las operaciones CRUD
mediante consultas parametrizadas y control de transacciones.
"""

import os
import sqlite3

# Garantiza que la ruta de ejecucion coincida con el directorio del proyecto
os.chdir(os.path.dirname(os.path.abspath(__file__)))

DB_NAME = "inventario.db"


def conectar_db():
    """
    Establece y retorna una conexion activa con la base de datos SQLite.

    Returns:
        sqlite3.Connection: Objeto de conexion a 'inventario.db'.

    Raises:
        sqlite3.Error: Si ocurre un fallo al abrir o crear el archivo de base de datos.
    """
    return sqlite3.connect(DB_NAME)


def cerrar_conexion(conexion):
    """
    Cierra de forma segura una conexion activa a la base de datos.

    Si existen cambios pendientes sin confirmar, realiza un rollback preventivo
    antes de liberar el recurso.

    Args:
        conexion (sqlite3.Connection | None): Conexion activa a cerrar.
    """
    if conexion is not None:
        try:
            if conexion.in_transaction:
                conexion.rollback()
            conexion.close()
        except sqlite3.Error as error:
            print(f"[ERROR] No se pudo cerrar la conexion correctamente: {error}")


def inicializar_db(conexion):
    """
    Crea la tabla 'productos' con las restricciones exactas de la catedra si no existe.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.

    Returns:
        tuple[bool, str]: Par (exito, mensaje) indicando el resultado de la operacion.
    """
    sentencia_sql = """
    CREATE TABLE IF NOT EXISTS "productos" (
        "id" INTEGER NOT NULL UNIQUE,
        "nombre" TEXT NOT NULL CHECK((trim("nombre") <> '' AND trim("nombre") GLOB '[A-Za-z0-9]*') AND length("nombre") <= 30),
        "descripcion" TEXT,
        "cantidad" INTEGER NOT NULL CHECK(("cantidad" >= 0)),
        "precio" REAL NOT NULL CHECK(("precio" > 0)),
        "categoria" TEXT,
        PRIMARY KEY("id" AUTOINCREMENT)
    ) STRICT;
    """
    try:
        cursor = conexion.cursor()
        cursor.execute(sentencia_sql)
        conexion.commit()
        return True, "Base de datos verificada e inicializada correctamente."
    except sqlite3.Error as error:
        conexion.rollback()
        return False, f"Error critico al inicializar la base de datos: {error}"


def agregar_producto(conexion, nombre, descripcion, cantidad, precio, categoria):
    """
    Inserta un nuevo producto en la tabla 'productos'.

    La validacion de tipos (STRICT) y reglas de dominio (CHECK) es delegada
    directamente al motor SQLite, capturando sqlite3.IntegrityError.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
        nombre (str): Nombre del producto.
        descripcion (str): Descripcion opcional del producto.
        cantidad (str | int): Stock inicial del producto.
        precio (str | float): Precio unitario del producto.
        categoria (str): Categoria del producto.

    Returns:
        tuple[bool, str]: Par (exito, mensaje_resultado).
    """
    sentencia_sql = """
    INSERT INTO "productos" ("nombre", "descripcion", "cantidad", "precio", "categoria")
    VALUES (?, ?, ?, ?, ?);
    """
    try:
        cursor = conexion.cursor()
        cursor.execute(
            sentencia_sql,
            (nombre, descripcion, cantidad, precio, categoria),
        )
        conexion.commit()
        nuevo_id = cursor.lastrowid
        return True, f"Producto registrado con exito (ID asignado: {nuevo_id})."
    except sqlite3.IntegrityError as error:
        conexion.rollback()
        mensaje = (
            "Datos invalidos rechazados por la base de datos.\n"
            "  Verifique las siguientes reglas obligatorias:\n"
            "  - Nombre: obligatorio, debe iniciar con letra o numero ASCII y tener hasta 30 caracteres.\n"
            "  - Cantidad: numero entero mayor o igual a 0.\n"
            "  - Precio: valor numerico mayor a 0 (use punto para decimales).\n"
            f"  [Detalle tecnico SQLite: {error}]"
        )
        return False, mensaje
    except sqlite3.Error as error:
        conexion.rollback()
        return False, f"Error de base de datos al registrar el producto: {error}"


def obtener_productos(conexion):
    """
    Recupera el listado completo de productos ordenados por ID ascendente.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.

    Returns:
        tuple[bool, list | str]: (True, lista_de_tuplas) o (False, mensaje_error).
    """
    sentencia_sql = """
    SELECT "id", "nombre", "descripcion", "cantidad", "precio", "categoria"
    FROM "productos"
    ORDER BY "id" ASC;
    """
    try:
        cursor = conexion.cursor()
        cursor.execute(sentencia_sql)
        registros = cursor.fetchall()
        return True, registros
    except sqlite3.Error as error:
        return False, f"Error al consultar el listado de productos: {error}"


def buscar_producto_por_id(conexion, producto_id):
    """
    Busca un producto especifico segun su identificador unico (ID).

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
        producto_id (int): Identificador numerico del producto.

    Returns:
        tuple[bool, tuple | None | str]: (True, fila_o_None) o (False, mensaje_error).
    """
    sentencia_sql = """
    SELECT "id", "nombre", "descripcion", "cantidad", "precio", "categoria"
    FROM "productos"
    WHERE "id" = ?;
    """
    try:
        cursor = conexion.cursor()
        cursor.execute(sentencia_sql, (producto_id,))
        registro = cursor.fetchone()
        return True, registro
    except sqlite3.Error as error:
        return False, f"Error al buscar el producto por ID: {error}"


def buscar_productos_por_nombre(conexion, texto_busqueda):
    """
    Busca productos cuyo nombre contenga parcialmente el texto indicado (LIKE).

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
        texto_busqueda (str): Subcadena a buscar dentro del campo nombre.

    Returns:
        tuple[bool, list | str]: (True, lista_de_tuplas) o (False, mensaje_error).
    """
    sentencia_sql = """
    SELECT "id", "nombre", "descripcion", "cantidad", "precio", "categoria"
    FROM "productos"
    WHERE "nombre" LIKE ?
    ORDER BY "id" ASC;
    """
    patron = f"%{texto_busqueda}%"
    try:
        cursor = conexion.cursor()
        cursor.execute(sentencia_sql, (patron,))
        registros = cursor.fetchall()
        return True, registros
    except sqlite3.Error as error:
        return False, f"Error al buscar productos por nombre: {error}"


def modificar_producto(conexion, producto_id, nueva_cantidad, nuevo_precio):
    """
    Actualiza la cantidad y el precio de un producto existente identificado por ID.

    La validacion de tipos y rangos es controlada por las restricciones STRICT y CHECK
    de SQLite mediante la captura de sqlite3.IntegrityError.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
        producto_id (int): ID del producto a actualizar.
        nueva_cantidad (str | int): Nuevo stock disponible.
        nuevo_precio (str | float): Nuevo precio unitario.

    Returns:
        tuple[bool, str]: Par (exito, mensaje_resultado).
    """
    sentencia_sql = """
    UPDATE "productos"
    SET "cantidad" = ?, "precio" = ?
    WHERE "id" = ?;
    """
    try:
        cursor = conexion.cursor()
        cursor.execute(sentencia_sql, (nueva_cantidad, nuevo_precio, producto_id))
        if cursor.rowcount == 0:
            conexion.rollback()
            return False, f"No existe ningun producto registrado con el ID {producto_id}."
        conexion.commit()
        return True, f"Producto con ID {producto_id} actualizado correctamente."
    except sqlite3.IntegrityError as error:
        conexion.rollback()
        mensaje = (
            "Actualizacion rechazada por las reglas de integridad de la base de datos.\n"
            "  Verifique las siguientes condiciones:\n"
            "  - Cantidad: numero entero mayor o igual a 0.\n"
            "  - Precio: valor numerico mayor a 0 (use punto para decimales).\n"
            f"  [Detalle tecnico SQLite: {error}]"
        )
        return False, mensaje
    except sqlite3.Error as error:
        conexion.rollback()
        return False, f"Error de base de datos al modificar el producto: {error}"


def eliminar_producto(conexion, producto_id):
    """
    Elimina de forma permanente un producto de la base de datos segun su ID.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
        producto_id (int): ID del producto a eliminar.

    Returns:
        tuple[bool, str]: Par (exito, mensaje_resultado).
    """
    sentencia_sql = """
    DELETE FROM "productos"
    WHERE "id" = ?;
    """
    try:
        cursor = conexion.cursor()
        cursor.execute(sentencia_sql, (producto_id,))
        if cursor.rowcount == 0:
            conexion.rollback()
            return False, f"No se encontro ningun producto con el ID {producto_id}."
        conexion.commit()
        return True, f"Producto con ID {producto_id} eliminado correctamente."
    except sqlite3.Error as error:
        conexion.rollback()
        return False, f"Error de base de datos al eliminar el producto: {error}"


def obtener_productos_bajo_stock(conexion, umbral):
    """
    Obtiene todos los productos cuya cantidad sea menor o igual al umbral especificado.

    Args:
        conexion (sqlite3.Connection): Conexion activa a la base de datos.
        umbral (int): Cantidad maxima de stock a incluir en el reporte.

    Returns:
        tuple[bool, list | str]: (True, lista_de_tuplas) o (False, mensaje_error).
    """
    sentencia_sql = """
    SELECT "id", "nombre", "descripcion", "cantidad", "precio", "categoria"
    FROM "productos"
    WHERE "cantidad" <= ?
    ORDER BY "cantidad" ASC, "id" ASC;
    """
    try:
        cursor = conexion.cursor()
        cursor.execute(sentencia_sql, (umbral,))
        registros = cursor.fetchall()
        return True, registros
    except sqlite3.Error as error:
        return False, f"Error al generar el reporte de bajo stock: {error}"
