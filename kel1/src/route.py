
from kel1.src.doubly_linked_list import DoublyLinkedList


class Route:
    """Merepresentasikan satu rute dengan dua arah perjalanan."""

    def __init__(
        self,
        route_id,
        route_name,
        directions,
        data_status="pending_verification",
        source_url=None,
        demo_mode=False
    ):
        self.route_id = str(route_id)
        self.route_name = route_name
        self.data_status = data_status
        self.source_url = source_url
        self.demo_mode = demo_mode

        self.directions = {
            "forward": DoublyLinkedList(),
            "backward": DoublyLinkedList()
        }

        for direction in ("forward", "backward"):
            stops = directions.get(direction, [])

            for stop in stops:
                self.directions[direction].append(
                    stop["stop_id"],
                    stop["stop_name"]
                )

        self.validate_structure()

    def get_path(self, direction):
        if direction not in self.directions:
            raise ValueError("Arah perjalanan tidak valid.")

        return self.directions[direction]

    def validate_structure(self):
        for direction, path in self.directions.items():
            if not path.validate_integrity():
                raise ValueError(
                    f"Struktur DLL arah {direction} pada "
                    f"rute {self.route_id} tidak valid."
                )

            ids = [
                node.stop_id
                for node in path.iter_nodes()
            ]

            if len(ids) != len(set(ids)):
                raise ValueError(
                    f"ID halte duplikat pada rute "
                    f"{self.route_id}, arah {direction}."
                )

        return True

    @property
    def is_ready(self):
        forward = self.directions["forward"]
        backward = self.directions["backward"]

        has_enough_stops = (
            forward.get_stop_count() >= 2
            and backward.get_stop_count() >= 2
        )

        return (
            has_enough_stops
            and (
                self.data_status == "verified"
                or self.demo_mode
            )
        )

    def get_direction_count(self, direction):
        return self.get_path(direction).get_stop_count()

    def display_route(self):
        print(
            f"\nRUTE {self.route_id}: {self.route_name}"
        )

        for direction in ("forward", "backward"):
            print(f"\nArah {direction.upper()}:")

            path = self.get_path(direction)

            if path.is_empty():
                print("Data halte belum tersedia.")
            else:
                path.display_forward()

