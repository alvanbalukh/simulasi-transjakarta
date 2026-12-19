
import pytest

from kel1.src.bus import Bus
from kel1.src.bus_manager import BusManager
from kel1.src.route import Route
from kel1.src.route_manager import RouteManager


def create_route():
    stops = [
        {"stop_id": 101, "stop_name": "Blok M"},
        {"stop_id": 102, "stop_name": "Bundaran Senayan"},
        {"stop_id": 103, "stop_name": "Senayan Bank Jakarta"},
        {"stop_id": 104, "stop_name": "Bendungan Hilir"},
        {"stop_id": 105, "stop_name": "Kota"}
    ]

    return Route(
        "1",
        "Blok M - Kota",
        "Blok M",
        "Kota",
        stops,
        "verified"
    )


def create_route_manager():
    manager = RouteManager()
    route = create_route()
    manager.routes[route.route_id] = route
    return manager


# ===== TEST TAHAP 2: BUS MOVEMENT =====

def test_bus_initial_position():
    bus = Bus("TJ-001", create_route())

    assert bus.bus_position.stop_name == "Blok M"


def test_bus_step_forward():
    bus = Bus("TJ-001", create_route())

    assert bus.step() is True
    assert bus.bus_position.stop_name == "Bundaran Senayan"


def test_bus_multiple_steps():
    bus = Bus("TJ-001", create_route())

    bus.step()
    bus.step()

    assert bus.bus_position.stop_name == "Senayan Bank Jakarta"
    assert bus.total_steps == 2


def test_bus_cannot_pass_terminal():
    bus = Bus("TJ-001", create_route())

    for _ in range(4):
        assert bus.step() is True

    assert bus.bus_position.stop_name == "Kota"
    assert bus.step() is False
    assert bus.total_steps == 4


def test_bus_reverse_direction():
    bus = Bus("TJ-001", create_route())

    bus.step()
    bus.reverse_direction()
    bus.step()

    assert bus.direction == "backward"
    assert bus.bus_position.stop_name == "Blok M"


def test_bus_cannot_move_backward_from_start():
    bus = Bus("TJ-001", create_route())

    bus.reverse_direction()

    assert bus.step() is False
    assert bus.bus_position.stop_name == "Blok M"


def test_bus_rejects_unready_route():
    route = Route(
        "2",
        "Rute Kosong",
        "Terminal A",
        "Terminal B",
        [],
        "pending_verification"
    )

    with pytest.raises(ValueError):
        Bus("TJ-002", route)


# ===== TEST TAHAP 3: BUS MANAGER =====

def test_dispatch_bus():
    manager = create_route_manager()
    bus_manager = BusManager()

    bus = bus_manager.dispatch_bus(
        "TJ-001", "1", manager
    )

    assert bus.bus_id == "TJ-001"
    assert bus_manager.get_bus("TJ-001") is bus


def test_dispatch_duplicate_bus_id():
    manager = create_route_manager()
    bus_manager = BusManager()

    bus_manager.dispatch_bus("TJ-001", "1", manager)

    with pytest.raises(ValueError):
        bus_manager.dispatch_bus("TJ-001", "1", manager)


def test_dispatch_unknown_route():
    manager = create_route_manager()
    bus_manager = BusManager()

    with pytest.raises(ValueError):
        bus_manager.dispatch_bus("TJ-002", "999", manager)


def test_multiple_buses():
    manager = create_route_manager()
    bus_manager = BusManager()

    bus_manager.dispatch_bus("TJ-001", "1", manager)
    bus_manager.dispatch_bus("TJ-002", "1", manager)

    assert bus_manager.get_bus_count() == 2


def test_step_all_buses():
    manager = create_route_manager()
    bus_manager = BusManager()

    bus_manager.dispatch_bus("TJ-001", "1", manager)
    bus_manager.dispatch_bus("TJ-002", "1", manager)

    results = bus_manager.step_all()

    assert results["TJ-001"]["moved"] is True
    assert results["TJ-002"]["moved"] is True

    assert bus_manager.get_bus("TJ-001").get_current_stop().stop_name == "Bundaran Senayan"
    assert bus_manager.get_bus("TJ-002").get_current_stop().stop_name == "Bundaran Senayan"


def test_reverse_selected_bus():
    manager = create_route_manager()
    bus_manager = BusManager()

    bus_manager.dispatch_bus("TJ-001", "1", manager)
    bus_manager.dispatch_bus("TJ-002", "1", manager)

    bus_manager.step_all()
    bus_manager.reverse_direction("TJ-001")

    assert bus_manager.get_bus("TJ-001").direction == "backward"
    assert bus_manager.get_bus("TJ-002").direction == "forward"


def test_reverse_unknown_bus():
    bus_manager = BusManager()

    with pytest.raises(ValueError):
        bus_manager.reverse_direction("TJ-999")

