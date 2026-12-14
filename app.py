import streamlit as st

from main import *

class Application:
    def __init__(self) -> None:
        self.data_analysis: data.DataAnalysis | None = None

    def load_data(self) -> None:
        self.data_analysis = data.DataAnalysis.from_files(
            data.DEFAULT_DATA_PATHS
        )

    def run(self) -> None:
        self.load_data()
        user_interface.data_analysis = self.data_analysis

        st.session_state["route_distances"] = ( 
            functions.get_route_distance(self.data_analysis.data)
        )

        st.session_state["route_durations"] = (
            functions.get_route_duration(self.data_analysis.data)
        )

        user_interface.configure_page()
       
if __name__ == "__main__":
    Application().run()