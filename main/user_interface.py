import math
import folium as fm
import pandas as pd
import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder, JsCode
from streamlit_folium import st_folium
import base64 # for picture import

import main
from main.project_info_footer import FOOTER_HTML


def configure_page(analysis: main.data.DataAnalysis) -> None:
    st.set_page_config(
        page_title="Wander Routen Finder",
        layout="wide",
    )

    show_background_image("images/background.jpg")

    column_left, column_right = st.columns([1, 3])

    with column_left:
        st.write("") # Space in UI for better layout 
        distance_range = show_distance_filter(
            main.functions.get_route_distance(analysis.data)
        )

        duration_range = show_duration_filter(
            main.functions.get_route_duration(analysis.data)
        )
        with st.expander("Weitere Filter"):
             difficulty_range = show_difficulty_filter()
             start_place, start_radius = show_start_filter()
             end_place, end_radius = show_end_filter()


    with column_right:
        st.write("") # Space in UI for better layout 

        filtered_routes = main.functions.filter_routes(
                analysis.data,
                distance_range,
                duration_range,
                difficulty_range,
                start_place,
                start_radius,
                end_place,
                end_radius,
            )

        if filtered_routes is None:
            filtered_routes = []
    
        # Karte mit den ausgewählten Routen anzeigen
        selected_routes = show_route_table(filtered_routes)

        map_object = create_map()

        show_routes_on_map(
            map_object,
            selected_routes
        )

    show_info_footer()
        



def get_filtered_routes() -> list[main.data.HikingRoute]:
    return st.session_state.get("filtered_routes", [])


def save_filtered_routes(routes) -> None:
    st.session_state["filtered_routes"] = routes


def show_error(message) -> None:
    st.error(message)


def show_warning(message) -> None:
    st.warning(message)


def show_info(message) -> None:
    st.info(message)


def show_success(message) -> None:
    st.success(message)


def show_divider() -> None:
    st.divider()


def show_distance_filter(distances) -> tuple[float, float]:
    max_distance = math.ceil(max(distances) * 2) / 2

    st.markdown("**Weglänge (km)**")

    distance_range = st.slider(
        "Gewünschte Länge",
        min_value=0.0,
        max_value=float(max_distance),
        value=(0.0, float(max_distance)),
        step=0.5,
        label_visibility="collapsed",
        key="distance_range",
    )
    return distance_range


def show_duration_filter(durations) -> tuple[float, float]:
    max_duration = math.ceil(max(durations) * 2) / 2

    st.markdown("**Dauer (Stunden)**")

    duration_range = st.slider(
        "Gewünschte Dauer",
        min_value=0.0,
        max_value=float(max_duration),
        value=(0.0, float(max_duration)),
        step=0.5,
        label_visibility="collapsed",
        key="duration_range",
    )
    return duration_range


def show_difficulty_filter() -> tuple[float, float]:
    st.markdown("**Schwierigkeitsgrad (SAC)**")

    difficulty_range = st.slider(
        "Gewünschter Schwierigkeitsgrad",
        min_value=1,
        max_value=6,
        value=(1, 6),
        step=1,
        label_visibility="collapsed",
        key="difficulty_range",
    )
    return difficulty_range


def show_start_filter() -> tuple[str, int]:
    st.markdown("**Startpunkt**")

    start_place = st.text_input(
        "Startort eingeben",
        placeholder="z. B. Kempten",
        key="start_place",
    )

    start_radius = st.slider(
        "Radius um den Startpunkt (km)",
        min_value=1,
        max_value=50,
        value=10,
        key="start_radius",
    )
    return start_place, start_radius


def show_end_filter() -> tuple[str, int]:
    st.markdown("**Endpunkt**")

    end_place = st.text_input(
        "Endort eingeben",
        placeholder="z. B. Oberstdorf",
        key="end_place",
    )

    end_radius = st.slider(
        "Radius um den Endpunkt (km)",
        min_value=1,
        max_value=50,
        value=10,
        key="end_radius",
    )
    return end_place, end_radius


def show_search_button() -> None:
    return st.button(
        "Wanderrouten suchen",
        type="primary",
        key="search_hiking_routes",
        )


def show_route_table(routes: list[main.data.HikingRoute],) -> list[main.data.HikingRoute]:
    st.subheader("Gefundene Wanderrouten")

    routes_table = [
        {
            "ID": route.id,
            "Name": route.name,
            "Region": route.region,
            "Schwierigkeit": route.difficulty,
            "Länge (km)": route.distance,
            "Dauer (Stunden)": route.duration,
        }
        for route in routes
    ]

    dataframe = pd.DataFrame(routes_table)
    
    grid_builder = GridOptionsBuilder.from_dataframe(
        dataframe
    )

    grid_builder.configure_selection(
        selection_mode="multiple",
        use_checkbox=False,
    )

    double_click_handler = JsCode(
        """
        function(params) {
            params.node.setSelected(true, false);
        }
        """
    )

    grid_builder.configure_grid_options(
        onRowDoubleClicked=double_click_handler
    )

    table_result = AgGrid(
        dataframe,
        gridOptions=grid_builder.build(),
        height=350,
        theme="streamlit",
        allow_unsafe_jscode=True,
        update_on=["selectionChanged"],
        key="hiking_routes_table",
    )

    selected_rows = table_result.get("selected_rows")

    if selected_rows is None:
        return []

    if isinstance(selected_rows, pd.DataFrame):
        selected_rows = selected_rows.to_dict("records")

    if not selected_rows:
        return []

    selected_ids = [
        row["ID"]
        for row in selected_rows
        if isinstance(row, dict) and "ID" in row
    ]

    return [
        route
        for route in routes
        if route.id in selected_ids
    ]


def show_selected_routes(selected_routes) -> None:
    st.subheader("Ausgewählte Routen")

    if not selected_routes:

        st.info(
            "Wähle Routen aus, um sie auf der Karte anzuzeigen."
        )
        return

    for route in selected_routes:
        with st.expander(route.name):

            st.write(f"**Region:** {route.region}")

            st.write(
                f"**Schwierigkeit:** {route.difficulty}"
            )

            st.write(f"**Länge:** {route.distance} km")

            st.write(
                f"**Dauer:** {route.duration} Stunden"
            )


def create_map() -> fm.Map:
    return fm.Map(
        location=[47.714849, 10.312662],
        zoom_start=11,
        control_scale=True,
    )


def _get_routes_map_center(routes: list[main.data.HikingRoute],) -> tuple[float, float] | None:
    """Return the midpoint of the selected routes' combined bounds."""
    coordinates = [
        point
        for route in routes
        for point in route.end_coordinates
        if len(point) >= 2
    ]
    if not coordinates:
        return None

    latitudes = [point[0] for point in coordinates]
    longitudes = [point[1] for point in coordinates]
    return (
        (min(latitudes) + max(latitudes)) / 2,
        (min(longitudes) + max(longitudes)) / 2,
    )


def show_routes_on_map(map_object: fm.Map,routes: list[main.data.HikingRoute],) -> None:

    colors = [
        "blue",
        "red",
        "green",
        "purple",
        "orange",
        "darkred",
    ]


    for index, route in enumerate(routes):
        if not route.end_coordinates:
            continue

        fm.PolyLine(
            locations=route.end_coordinates,
            color=colors[index % len(colors)],
            weight=5,
            opacity=0.8,
            tooltip=route.name,
        ).add_to(map_object)

        fm.Marker(
            location=route.end_coordinates[0],
            tooltip=f"Start: {route.name}",
        ).add_to(map_object)

        fm.Marker(
            location=route.end_coordinates[-1],
            tooltip=f"Ende: {route.name}",
        ).add_to(map_object)

    st_folium(
        map_object,
        width=None,
        height=450,
        use_container_width=True,
        center=_get_routes_map_center(routes),
    )


def show_results(selected_routes) -> None:
    column1, column2 = st.columns([1, 3])

    with column1:
        show_selected_routes(selected_routes)

    with column2:
        show_routes_on_map(create_map(), selected_routes)


def show_info_footer() -> None:
    st.markdown(
        FOOTER_HTML,
        unsafe_allow_html=True,
    )


# AI generated function to show a background image in Streamlit
def show_background_image(image_path) -> None:
    with open(image_path, "rb") as image_file:
        encoded_image = base64.b64encode(image_file.read()).decode()

    st.markdown(
        f"""
        <div style="
            background-image: url('data:image/jpeg;base64,{encoded_image}');
            background-size: cover;
            background-position: center;
            height: 150px;
            width: 100%;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
        ">
            <h1 style="
                color: grey;
                font-size: 125px;
                text-shadow: 10px 10px 25px black;
            ">
                Wander Routen Finder
            </h1>
        </div>
        """,
        unsafe_allow_html=True
    )