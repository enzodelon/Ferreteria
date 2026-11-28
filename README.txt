==============================================================================
SISTEMA DE GESTION DE INVENTARIO - TRABAJO FINAL INTEGRADOR (TFI)
Curso   : Iniciacion a la programacion con Python - Talento Tech
Docente : Leandro Fazio
==============================================================================

1. DESCRIPCION DEL SISTEMA
--------------------------
Aplicacion de consola desarrollada en Python 3 puro para la administracion
integral del inventario de productos de un comercio. Permite registrar altas,
consultas generales, busquedas especificas, actualizaciones de stock y precio,
bajas con confirmacion y reportes de alerta por bajo stock.

La persistencia de datos se implementa sobre un motor relacional embebido
SQLite 3 ('inventario.db') utilizando tablas en modo STRICT, restricciones
declarativas CHECK, manejo explicito de transacciones (commit/rollback) y
consultas SQL parametrizadas ('?') para prevenir inyeccion SQL.


2. ARQUITECTURA MODULAR DEL PROYECTO
------------------------------------
El sistema se divide estrictamente en tres modulos de codigo y este manual:

  * tfi.py          : Punto de entrada exclusivo de la aplicacion. Fija el
                      directorio de trabajo actual, inicializa la conexion,
                      ejecuta el bucle principal en main() y asegura el cierre
                      de recursos al finalizar.
  * mod_backend.py  : Capa de acceso a datos (DAO/Backend). Contiene la
                      creacion de la tabla 'productos', las sentencias SQL
                      parametrizadas, las transacciones y la captura de
                      excepciones sqlite3.IntegrityError y sqlite3.Error.
  * mod_frontend.py : Capa de presentacion e interaccion con el usuario.
                      Implementa la limpieza de pantalla multiplataforma,
                      el menu con estructura match-case, pausas de lectura y
                      el formateo tabular alineado mediante f-strings.
  * inventario.db   : Archivo de base de datos SQLite generado automaticamente
                      en el mismo directorio del proyecto al iniciar tfi.py.
  * README.txt      : Manual tecnico y guia de uso para el usuario final.


3. REQUISITOS DE EJECUCION
--------------------------
  * Sistema Operativo : Windows, Linux o macOS.
  * Interprete Python : Python 3.10 o superior (requerido para la sentencia
                        estructural match-case).
  * Motor SQLite      : SQLite 3.37.0 o superior (incluido por defecto en las
                        distribuciones oficiales de Python 3.10+, necesario
                        para el soporte de tablas STRICT).
  * Dependencias      : Ninguna libreria externa. Se emplean unicamente los
                        modulos nativos 'sqlite3', 'os' y 'sys'.


4. INSTRUCCIONES DE INSTALACION Y EJECUCION
-------------------------------------------
1. Ubique los archivos 'tfi.py', 'mod_backend.py', 'mod_frontend.py' y
   'README.txt' dentro de una misma carpeta local.

2. Abra la carpeta en Visual Studio Code (o cualquier terminal del sistema).

3. Ejecute unicamente el archivo principal 'tfi.py':

   En Windows:
       python tfi.py

   En Linux / macOS:
       python3 tfi.py

   Nota: Gracias al uso de os.chdir(os.path.dirname(os.path.abspath(__file__))),
   la base de datos 'inventario.db' se creara y abrira siempre en la carpeta
   donde se encuentra 'tfi.py', sin importar desde que ruta se invoque.


5. GUIA DE USO DEL MENU PRINCIPAL (OPERACIONES CRUD)
----------------------------------------------------
Al iniciar el sistema se presentara un menu numerado del 1 al 7:

  [1] Agregar producto
      Solicita Nombre, Descripcion, Cantidad, Precio y Categoria.
      Reglas validadas directamente por el motor SQLite (STRICT + CHECK):
        - Nombre   : Obligatorio, maximo 30 caracteres, debe comenzar con un
                     caracter alfanumerico ASCII (A-Z, a-z, 0-9) y no puede
                     estar vacio ni contener solo espacios.
        - Cantidad : Numero entero mayor o igual a 0 (ej: 0, 15, 100).
        - Precio   : Numero real mayor a 0. Utilizar punto '.' para decimales
                     (ej: 1250.50).
        - Descripcion y Categoria: Texto libre opcional.

  [2] Consultar listado de productos
      Despliega una tabla alineada en texto plano con todos los productos
      registrados (ID, Nombre, Descripcion, Cantidad, Precio y Categoria)
      junto con el conteo total de articulos.

  [3] Buscar producto
      Ofrece dos modalidades de consulta:
        1. Por ID exacto: busca un unico registro mediante su clave primaria.
        2. Por nombre   : busca coincidencias parciales utilizando el operador
                          SQL LIKE (insensible a mayusculas/minusculas para
                          caracteres ASCII).

  [4] Modificar producto
      Solicita el ID del producto, verifica su existencia mostrando los datos
      actuales en pantalla y permite ingresar la nueva Cantidad y el nuevo
      Precio, aplicando las mismas validaciones de integridad de SQLite.

  [5] Eliminar producto
      Solicita el ID del producto, exhibe el registro correspondiente y exige
      confirmacion explicita ('s' para confirmar, 'n' para cancelar) antes de
      ejecutar el borrado definitivo en la base de datos.

  [6] Reporte de bajo stock
      Solicita un umbral numerico entero (>= 0) y lista ordenadamente todos
      los productos cuyo stock actual sea menor o igual a dicho umbral
      (cantidad <= umbral), facilitando la reposicion de mercaderia.

  [7] Salir
      Revierte cualquier transaccion inconclusa si la hubiera, cierra de forma
      segura la conexion activa con 'inventario.db' y finaliza la ejecucion.


6. SEGURIDAD Y MANEJO DE ERRORES
--------------------------------
  * Prevencion de SQL Injection: Todas las operaciones que reciben parametros
    del usuario utilizan marcadores posicionales '?' en el cursor de SQLite.
  * Integridad Declarativa: Las restricciones de tipos y rangos residen en el
    esquema SQL STRICT; Python captura sqlite3.IntegrityError, ejecuta
    rollback() y presenta un aviso claro sin interrumpir el programa.
  * Tolerancia a Fallos: Se captura sqlite3.Error ante cualquier inconveniente
    de entrada/salida y KeyboardInterrupt (Ctrl+C) para garantizar el cierre
    limpio de la base de datos en el bloque finally.
==============================================================================
Desarrollado por Enzo Matías Delon Perez