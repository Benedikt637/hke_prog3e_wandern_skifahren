class ProjectInfo:
    def status(self):
        self.name = "Wander Routen Finder"
        self.version = "1.0.0"
        self.description = "Eine APP zum finden von Wanderrouten in der Umgebung"
        self.developers = ["Simon Trommer", "Benedikt Rosenstetter", "Tobias Reisle", "Luis Wehrmann"]
        self.product_owner = "Benedikt Rosenstetter"
        self.tags = ["streamlit", "folium", "pandas", "geopandas", "streamlit-folium", "geopy", "st_aggrid"]
        self.testing_tags = ["unittest", "coverage", "black", "isort", "pylint", "pyright"]

        print("")
        print("======================================================================================")
        print(f"App-Name: {self.name}")
        print(f"Version: {self.version}")
        print(f"Beschreibung: {self.description}")
        print(f"Entwickler: {self.developers}")
        print(f"Produkt Owner: {self.product_owner}")
        print(f"Tags: {self.tags}")
        print(f"Testing Tags: {self.testing_tags}")
        print("======================================================================================")
        print("")


if __name__ == "__main__":
    app = ProjectInfo()
    app.status()
