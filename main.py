# SPDX-License-Identifier: GPL-3.0-or-later

"""Launch LtATC: Python The Game with `python main.py`."""

import argparse
import logging

from app_version import current_version


def main() -> None:
    parser = argparse.ArgumentParser(description="LtATC: Python The Game")
    parser.add_argument("--version", action="version", version=current_version())
    parser.add_argument("--gtk", action="store_true", help="Launch the GTK 4 Sandbox")
    parser.add_argument("--smoke-test", metavar="REPORT", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.smoke_test:
        from release_smoke import run_smoke_test

        raise SystemExit(run_smoke_test(args.smoke_test))
    logging.basicConfig(level=logging.WARNING, format="[%(levelname)s] %(message)s")
    if args.gtk:
        from ui.gtk_window import GtkUnavailable, run

        try:
            raise SystemExit(run())
        except GtkUnavailable as exc:
            parser.exit(1, f"{exc}\n")

    import tkinter as tk

    from ui.main_window import MainWindow

    root = tk.Tk()
    MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
