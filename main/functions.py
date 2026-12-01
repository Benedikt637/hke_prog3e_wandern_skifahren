# Libraries
import math
from functools import lru_cache
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from geopy.exc import GeocoderTimedOut, GeocoderServiceError


# --------------------------------------------------
# Geocoding for starting and ending points
# --------------------------------------------------

# Create the OpenStreetMap geocoder once.
geocoder = Nominatim(user_agent="wander_routen_finder")

# Wait at least one second between requests.
geocode_with_delay = RateLimiter(
    geocoder.geocode,
    min_delay_seconds=1
)


@lru_cache(maxsize=128)
def get_coordinates(place):
    """
    Converts a place name into geographic coordinates.

    Args:
        place (str): Name of the location to search for.

    Returns:
        tuple | None: Latitude and longitude, or None.
    """

    if not place or not place.strip():
        return None

    try:
        result = geocode_with_delay(
            place.strip(),
            timeout=10
        )

        if result is None:
            return None

        return (
            result.latitude,
            result.longitude
        )

    except (GeocoderTimedOut, GeocoderServiceError):
        return None


# --------------------------------------------------
# Sorting functions
# --------------------------------------------------

def sort_by_name(routes, descending=False):
    """
    Sorts hiking routes alphabetically by their names.
    """

    return sorted(
        routes,
        key=lambda route: route.name.lower(),
        reverse=descending
    )


def sort_by_difficulty(routes, descending=False):
    """
    Sorts routes by their SAC difficulty level.

    The number after the T is evaluated numerically,
    so T2 is sorted before T10.
    """

    def difficulty_as_number(route):
        try:
            return int(
                route.difficulty.upper().replace("T", "")
            )
        except (ValueError, AttributeError):
            return float("inf")

    return sorted(
        routes,
        key=difficulty_as_number,
        reverse=descending
    )


def sort_by_distance(routes, descending=False):
    """
    Sorts routes by distance.
    Routes without a distance value are always placed at the end.
    """

    known_routes = [
        route for route in routes
        if route.distance is not None
    ]

    unknown_routes = [
        route for route in routes
        if route.distance is None
    ]

    known_routes.sort(
        key=lambda route: route.distance,
        reverse=descending
    )

    return known_routes + unknown_routes


def sort_by_duration(routes, descending=False):
    """
    Sorts routes by duration.
    Routes without a duration value are always placed at the end.
    """

    known_routes = [
        route for route in routes
        if route.duration is not None
    ]

    unknown_routes = [
        route for route in routes
        if route.duration is None
    ]

    known_routes.sort(
        key=lambda route: route.duration,
        reverse=descending
    )

    return known_routes + unknown_routes


# --------------------------------------------------
# Basic filtering functions
# --------------------------------------------------

def filter_by_difficulty(routes, difficulty):
    """
    Filters routes by a specific SAC difficulty level.
    """

    return [
        route for route in routes
        if route.difficulty == difficulty
    ]


def filter_by_max_distance(routes, max_distance):
    """
    Filters routes by a maximum distance.
    """

    return [
        route for route in routes
        if route.distance is not None
        and route.distance <= max_distance
    ]


def filter_by_max_duration(routes, max_duration):
    """
    Filters routes by a maximum duration.
    """

    return [
        route for route in routes
        if route.duration is not None
        and route.duration <= max_duration
    ]


# --------------------------------------------------
# Combined filter for distance, duration and difficulty
# --------------------------------------------------

def filter_by_range(
    routes,
    min_distance,
    max_distance,
    min_duration,
    max_duration,
    min_difficulty,
    max_difficulty
):
    """
    Filters hiking routes by distance, duration
    and SAC difficulty level.

    Routes with missing or invalid values are skipped.
    """

    filtered_routes = []

    for route in routes:

        # Distance and duration must be available.
        if route.distance is None or route.duration is None:
            continue

        # Convert SAC difficulty into a number.
        try:
            difficulty = int(
                route.difficulty.upper().replace("T", "")
            )
        except (ValueError, AttributeError):
            continue

        # Check whether all filter conditions are satisfied.
        if (
            min_distance <= route.distance <= max_distance
            and min_duration <= route.duration <= max_duration
            and min_difficulty <= difficulty <= max_difficulty
        ):
            filtered_routes.append(route)

    return filtered_routes


# --------------------------------------------------
# Geographic distance calculation
# --------------------------------------------------

def calculate_distance(coordinate1, coordinate2):
    """
    Calculates the distance between two geographic
    coordinates using the Haversine formula.

    Both coordinates must be provided in the format
    [latitude, longitude].

    Returns:
        float: Distance in kilometers.
    """

    earth_radius = 6371.0

    lat1, lon1 = map(math.radians, coordinate1)
    lat2, lon2 = map(math.radians, coordinate2)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return earth_radius * c


# --------------------------------------------------
# Filtering by starting and ending points
# --------------------------------------------------

def filter_by_start_and_end(
    routes,
    start_coordinates=None,
    end_coordinates=None,
    start_radius=None,
    end_radius=None
):
    """
    Filters hiking routes based on their geographic
    starting and ending points.

    A route is kept if:

    - Its starting point is within the starting radius.
    - Its ending point is within the ending radius.

    Locations that are not specified are ignored.

    Coordinates must be provided in the format
    [latitude, longitude].
    """

    filtered_routes = []

    for route in routes:

        # Skip routes without coordinates.
        if not route.coordinates:
            continue

        # ------------------------------------------
        # Check starting point
        # ------------------------------------------

        if start_coordinates is not None:

            route_start = route.coordinates[0]

            start_distance = calculate_distance(
                start_coordinates,
                route_start
            )

            if start_distance > start_radius:
                continue

        # ------------------------------------------
        # Check ending point
        # ------------------------------------------

        if end_coordinates is not None:

            route_end = route.coordinates[-1]

            end_distance = calculate_distance(
                end_coordinates,
                route_end
            )

            if end_distance > end_radius:
                continue

        # The route satisfies all specified conditions.
        filtered_routes.append(route)

    return filtered_routes