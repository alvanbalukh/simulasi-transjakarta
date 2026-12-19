import json
from pathlib import Path

DATA_FILE = Path("data/routes.json")

def main():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    routes = data.get("routes", [])
    seen, ready, pending, problems = set(), [], [], []
    for route in routes:
        rid = str(route.get("route_id", "")); name = route.get("route_name", "(tanpa nama)")
        if not rid or rid in seen: problems.append(f"ID rute kosong/duplikat: {rid!r}")
        seen.add(rid)
        directions = route.get("directions", {})
        forward, backward = directions.get("forward", []), directions.get("backward", [])
        for label, stops in (("forward", forward), ("backward", backward)):
            ids = [s.get("stop_id") for s in stops]
            if len(ids) != len(set(ids)): problems.append(f"Rute {rid}: stop_id duplikat pada {label}")
            if any(not s.get("stop_id") or not s.get("stop_name") for s in stops): problems.append(f"Rute {rid}: halte tanpa ID/nama pada {label}")
        item = (rid, name, len(forward), len(backward))
        if route.get("data_status") == "verified" and len(forward) >= 2 and len(backward) >= 2: ready.append(item)
        else: pending.append((*item, route.get("data_status", "pending_verification")))
    print(f"Total rute: {len(routes)} | Siap: {len(ready)} | Belum siap: {len(pending)} | Masalah struktur: {len(problems)}")
    for x in ready: print(f"SIAP       {x[0]} | {x[1]} | maju={x[2]} mundur={x[3]}")
    for x in pending: print(f"BELUM SIAP {x[0]} | {x[1]} | maju={x[2]} mundur={x[3]} | {x[4]}")
    for x in problems: print("MASALAH:", x)
    if problems: raise SystemExit(1)
    print("Audit struktur selesai. Rute pending memang belum memiliki data halte terverifikasi.")

if __name__ == "__main__": main()

