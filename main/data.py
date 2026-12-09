import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Any, Union, Protocol, Dict


# Helper function that safely converts different input types (int, float, comma or dot strings, None)
# into a float and falls back to a default value on invalid inputs
def _parse_float(value: Any, default: float = 0.0) -> float:
    # Catch None and booleans (in Python subclasses of int) so they are not parsed incorrectly
    if value is None or isinstance(value, bool):
        return default
    # Convert numeric values directly to float
    if isinstance(value, (int, float)):
        return float(value)
    # Clean up strings (replace comma decimal separator with dot) and convert to float
    if isinstance(value, str):
        cleaned = value.strip().replace(",", ".")
        try:
            return float(cleaned)
        except ValueError:
            return default
    # Return the default value for all other types
    return default


# Duck-typing interface for readers: any class implementing read(file) fits without inheritance
class RouteReader(Protocol):
    def read(self, file) -> List["Wanderdaten"]:
        ...


# Creates a data class Wanderdaten that stores the desired properties of a hiking route
@dataclass
class Wanderdaten:
    name: str
    schwierigkeit: str
    dauer: float
    laenge: float
    # default_factory=list ensures that lists default to empty when no values are passed
    start_koordinaten: List[float] = field(default_factory=list)  # [lat, lon]
    koordinaten: List[List[float]] = field(default_factory=list)  # [[lat, lon], ...]

    # Method that returns the number of coordinate points
    def n_samples(self) -> int:
        """Returns the number of coordinate points."""
        return len(self.koordinaten)


# Reader for JSON and GeoJSON files (satisfies RouteReader via duck typing)
class JsonDataReader:
    file_format = ".json"

    # Method for reading JSON files and creating Wanderdaten instances
    def read(self, file) -> List[Wanderdaten]:
        # Opens the file in read mode with UTF-8 encoding and loads the content as JSON
        with open(file, "r", encoding="utf-8") as f:
            content = json.load(f)

        # Flexible: handles single objects, lists, or GeoJSON FeatureCollections
        # Checks whether the data is present as a dictionary
        if isinstance(content, dict):
            # Distinguishes whether the data is inside "features" (GeoJSON FeatureCollection) or flat at the root
            if "features" in content:
                items = content["features"]
            # If the data is flat at the root, it is converted into a list
            else:
                items = [content]
        # If the data is already in a list, it is used directly
        elif isinstance(content, list):
            items = content
        # If the data is neither a dictionary nor a list, it is converted into a list
        else:
            items = [content]

        routes = []
        for item in items:
            # Distinguishes whether the attribute data is inside "properties" (GeoJSON) or directly on the object
            props = item.get("properties", item)

            # Extract coordinates (supports GeoJSON "geometry.coordinates" or direct "coordinates")
            raw_coords = []
            if "geometry" in item and "coordinates" in item["geometry"]:
                raw_coords = item["geometry"]["coordinates"]
            elif "coordinates" in item:
                raw_coords = item["coordinates"]

            # IMPORTANT: GeoJSON stores [lon, lat] (optionally with elevation) -> convert to [lat, lon] for Folium
            folium_coords = [[lat, lon] for lon, lat, *_ in raw_coords] if raw_coords else []

            # Extract the first coordinate pair as the start coordinate, if available
            start_coord = folium_coords[0] if folium_coords else []

            # Create a Wanderdaten instance with the extracted information and field fallbacks
            route = Wanderdaten(
                name=props.get("name", "Unknown Route"),
                schwierigkeit=props.get("sac_skala", props.get("schwierigkeit", "Unknown")),
                dauer=_parse_float(
                    props.get("dauer_stunden", props.get("dauer_Stunden", props.get("dauer", props.get("dauer_h", 0.0))))
                ),
                laenge=_parse_float(
                    props.get("distanz_km", props.get("laenge", props.get("laenge_km", 0.0)))
                ),
                start_koordinaten=start_coord,
                koordinaten=folium_coords
            )
            # The created route is appended to the list of routes
            routes.append(route)

        # routes is returned to from_file, which creates a Datenauswertung instance from it (auswertung.data)
        return routes


# Class Datenauswertung that manages and provides the loaded hiking route data
class Datenauswertung:
    # Available readers by file extension (any object implementing read(file) can be added)
    readers: Dict[str, RouteReader] = {
        ".json": JsonDataReader(),
    }

    # Delegates normalization and validation directly to the data setter
    def __init__(self, data: Union[Wanderdaten, List[Wanderdaten]]):
        self.data = data

    # Attribute property for read access to the route list and encapsulation of _data
    @property
    def data(self) -> List[Wanderdaten]:
        return self._data

    # Setter for the data that ensures at least one route is passed
    @data.setter
    def data(self, value: Union[Wanderdaten, List[Wanderdaten]]) -> None:
        # If value is a list, it is used directly
        if isinstance(value, list):
            items = value
        # If value is a tuple, it is converted into a list
        elif isinstance(value, tuple):
            items = list(value)
        # If value is a single Wanderdaten instance, it is converted into a list
        else:
            items = [value]

        # Prevents empty route lists
        if not items:
            raise ValueError("At least one route must be provided.")

        # Stores the data in the private attribute _data
        self._data = items

    # Class method that creates a Datenauswertung instance from a file
    @classmethod
    def from_file(cls, file):
        # Determines the file extension and converts it to lowercase
        suffix = Path(file).suffix.lower()
        # EAFP: fetch reader directly from readers and catch KeyError explicitly
        try:
            reader = cls.readers[suffix]
        except KeyError:
            raise ValueError(f"No reader registered for format '{suffix}'.")

        # Keep read(file) outside the try block so errors while reading are not masked
        return cls(reader.read(file))

    # Returns a brief status message about the number of loaded routes
    def status(self):
        return f"{len(self.data)} routes loaded"


# Default path to the hiking routes file relative to this data.py
STANDARD_DATEI = Path(__file__).resolve().parent / "Wanderwege.json"

# Only executed when data.py is run directly, not when imported by app.py
if __name__ == "__main__":
    auswertung = Datenauswertung.from_file(STANDARD_DATEI)
    print(auswertung.status())