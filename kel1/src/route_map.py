
class RouteMap:

    @staticmethod
    def display(route, buses=None):
        buses = buses or []

        print("\n========== DYNAMIC ROUTE MAP ==========")
        print(f"Rute {route.route_id}: {route.route_name}")

        for direction in ("forward", "backward"):
            path = route.get_path(direction)

            print(f"\nArah {direction.upper()}")

            if path.is_empty():
                print("Data halte belum tersedia.")
                continue

            nodes = list(path.iter_nodes())

            for index, node in enumerate(nodes):
                bus_ids = [
                    bus.bus_id
                    for bus in buses
                    if (
                        bus.direction == direction
                        and bus.bus_position.stop_id == node.stop_id
                    )
                ]

                if bus_ids:
                    marker = "[" + ",".join(bus_ids) + "]"
                else:
                    marker = ""

                print(f"  {node.stop_name} {marker}")

                if index < len(nodes) - 1:
                    print("       |")
                    print("       v")
