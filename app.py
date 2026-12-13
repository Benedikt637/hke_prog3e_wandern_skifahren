import streamlit as st
from main import *

class Application:
    def __init__(self):
        self.route_data = None

    def load_data(self):
        self.route_data = data.DataAnalysis.from_files(
            data.DEFAULT_DATA_PATHS
        )

    def run(self):
        self.load_data()

        st.session_state["route_distances"] = ( 
            functions.get_route_distance(self.route_data.data)
        )

        st.session_state["route_durations"] = (
            functions.get_route_duration(self.route_data.data)
        )

        user_interface.configure_page()
       

if __name__ == "__main__":
    Application().run()