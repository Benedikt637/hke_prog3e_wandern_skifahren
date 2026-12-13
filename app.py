from main import *

class Application:
    def __init__(self):
        self.route_data = None

    def load_data(self):
        self.route_data = data.DataAnalysis.from_files(
            data.DEFAULT_DATA_PATHS
        )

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

        route_distances = functions.get_route_distance(self.route_data.data)
        route_durations = functions.get_route_duration(self.route_data.data)

        if not route_distances or not route_durations:
            user_interface.show_warning(
                "Es fehlen Längen- oder Zeitangaben."
            )
            return

        distance_range, duration_range, difficulty_range = (
            user_interface.show_filters(route_distances, route_durations))

        (start_place, start_radius, end_place, end_radius,) = user_interface.show_location_filters()

        if user_interface.show_search_button():

            filtered_routes = functions.filter_routes(
                self.route_data,
                distance_range,
                duration_range,
                difficulty_range,
                start_place,
                start_radius,
                end_place,
                end_radius,)

            if filtered_routes is None:
                return

            user_interface.save_filtered_routes(filtered_routes)

        filtered_routes = user_interface.get_filtered_routes()

        if filtered_routes is None:
            user_interface.show_info(
                "Stelle deine Filter ein und starte die Suche.")
            return

        user_interface.show_divider()

        if not filtered_routes:
            user_interface.show_warning(
                "Keine passenden Wanderrouten gefunden.")
            return

        user_interface.show_success(
            f"{len(filtered_routes)} passende Wanderrouten gefunden.")

        selected_routes = user_interface.show_route_table(filtered_routes)

        user_interface.show_divider()

        user_interface.show_results(selected_routes)

        user_interface.show_info_footer()


if __name__ == "__main__":
    Application().run()