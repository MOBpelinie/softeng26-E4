import argparse
import json
import os
import sys
import httpx

DEFAULT_API = os.getenv("SOLAR_API_URL", "http://127.0.0.1:8000/api")


def _request(method: str, path: str, payload=None):
    url = f"{DEFAULT_API.rstrip('/')}{path}"
    try:
        with httpx.Client(timeout=20.0) as client:
            resp = client.request(method, url, json=payload)
            resp.raise_for_status()
            if resp.status_code == 204 or not resp.text:
                return {"status": "ok"}
            return resp.json()
    except httpx.HTTPStatusError as exc:
        print(f"API error ({exc.response.status_code}): {exc.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Connection error: {exc}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Solar Estimator Layered CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("health", help="Check backend and database health")

    sim = sub.add_parser("simulate", help="Run a PV yield simulation")
    sim.add_argument("--city", required=True)
    sim.add_argument("--kwp", type=float, default=5.0)
    sim.add_argument("--tilt", type=float, default=30.0)
    sim.add_argument("--azimuth", type=float, default=0.0)
    sim.add_argument("--loss", type=float, default=14.0)
    sim.add_argument("--save", action="store_true")

    cmp = sub.add_parser("compare", help="Compare two PV scenarios")
    cmp.add_argument("--city-a", required=True)
    cmp.add_argument("--kwp-a", type=float, default=5.0)
    cmp.add_argument("--city-b", required=True)
    cmp.add_argument("--kwp-b", type=float, default=6.0)
    cmp.add_argument("--tariff", type=float, default=0.22)

    sub.add_parser("systems", help="List saved solar systems")

    add_sys = sub.add_parser("add-system", help="Create a saved solar system")
    add_sys.add_argument("--name", required=True)
    add_sys.add_argument("--city", required=True)
    add_sys.add_argument("--kwp", type=float, default=5.0)
    add_sys.add_argument("--tilt", type=float, default=30.0)
    add_sys.add_argument("--azimuth", type=float, default=0.0)
    add_sys.add_argument("--loss", type=float, default=14.0)

    alerts = sub.add_parser("alerts", help="Evaluate 7-day weather alerts for a system")
    alerts.add_argument("--system-id", required=True)

    args = parser.parse_args()

    if args.command == "health":
        data = _request("GET", "/health")
    elif args.command == "simulate":
        data = _request(
            "POST",
            "/simulations",
            {
                "location": {"city_name": args.city},
                "peak_power_kwp": args.kwp,
                "tilt_angle": args.tilt,
                "azimuth_angle": args.azimuth,
                "system_loss_pct": args.loss,
                "save_system": args.save,
            },
        )
    elif args.command == "compare":
        base = {"tilt_angle": 30.0, "azimuth_angle": 0.0, "system_loss_pct": 14.0}
        data = _request(
            "POST",
            "/comparisons",
            {
                "scenario_a": {"location": {"city_name": args.city_a}, "peak_power_kwp": args.kwp_a, **base},
                "scenario_b": {"location": {"city_name": args.city_b}, "peak_power_kwp": args.kwp_b, **base},
                "tariff_eur_kwh": args.tariff,
            },
        )
    elif args.command == "systems":
        data = _request("GET", "/systems")
    elif args.command == "add-system":
        data = _request(
            "POST",
            "/systems",
            {
                "name": args.name,
                "location": {"city_name": args.city},
                "peak_power_kwp": args.kwp,
                "tilt_angle": args.tilt,
                "azimuth_angle": args.azimuth,
                "system_loss_pct": args.loss,
            },
        )
    elif args.command == "alerts":
        data = _request("GET", f"/systems/{args.system_id}/alerts")

    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
