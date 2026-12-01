# Libraries
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Union

# This data class stores all properties of a single hiking route.
# The @dataclass decorator automatically generates the constructor
# (__init__) and other standard methods.
@dataclass
class HikingData:

    # Unique ID of the hiking route from the JSON file
    id: int

    # Name and region of the hiking route
    name: str
    region: str

    # SAC difficulty level, e.g. T1 or T2
    difficulty: str

    # Duration and distance are stored as floats.
    # Optional also allows None if a value is missing.
    duration: Optional[float]
    distance: Optional[float]

    # Starting coordinates in the format [latitude, longitude]
    # default_factory=list creates a separate empty list for each route.
    start_coordinates: list[float] = field(default_factory=list)

    # Complete coordinate path of the route
    # Format: [[latitude, longitude], ...]
    coordinates: list[list[float]] = field(default_factory=list)

    # Returns the number of available coordinate points
    def n_samples(self) -> int:
        """Returns the number of coordinate points of a route."""
        return len(self.coordinates)


# This class is responsible for reading the JSON file.
# It converts the JSON data into HikingData objects.
class JsonDataReader:

    # Defines the supported file format.
    file_format = ".json"

    # Helper method to convert a value to float.
    # If a value is missing or invalid, None is returned.
    @staticmethod
    def convert_float(value) -> Optional[float]:

        # Check whether a value is available.
        if value is None or value == "":
            return None

        # Try to convert the value to a floating-point number.
        try:
            return float(value)

        # Return None if the conversion is not possible.
        except (ValueError, TypeError):
            return None

    # Reads the JSON file and returns a list of HikingData objects.
    def read(self, file: Union[str, Path]) -> list[HikingData]:

        # Open the file using UTF-8 encoding and load the JSON data.
        with open(file, "r", encoding="utf-8") as f:
            content = json.load(f)

        # Check whether the file contains a GeoJSON FeatureCollection.
        if isinstance(content, dict) and "features" in content:
            items = content["features"]

        # Also support a directly provided list of routes.
        elif isinstance(content, list):
            items = content

        # Other JSON structures are not supported.
        else:
            raise ValueError("Invalid JSON structure.")

        # Store the converted HikingData objects.
        routes = []

        # Process each route in the JSON file individually.
        for item in items:

            # For GeoJSON, route properties are stored
            # inside the "properties" key.
            props = item.get("properties", item)

            # The geometry contains the route's coordinate path.
            geometry = item.get("geometry") or {}
            raw_coords = geometry.get("coordinates", [])

            # GeoJSON stores coordinates as [longitude, latitude].
            # Folium requires [latitude, longitude].
            # Therefore, the values are swapped here.
            folium_coords = [
                [float(lat), float(lon)]
                for lon, lat in raw_coords
            ]

            # Use the first coordinate as the route's starting point.
            # If no coordinates are available, keep the list empty.
            start_coord = (
                folium_coords[0]
                if folium_coords else []
            )

            # Create a HikingData object from the JSON properties.
            route = HikingData(

                # Retrieve the route ID from the properties.
                id=props.get("id", 0),

                # Retrieve the route name.
                # Use a default value if no name is available.
                name=props.get("name", "Unknown route"),

                # Retrieve the route region.
                region=props.get("region", "Unknown"),

                # Retrieve the SAC difficulty level.
                difficulty=props.get("sac_skala", "Unknown"),

                # Retrieve the duration in hours from the JSON attribute.
                # The key in your file is "dauer_stunden".
                duration=self.convert_float(
                    props.get("dauer_stunden")
                ),

                # Retrieve the route distance in kilometers.
                distance=self.convert_float(
                    props.get("distanz_km")
                ),

                # Store the starting point and the complete coordinate path.
                start_coordinates=start_coord,
                coordinates=folium_coords
            )

            # Add the completed route object to the route list.
            routes.append(route)

        # Return all loaded hiking routes to the caller.
        return routes


# This class manages the loaded hiking data.
# It provides access to the data and allows an instance
# to be created directly from a JSON file.
class DataAnalysis:

    # Dictionary containing the available readers.
    # The appropriate reader is selected based on the file extension.
    readers = {
        ".json": JsonDataReader()
    }

    # Constructor: receives the loaded hiking data.
    def __init__(self, data: Union[HikingData, list[HikingData]]):

        # Pass the data to the setter, which validates it.
        self.data = data

    # Property allows read access to the data.
    @property
    def data(self) -> list[HikingData]:
        return self._data

    # Setter validates the provided data and stores it internally.
    @data.setter
    def data(self, value):

        # Convert a tuple into a list.
        if isinstance(value, tuple):
            items = list(value)

        elif isinstance(value, list):
            items = value

        else:
            items = [value]

        # At least one route must be available.
        if not items:
            raise ValueError(
                "At least one route must be available."
            )

        # Check whether all elements are HikingData objects.
        if not all(
            isinstance(route, HikingData)
            for route in items
        ):
            raise TypeError(
                "All elements must be HikingData objects."
            )

        # Store the validated data in the private attribute.
        self._data = items

    # Class method to create a DataAnalysis instance from a file.
    # cls refers to the DataAnalysis class itself.
    @classmethod
    def from_file(cls, file):

        # Convert the provided file path into a Path object.
        file = Path(file)

        # Check whether the specified file exists.
        if not file.exists():
            raise FileNotFoundError(
                f"File not found: {file}"
            )

        # Determine the file extension, e.g. .json.
        suffix = file.suffix.lower()

        # Check whether a suitable reader is registered.
        if suffix not in cls.readers:
            raise ValueError(
                f"No reader registered for {suffix}."
            )

        # Select the appropriate reader based on the file extension.
        reader = cls.readers[suffix]

        # The reader loads the file and creates HikingData objects.
        # A new DataAnalysis instance is then created.
        return cls(reader.read(file))

    # Returns a short status message with the number of loaded routes.
    def status(self):
        return f"{len(self.data)} routes loaded"