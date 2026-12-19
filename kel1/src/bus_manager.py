
from kel1.src.bus import Bus
from kel1.src.event_logger import EventLogger


class BusManager:

    def __init__(self, min_gap_stops=1):
        self.buses = {}
        self.min_gap_stops = min_gap_stops
        self.logger = EventLogger()

    def dispatch_bus(
        self,
        bus_id,
        route_id,
        route_manager,
        direction="forward"
    ):
        bus_id = str(bus_id)

        if bus_id in self.buses:
            print("ID bus sudah digunakan.")
            return False

        route = route_manager.get_route(route_id)

        if route is None:
            print("Rute tidak ditemukan.")
            return False

        if not route.is_ready:
            print("Rute belum siap digunakan.")
            return False

        if direction not in ("forward", "backward"):
            print("Arah perjalanan tidak valid.")
            return False

        path = route.get_path(direction)

        # Semua bus harus berangkat dari halte pertama.
        start_node = path.head

        if start_node is None:
            print("Rute tidak memiliki halte awal.")
            return False

        # Cegah dua bus menempati halte awal yang sama.
        for other in self.buses.values():
            if other.status != "active":
                continue

            if other.route.route_id != route.route_id:
                continue

            if other.bus_position.stop_id == start_node.stop_id:
                print(
                    "Dispatch ditolak. Halte awal "
                    f"{start_node.stop_name} sedang ditempati "
                    "bus lain."
                )
                return False

        bus = Bus(
            bus_id=bus_id,
            route=route,
            direction=direction,
            start_node=start_node
        )

        self.buses[bus_id] = bus

        self.logger.log(
            "DISPATCH",
            f"Bus {bus_id} berangkat dari "
            f"{start_node.stop_name}, rute {route.route_id}, "
            f"arah {direction}.",
            bus_id
        )

        print(
            f"Bus {bus_id} berhasil diberangkatkan "
            f"dari halte pertama: {start_node.stop_name}."
        )

        return True

    def get_bus(self, bus_id):
        return self.buses.get(str(bus_id))

    def step_all(self):
        print("\n========== STEP BUS ==========")

        active_buses = [
            bus for bus in self.buses.values()
            if bus.status == "active"
        ]

        # Bus yang lebih depan diproses terlebih dahulu.
        ordered_buses = sorted(
            active_buses,
            key=lambda bus: (
                bus.route.route_id,
                bus.direction,
                bus.get_current_index()
            ),
            reverse=True
        )

        moved = 0

        for bus in ordered_buses:
            if getattr(bus, "delay_ticks", 0) > 0:
                print(f"Bus {bus.bus_id} tertunda ({bus.delay_ticks} menit).")
                continue

            next_node = bus.get_next_node()

            if next_node is None:
                bus.status = "arrived"

                self.logger.log(
                    "ARRIVAL",
                    f"Bus {bus.bus_id} tiba di terminal "
                    f"{bus.bus_position.stop_name}.",
                    bus.bus_id
                )

                print(
                    f"Bus {bus.bus_id} tiba di terminal "
                    f"{bus.bus_position.stop_name}."
                )
                continue

            if self._has_conflict(bus, next_node):
                self.logger.log(
                    "CONFLICT",
                    f"Bus {bus.bus_id} tertahan di "
                    f"{bus.bus_position.stop_name}.",
                    bus.bus_id
                )

                print(
                    f"Bus {bus.bus_id} tertahan karena konflik."
                )
                continue

            old_stop = bus.bus_position.stop_name

            bus.move_to(next_node)
            moved += 1

            self.logger.log(
                "MOVE",
                f"Bus {bus.bus_id} bergerak dari "
                f"{old_stop} ke {next_node.stop_name}.",
                bus.bus_id
            )

            print(
                f"Bus {bus.bus_id}: "
                f"{old_stop} -> {next_node.stop_name}"
            )

        if moved == 0:
            print("Tidak ada bus yang bergerak.")

    def _has_conflict(self, moving_bus, target_node):
        path = moving_bus.route.get_path(
            moving_bus.direction
        )

        target_index = path.index_of(target_node.stop_id)

        for other in self.buses.values():
            if other.bus_id == moving_bus.bus_id:
                continue

            if other.status != "active":
                continue

            if other.route.route_id != moving_bus.route.route_id:
                continue

            if (
                other.bus_position.stop_id
                == target_node.stop_id
            ):
                return True

            if other.direction == moving_bus.direction:
                other_index = other.get_current_index()

                distance = abs(target_index - other_index)

                if distance <= self.min_gap_stops:
                    return True

        return False

    def reverse_direction(self, bus_id):
        bus = self.get_bus(bus_id)

        if bus is None:
            print("Bus tidak ditemukan.")
            return False

        old_direction = bus.direction
        old_stop = bus.bus_position.stop_name
        old_position = bus.bus_position

        if not bus.reverse_direction():
            print(
                "Pergantian arah gagal. "
                "Bus harus berada di terminal akhir."
            )
            return False

        for other in self.buses.values():
            if other.bus_id == bus.bus_id:
                continue

            if other.status != "active":
                continue

            if other.route.route_id != bus.route.route_id:
                continue

            if (
                other.bus_position.stop_id
                == bus.bus_position.stop_id
            ):
                # Pulihkan posisi dan arah sebelumnya.
                bus.direction = old_direction
                bus.bus_position = old_position

                print(
                    "Pergantian arah ditolak karena terminal "
                    "sedang ditempati bus lain."
                )
                return False

        self.logger.log(
            "REVERSE",
            f"Bus {bus.bus_id} berganti arah dari "
            f"{old_direction} menjadi {bus.direction} "
            f"di {old_stop}.",
            bus.bus_id
        )

        print(
            f"Bus {bus.bus_id} berhasil berganti arah "
            f"menjadi {bus.direction.upper()}."
        )

        return True

    def display_all_buses(self):
        print("\n========== DAFTAR BUS ==========")

        if not self.buses:
            print("Belum ada bus.")
            return

        for bus in self.buses.values():
            bus.display_info()

    def detect_conflicts(self):
        print("\n========== DETEKSI KONFLIK ==========")

        conflicts = []

        active_buses = [
            bus for bus in self.buses.values()
            if bus.status == "active"
        ]

        for i in range(len(active_buses)):
            for j in range(i + 1, len(active_buses)):
                bus_a = active_buses[i]
                bus_b = active_buses[j]

                if (
                    bus_a.route.route_id
                    != bus_b.route.route_id
                ):
                    continue

                if (
                    bus_a.bus_position.stop_id
                    == bus_b.bus_position.stop_id
                ):
                    conflicts.append(
                        (
                            bus_a.bus_id,
                            bus_b.bus_id,
                            "Halte sama"
                        )
                    )
                    continue

                if bus_a.direction == bus_b.direction:
                    distance = abs(
                        bus_a.get_current_index()
                        - bus_b.get_current_index()
                    )

                    if distance <= self.min_gap_stops:
                        conflicts.append(
                            (
                                bus_a.bus_id,
                                bus_b.bus_id,
                                f"Jarak {distance} halte"
                            )
                        )

        if not conflicts:
            print("Tidak ditemukan konflik.")
        else:
            for bus_a, bus_b, reason in conflicts:
                print(
                    f"Konflik Bus {bus_a} dan Bus {bus_b}: "
                    f"{reason}"
                )

        return conflicts

    def get_bus_count(self):
        return len(self.buses)

