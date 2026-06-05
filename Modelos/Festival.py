class Festival:
    def __init__(self, id, nombre_festival, provincia, id_banda_headliner, headliner_nombre=None):
        self.id = id
        self.nombre_festival = nombre_festival
        self.provincia = provincia
        self.id_banda_headliner = id_banda_headliner
        self.headliner_nombre = headliner_nombre

    def esta_en_buenos_aires(self):
        return self.provincia.strip().lower() == "buenos aires"

    def descripcion_headliner(self):
        nombre = self.headliner_nombre or f"ID {self.id_banda_headliner}"
        return f"Headliner: {nombre}"

    def a_diccionario(self):
        return {
            "ID": self.id,
            "Festival": self.nombre_festival,
            "Provincia": self.provincia,
            "Headliner": self.headliner_nombre or self.id_banda_headliner,
            "Sede historica BA": "Si" if self.esta_en_buenos_aires() else "No",
            "Descripcion": self.descripcion_headliner(),
        }
