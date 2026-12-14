from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Union, Protocol, Dict, Sequence

from .readers.CsvDataReader import CsvDataReader
from .readers.JsonDataReader import JsonDataReader


DEFAULT_DATA_PATHS = (
    Path(__file__).resolve().parent / "datasources" / "Wanderwege.json",
    Path(__file__).resolve().parent / "datasources" / "wanderrouten_tannheimer_tal.csv",
)

# Duck-typing interface for readers: any class implementing read(file) fits without inheritance
class RouteReader(Protocol):
    def read(self, file: Union[str, Path]) -> List["HikingRoute"]:
        ...


# Creates a data class HikingRoute that stores the desired properties of a hiking route
@dataclass
class HikingRoute:
    route_id: Union[int, str]
    name: str
    region: str
    difficulty: str
    duration: float
    distance: float
    # default_factory=list ensures that lists default to empty when no values are passed
    start_coordinates: List[float] = field(default_factory=list)  # [lat, lon]
    coordinates: List[List[float]] = field(default_factory=list)  # [[lat, lon], ...]

    @property
    def id(self) -> Union[int, str]:
        """Return the route identifier."""
        return self.route_id
    
    # Method that returns the number of coordinate points
    def n_samples(self) -> int:
        """Returns the number of coordinate points."""
        return len(self.coordinates)


# Class DataAnalysis that manages and provides the loaded hiking route data
class DataAnalysis:
    # Available readers by file extension (any object implementing read(file) can be added)
    readers: Dict[str, RouteReader] = {
        ".csv": CsvDataReader(),
        ".json": JsonDataReader(),
    }

    # Delegates normalization and validation directly to the data setter
    def __init__(self, data: Union[HikingRoute, List[HikingRoute]]) -> None:
        self.data = data

    # Attribute property for read access to the route list and encapsulation of _data
    @property
    def data(self) -> List[HikingRoute]:
        return self._data

    # Setter for the data that ensures at least one route is passed
    @data.setter
    def data(self, value: Union[HikingRoute, List[HikingRoute]]) -> None:
        # If value is a list, it is used directly
        if isinstance(value, list):
            items = value
        # If value is a tuple, it is converted into a list
        elif isinstance(value, tuple):
            items = list(value)
        # If value is a single HikingRoute instance, it is converted into a list
        else:
            items = [value]

        # Prevents empty route lists
        if not items:
            raise ValueError("At least one route must be provided.")

        # Stores the data in the private attribute _data
        self._data = items

    # Class method that creates a Datenauswertung instance from a file
    @classmethod
    def from_file(cls, file: Union[str, Path]) -> "DataAnalysis":
        """Create an analysis instance from one supported data file."""
        suffix = Path(file).suffix.lower()
        # EAFP: fetch reader directly from readers and catch KeyError explicitly
        try:
            reader = cls.readers[suffix]
        except KeyError:
            raise ValueError(f"No reader registered for format '{suffix}'.")

        # Keep read(file) outside the try block so errors while reading are not masked
        return cls(reader.read(file))

    @classmethod
    def from_files(cls, files: Sequence[Union[str, Path]]) -> "DataAnalysis":
        """Combine routes loaded from multiple supported data files."""
        routes = []
        for file in files:
            suffix = Path(file).suffix.lower()
            try:
                reader = cls.readers[suffix]
            except KeyError:
                raise ValueError(f"No reader registered for format '{suffix}'.")
            routes.extend(reader.read(file))

        return cls(routes)

    # Returns a brief status message about the number of loaded routes
    def status(self) -> str:
        return f"{len(self.data)} routes loaded"


# Only executed when data.py is run directly, not when imported by app.py
if __name__ == "__main__":
    auswertung = DataAnalysis.from_files(DEFAULT_DATA_PATHS)
    print(auswertung.status())

# Keep the previous class name available for compatibility.
HikingData = HikingRoute