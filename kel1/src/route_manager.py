
import json
import os

from kel1.src.route import Route
from kel1.src.validator import validate_route_data


class RouteManager:

    def __init__(self, file_path="data/routes.json"):
        self.file_path = file_path
        self.routes = {}
        self.load_routes()

    def load_routes(self):
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(
                f"File tidak ditemukan: {self.file_path}"
            )

        with open(self.file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        for route_data in data.get("routes", []):
            valid, errors = validate_route_data(route_data)

            if not valid:
                print(
                    f"\nPeringatan data rute "
                    f"{route_data.get('route_id')}:"
                )

                for error in errors:
                    print("-", error)

                if route_data.get("data_status") == "verified":
                    print(
                        "Rute terverifikasi tidak dimuat "
                        "karena validasi gagal."
                    )
                    continue

            route = Route(
                route_id=route_data["route_id"],
                route_name=route_data["route_name"],
                directions=route_data.get("directions", {}),
                data_status=route_data.get(
                    "data_status",
                    "pending_verification"
                ),
                source_url=route_data.get("source_url"),
                demo_mode=True
            )

            if route.route_id in self.routes:
                raise ValueError(
                    f"ID rute duplikat: {route.route_id}"
                )

            self.routes[route.route_id] = route

    def get_route(self, route_id):
        return self.routes.get(str(route_id))

    def get_all_routes(self):
        return list(self.routes.values())

    def display_all_routes(self):
        print("\n========== KATALOG RUTE BRT ==========")

        if not self.routes:
            print("Belum ada data rute.")
            return

        for route in self.routes.values():
            forward_path = route.directions.get("forward")
            backward_path = route.directions.get("backward")

            forward_count = (
                forward_path.get_stop_count()
                if forward_path else 0
            )

            backward_count = (
                backward_path.get_stop_count()
                if backward_path else 0
            )

            if forward_count < 2 or backward_count < 2:
                status = "DATA TIDAK LENGKAP"
            elif route.data_status == "verified":
                status = "TERVERIFIKASI"
            else:
                status = "MODE DEMO"

            print(
                f"{route.route_id:6} | "
                f"{route.route_name:45} | "
                f"{status:20} | "
                f"F: {forward_count:2} | "
                f"B: {backward_count:2}"
            )

        print("\nKeterangan:")
        print("F = Jumlah halte arah forward")
        print("B = Jumlah halte arah backward")
        print("MODE DEMO = Dapat digunakan untuk simulasi")
        print("TERVERIFIKASI = Data rute telah diverifikasi")

    def search_stop(self, keyword):
        keyword = keyword.lower()
        results = []

        for route in self.routes.values():
            for direction, path in route.directions.items():
                for node in path.iter_nodes():
                    if keyword in node.stop_name.lower():
                        results.append({
                            "route_id": route.route_id,
                            "route_name": route.route_name,
                            "direction": direction,
                            "stop_id": node.stop_id,
                            "stop_name": node.stop_name
                        })

        return results

