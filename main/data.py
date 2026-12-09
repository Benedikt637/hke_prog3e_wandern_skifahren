
"""Data models and JSON loading for hiking routes."""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


DEFAULT_DATA_PATH = (
    Path(__file__).resolve().parent
    / "datasources"
    / "Wanderwege.json"
)


@dataclass
class HikingRoute:
    """Represent one hiking route with application-ready data."""

    route_id: int
    name: str
    region: str
    difficulty: str
    duration: float | None = None
    distance: float | None = None
    start_coordinates: list[float] = field(default_factory=list)
    coordinates: list[list[float]] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Validate route coordinates after initialization."""
        if self.start_coordinates:
            self._validate_coordinate(self.start_coordinates)

        for coordinate in self.coordinates:
            self._validate_coordinate(coordinate)

    @staticmethod
    def _validate_coordinate(coordinate: list[float]) -> None:
        """Check whether a coordinate contains valid latitude and longitude."""
        if len(coordinate) != 2:
            raise ValueError(
                "A coordinate must contain latitude and longitude."
            )

        latitude, longitude = coordinate

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude.")

    @property
    def id(self) -> int:
        """Return the route identifier."""
        return self.route_id

    def n_samples(self) -> int:
        """Return the number of coordinate points."""
        return len(self.coordinates)


class JsonDataReader:
    """Read JSON or GeoJSON files and create route objects."""

    file_format: str = ".json"

    @staticmethod
    def _to_float(value: Any) -> float | None:
        """Convert a value to float, if possible."""
        if value in (None, ""):
            return None

        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _get_coordinate_path(
        item: dict[str, Any]
    ) -> list[list[float]]:
        """Convert GeoJSON coordinates to latitude-longitude pairs."""
        geometry = item.get("geometry") or {}
        raw_coordinates = geometry.get("coordinates") or []

        if geometry.get("type") == "LineString":
            coordinate_pairs = raw_coordinates
        elif geometry.get("type") == "MultiLineString":
            coordinate_pairs = [
                point
                for segment in raw_coordinates
                for point in segment
            ]
        else:
            coordinate_pairs = []

        converted: list[list[float]] = []

        for pair in coordinate_pairs:
            if not isinstance(pair, (list, tuple)) or len(pair) < 2:
                continue

            try:
                longitude = float(pair[0])
                latitude = float(pair[1])
            except (TypeError, ValueError):
                continue

            if (
                -180 <= longitude <= 180
                and -90 <= latitude <= 90
            ):
                converted.append([latitude, longitude])

        return converted

    def read(self, file_path: str | Path) -> list[HikingRoute]:
        """Load and validate routes from a JSON file."""
        path = Path(file_path)

        with path.open("r", encoding="utf-8") as file:
            content = json.load(file)

        if (
            isinstance(content, dict)
            and isinstance(content.get("features"), list)
        ):
            items = content["features"]
        elif isinstance(content, list):
            items = content
        else:
            raise ValueError(
                "Unsupported JSON format. Expected a GeoJSON "
                "FeatureCollection or a list of route objects."
            )

        routes: list[HikingRoute] = []

        for index, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                continue

            properties = item.get("properties", item)

            if not isinstance(properties, dict):
                continue

            coordinates = self._get_coordinate_path(item)
            raw_id = properties.get("id", index)

            try:
                route_id = int(raw_id)
            except (TypeError, ValueError):
                route_id = index

            routes.append(
                HikingRoute(
                    route_id=route_id,
                    name=str(
                        properties.get("name") or "Unknown route"
                    ),
                    region=str(
                        properties.get("region") or "Unknown"
                    ),
                    difficulty=str(
                        properties.get("sac_skala") or "Unknown"
                    ),
                    duration=self._to_float(
                        properties.get("dauer_stunden")
                    ),
                    distance=self._to_float(
                        properties.get("distanz_km")
                    ),
                    start_coordinates=(
                        coordinates[0].copy() if coordinates else []
                    ),
                    coordinates=coordinates,
                )
            )

        if not routes:
            raise ValueError(
                "The JSON file does not contain valid routes."
            )

        return routes


class RouteRepository:
    """Encapsulate route loading and file access."""

    def __init__(
        self,
        reader: JsonDataReader | None = None
    ) -> None:
        self._reader: JsonDataReader = reader or JsonDataReader()

    def load(self, file_path: str | Path) -> list[HikingRoute]:
        """Load route objects from the specified file."""
        return self._reader.read(file_path)


class DataAnalysis:
    """Provide a validated collection of hiking routes."""

    def __init__(
        self,
        data: HikingRoute | list[HikingRoute]
    ) -> None:
        """Create an analysis collection from route objects."""
        items = [data] if isinstance(data, HikingRoute) else list(data)

        if not items:
            raise ValueError("At least one route must be available.")

        if not all(
            isinstance(route, HikingRoute) for route in items
        ):
            raise TypeError(
                "All entries must be HikingRoute objects."
            )

        self._data: list[HikingRoute] = items

    @property
    def data(self) -> tuple[HikingRoute, ...]:
        """Return routes as an immutable collection."""
        return tuple(self._data)

    @classmethod
    def from_file(
        cls,
        file_path: str | Path
    ) -> "DataAnalysis":
        """Create an analysis instance from a JSON file."""
        routes = RouteRepository().load(file_path)
        return cls(routes)

    def status(self) -> str:
        """Return a short loading status."""
        return f"{len(self._data)} routes loaded"


# Keep the previous class name available for compatibility.
HikingData = HikingRoute