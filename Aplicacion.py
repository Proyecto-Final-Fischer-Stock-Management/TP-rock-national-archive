from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from Datos.BaseDeDatos import (
    actualizar_album,
    actualizar_banda,
    actualizar_festival,
    crear_album,
    crear_banda,
    crear_festival,
    eliminar_album,
    eliminar_banda,
    eliminar_festival,
    inicializar_base_datos,
    listar_albumes,
    listar_bandas,
    listar_festivales,
    obtener_conexion,
    obtener_album_por_id,
    obtener_banda_por_id,
    obtener_festival_por_id,
)
from Modelos.Album import Album
from Modelos.Banda import Banda
from Modelos.Festival import Festival


ANIO_ACTUAL = date.today().year
RUTA_CSV_BANDAS = Path(__file__).resolve().parent / "Datos" / "bandas_rock.csv"


def convertir_bandas(registros):
    bandas = []
    for registro in registros:
        bandas.append(
            Banda(
                registro["id"],
                registro["nombre"],
                registro["subgenero"],
                registro["anio_formacion"],
            )
        )
    return bandas


def convertir_albumes(registros):
    albumes = []
    for registro in registros:
        albumes.append(
            Album(
                registro["id"],
                registro["titulo"],
                registro["anio_lanzamiento"],
                registro["id_banda"],
                registro.get("banda_nombre"),
            )
        )
    return albumes


def convertir_festivales(registros):
    festivales = []
    for registro in registros:
        festivales.append(
            Festival(
                registro["id"],
                registro["nombre_festival"],
                registro["provincia"],
                registro["id_banda_headliner"],
                registro.get("headliner_nombre"),
            )
        )
    return festivales


def mostrar_tabla(objetos):
    datos = []
    for objeto in objetos:
        datos.append(objeto.a_diccionario())

    if datos:
        st.dataframe(datos, width="stretch")
    else:
        st.info("No hay datos para mostrar.")


def validar_texto(valor, nombre_campo):
    if not valor.strip():
        st.error(f"El campo {nombre_campo} no puede estar vacío.")
        return False
    return True


def opciones_bandas():
    bandas = listar_bandas()
    return {f'{banda["id"]} - {banda["nombre"]}': banda["id"] for banda in bandas}


def seleccionar_banda(texto, clave):
    opciones = opciones_bandas()
    if not opciones:
        st.warning("Primero hay que cargar al menos una banda.")
        return None
    seleccion = st.selectbox(texto, list(opciones.keys()), key=clave)
    return opciones[seleccion]


def importar_bandas_desde_csv(ruta_csv=RUTA_CSV_BANDAS):
    datos = pd.read_csv(ruta_csv)
    nombres_existentes = {banda["nombre"].strip().lower() for banda in listar_bandas()}
    cantidad_importada = 0

    for _, fila in datos.iterrows():
        nombre = str(fila["nombre"]).strip()
        subgenero = str(fila["subgenero"]).strip()
        anio_formacion = int(fila["anio_formacion"])

        if nombre.lower() not in nombres_existentes:
            crear_banda(nombre, subgenero, anio_formacion)
            nombres_existentes.add(nombre.lower())
            cantidad_importada += 1

    return cantidad_importada, len(datos)


def calcular_estadisticas_bandas():
    with obtener_conexion() as conexion:
        datos = pd.read_sql(
            "SELECT nombre, subgenero, anio_formacion FROM bandas;",
            conexion,
        )

    if datos.empty:
        return datos, None

    anios = datos["anio_formacion"].dropna()
    moda = anios.mode()
    estadisticas = {
        "media": anios.mean(),
        "mediana": anios.median(),
        "moda": moda.iloc[0] if not moda.empty else None,
    }
    return datos, estadisticas


def interpretar_estadisticas(media, mediana, moda):
    diferencia = abs(media - mediana)
    if diferencia <= 3:
        relacion = "La media y la mediana son parecidas, entonces los años de formación están bastante equilibrados."
    else:
        relacion = "La media y la mediana están algo separadas, entonces hay bandas muy antiguas o muy nuevas que mueven el promedio."

    return (
        f"{relacion} La moda es {int(moda)}, lo que muestra que ese año se repite más que los demás "
        "en el conjunto de bandas cargadas."
    )


def seccion_bandas():
    st.header("Bandas y Artistas")

    registros = listar_bandas()
    bandas = convertir_bandas(registros)
    subgeneros = sorted({banda.subgenero for banda in bandas})
    filtro = st.selectbox("Filtrar por subgénero", ["Todos"] + subgeneros)
    bandas_filtradas = [banda for banda in bandas if filtro == "Todos" or banda.subgenero == filtro]
    mostrar_tabla(bandas_filtradas)

    st.subheader("Agregar banda")
    with st.form("form_crear_banda"):
        nombre = st.text_input("Nombre")
        subgenero = st.text_input("Subgénero")
        anio_formacion = st.number_input("Año de formación", min_value=1900, max_value=ANIO_ACTUAL, step=1)
        enviar = st.form_submit_button("Guardar banda")

    if enviar:
        if validar_texto(nombre, "Nombre") and validar_texto(subgenero, "Subgénero"):
            crear_banda(nombre.strip(), subgenero.strip(), int(anio_formacion))
            st.success("Banda cargada correctamente.")
            st.rerun()

    st.subheader("Modificar banda por ID")
    id_editar = st.number_input("ID de banda a modificar", min_value=1, step=1, key="id_editar_banda")
    banda_encontrada = obtener_banda_por_id(int(id_editar))
    if banda_encontrada:
        with st.form("form_editar_banda"):
            nuevo_nombre = st.text_input("Nuevo nombre", value=banda_encontrada["nombre"])
            nuevo_subgenero = st.text_input("Nuevo subgénero", value=banda_encontrada["subgenero"])
            nuevo_anio = st.number_input(
                "Nuevo año de formación",
                min_value=1900,
                max_value=ANIO_ACTUAL,
                value=banda_encontrada["anio_formacion"],
                step=1,
            )
            actualizar = st.form_submit_button("Actualizar banda")

        if actualizar:
            if validar_texto(nuevo_nombre, "Nombre") and validar_texto(nuevo_subgenero, "Subgénero"):
                actualizar_banda(int(id_editar), nuevo_nombre.strip(), nuevo_subgenero.strip(), int(nuevo_anio))
                st.success("Banda actualizada correctamente.")
                st.rerun()
    else:
        st.info("No existe una banda con ese ID.")

    st.subheader("Eliminar banda por ID")
    id_eliminar = st.number_input("ID de banda a eliminar", min_value=1, step=1, key="id_eliminar_banda")
    if st.button("Eliminar banda"):
        try:
            filas = eliminar_banda(int(id_eliminar))
            if filas:
                st.success("Banda eliminada correctamente.")
                st.rerun()
            else:
                st.error("No existe una banda con ese ID.")
        except Exception:
            st.error("No se puede eliminar una banda asociada a álbumes o festivales.")


def seccion_albumes():
    st.header("Catálogo de Álbumes")

    registros = listar_albumes()
    albumes = convertir_albumes(registros)
    bandas_disponibles = sorted({album.banda_nombre for album in albumes if album.banda_nombre})
    filtro = st.selectbox("Filtrar por banda", ["Todas"] + bandas_disponibles)
    albumes_filtrados = [album for album in albumes if filtro == "Todas" or album.banda_nombre == filtro]
    mostrar_tabla(albumes_filtrados)

    st.subheader("Agregar álbum")
    id_banda = seleccionar_banda("Banda del álbum", "banda_crear_album")
    with st.form("form_crear_album"):
        titulo = st.text_input("Título")
        anio_lanzamiento = st.number_input("Año de lanzamiento", min_value=1900, max_value=ANIO_ACTUAL, step=1)
        enviar = st.form_submit_button("Guardar álbum")

    if enviar and id_banda:
        if validar_texto(titulo, "Título"):
            crear_album(titulo.strip(), int(anio_lanzamiento), id_banda)
            st.success("Álbum cargado correctamente.")
            st.rerun()

    st.subheader("Modificar álbum por ID")
    id_editar = st.number_input("ID de álbum a modificar", min_value=1, step=1, key="id_editar_album")
    album_encontrado = obtener_album_por_id(int(id_editar))
    if album_encontrado:
        id_banda_edicion = seleccionar_banda("Nueva banda del álbum", "banda_editar_album")
        with st.form("form_editar_album"):
            nuevo_titulo = st.text_input("Nuevo título", value=album_encontrado["titulo"])
            nuevo_anio = st.number_input(
                "Nuevo año de lanzamiento",
                min_value=1900,
                max_value=ANIO_ACTUAL,
                value=album_encontrado["anio_lanzamiento"],
                step=1,
            )
            actualizar = st.form_submit_button("Actualizar álbum")

        if actualizar and id_banda_edicion:
            if validar_texto(nuevo_titulo, "Título"):
                actualizar_album(int(id_editar), nuevo_titulo.strip(), int(nuevo_anio), id_banda_edicion)
                st.success("Álbum actualizado correctamente.")
                st.rerun()
    else:
        st.info("No existe un álbum con ese ID.")

    st.subheader("Eliminar álbum por ID")
    id_eliminar = st.number_input("ID de álbum a eliminar", min_value=1, step=1, key="id_eliminar_album")
    if st.button("Eliminar álbum"):
        filas = eliminar_album(int(id_eliminar))
        if filas:
            st.success("Álbum eliminado correctamente.")
            st.rerun()
        else:
            st.error("No existe un álbum con ese ID.")


def seccion_festivales():
    st.header("Registro de Festivales")

    registros = listar_festivales()
    festivales = convertir_festivales(registros)
    provincias = sorted({festival.provincia for festival in festivales})
    filtro = st.selectbox("Filtrar por provincia", ["Todas"] + provincias)
    festivales_filtrados = [festival for festival in festivales if filtro == "Todas" or festival.provincia == filtro]
    mostrar_tabla(festivales_filtrados)

    st.subheader("Agregar festival")
    id_headliner = seleccionar_banda("Banda headliner", "banda_crear_festival")
    with st.form("form_crear_festival"):
        nombre_festival = st.text_input("Nombre del festival")
        provincia = st.text_input("Provincia")
        enviar = st.form_submit_button("Guardar festival")

    if enviar and id_headliner:
        if validar_texto(nombre_festival, "Nombre del festival") and validar_texto(provincia, "Provincia"):
            crear_festival(nombre_festival.strip(), provincia.strip(), id_headliner)
            st.success("Festival cargado correctamente.")
            st.rerun()

    st.subheader("Modificar festival por ID")
    id_editar = st.number_input("ID de festival a modificar", min_value=1, step=1, key="id_editar_festival")
    festival_encontrado = obtener_festival_por_id(int(id_editar))
    if festival_encontrado:
        id_headliner_edicion = seleccionar_banda("Nuevo headliner", "banda_editar_festival")
        with st.form("form_editar_festival"):
            nuevo_nombre = st.text_input("Nuevo nombre del festival", value=festival_encontrado["nombre_festival"])
            nueva_provincia = st.text_input("Nueva provincia", value=festival_encontrado["provincia"])
            actualizar = st.form_submit_button("Actualizar festival")

        if actualizar and id_headliner_edicion:
            if validar_texto(nuevo_nombre, "Nombre del festival") and validar_texto(nueva_provincia, "Provincia"):
                actualizar_festival(int(id_editar), nuevo_nombre.strip(), nueva_provincia.strip(), id_headliner_edicion)
                st.success("Festival actualizado correctamente.")
                st.rerun()
    else:
        st.info("No existe un festival con ese ID.")

    st.subheader("Eliminar festival por ID")
    id_eliminar = st.number_input("ID de festival a eliminar", min_value=1, step=1, key="id_eliminar_festival")
    if st.button("Eliminar festival"):
        filas = eliminar_festival(int(id_eliminar))
        if filas:
            st.success("Festival eliminado correctamente.")
            st.rerun()
        else:
            st.error("No existe un festival con ese ID.")


def seccion_estadisticas():
    st.header("Estadísticas")
    st.write("Análisis de tendencia central sobre el año de formación de las bandas.")

    st.subheader("Importar dataset CSV")
    st.write(f"Archivo usado: `{RUTA_CSV_BANDAS.name}`")
    if st.button("Importar bandas desde CSV"):
        cantidad_importada, total_filas = importar_bandas_desde_csv()
        st.success(f"Se importaron {cantidad_importada} bandas nuevas de {total_filas} filas del CSV.")
        if cantidad_importada == 0:
            st.info("No se agregaron filas porque esas bandas ya estaban cargadas.")

    datos, estadisticas = calcular_estadisticas_bandas()
    if estadisticas is None:
        st.info("Todavía no hay bandas cargadas para analizar.")
        return

    st.subheader("Datos analizados")
    st.dataframe(datos, width="stretch")

    st.subheader("Medidas de tendencia central")
    col_media, col_mediana, col_moda = st.columns(3)
    col_media.metric("Media", f"{estadisticas['media']:.2f}")
    col_mediana.metric("Mediana", f"{estadisticas['mediana']:.0f}")
    col_moda.metric("Moda", f"{int(estadisticas['moda'])}")

    st.subheader("Interpretación")
    st.write(
        interpretar_estadisticas(
            estadisticas["media"],
            estadisticas["mediana"],
            estadisticas["moda"],
        )
    )


def main():
    st.set_page_config(page_title="Rock Nacional Archive", layout="wide")
    inicializar_base_datos()

    st.title("Rock Nacional Archive")
    st.sidebar.title("Menú de navegación")
    opcion = st.sidebar.radio(
        "Seleccionar sección",
        ["Bandas y Artistas", "Catálogo de Álbumes", "Registro de Festivales", "Estadísticas"],
    )

    if opcion == "Bandas y Artistas":
        seccion_bandas()
    elif opcion == "Catálogo de Álbumes":
        seccion_albumes()
    elif opcion == "Registro de Festivales":
        seccion_festivales()
    else:
        seccion_estadisticas()


if __name__ == "__main__":
    main()
