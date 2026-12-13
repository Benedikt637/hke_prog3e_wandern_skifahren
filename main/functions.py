"""Business logic for filtering, sorting, and geocoding hiking routes."""

import math
from functools import lru_cache
from typing import Sequence, TypeVar

from geopy.exc import GeocoderServiceError, GeocoderTimedOut
from geopy.extra.rate_limiter import RateLimiter
from geopy.geocoders import Nominatim

from main.data import HikingRoute


RouteT = TypeVar("RouteT", bound=HikingRoute)

_geocoder = Nominatim(
    user_agent="hke_hiking_route_finder"
)

_geocode_with_delay = RateLimiter(
    _geocoder.geocode,
    min_delay_seconds=1,
    swallow_exceptions=False,
)


@lru_cache(maxsize=128)
def get_coordinates(
    place: str
) -> tuple[float, float] | None:
    """Convert a place name into coordinates and cache the result."""
    normalized_place = place.strip() if place else ""

    if not normalized_place:
        return None

    try:
        result = _geocode_with_delay(
            normalized_place,
            timeout=10
        )
    except (GeocoderTimedOut, GeocoderServiceError):
        return None

    if result is None:
        return None

    return result.latitude, result.longitude


def sort_by_name(
    routes: Sequence[RouteT],
    descending: bool = False
) -> list[RouteT]:
    """Sort routes alphabetically by name."""
    return sorted(
        routes,
        key=lambda route: route.name.casefold(),
        reverse=descending,
    )


def _difficulty_number(
    route: HikingRoute
) -> int | None:
    """Extract the numeric SAC level from values such as T2."""
    try:
        difficulty = route.difficulty.strip().upper()
        return int(difficulty.removeprefix("T"))
    except (ValueError, AttributeError):
        return None


def sort_by_difficulty(
    routes: Sequence[RouteT],
    descending: bool = False
) -> list[RouteT]:
    """Sort routes by SAC difficulty."""
    known_routes = [
        route
        for route in routes
        if _difficulty_number(route) is not None
    ]

    unknown_routes = [
        route
        for route in routes
        if _difficulty_number(route) is None
    ]

    known_routes.sort(
        key=lambda route: _difficulty_number(route) or 0,
        reverse=descending,
    )

    return known_routes + unknown_routes


def _sort_optional_number(
    routes: Sequence[RouteT],
    attribute: str,
    descending: bool,
) -> list[RouteT]:
    """Sort numeric values and place missing values at the end."""
    known_routes = [
        route
        for route in routes
        if getattr(route, attribute) is not None
    ]

    unknown_routes = [
        route
        for route in routes
        if getattr(route, attribute) is None
    ]

    known_routes.sort(
        key=lambda route: getattr(route, attribute),
        reverse=descending,
    )

    return known_routes + unknown_routes


def sort_by_distance(
    routes: Sequence[RouteT],
    descending: bool = False
) -> list[RouteT]:
    """Sort routes by distance."""
    return _sort_optional_number(
        routes,
        "distance",
        descending,
    )


def sort_by_duration(
    routes: Sequence[RouteT],
    descending: bool = False
) -> list[RouteT]:
    """Sort routes by duration."""
    return _sort_optional_number(
        routes,
        "duration",
        descending,
    )


def filter_by_difficulty(
    routes: Sequence[RouteT],
    difficulty: str
) -> list[RouteT]:
    """Return routes with the requested difficulty."""
    return [
        route
        for route in routes
        if route.difficulty == difficulty
    ]


def filter_by_max_distance(
    routes: Sequence[RouteT],
    max_distance: float
) -> list[RouteT]:
    """Return routes within the maximum distance."""
    return [
        route
        for route in routes
        if route.distance is not None
        and route.distance <= max_distance
    ]


def filter_by_max_duration(
    routes: Sequence[RouteT],
    max_duration: float
) -> list[RouteT]:
    """Return routes within the maximum duration."""
    return [
        route
        for route in routes
        if route.duration is not None
        and route.duration <= max_duration
    ]


def filter_by_range(
    routes: Sequence[RouteT],
    min_distance: float,
    max_distance: float,
    min_duration: float,
    max_duration: float,
    min_difficulty: int,
    max_difficulty: int,
) -> list[RouteT]:
    """Filter routes by distance, duration, and SAC difficulty."""
    filtered_routes = []

    for route in routes:
        difficulty = _difficulty_number(route)

        if (
            route.distance is None
            or route.duration is None
            or difficulty is None
        ):
            continue

        if (
            min_distance <= route.distance <= max_distance
            and min_duration <= route.duration <= max_duration
            and min_difficulty <= difficulty <= max_difficulty
        ):
            filtered_routes.append(route)

    return filtered_routes


def calculate_distance(
    coordinate1: Sequence[float],
    coordinate2: Sequence[float]
) -> float:
    """Calculate the great-circle distance in kilometers.

    Coordinates must be given as latitude-longitude pairs.
    """
    earth_radius_km = 6371.0

    latitude1, longitude1 = map(
        math.radians,
        coordinate1
    )
    latitude2, longitude2 = map(
        math.radians,
        coordinate2
    )

    delta_latitude = latitude2 - latitude1
    delta_longitude = longitude2 - longitude1

    haversine_value = (
        math.sin(delta_latitude / 2) ** 2
        + math.cos(latitude1)
        * math.cos(latitude2)
        * math.sin(delta_longitude / 2) ** 2
    )

    # Prevent floating-point errors outside the valid range.
    haversine_value = min(
        1.0,
        max(0.0, haversine_value)
    )

    central_angle = 2 * math.atan2(
        math.sqrt(haversine_value),
        math.sqrt(1 - haversine_value),
    )

    return earth_radius_km * central_angle

# Nicht mehr in Gebrauch
"""def sort_routes(routes, sort_attribute, descending):
        if sort_attribute == "Name":
            return sort_by_name(routes, descending)

        if sort_attribute == "Schwierigkeit":
            return sort_by_difficulty(
                routes, descending
            )

        if sort_attribute == "Länge":
            return sort_by_distance(
                routes, descending
            )

        return sort_by_duration(
            routes, descending
        )"""

def filter_routes(
        data_analysis,
        distance_range,
        duration_range,
        difficulty_range,
        start_place,
        start_radius,
        end_place,
        end_radius,):
        filtered_routes = filter_by_range(
            data_analysis.data,
            distance_range[0],
            distance_range[1],
            duration_range[0],
            duration_range[1],
            difficulty_range[0],
            difficulty_range[1],
        )

        start_coordinates = None

        if start_place.strip():

            start_coordinates = get_coordinates(
                start_place
            )

            if start_coordinates is None:
                show_error(
                    f"Startort '{start_place}' wurde nicht gefunden."
                )
                return None

        end_coordinates = None

        if end_place.strip():

            end_coordinates = get_coordinates(
                end_place
            )

            if end_coordinates is None:
                show_error(
                    f"Endort '{end_place}' wurde nicht gefunden."
                )
                return None

        filtered_routes = filter_by_start_and_end(
            filtered_routes,
            start_coordinates=start_coordinates,
            end_coordinates=end_coordinates,
            start_radius=start_radius,
            end_radius=end_radius,
        )

        return filtered_routes

def filter_by_start_and_end(
    routes: Sequence[RouteT],
    start_coordinates: Sequence[float] | None = None,
    end_coordinates: Sequence[float] | None = None,
    start_radius: float | None = None,
    end_radius: float | None = None,
) -> list[RouteT]:

    """ A missing location disables the corresponding location filter. All values in kilometers """
    filtered_routes = []

    for route in routes:
        if not route.coordinates:
            continue

        if start_coordinates is not None:
            if start_radius is None:
                continue

            distance_to_start = calculate_distance(
                start_coordinates,
                route.coordinates[0],
            )

            if distance_to_start > start_radius:
                continue

        if end_coordinates is not None:
            if end_radius is None:
                continue

            distance_to_end = calculate_distance(
                end_coordinates,
                route.coordinates[-1],
            )

            if distance_to_end > end_radius:
                continue

        filtered_routes.append(route)

    return filtered_routes

def get_route_duration(route_data):
    duration = [
        route.duration
        for route in route_data
        if route.duration is not None
    ]
    return duration

def get_route_distance(route_data):
    distance = [
        route.distance
        for route in route_data
        if route.distance is not None
    ]
    return distance