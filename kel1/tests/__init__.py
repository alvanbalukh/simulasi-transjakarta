import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def validate_route_data(route_data):
    errors = []

    required_fields = [
        "route_id",
        "route_name",
        "directions",
        "data_status"
    ]

    for field in required_fields:
        if field not in route_data:
            errors.append(f"Field {field} tidak ditemukan.")

    if errors:
        return False, errors

    directions = route_data["directions"]

    for direction in ("forward", "backward"):
        stops = directions.get(direction, [])

        if len(stops) < 2:
            errors.append(
                f"Rute {route_data['route_id']}: "
                f"data arah {direction} minimal 2 halte."
            )
            continue

        stop_ids = [
            str(stop.get("stop_id", ""))
            for stop in stops
        ]

        stop_names = [
            stop.get("stop_name", "").strip()
            for stop in stops
        ]

        if any(not stop_id for stop_id in stop_ids):
            errors.append(
                f"Rute {route_data['route_id']}: "
                f"ada ID halte kosong pada arah {direction}."
            )

        if any(not name for name in stop_names):
            errors.append(
                f"Rute {route_data['route_id']}: "
                f"ada nama halte kosong pada arah {direction}."
            )

        if len(stop_ids) != len(set(stop_ids)):
            errors.append(
                f"Rute {route_data['route_id']}: "
                f"ID halte duplikat pada arah {direction}."
            )

    if route_data["data_status"] == "verified":
        if not route_data.get("source_url"):
            errors.append(
                f"Rute {route_data['route_id']} "
                "belum memiliki sumber resmi."
            )

    return len(errors) == 0, errors


