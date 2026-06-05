from datetime import date


class Banda:
    def __init__(self, id, nombre, subgenero, anio_formacion):
        self.id = id
        self.nombre = nombre
        self.subgenero = subgenero
        self.anio_formacion = anio_formacion

    def anios_de_trayectoria(self):
        return date.today().year - self.anio_formacion

    def es_leyenda(self):
        return self.anios_de_trayectoria() >= 30

    def a_diccionario(self):
        return {
            "ID": self.id,
            "Nombre": self.nombre,
            "Subgenero": self.subgenero,
            "Anio de formacion": self.anio_formacion,
            "Trayectoria": self.anios_de_trayectoria(),
            "Leyenda": "Si" if self.es_leyenda() else "No",
        }
