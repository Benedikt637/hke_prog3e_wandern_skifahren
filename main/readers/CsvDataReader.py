"""Read hiking route data from CSV files."""

import csv
import json
from pathlib import Path
from typing import TYPE_CHECKING, List, Union

from .JsonDataReader import _parse_float

if TYPE_CHECKING:
    from main.data import HikingRoute


class CsvDataReader:
    """Parse CSV rows into hiking routes."""

    file_format = ".csv"

    def read(self, file: Union[str, Path]) -> List["HikingRoute"]:
        """Read hiking routes from a CSV file."""
        from main.data import HikingRoute

        with open(file, "r", encoding="utf-8-sig", newline="") as csv_file:
            rows = csv.DictReader(csv_file)
            routes: List[HikingRoute] = []

            for row in rows:
                properties = {
                    key.strip().lower(): value
                    for key, value in row.items()
                    if key is not None
                }

                route_id = (
                    properties.get(
                        "id",
                        properties.get(
                            "route_id",
                            properties.get("routen_id", "-1"),
                        ),
                    )
                    or "-1"
                )

                raw_coordinates = properties.get("coordinates")
                if raw_coordinates:
                    decoded = json.loads(raw_coordinates)
                    if isinstance(decoded, dict):
                        raw_coordinates = decoded.get("coordinates", [])
                    else:
                        raw_coordinates = decoded
                else:
                    raw_coordinates = []

                folium_coordinates = (
                    [
                        [latitude, longitude]
                        for longitude, latitude, *_ in raw_coordinates
                    ]
                    if raw_coordinates
                    else []
                )

                routes.append(
                    HikingRoute(
                        route_id=route_id,
                        name=properties.get("name") or "Unknown Route",
                        region=(
                            properties.get("region")
                            or properties.get("gebiet")
                            or "Unknown Region"
                        ),
                        difficulty=(
                            properties.get("sac_skala")
                            or properties.get("schwierigkeit")
                            or properties.get("difficulty")
                            or "Unknown"
                        ),
                        duration=_parse_float(
                            properties.get(
                                "dauer_stunden",
                                properties.get(
                                    "dauer",
                                    properties.get(
                                        "dauer_h",
                                        properties.get("duration", 0.0),
                                    ),
                                ),
                            )
                        ),
                        distance=_parse_float(
                            properties.get(
                                "distanz_km",
                                properties.get(
                                    "laenge",
                                    properties.get(
                                        "laenge_km",
                                        properties.get("distance", 0.0),
                                    ),
                                ),
                            )
                        ),
                        start_coordinates=(
                            folium_coordinates[0] if folium_coordinates else []
                        ),
                        end_coordinates=folium_coordinates,
                    )
                )

        return routes
