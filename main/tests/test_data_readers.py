
import unittest
import json
import tempfile
import shutil
from pathlib import Path

from main.readers.JsonDataReader import JsonDataReader, _parse_float


class TestJsonDataReader(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.reader = JsonDataReader()
        self.file = self.folder / "test.json"

    def tearDown(self) -> None:
        shutil.rmtree(self.folder)

    def create_file(self, data) -> None:
        self.file.write_text(json.dumps(data))
        return self.file

    def test_single_route(self) -> None:
        data = {
            "id": 1,
            "name": "Bergwanderung",
            "region": "Bayern",
            "schwierigkeit": "T2",
            "dauer": 4.5,
            "laenge": 12.3
        }

        routes = self.reader.read(self.create_file(data))

        self.assertEqual(len(routes), 1)
        self.assertEqual(routes[0].name, "Bergwanderung")
        self.assertEqual(routes[0].duration, 4.5)
        self.assertEqual(routes[0].distance, 12.3)

    def test_multiple_routes(self) -> None:
        data = [
            {"id": 1, "name": "Route A"},
            {"id": 2, "name": "Route B"}
        ]

        routes = self.reader.read(self.create_file(data))

        self.assertEqual(len(routes), 2)
        self.assertEqual(routes[0].name, "Route A")
        self.assertEqual(routes[1].name, "Route B")

    def test_geojson_coordinates(self) -> None:
        data = {
            "features": [{
                "properties": {"id": 1, "name": "Geo Route"},
                "geometry": {
                    "coordinates": [[11.5, 47.2], [11.6, 47.3]]
                }
            }]
        }

        routes = self.reader.read(self.create_file(data))

        self.assertEqual(
            routes[0].end_coordinates,
            [[47.2, 11.5], [47.3, 11.6]]
        )

    def test_missing_attributes(self) -> None:
        routes = self.reader.read(self.create_file({"id": 1}))

        self.assertEqual(routes[0].name, "Unknown Route")
        self.assertEqual(routes[0].region, "Unknown Region")
        self.assertEqual(routes[0].duration, 0.0)
        self.assertEqual(routes[0].distance, 0.0)

    def test_invalid_json(self) -> None:
        self.file.write_text("{invalid}")

        with self.assertRaises(json.JSONDecodeError):
            self.reader.read(self.file)

    def test_empty_feature_collection(self) -> None:
        routes = self.reader.read(self.create_file({"features": []}))

        self.assertEqual(routes, [])



class TestParseFloat(unittest.TestCase):
    def test_parse_integer(self) -> None:
        self.assertEqual(_parse_float(5), 5.0)

    def test_parse_comma_number(self) -> None:
        self.assertEqual(_parse_float("5,5"), 5.5)

    def test_parse_decimal_number(self) -> None:
        self.assertEqual(_parse_float("5.5"), 5.5)

    def test_parse_none(self) -> None:
        self.assertEqual(_parse_float(None), 0.0)

    def test_parse_invalid_value(self) -> None:
        self.assertEqual(_parse_float("abc"), 0.0)

    def test_parse_boolean(self) -> None:
        self.assertEqual(_parse_float(True), 0.0)