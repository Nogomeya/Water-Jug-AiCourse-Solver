"""Start the desktop app or use --console for the terminal."""
import argparse
from console import run_console


def main():
    parser = argparse.ArgumentParser(description="Water Jug Solver")
    parser.add_argument("--console", action="store_true", help="Run both searches in the terminal")
    parser.add_argument("values", nargs="*", help="Optional A B TARGET for console mode")
    args = parser.parse_args()
    if args.console or args.values:
        if len(args.values) not in (0, 3):
            parser.error("Supply A B TARGET or leave all three blank.")
        return run_console(args.values)
    try:
        from GUI import WaterJugStudio
    except ImportError as exc:
        print(f"GUI dependency unavailable: {exc}")
        print("Check python -m tkinter")
        print("Starting console mode.")
        return run_console()
    WaterJugStudio().mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
