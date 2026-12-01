# Libraries
import streamlit as st
import folium as fm
import pandas as pd
import math
from st_aggrid import AgGrid, GridOptionsBuilder, JsCode
from streamlit_folium import st_folium
from pathlib import Path
import main.data as data
import main.functions as functions

# --------------------------------------------------
# Define data source
# --------------------------------------------------

JSON_FILE = (
    Path(__file__).resolve().parent
    / "main"
    / "datasources"
    / "Wanderwege.json"
)


# --------------------------------------------------
# Main application class
# --------------------------------------------------

class HikingApp:

    def __init__(self):
        """Initialize the data manager."""
        self.data_analysis = None

    def load_data(self):
        """Load hiking routes from the JSON file."""

        self.data_analysis = data.DataAnalysis.from_file(
            JSON_FILE
        )

    def show_filters(self):
        """Display the sliders for route searching."""

        st.subheader("Wanderrouten filtern")

        routes = self.data_analysis.data

        distances = [
            route.distance for route in routes
            if route.distance is not None
        ]

        durations = [
            route.duration for route in routes
            if route.duration is not None
        ]

        if not distances or not durations:
            st.warning("Es fehlen Längen- oder Zeitangaben.")
            return None

        # Round maximum values up to half-step increments.
        max_distance = math.ceil(max(distances) * 2) / 2
        max_duration = math.ceil(max(durations) * 2) / 2

        # Select distance.
        st.markdown("**Weglänge (km)**")

        distance_range = st.slider(
            "Gewünschte Länge",
            min_value=0.0,
            max_value=float(max_distance),
            value=(0.0, float(max_distance)),
            step=0.5,
            label_visibility="collapsed",
            key="distance_range"
        )

        # Select duration.
        st.markdown("**Dauer (Stunden)**")

        duration_range = st.slider(
            "Gewünschte Dauer",
            min_value=0.0,
            max_value=float(max_duration),
            value=(0.0, float(max_duration)),
            step=0.5,
            label_visibility="collapsed",
            key="duration_range"
        )

        # Select difficulty.
        st.markdown("**Schwierigkeitsgrad (SAC)**")

        difficulty_range = st.slider(
            "Gewünschter Schwierigkeitsgrad",
            min_value=1,
            max_value=6,
            value=(1, 6),
            step=1,
            label_visibility="collapsed",
            key="difficulty_range"
        )

        return (
            distance_range,
            duration_range,
            difficulty_range
        )

    def sort_routes(self, routes):
        """Sort the filtered routes by a selected attribute."""

        sort_attribute = st.selectbox(
            "Sortieren nach",
            ["Name", "Schwierigkeit", "Länge", "Dauer"]
        )

        sort_order = st.radio(
            "Reihenfolge",
            ["Aufsteigend", "Absteigend"],
            horizontal=True
        )

        descending = sort_order == "Absteigend"

        if sort_attribute == "Name":
            return functions.sort_by_name(
                routes, descending
            )

        elif sort_attribute == "Schwierigkeit":
            return functions.sort_by_difficulty(
                routes, descending
            )

        elif sort_attribute == "Länge":
            return functions.sort_by_distance(
                routes, descending
            )

        else:
            return functions.sort_by_duration(
                routes, descending
            )

    def show_route_table(self, routes):
        """
        Display hiking routes in an interactive table.

        Double-clicking a row selects the corresponding
        route for display on the map.
        """

        st.subheader("Gefundene Wanderrouten")

        # Prepare route data for the table.
        routes_table = []

        for route in routes:
            routes_table.append({
                "ID": route.id,
                "Name": route.name,
                "Region": route.region,
                "Schwierigkeit": route.difficulty,
                "Länge (km)": route.distance,
                "Dauer (Stunden)": route.duration
            })

        df = pd.DataFrame(routes_table)

        # Configure the interactive table.
        grid_builder = GridOptionsBuilder.from_dataframe(df)

        grid_builder.configure_selection(
            selection_mode="multiple",
            use_checkbox=False
        )

        # Double-click selects a table row.
        double_click_handler = JsCode("""
            function(params) {
                params.node.setSelected(true, false);
            }
        """)

        grid_builder.configure_grid_options(
            onRowDoubleClicked=double_click_handler
        )

        grid_options = grid_builder.build()

        # Display the table.
        table_result = AgGrid(
            df,
            gridOptions=grid_options,
            height=400,
            theme="streamlit",
            allow_unsafe_jscode=True,
            update_on=["selectionChanged"],
            key="hiking_routes_table"
        )

        # Retrieve selected rows.
        selected_rows = table_result.get(
            "selected_rows"
        )

        if selected_rows is None:
            return []

        # Convert DataFrame to dictionaries.
        if isinstance(selected_rows, pd.DataFrame):
            selected_rows = selected_rows.to_dict(
                "records"
            )

        if len(selected_rows) == 0:
            return []

        # Retrieve the IDs of the selected routes.
        selected_ids = []

        for row in selected_rows:
            if isinstance(row, dict) and "ID" in row:
                selected_ids.append(int(row["ID"]))

        # Return the original hiking routes.
        return [
            route for route in routes
            if route.id in selected_ids
        ]

    def show_routes_on_map(self, routes):
        """Display the selected routes on a Folium map."""

        map_object = fm.Map(
            location=[47.714849, 10.312662],
            zoom_start=11,
            control_scale=True
        )

        colors = [
            "blue", "red", "green",
            "purple", "orange", "darkred"
        ]

        for index, route in enumerate(routes):

            if not route.coordinates:
                continue

            fm.PolyLine(
                locations=route.coordinates,
                color=colors[index % len(colors)],
                weight=5,
                opacity=0.8,
                tooltip=route.name
            ).add_to(map_object)

            fm.Marker(
                location=route.coordinates[0],
                tooltip=f"Start: {route.name}"
            ).add_to(map_object)

            fm.Marker(
                location=route.coordinates[-1],
                tooltip=f"Ende: {route.name}"
            ).add_to(map_object)

        st_folium(
            map_object,
            width=None,
            height=650,
            use_container_width=True
        )

    def show_location_filters(self):
        """
        Display input fields for the start and end locations
        and their corresponding search radii.
        """

        st.subheader("Start- und Endpunkt eingrenzen")

        start_column, end_column = st.columns(2)

        with start_column:
            st.markdown("**Startpunkt**")

            start_place = st.text_input(
                "Startort eingeben",
                placeholder="z. B. Kempten",
                key="start_place"
            )

            start_radius = st.slider(
                "Radius um den Startpunkt (km)",
                min_value=1,
                max_value=50,
                value=10,
                key="start_radius"
            )

        with end_column:
            st.markdown("**Endpunkt**")

            end_place = st.text_input(
                "Endort eingeben",
                placeholder="z. B. Oberstdorf",
                key="end_place"
            )

            end_radius = st.slider(
                "Radius um den Endpunkt (km)",
                min_value=1,
                max_value=50,
                value=10,
                key="end_radius"
            )

        return start_place, start_radius, end_place, end_radius

    def run(self):
        """Run the complete application workflow."""

        st.set_page_config(
            page_title="Wander Routen Finder",
            layout="wide"
        )

        st.title("Wander Routen Finder")

        # Load data.
        try:
            self.load_data()

        except (FileNotFoundError, ValueError, TypeError) as error:
            st.error(f"Fehler beim Laden der Daten: {error}")
            return

        # Display filter controls.
        filter_values = self.show_filters()

        if filter_values is None:
            return

        (
            distance_range,
            duration_range,
            difficulty_range
        ) = filter_values

        # Display start and end location filters.
        (
            start_place,
            start_radius,
            end_place,
            end_radius
        ) = self.show_location_filters()

        # Execute the search only when the button is clicked.
        if st.button(
            "Wanderrouten suchen",
            type="primary",
            key="search_hiking_routes"
        ):

            # Apply the basic filters first.
            filtered_routes = functions.filter_by_range(
                self.data_analysis.data,
                distance_range[0],
                distance_range[1],
                duration_range[0],
                duration_range[1],
                difficulty_range[0],
                difficulty_range[1]
            )

            # Convert the start location into coordinates.
            start_coordinates = None

            if start_place.strip():
                start_coordinates = functions.get_coordinates(
                    start_place
                )

                if start_coordinates is None:
                    st.error(
                        f"Startort '{start_place}' wurde nicht gefunden."
                    )
                    return

            # Convert the end location into coordinates.
            end_coordinates = None

            if end_place.strip():
                end_coordinates = functions.get_coordinates(
                    end_place
                )

                if end_coordinates is None:
                    st.error(
                        f"Endort '{end_place}' wurde nicht gefunden."
                    )
                    return

            # Filter routes by their starting and ending points.
            filtered_routes = functions.filter_by_start_and_end(
                filtered_routes,
                start_coordinates=start_coordinates,
                end_coordinates=end_coordinates,
                start_radius=start_radius,
                end_radius=end_radius
            )

            # Store the results in the session.
            st.session_state["filtered_routes"] = filtered_routes

        # Display results only after a search has been performed.
        if "filtered_routes" not in st.session_state:
            st.info(
                "Stelle deine Filter ein und starte die Suche."
            )
            return

        filtered_routes = st.session_state["filtered_routes"]

        st.divider()

        if not filtered_routes:
            st.warning("Keine passenden Wanderrouten gefunden.")
            return

        st.success(
            f"{len(filtered_routes)} passende Wanderrouten gefunden."
        )

        # Display the table and retrieve selected routes.
        selected_routes = self.show_route_table(
            filtered_routes
        )

        st.divider()

        # Display route information and the map.
        column1, column2 = st.columns([1, 3])

        # Left column: information about selected routes.
        with column1:

            st.subheader("Ausgewählte Routen")

            if selected_routes:

                for route in selected_routes:

                    with st.expander(route.name):

                        st.write(f"**Region:** {route.region}")
                        st.write(
                            f"**Schwierigkeit:** {route.difficulty}"
                        )
                        st.write(f"**Länge:** {route.distance} km")
                        st.write(f"**Dauer:** {route.duration} Stunden")

            else:
                st.info(
                    "Wähle Routen aus, um sie auf der Karte anzuzeigen."
                )

        # Right column: map.
        with column2:

            self.show_routes_on_map(
                selected_routes
            )


# --------------------------------------------------
# Application entry point
# --------------------------------------------------

if __name__ == "__main__":

    app = HikingApp()
    app.run()