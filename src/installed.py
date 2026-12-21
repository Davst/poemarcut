"""Windows installer entry point. Run Velopack before loading Qt or settings."""

import os
from pathlib import Path

import velopack


def launch() -> None:
    velopack.App().set_auto_apply_on_startup(True).run()
    data = Path(os.environ["LOCALAPPDATA"]) / "Davst.PoEMarcut.Data"
    data.mkdir(parents=True, exist_ok=True)
    os.chdir(data)

    from poemarcut import update
    from poemarcut_gui import main

    update.installed = True
    main()


if __name__ == "__main__":
    launch()
