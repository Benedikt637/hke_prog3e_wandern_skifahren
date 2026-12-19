"""Data models and analysis for hiking routes."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Protocol, Sequence, Union

from .readers.CsvDataReader import CsvDataReader
from .readers.JsonDataReader import JsonDataReader

DATA_SOURCE_DIR = Path(__file__).resolve().parent / "datasources"
DEFAULT_DATA_PATHS = (
    DATA_SOURCE_DIR / "Wanderwege.json",
    DATA_SOURCE_DIR / "wanderrouten_tannheimer_tal.csv",
)


# Readers are compatible by implementing read().
class RouteReader(Protocol):
    """Interface implemented by supported route readers."""

    def read(self, file: Union[str, Path]) -> List["HikingRoute"]:
        """Read routes from a file."""
        ...


@dataclass
class HikingRoute:
    """Store the details and coordinates of a hiking route."""

    route_id: Union[int, str]
    name: str
    region: str
    difficulty: str
    duration: float
    distance: float
    start_coordinates: List[float] = field(default_factory=list)
    end_coordinates: List[List[float]] = field(default_factory=list)

    @property
    def id(self) -> Union[int, str]:
        """Return the route identifier."""
        return self.route_id

    def n_samples(self) -> int:
        """Return the number of coordinate points."""
        return len(self.end_coordinates)


class DataAnalysis:
    """Load route data from supported files and expose the loaded routes."""

    readers: Dict[str, RouteReader] = {
        ".csv": CsvDataReader(),
        ".json": JsonDataReader(),
    }

    def __init__(
        self,
        data: Union[HikingRoute, Sequence[HikingRoute]],
    ) -> None:
        """Create an analysis object from one route or a sequence of routes."""
        self.data = data

    @property
    def data(self) -> List[HikingRoute]:
        """Return the loaded routes."""
        return self._data

    @data.setter
    def data(self, value: Union[HikingRoute, Sequence[HikingRoute]]) -> None:
        """Replace the routes, rejecting an empty collection."""
        if isinstance(value, HikingRoute):
            items = [value]
        else:
            items = list(value)

        if not items:
            raise ValueError("At least one route must be provided.")

        self._data = items

    @classmethod
    def _reader_for(cls, file: Union[str, Path]) -> RouteReader:
        """Return the reader registered for a file's extension."""
        suffix = Path(file).suffix.lower()
        try:
            return cls.readers[suffix]
        except KeyError as exc:
            message = f"No reader registered for format '{suffix}'."
            raise ValueError(message) from exc

    @classmethod
    def from_file(cls, file: Union[str, Path]) -> "DataAnalysis":
        """Create an analysis instance from one supported data file."""
        return cls(cls._reader_for(file).read(file))

    @classmethod
    def from_files(cls, files: Sequence[Union[str, Path]]) -> "DataAnalysis":
        """Combine routes loaded from multiple supported data files."""
        routes: List[HikingRoute] = []
        for file in files:
            suffix = Path(file).suffix.lower()
            try:
                reader = cls.readers[suffix]
            except KeyError:
                message = f"No reader registered for format '{suffix}'."
                raise ValueError(message)
            routes.extend(reader.read(file))

        return cls(routes)

    def status(self) -> str:
        """Return a brief summary of the loaded routes."""
        return f"{len(self.data)} routes loaded"


if __name__ == "__main__":
    auswertung = DataAnalysis.from_files(DEFAULT_DATA_PATHS)
    print(auswertung.status())

# Preserve the previous public name for compatibility.
HikingData = HikingRoute
