import math

from main import *

class Application:
    def __init__(self):
        self.data_analysis = None

    def load_data(self):
        self.data_analysis = data.DataAnalysis.from_files(
            data.DEFAULT_DATA_PATHS
        )

    def sort_routes(self, routes, sort_attribute, descending):
        if sort_attribute == "Name":
            return functions.sort_by_name(routes, descending)

        if sort_attribute == "Schwierigkeit":
            return functions.sort_by_difficulty(
                routes, descending
            )

        if sort_attribute == "Länge":
            return functions.sort_by_distance(
                routes, descending
            )

        return functions.sort_by_duration(
            routes, descending
        )

    def filter_routes(
        self,
        distance_range,
        duration_range,
        difficulty_range,
        start_place,
        start_radius,
        end_place,
        end_radius,
    ):
        filtered_routes = functions.filter_by_range(
            self.data_analysis.data,
            distance_range[0],
            distance_range[1],
            duration_range[0],
            duration_range[1],
            difficulty_range[0],
            difficulty_range[1],
        )

        start_coordinates = None

        if start_place.strip():

            start_coordinates = functions.get_coordinates(
                start_place
            )

            if start_coordinates is None:
                show_error(
                    f"Startort '{start_place}' wurde nicht gefunden."
                )
                return None

        end_coordinates = None

        if end_place.strip():

            end_coordinates = functions.get_coordinates(
                end_place
            )

            if end_coordinates is None:
                show_error(
                    f"Endort '{end_place}' wurde nicht gefunden."
                )
                return None

        filtered_routes = functions.filter_by_start_and_end(
            filtered_routes,
            start_coordinates=start_coordinates,
            end_coordinates=end_coordinates,
            start_radius=start_radius,
            end_radius=end_radius,
        )

        return filtered_routes

    def run(self):
        user_interface.configure_page()

        try:
            self.load_data()

        except (
            FileNotFoundError,
            ValueError,
            TypeError,
        ) as error:

            user_interface.show_error(
                f"Fehler beim Laden der Daten: {error}"
            )
            return

        distances = [
            route.distance
            for route in self.data_analysis.data
            if route.distance is not None
        ]

        durations = [
            route.duration
            for route in self.data_analysis.data
            if route.duration is not None
        ]

        if not distances or not durations:
            user_interface.show_warning(
                "Es fehlen Längen- oder Zeitangaben."
            )
            return

        distance_range, duration_range, difficulty_range = (
            user_interface.show_filters(distances, durations)
        )

        (
            start_place,
            start_radius,
            end_place,
            end_radius,
        ) = user_interface.show_location_filters()

        if user_interface.show_search_button():

            filtered_routes = self.filter_routes(
                distance_range,
                duration_range,
                difficulty_range,
                start_place,
                start_radius,
                end_place,
                end_radius,
            )

            if filtered_routes is None:
                return

            user_interface.save_filtered_routes(filtered_routes)

        filtered_routes = user_interface.get_filtered_routes()

        if filtered_routes is None:
            user_interface.show_info(
                "Stelle deine Filter ein und starte die Suche."
            )
            return

        user_interface.show_divider()

        if not filtered_routes:
            user_interface.show_warning(
                "Keine passenden Wanderrouten gefunden."
            )
            return

        user_interface.show_success(
            f"{len(filtered_routes)} passende Wanderrouten gefunden."
        )

        selected_routes = user_interface.show_route_table(
            filtered_routes
        )

        user_interface.show_divider()

        user_interface.show_results(selected_routes)

        user_interface.show_info_footer()


if __name__ == "__main__":
    app = Application()
    app.run()
