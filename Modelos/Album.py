from datetime import date


class Album:
    def __init__(self, id, titulo, anio_lanzamiento, id_banda, banda_nombre=None):
        self.id = id
        self.titulo = titulo
        self.anio_lanzamiento = anio_lanzamiento
        self.id_banda = id_banda
        self.banda_nombre = banda_nombre

    def antiguedad(self):
        return date.today().year - self.anio_lanzamiento

    def es_clasico(self):
        return self.anio_lanzamiento <= 2000

    def a_diccionario(self):
        return {
            "ID": self.id,
            "Titulo": self.titulo,
            "Anio de lanzamiento": self.anio_lanzamiento,
            "Banda": self.banda_nombre or self.id_banda,
            "Antiguedad": self.antiguedad(),
            "Clasico": "Si" if self.es_clasico() else "No",
        }
