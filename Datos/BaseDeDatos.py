import sqlite3
from pathlib import Path


RUTA_BASE_DATOS = Path(__file__).resolve().parent.parent / "rock_argentino.db"


def obtener_conexion():
    conexion = sqlite3.connect(RUTA_BASE_DATOS)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON;")
    return conexion


def inicializar_base_datos():
    with obtener_conexion() as conexion:
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS bandas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                subgenero TEXT,
                anio_formacion INTEGER
            );
            """
        )
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS albumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                anio_lanzamiento INTEGER,
                id_banda INTEGER,
                FOREIGN KEY (id_banda) REFERENCES bandas(id)
            );
            """
        )
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS festivales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_festival TEXT NOT NULL,
                provincia TEXT,
                id_banda_headliner INTEGER,
                FOREIGN KEY (id_banda_headliner) REFERENCES bandas(id)
            );
            """
        )
        cantidad_bandas = conexion.execute("SELECT COUNT(*) FROM bandas;").fetchone()[0]
        if cantidad_bandas == 0:
            conexion.executemany(
                "INSERT INTO bandas (nombre, subgenero, anio_formacion) VALUES (?, ?, ?);",
                [
                    ("Seru Giran", "Rock Progresivo", 1978),
                    ("Soda Stereo", "New Wave/Rock", 1982),
                    ("Patricio Rey y sus Redonditos de Ricota", "Rock Alternativo", 1976),
                ],
            )


def crear_banda(nombre, subgenero, anio_formacion):
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            "INSERT INTO bandas (nombre, subgenero, anio_formacion) VALUES (?, ?, ?);",
            (nombre, subgenero, anio_formacion),
        )
        return cursor.lastrowid


def listar_bandas():
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            "SELECT id, nombre, subgenero, anio_formacion FROM bandas;"
        ).fetchall()
        return [dict(fila) for fila in filas]


def obtener_banda_por_id(id_banda):
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            "SELECT id, nombre, subgenero, anio_formacion FROM bandas WHERE id = ?;",
            (id_banda,),
        ).fetchone()
        return dict(fila) if fila else None


def actualizar_banda(id_banda, nombre, subgenero, anio_formacion):
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            "UPDATE bandas SET nombre = ?, subgenero = ?, anio_formacion = ? WHERE id = ?;",
            (nombre, subgenero, anio_formacion, id_banda),
        )
        return cursor.rowcount


def eliminar_banda(id_banda):
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            "DELETE FROM bandas WHERE id = ?;",
            (id_banda,),
        )
        return cursor.rowcount


def crear_album(titulo, anio_lanzamiento, id_banda):
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            "INSERT INTO albumes (titulo, anio_lanzamiento, id_banda) VALUES (?, ?, ?);",
            (titulo, anio_lanzamiento, id_banda),
        )
        return cursor.lastrowid


def listar_albumes():
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            "SELECT al.id, al.titulo, al.anio_lanzamiento, al.id_banda, b.nombre AS banda_nombre FROM albumes al INNER JOIN bandas b ON al.id_banda = b.id;"
        ).fetchall()
        return [dict(fila) for fila in filas]


def obtener_album_por_id(id_album):
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            "SELECT id, titulo, anio_lanzamiento, id_banda FROM albumes WHERE id = ?;",
            (id_album,),
        ).fetchone()
        return dict(fila) if fila else None


def listar_albumes_por_banda(id_banda):
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            "SELECT id, titulo, anio_lanzamiento FROM albumes WHERE id_banda = ?;",
            (id_banda,),
        ).fetchall()
        return [dict(fila) for fila in filas]


def actualizar_album(id_album, titulo, anio_lanzamiento, id_banda):
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            "UPDATE albumes SET titulo = ?, anio_lanzamiento = ?, id_banda = ? WHERE id = ?;",
            (titulo, anio_lanzamiento, id_banda, id_album),
        )
        return cursor.rowcount


def eliminar_album(id_album):
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            "DELETE FROM albumes WHERE id = ?;",
            (id_album,),
        )
        return cursor.rowcount


def crear_festival(nombre_festival, provincia, id_banda_headliner):
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            "INSERT INTO festivales (nombre_festival, provincia, id_banda_headliner) VALUES (?, ?, ?);",
            (nombre_festival, provincia, id_banda_headliner),
        )
        return cursor.lastrowid


def listar_festivales():
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            "SELECT f.id, f.nombre_festival, f.provincia, f.id_banda_headliner, b.nombre AS headliner_nombre FROM festivales f INNER JOIN bandas b ON f.id_banda_headliner = b.id;"
        ).fetchall()
        return [dict(fila) for fila in filas]


def obtener_festival_por_id(id_festival):
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            "SELECT id, nombre_festival, provincia, id_banda_headliner FROM festivales WHERE id = ?;",
            (id_festival,),
        ).fetchone()
        return dict(fila) if fila else None


def listar_festivales_por_headliner(id_banda_headliner):
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            "SELECT id, nombre_festival, provincia FROM festivales WHERE id_banda_headliner = ?;",
            (id_banda_headliner,),
        ).fetchall()
        return [dict(fila) for fila in filas]


def actualizar_festival(id_festival, nombre_festival, provincia, id_banda_headliner):
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            "UPDATE festivales SET nombre_festival = ?, provincia = ?, id_banda_headliner = ? WHERE id = ?;",
            (nombre_festival, provincia, id_banda_headliner, id_festival),
        )
        return cursor.rowcount


def eliminar_festival(id_festival):
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            "DELETE FROM festivales WHERE id = ?;",
            (id_festival,),
        )
        return cursor.rowcount
