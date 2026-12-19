
import unittest

from kel1.src.route import Route
from kel1.src.bus import Bus
from kel1.src.bus_manager import BusManager


class FakeRouteManager:

    def __init__(self, route):
        self.route = route

    def get_route(self, route_id):
        if str(route_id) == self.route.route_id:
            return self.route
        return None


class TestTransJakartaProject(unittest.TestCase):

    def setUp(self):
        directions = {
            "forward": [
                {"stop_id": "A", "stop_name": "Blok M"},
                {"stop_id": "B", "stop_name": "ASEAN"},
                {"stop_id": "C", "stop_name": "Bundaran Senayan"},
                {"stop_id": "D", "stop_name": "Bendungan Hilir"},
                {"stop_id": "E", "stop_name": "Kota"}
            ],
            "backward": [
                {"stop_id": "E", "stop_name": "Kota"},
                {"stop_id": "D", "stop_name": "Bendungan Hilir"},
                {"stop_id": "C", "stop_name": "Bundaran Senayan"},
                {"stop_id": "F", "stop_name": "Kejaksaan Agung"},
                {"stop_id": "A", "stop_name": "Blok M"}
            ]
        }

        self.route = Route(
            route_id="TEST",
            route_name="Rute Pengujian",
            directions=directions,
            data_status="verified",
            source_url="https://example.com/test-map"
        )

        self.route_manager = FakeRouteManager(self.route)


    def test_detect_same_stop_conflict(self):
        manager = BusManager(min_gap_stops=1)

        manager.dispatch_bus(
            "TJ-16", "TEST", self.route_manager, "forward"
        )

        manager.dispatch_bus(
            "TJ-17", "TEST", self.route_manager, "backward"
        )

        bus_a = manager.get_bus("TJ-16")
        bus_b = manager.get_bus("TJ-17")

        # Simulasikan kedua bus berada di halte Blok M.
        bus_b.bus_position = (
            self.route.get_path("backward").find_stop("A")
        )

        conflicts = manager.detect_conflicts()

        self.assertEqual(len(conflicts), 1)
        self.assertEqual(
            conflicts[0][2],
            "Halte sama"
        )

    
    def test_reverse_rejected_before_terminal(self):
        bus = Bus("TJ-10", self.route, "forward")

        # Bus masih berada di halte awal.
        self.assertFalse(bus.reverse_direction())
        self.assertEqual(bus.direction, "forward")

        # Bus bergerak satu halte, tetapi belum mencapai terminal.
        bus.move_to(bus.get_next_node())

        self.assertFalse(bus.reverse_direction())
        self.assertEqual(bus.direction, "forward")

    def test_reverse_allowed_at_terminal(self):
        bus = Bus("TJ-11", self.route, "forward")

        # Bergerak sampai terminal akhir.
        while bus.can_step():
            bus.move_to(bus.get_next_node())

        self.assertEqual(
            bus.get_current_stop().stop_name,
            "Kota"
        )

        self.assertTrue(bus.reverse_direction())
        self.assertEqual(bus.direction, "backward")
        self.assertEqual(
            bus.get_current_stop().stop_name,
            "Kota"
        )

    def test_two_buses_move_without_conflict(self):
        manager = BusManager(min_gap_stops=1)

        self.assertTrue(
            manager.dispatch_bus(
                "TJ-12", "TEST", self.route_manager, "forward"
            )
        )

        self.assertTrue(
            manager.dispatch_bus(
                "TJ-13", "TEST", self.route_manager, "forward"
            )
        )

        bus_a = manager.get_bus("TJ-12")
        bus_b = manager.get_bus("TJ-13")

        initial_distance = abs(
            bus_a.get_current_index()
            - bus_b.get_current_index()
        )

        self.assertGreater(initial_distance, 1)

        manager.step_all()

        final_distance = abs(
            bus_a.get_current_index()
            - bus_b.get_current_index()
        )

        self.assertGreater(final_distance, 1)

    def test_opposite_direction_dispatch(self):
        manager = BusManager(min_gap_stops=1)

        self.assertTrue(
            manager.dispatch_bus(
                "TJ-14", "TEST", self.route_manager, "forward"
            )
        )

        self.assertTrue(
            manager.dispatch_bus(
                "TJ-15", "TEST", self.route_manager, "backward"
            )
        )

        bus_a = manager.get_bus("TJ-14")
        bus_b = manager.get_bus("TJ-15")

        self.assertNotEqual(
            bus_a.bus_position.stop_id,
            bus_b.bus_position.stop_id
        )


    def test_route_ready(self):
        self.assertTrue(self.route.is_ready)

    def test_forward_movement(self):
        bus = Bus("TJ-01", self.route, "forward")

        self.assertEqual(
            bus.get_current_stop().stop_name,
            "Blok M"
        )

        self.assertTrue(bus.can_step())

        bus.move_to(bus.get_next_node())

        self.assertEqual(
            bus.get_current_stop().stop_name,
            "ASEAN"
        )

    def test_backward_movement(self):
        bus = Bus("TJ-02", self.route, "backward")

        self.assertEqual(
            bus.get_current_stop().stop_name,
            "Kota"
        )

        self.assertTrue(bus.can_step())

        bus.move_to(bus.get_next_node())

        self.assertEqual(
            bus.get_current_stop().stop_name,
            "Bendungan Hilir"
        )

    def test_reverse_direction(self):
        bus = Bus("TJ-03", self.route, "forward")

        # Gerakkan bus hingga terminal Kota.
        for _ in range(4):
            bus.move_to(bus.get_next_node())

        self.assertEqual(
            bus.get_current_stop().stop_name,
            "Kota"
        )

        self.assertTrue(bus.reverse_direction())
        self.assertEqual(bus.direction, "backward")
        self.assertEqual(
            bus.get_current_stop().stop_name,
            "Kota"
        )

        bus.move_to(bus.get_next_node())

        self.assertEqual(
            bus.get_current_stop().stop_name,
            "Bendungan Hilir"
        )

    def test_dispatch_bus(self):
        manager = BusManager(min_gap_stops=1)

        result = manager.dispatch_bus(
            "TJ-04",
            "TEST",
            self.route_manager,
            "forward"
        )

        self.assertTrue(result)
        self.assertEqual(manager.get_bus_count(), 1)

    def test_dispatch_two_buses(self):
        manager = BusManager(min_gap_stops=1)

        first = manager.dispatch_bus(
            "TJ-05",
            "TEST",
            self.route_manager,
            "forward"
        )

        second = manager.dispatch_bus(
            "TJ-06",
            "TEST",
            self.route_manager,
            "forward"
        )

        self.assertTrue(first)
        self.assertTrue(second)

        bus_a = manager.get_bus("TJ-05")
        bus_b = manager.get_bus("TJ-06")

        distance = abs(
            bus_a.get_current_index()
            - bus_b.get_current_index()
        )

        self.assertGreater(distance, 1)

    def test_step_all(self):
        manager = BusManager()

        manager.dispatch_bus(
            "TJ-07",
            "TEST",
            self.route_manager,
            "forward"
        )

        bus = manager.get_bus("TJ-07")
        initial_position = bus.get_current_stop().stop_name

        manager.step_all()

        self.assertNotEqual(
            bus.get_current_stop().stop_name,
            initial_position
        )

    def test_conflict_detection(self):
        manager = BusManager(min_gap_stops=1)

        manager.dispatch_bus(
            "TJ-08",
            "TEST",
            self.route_manager,
            "forward"
        )

        manager.dispatch_bus(
            "TJ-09",
            "TEST",
            self.route_manager,
            "forward"
        )

        conflicts = manager.detect_conflicts()

        self.assertEqual(len(conflicts), 0)

    


if __name__ == "__main__":
    unittest.main()
0
