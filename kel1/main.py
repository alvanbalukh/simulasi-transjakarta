
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kel1.src.route_manager import RouteManager
from kel1.src.bus_manager import BusManager
from kel1.src.route_map import RouteMap


def show_menu():
    print("\n" + "=" * 55)
    print("       TRANSJAKARTA ROUTE MANAGEMENT SYSTEM")
    print("=" * 55)

    print("1.  Tampilkan katalog rute")
    print("2.  Tampilkan detail rute")
    print("3.  Cari halte")
    print("4.  Dispatch bus")
    print("5.  STEP - Gerakkan semua bus")
    print("6.  Reverse direction bus")
    print("7.  Tampilkan seluruh bus")
    print("8.  Tampilkan Dynamic Route Map")
    print("9.  Deteksi konflik bus")
    print("10. Tampilkan Event Log")
    print("11. Export Event Log")
    print("0.  Keluar")

    print("=" * 55)


def main():
    try:
        route_manager = RouteManager("data/routes.json")
    except Exception as error:
        print(f"Gagal memuat data rute: {error}")
        return

    bus_manager = BusManager(min_gap_stops=1)

    print("\nSistem berhasil dijalankan.")

    while True:
        show_menu()

        choice = input("Pilih menu: ").strip()

        if choice == "1":
            route_manager.display_all_routes()

        elif choice == "2":
            route_id = input("Masukkan ID rute: ").strip()

            route = route_manager.get_route(route_id)

            if route:
                route.display_route()
            else:
                print("Rute tidak ditemukan.")

        elif choice == "3":
            keyword = input("Masukkan nama halte: ").strip()

            results = route_manager.search_stop(keyword)

            if not results:
                print("Halte tidak ditemukan.")
            else:
                for result in results:
                    print(
                        f"Rute {result['route_id']} | "
                        f"{result['route_name']} | "
                        f"{result['direction']} | "
                        f"{result['stop_name']}"
                    )

        elif choice == "4":
            bus_id = input("ID bus: ").strip()
            route_id = input("ID rute: ").strip()

            direction = input(
                "Arah (forward/backward) [forward]: "
            ).strip().lower() or "forward"

            bus_manager.dispatch_bus(
                bus_id,
                route_id,
                route_manager,
                direction
            )

        elif choice == "5":
            bus_manager.step_all()

        elif choice == "6":
            bus_id = input("Masukkan ID bus: ").strip()

            bus_manager.reverse_direction(bus_id)

        elif choice == "7":
            bus_manager.display_all_buses()

        elif choice == "8":
            route_id = input("Masukkan ID rute: ").strip()

            route = route_manager.get_route(route_id)

            if route:
                related_buses = [
                    bus
                    for bus in bus_manager.buses.values()
                    if bus.route.route_id == route.route_id
                ]

                RouteMap.display(route, related_buses)
            else:
                print("Rute tidak ditemukan.")

        elif choice == "9":
            bus_manager.detect_conflicts()

        elif choice == "10":
            bus_manager.logger.display_events()

        elif choice == "11":
            bus_manager.logger.export_json()

        elif choice == "0":
            print("\nProgram selesai.")
            break

        else:
            print("Pilihan tidak valid.")

        input("\nTekan ENTER untuk melanjutkan...")


if __name__ == "__main__":
    main()

