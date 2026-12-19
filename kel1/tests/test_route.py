import json
import pytest

from kel1.src.route import Route
from kel1.src.route_manager import RouteManager


def sample_stops():

    return [
        {"stop_id": 101, "stop_name": "Blok M"},
        {"stop_id": 102, "stop_name": "Bundaran Senayan"},
        {"stop_id": 103, "stop_name": "Kota"},
    ]


def test_create_route():

    route = Route("1", "Blok M - Kota", "Blok M", "Kota", sample_stops(), "verified")

    assert route.route_id == "1"
    assert route.stops.get_stop_count() == 3


def test_route_ready():

    route = Route("1", "Blok M - Kota", "Blok M", "Kota", sample_stops(), "verified")

    assert route.is_ready is True


def test_route_not_verified():

    route = Route(
        "2", "Rute Contoh", "Terminal A", "Terminal B", [], "pending_verification"
    )

    assert route.is_ready is False


def test_invalid_start_terminal():

    with pytest.raises(ValueError):
        Route("1", "Rute Contoh", "Terminal Salah", "Kota", sample_stops(), "verified")


def test_duplicate_stop_id():

    stops = [
        {"stop_id": 101, "stop_name": "Blok M"},
        {"stop_id": 101, "stop_name": "Kota"},
    ]

    with pytest.raises(ValueError):
        Route("1", "Rute Contoh", "Blok M", "Kota", stops, "pending_verification")


def test_load_json(tmp_path):

    data = {
        "routes": [
            {
                "route_id": "1",
                "route_name": "Blok M - Kota",
                "start_terminal": "Blok M",
                "end_terminal": "Kota",
                "data_status": "verified",
                "stops": sample_stops(),
            }
        ]
    }

    file_path = tmp_path / "routes.json"

    file_path.write_text(json.dumps(data), encoding="utf-8")

    manager = RouteManager()

    total = manager.load_from_json(file_path)

    assert total == 1
    assert manager.get_route("1") is not None


def test_search_stop():

    manager = RouteManager()

    route = Route("1", "Blok M - Kota", "Blok M", "Kota", sample_stops(), "verified")

    manager.routes["1"] = route

    results = manager.search_stop(102)

    assert len(results) == 1
    assert results[0]["stop"].stop_name == "Bundaran Senayan"

