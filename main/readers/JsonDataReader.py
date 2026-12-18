import json
from typing import TYPE_CHECKING, Any, List

if TYPE_CHECKING:
    from main.data import HikingRoute

def _parse_float(value: Any, default: float = 0.0) -> float:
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
    file_format = ".json"

    # Method for reading JSON files and creating HikingData instances
    def read(self, file) -> List["HikingRoute"]:
        from main.data import HikingRoute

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

            # Create a HikingRoute instance with the extracted information and field fallbacks
            route = HikingRoute(
                route_id=props.get("id", props.get("route_id", -1)),
                name=props.get("name", "Unknown Route"),#
                region=props.get("region", props.get("gebiet", "Unknown Region")),
                difficulty=props.get("sac_skala", props.get("schwierigkeit", "Unknown")),
                duration=_parse_float(
                    props.get("dauer_stunden", props.get("dauer_Stunden", props.get("dauer", props.get("dauer_h", 0.0))))
                ),
                distance=_parse_float(
                    props.get("distanz_km", props.get("laenge", props.get("laenge_km", 0.0)))
                ),
                start_coordinates=start_coord,
                end_coordinates=folium_coords
            )
            # The created route is appended to the list of routes
            routes.append(route)

        # routes is returned to from_file, which creates a Datenauswertung instance from it (auswertung.data)
        return routes