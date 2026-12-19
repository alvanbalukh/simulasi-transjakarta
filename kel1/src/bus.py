
class Bus:
    """Merepresentasikan bus yang bergerak pada satu jalur rute."""

    def __init__(
        self,
        bus_id,
        route,
        direction="forward",
        start_node=None
    ):
        if not route.is_ready:
            raise ValueError(
                f"Rute {route.route_id} belum siap digunakan."
            )

        if direction not in ("forward", "backward"):
            raise ValueError("Arah bus tidak valid.")

        self.bus_id = str(bus_id)
        self.route = route
        self.direction = direction

        path = self.route.get_path(direction)
        self.bus_position = start_node or path.head

        if self.bus_position is None:
            raise ValueError("Posisi awal bus tidak tersedia.")

        self.total_steps = 0
        self.status = "active"

    @property
    def current_node(self):
        return self.bus_position

    def get_current_stop(self):
        return self.bus_position

    def get_current_index(self):
        path = self.route.get_path(self.direction)
        return path.index_of(self.bus_position.stop_id)

    def can_step(self):
        return self.bus_position.next is not None

    def get_next_node(self):
        return self.bus_position.next

    def move_to(self, node):
        if node is None:
            return False

        self.bus_position = node
        self.total_steps += 1
        self.status = "active"
        return True

    def reverse_direction(self):
        """
        Berganti arah hanya jika bus berada di terminal akhir
        jalur yang sedang ditempuh.
        """

        current_path = self.route.get_path(self.direction)

        # Pastikan bus berada di terminal akhir.
        if self.bus_position is not current_path.tail:
            return False

        new_direction = (
            "backward" if self.direction == "forward"
            else "forward"
        )

        new_path = self.route.get_path(new_direction)

        if new_path.head is None:
            return False

        # Pastikan nama terminal kedua arah sama.
        if (
            new_path.head.stop_name.strip().lower()
            != self.bus_position.stop_name.strip().lower()
        ):
            return False

        # Pindahkan bus ke jalur arah sebaliknya.
        self.direction = new_direction
        self.bus_position = new_path.head
        self.status = "active"

        return True

    def display_info(self):
        print(
            f"Bus {self.bus_id} | "
            f"Rute {self.route.route_id} | "
            f"{self.direction.upper()} | "
            f"Posisi: {self.bus_position.stop_name} | "
            f"Langkah: {self.total_steps} | "
            f"Status: {self.status}"
        )
