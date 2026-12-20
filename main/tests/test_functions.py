import unittest
import json
import tempfile
import shutil
from pathlib import Path

from main.data import HikingRoute
from main.readers.JsonDataReader import JsonDataReader
from main.functions import get_coordinates, get_route_difficulty_number, get_route_duration, get_route_distance


class TestGetCoordinates(unittest.TestCase):
    # Setup and teardown not needed, because no files are created
    def test_empty_place(self) -> None:
        self.assertIsNone(get_coordinates(""))

    def test_whitespace_place(self) -> None:
        self.assertIsNone(get_coordinates("   "))

    def test_kempten_name(self) -> None:
        result = get_coordinates("Kempten")

        self.assertIsNotNone(result)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
    
    def test_kempten_plz(self) -> None:
        result = get_coordinates("87435")

        self.assertIsNotNone(result)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
    
    def test_non_existent_place(self) -> None:
        result = get_coordinates("ThisPlaceDoesNotExist12345")
        self.assertIsNone(result)

# Muss erst in get_coordinates implementiert werden damit der Test erfüllt werden kann.
    """def test_none_existent_plz(self):
        result = get_coordinates("00000")
        self.assertIsNone(result)"""


        
def create_test_data() -> None:
    return [
        HikingRoute(1, "Wanderung Eins", "Bayern", "T5", 2, 13),
        HikingRoute(2, "Wanderung Zwei", "Bayern", "T4", 4, 1),
        HikingRoute(3, "Wanderung Drei", "Bayern", "T3", 6, 11),
        HikingRoute(4, "Wanderung Vier", "Bayern", "T2", 5, 9),
        HikingRoute(5, "Wanderung Fünf", "Bayern", "T1", 7, 8),
    ]


class TestGetDifficulty(unittest.TestCase):
    def setUp(self) -> None:
        self.routes = create_test_data()

    def test_get_correct_difficulty_number(self) -> None:
        test_result = get_route_difficulty_number(self.routes [0])
        self.assertEqual(test_result, 5)

    def test_get_incorrect_difficulty_number(self) -> None:
        test_result = get_route_difficulty_number(self.routes [1])
        self.assertNotEqual(test_result, 2)
        

class TestGetDuration(unittest.TestCase):
    def setUp(self) -> None:
        self.routes = create_test_data()

    def test_get_correct_route_duration(self) -> None:
        test_result = get_route_duration(self.routes)
        self.assertEqual(test_result, [2, 4, 6, 5, 7])

    def test_get_incorrect_route_duration(self) -> None:
        test_result = get_route_duration(self.routes)
        self.assertNotEqual(test_result, [1, 2, 3, 4, 5])


class TestGetDistance(unittest.TestCase):
    def setUp(self) -> None:
        self.routes = create_test_data()

    def test_get_correct_route_distance(self) -> None:
        test_result = get_route_distance(self.routes)
        self.assertEqual(test_result, [13, 1, 11, 9, 8])

    def test_get_incorrect_route_distance(self) -> None:
        test_result = get_route_distance(self.routes)
        self.assertNotEqual(test_result, [-1, 2, 3, 4, 5])