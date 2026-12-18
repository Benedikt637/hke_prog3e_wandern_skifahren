
import unittest
import json
import tempfile
import shutil
from pathlib import Path

from main.data import HikingRoute, DataAnalysis


class TestHikingRoute(unittest.TestCase):
    def setUp(self):
        self.route = HikingRoute(
            1, "Bergwanderung", "Bayern", "T2", 4.5, 12.3
        )

    def test_route_id(self):
        self.assertEqual(self.route.id, 1)

    def test_route_samples(self):
        self.route.end_coordinates = [[47.2, 10.5], [47.3, 10.6]]

        self.assertEqual(self.route.n_samples(), 2)



class TestDataAnalysis(unittest.TestCase):
    def setUp(self):
        self.route = HikingRoute(
            1, "Bergwanderung", "Bayern", "T2", 4.5, 12.3
        )

    def test_single_route(self):
        analysis = DataAnalysis(self.route)

        self.assertEqual(len(analysis.data), 1)
        self.assertEqual(analysis.data[0].name, "Bergwanderung")

    def test_multiple_routes(self):
        routes = [
            self.route,
            HikingRoute(2, "Route B", "Bayern", "T3", 3, 8)
        ]

        analysis = DataAnalysis(routes)

        self.assertEqual(len(analysis.data), 2)

    def test_tuple_routes(self):
        analysis = DataAnalysis((self.route,))

        self.assertIsInstance(analysis.data, list)
        self.assertEqual(len(analysis.data), 1)

    def test_empty_routes(self):
        with self.assertRaises(ValueError):
            DataAnalysis([])

    def test_status(self):
        analysis = DataAnalysis(self.route)

        self.assertEqual(analysis.status(), "1 routes loaded")

    def test_data_setter(self):
        analysis = DataAnalysis(self.route)

        new_route = HikingRoute(2, "Route B", "Bayern", "T3", 3, 8)
        analysis.data = new_route

        self.assertEqual(analysis.data[0].name, "Route B")


class TestDataAnalysisFiles(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.folder)

    def create_file(self, name, data):
        file = self.folder / name
        file.write_text(json.dumps(data))
        return file

    def test_from_file(self):
        data = {
            "id": 1,
            "name": "Bergwanderung",
            "region": "Bayern",
            "schwierigkeit": "T2",
            "dauer": 4.5,
            "laenge": 12.3
        }

        file = self.create_file("route.json", data)
        analysis = DataAnalysis.from_file(file)

        self.assertEqual(len(analysis.data), 1)
        self.assertEqual(analysis.data[0].name, "Bergwanderung")

    def test_from_files(self):
        data1 = {
            "id": 1,
            "name": "Route A",
            "region": "Bayern",
            "schwierigkeit": "T2",
            "dauer": 4,
            "laenge": 10
        }

        data2 = {
            "id": 2,
            "name": "Route B",
            "region": "Tirol",
            "schwierigkeit": "T3",
            "dauer": 5,
            "laenge": 12
        }

        file1 = self.create_file("route1.json", data1)
        file2 = self.create_file("route2.json", data2)

        analysis = DataAnalysis.from_files([file1, file2])

        self.assertEqual(len(analysis.data), 2)
        self.assertEqual(analysis.data[0].name, "Route A")
        self.assertEqual(analysis.data[1].name, "Route B")

    def test_unsupported_file_format(self):
        file = self.folder / "route.txt"

        with self.assertRaises(ValueError):
            DataAnalysis.from_file(file)

    def test_unsupported_format_in_from_files(self):
        file = self.folder / "route.txt"

        with self.assertRaises(ValueError):
            DataAnalysis.from_files([file])

    def test_invalid_json_file(self):
        file = self.folder / "invalid.json"
        file.write_text("{invalid}")

        with self.assertRaises(json.JSONDecodeError):
            DataAnalysis.from_file(file)

    def test_empty_files_list(self):
        with self.assertRaises(ValueError):
            DataAnalysis.from_files([])