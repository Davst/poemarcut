# PoE Marcut (Path of Exile 1 and 2 Market Cut)
You log in to PoE for the day and you have a bunch of unsold items in your merchant tabs.

Are you going to price check every single one of them again? No way, total waste of time.

Instead, PoEMarcut does the math for you in quickly adjusting item prices downward. Hover over an item, press F2+F3 to reduce its price by the % you set. Repeat on the next item. Do it every time you log on until items sell or they reach nothing and you vendor them.

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/I2I7ROZFD) / [![patreon](https://github.com/user-attachments/assets/d52158fe-389c-446e-9054-867f88c5462e)](https://patreon.com/cdrpt) / [![discord](https://cdn.prod.website-files.com/6257adef93867e50d84d30e2/66e3d74e9607e61eeec9c91b_Logo.svg)](https://discord.gg/gRMjT5gVms)

## Usage
1. Run `poemarcut.exe`. The GUI window will open. Configure settings to your liking.
2. Hover your mouse cursor over an item in a merchant tab.
3. Press `F2` (default) or `right-click` to open the item price dialog.
4. Press `F3` (default) to adjust the price text downward by 10% (default) and close the dialog.
   (F3 will change to the next-lowest configured currency when the current amount is 1 or max_discount is exceeded.)

- With duplicate protection off, press `F1` before `F2` if you want to copy the item for currency conversion.
   
Press `F6` by default to pause or resume pricing in the GUI. In the CLI, this key exits the program.

On Windows, turn on **Merchant only** in Logic settings to limit pricing hotkeys to the English Merchant panel. PoEMarcut checks the title when you press a pricing key. If the title is hidden or unreadable, it skips the action. The stop key still works anywhere in the game.

The new price is always rounded down (decimal is truncated), to ensure the price is always reduced, even when the existing price is `2` (which will become `1` unless configured otherwise).

An existing price of `1` will be changed into the next lowest currency if configured.

An optional setting `max_actual_discount` will prevent very low prices from being reduced further, eg `40%` will prevent `2` from being reduced to `1` (50% actual, 40% maximum).

A list of currency conversions is also displayed per current poe.ninja economy data.

### Prevent duplicate discounts

To avoid discounting the same item twice, turn on **Prevent duplicates** in Logic settings. Use `F2` and `F3` as usual. `F2` copies the item and checks for a match before opening the price dialog.

If you lower an item from 100 to 90 chaos, PoEMarcut skips matching items at 90 chaos. You can still discount another copy at 100. If a separate item has the same rolls and price, use `Shift+F2` to allow one discount.

The timer starts when PoEMarcut pastes the price, even if you cancel the dialog. It runs for 5 minutes by default and keeps counting while the app is closed. You can set it to any value from 1 to 60 minutes. PoEMarcut saves only item fingerprints and timestamps in `repriced-items.json` beside `settings.yaml`.

## GGG TOS Compliance
Completely [GGG TOS policy compliant](https://www.pathofexile.com/developer/docs#policy) and legal. The tool is a simple keyboard macro that only performs one 'server action' per key press, following the policy.
You have to invoke each action of the tool on each item you want to reprice.

## Windows installer

Download [PoEMarcut Setup](https://github.com/Davst/poemarcut/releases/latest/download/Davst.PoEMarcut-win-Setup.exe) for Windows x64. Close older copies before starting the installed app.

The installed app checks this fork's stable GitHub releases at startup and every 16 hours. When a download finishes, choose **Restart to update** or quit to install it without reopening. Closing to the tray leaves the app running.

The installer keeps settings and duplicate history in `%LOCALAPPDATA%\Davst.PoEMarcut.Data`. To keep your existing settings, quit the app and copy your old `settings.yaml` and `repriced-items.json` there.

## Settings
Minimize and Close both send the app to the system tray by default. Change either option in GUI settings. Choose **Quit** from the tray menu to exit.

Settings such as hotkeys, price adjustment percentage, leagues, etc can be edited in the GUI and are stored in `settings.yaml`.

`settings.yaml` is created with defaults if it doesn't exist at start.

This plain-text file can be edited with any text editor and contains descriptions of each setting.

## Credits
Inspired by the proof-of-concept by [@nickycakes](https://github.com/nickycakes/poe2price)

## Advanced

### Running from the command line
Recommend running with `poetry`, eg `poetry run python poemarcut_gui.py`

- Download the repository via one of the options in the green Code button on Github (zip, clone, etc).

- Before first use, initialize poetry's venv by running `poetry install` in the repo directory.

- If needed, [install poetry](https://python-poetry.org/docs/) (via pipx) or use your own python venv of choice.

#### Full Windows instructions
1. Install Python 3.12 or 3.13 from the Microsoft Store app, if you don't already have it installed.
2. Open terminal
3. `python -m pip install --user pipx` to get pipx
4. `.\pipx.exe ensurepath`
5. `pipx install poetry` to get poetry
6. Download/clone source from github somewhere
7. `poetry install` in the source folder to initialize poetry environment for the folder
8. `poetry run python poemarcut_gui.py` (or `poemarcut_cli.py`)

### Building
Run `poetry run build` for the standalone executable.

For the Windows installer, use a Windows x64 Python 3.12 environment in `.venv` with the project dependencies installed and a .NET 10 SDK. Run `./build-installer.ps1 -Version 0.7.1` in PowerShell. Use the same version in `pyproject.toml` and `src/poemarcut/__init__.py`.

Publish the setup executable, full nupkg and `releases.win.json` together in a stable GitHub release. The installer uses Velopack and checks Davst/poemarcut only.
