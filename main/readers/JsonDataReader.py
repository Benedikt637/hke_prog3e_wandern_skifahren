"""Read hiking route data from JSON and GeoJSON files."""

import json
from pathlib import Path
from typing import TYPE_CHECKING, List, Union

if TYPE_CHECKING:
    from main.data import HikingRoute


def _parse_float(value: object, default: float = 0.0) -> float:
    if value is None or isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.strip().replace(",", ".")
        try:
            return float(cleaned)
        except ValueError:
            return default
    return default


# Reader for JSON and GeoJSON files (satisfies RouteReader via duck typing)
class JsonDataReader:
    """Parse JSON and GeoJSON records into hiking routes."""

    file_format = ".json"

    def read(self, file: Union[str, Path]) -> List["HikingRoute"]:
        """Read hiking routes from a JSON file."""
        from main.data import HikingRoute

        with open(file, "r", encoding="utf-8") as json_file:
            content = json.load(json_file)

        if isinstance(content, dict):
            items = content["features"] if "features" in content else [content]
        elif isinstance(content, list):
            items = content
        else:
            items = [content]

        routes: List[HikingRoute] = []
        for item in items:
            props = item.get("properties", item)

            raw_coords = []
            if "geometry" in item and "coordinates" in item["geometry"]:
                raw_coords = item["geometry"]["coordinates"]
            elif "coordinates" in item:
                raw_coords = item["coordinates"]

            # GeoJSON is [lon, lat]; Folium expects [lat, lon].
            folium_coords = []
            if raw_coords:
                folium_coords = [[lat, lon] for lon, lat, *_ in raw_coords]
            start_coord = folium_coords[0] if folium_coords else []
            region = props.get("region", props.get("gebiet", "Unknown Region"))

            route = HikingRoute(
                route_id=props.get("id", props.get("route_id", -1)),
                name=props.get("name", "Unknown Route"),
                region=region,
                difficulty=props.get(
                    "sac_skala", props.get("schwierigkeit", "Unknown")
                ),
                duration=_parse_float(
                    props.get(
                        "dauer_stunden",
                        props.get(
                            "dauer_Stunden",
                            props.get("dauer", props.get("dauer_h", 0.0)),
                        ),
                    )
                ),
                distance=_parse_float(
                    props.get(
                        "distanz_km",
                        props.get("laenge", props.get("laenge_km", 0.0)),
                    )
                ),
                start_coordinates=start_coord,
                end_coordinates=folium_coords,
            )
            routes.append(route)

        return routes
