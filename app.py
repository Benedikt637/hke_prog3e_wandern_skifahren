import streamlit as st

from main import *

class Application:
    def __init__(self) -> None:
        self.data_analysis: data.DataAnalysis | None = None

        # Prints the project info once
        if "project_info_shown" not in st.session_state:
            project_info.ProjectInfo().status()
            st.session_state.project_info_shown = True

    def load_data(self) -> data.DataAnalysis:
        analysis = data.DataAnalysis.from_files(
            data.DEFAULT_DATA_PATHS
        )
        self.data_analysis = analysis
        return analysis

    def run(self) -> None:
        analysis = self.load_data()

        st.session_state["route_distances"] = ( 
            functions.get_route_distance(analysis.data)
        )

        st.session_state["route_durations"] = (
            functions.get_route_duration(analysis.data)
        )

        user_interface.configure_page(analysis)

        

            
       
if __name__ == "__main__":
    Application().run()