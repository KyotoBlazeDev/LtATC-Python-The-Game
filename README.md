# LtATC: Python The Game

[![Tests](https://github.com/KyotoBlazeDev/LtATC-Python-The-Game/actions/workflows/python-app.yml/badge.svg?branch=main&event=push)](https://github.com/KyotoBlazeDev/LtATC-Python-The-Game/actions/workflows/python-app.yml)
[![Portable build](https://github.com/KyotoBlazeDev/LtATC-Python-The-Game/actions/workflows/release.yml/badge.svg?branch=main&event=workflow_dispatch)](https://github.com/KyotoBlazeDev/LtATC-Python-The-Game/actions/workflows/release.yml)

![LtATC Python The Game with Mervyn and a sweeping radar.](docs/media/ltatc.gif)

LtATC: Python The Game is an educational ATC game prototype, but its 1990s theme from the Windows 95 era. The retro-style look is pixelated, and it captures a Windows 95-era feel. It is not intended for real-world air traffic control training or operational use.

<img width="900" height="360" alt="image" src="https://github.com/user-attachments/assets/7cbb980f-0eff-4f15-95bf-b3d5a14d5e06" />
_Game cover art of LtATC: Python The Game._

## Current status

**Local release candidate — v1.0.0 Stable**

Latest published release: **[v0.9.0-beta-9](https://github.com/KyotoBlazeDev/LtATC-Python-The-Game/releases/tag/v0.9.0-beta-9)**. See
[Beta 7 release notes](RELEASE_NOTES.md) for the desktop touch controls and November licensing update.

Release date: ~~**October 7, 2026**~~. I’ve rescheduled it to **December 20, 2026**. The complexity of the project requires more time, and with exams coming up, I want to ensure I deliver my best ideas and features. Codex will continue to co-author the development under human oversight. KyotoBlazeDev will continue as a work in progress, though bugs may be encountered.

> [!IMPORTANT]
> ## AI usage disclaimer
> AI-assisted tools were used during development. The developer reviewed and integrated all resulting material. The developer remains responsible for the project's design, implementation, and published content.
> 
> The original concept, **Learn The ATC: Python Edition**, is a Tkinter educational game about four air traffic service functions, developed on September 11, 2026, under a private development build project; it may be public on the X posts (BlazeGamerzz, known as BlazeLegacy774) with a reference image.
>
> <img width="1920" height="1080" alt="Cuplikan layar 2026-09-11 212616" src="https://github.com/user-attachments/assets/1b816859-cb04-4b91-ac6e-3c2d83052faa" />
> 
> Story Mode is now a set of source-labeled decision studies based on documented NTSB incidents. The scenarios use schematic aircraft positions, simplified choices, and paraphrased summaries. They do not reproduce flight tracks, radio transcripts, or operational procedures.

## Plot

In the 1990s, you work as an air traffic controller, interpreting the radar picture and responding to aircraft requests. Every scenario is simulated and must not be used for real-world ATC operations. In 1995, these simulators were iconic but retro for a Windows 95 theme used as an `import tkinter as tk` code theme, rather than `from tkinter import ttk`.

## Run

On a desktop touchscreen, enable **Touch controls** in the gameplay toolbar for
buttons sized to at least 44 effective pixels in each dimension (using Tk's
display scaling), wider radar tap targets, and
**Controls up/down** and **Traffic up/down** buttons for scrolling without a wheel.
Swipe vertically over sidebar text, blank space or buttons to scroll; swiping
over a button cancels its action. Swipes within an overflowing traffic list
scroll that list. Menus, text fields and scrollbar thumbs keep their normal input.
When radar targets overlap, selection uses the nearest target; flight strips
also let you choose a specific aircraft. Touch mode includes Pause/Resume,
Previous/Next aircraft and Clear selection buttons. Sandbox settings move into
the scrolling sidebar in touch mode to preserve radar space in smaller windows.
The setting lasts for the current app
session. This uses the operating system's single-touch mouse events in Tk;
multitouch gestures and an iOS/Android build are not implemented.

Use Python 3.11 or newer. No packages or network access are required.

```powershell
python main.py
```

### GTK 4 Sandbox

Run the optional GTK frontend from the source checkout with Python 3.11 or
newer and an active desktop session. On Debian or Ubuntu, install GTK 4,
PyGObject, and the Cairo bindings for the system Python.

```sh
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0
python3 main.py --gtk
```

On Fedora, use `sudo dnf install python3-gobject gtk4`. For Arch Linux, macOS,
and Windows (MSYS2), see the [PyGObject installation guide](https://pygobject.gnome.org/getting_started.html).
The GTK option is documented for source checkouts. Use the regular Tkinter
launcher for the portable Windows build.

GTK opens in paused Free Sandbox. Select an aircraft on the radar or in the
traffic strips, then issue clearances and select **Resume**. The scenario
selector also offers **Busy Runway** and **Priority Arrival**. Story, Lessons,
scenario files, three-minute shifts, DOS, and Teletext are available in Tkinter.

GTK is a desktop widget toolkit, and PyGObject exposes it to Python. The GTK
frontend uses native controls and a Cairo drawing area for radar. A GLib timer
advances the same simulation and Sandbox rules used by Tkinter. GTK 4 needs
platform libraries and introspection data alongside the Python bindings, which
adds a packaging dependency for a standalone build.
[PyGObject overview](https://pygobject.gnome.org/) · [GTK drawing area](https://docs.gtk.org/gtk4/class.DrawingArea.html)

## Portable Windows release

The portable edition is a Windows x64 ZIP. Extract the entire ZIP and run
`LtATC/LtATC.exe`; keep its `_internal` folder beside the executable. Python and an
installer are not required. Progress stays in `%LOCALAPPDATA%\LtATC\progress.json`,
so replacing the extracted game folder does not erase progress.

To build locally with 64-bit Python 3.12 on Windows:

```powershell
python -m pip install -r requirements-build.txt
python scripts/build_portable.py
```

The script writes a ZIP, its `.zip.sha256` checksum, and a smoke-test JSON report
under ignored `artifacts/`. It extracts and launches the candidate ZIP from an
isolated folder before accepting it. The check exercises bundled images and
animation frames, the menu, Sandbox radar and flight strip, scenario save/load,
and DOS/Teletext displays. It uses temporary progress and scenario files.

`.github/workflows/release.yml` runs when a `v*` tag is pushed. Supported versions
are `vX.Y.Z` and numbered alpha/beta/rc suffixes with a dot or hyphen, such as
`v0.9.0-beta-4` or `v0.9.0-beta.4`. Commit the desired
release contents first, then create and push the chosen tag. The workflow tests
Python 3.11–3.13 on Linux and Windows, builds on Windows with Python 3.12, verifies
the extracted ZIP, and uploads the ZIP and checksum to a **draft GitHub release**.
Prerelease tags are marked as prereleases. Review the files and generated notes
before publishing the draft. The executable is currently unsigned.

For a manual run, open Actions → Portable Windows release → Run workflow. Leave
the branch set to `main`. With the inputs blank, this creates a preview ZIP named
with `v0.0.0-preview.<run-number>` in the workflow artifact, without creating a release.
To create a draft release from `main`, enter the desired version and check
**Create a draft GitHub release**. After tests and packaging pass, the workflow
creates that tag at the tested commit if it does not exist. An existing tag must
point to the same commit; existing tags are never moved. You can also select an
existing tag and check the draft option to build a draft for that tag. Reruns
can replace assets on an existing draft, but refuse to alter a published release.
Only the final release job receives `contents: write`; test and build jobs have
read access. The smoke report remains available in the workflow artifact for 14 days.

Verify the downloaded ZIP in PowerShell with `Get-FileHash <zip-path> -Algorithm SHA256`
and compare it with the supplied checksum file. A checksum confirms the downloaded
file's contents; it is not a publisher signature.

## Gameplay / How to use

![Mervyn points to the Sandbox radar with a sweeping line, two aircraft, and their flight strips.](docs/media/radar-scope.gif)

The Tkinter window opens to the main menu. Story Mode offers four case studies; Lesson Mode offers four separate guided exercises; Sandbox Mode is free experimentation without story consequences. Click an aircraft marker to select it. In Story Mode, use the **Story objective** decision buttons to review evidence, choose a safety response, and read the documented outcome. Standard clearance buttons are reserved for Lesson and Sandbox modes. Advance case narration with **Next dialogue**.

Lesson 4 guides ARRIVAL 04 through approach, a practice go-around, a second approach, a runway check, and landing. Follow the current objective in the lesson panel; completion requires the aircraft to stop and release the runway.

Sandbox **Traffic rate** now generates airborne traffic automatically: Low every 20 simulation seconds, Medium every 10, and High every 5. Manual disables automatic generation. Traffic enters at radar edges only when a position avoids predicted conflicts; a blocked attempt is skipped until the next interval. Generation respects pause, simulation speed, game over, and the 30-aircraft limit. Changing the rate restarts its interval. Weather and time settings remain labels.

The graphical radar shows a short aircraft trail and a yellow dashed **8-second target-direction preview** for the selected airborne aircraft. The preview uses target heading and speed, so it is a simplified projection rather than the actual curved turning path. Trails clear when traffic is removed or a scenario restarts.

The remastered red plane artwork supplies the window icon and the icon for newly built portable executables. On graphical radar, aircraft markers rotate with their current heading in five-degree steps; DOS and Teletext retain their character markers.

Use the **Sandbox** menu for these activities:

- **Start three-minute shift** starts fresh traffic and increases the rate from Low to Medium to High each minute. Guide aircraft out of the sector or land them while maintaining separation. Manual spawning and removal are disabled during a shift. The report awards 100 points per completed assignment plus one point per second without a current separation warning. Paused time does not count. Completion or collision freezes the shift; start another shift or use Simulation → Reset Scenario for regular Sandbox.
- **Busy Runway** and **Priority Arrival** start paused with fixed traffic and a briefing. Sequence a departure and an arrival on Runway 27 in Busy Runway. In Priority Arrival, land the priority aircraft before the other arrival. Complete the assignments within three simulation minutes. **Retry scenario** restores the starting traffic and **Free Sandbox** returns to open practice.
- **View shift debrief** reopens the most recent report for the current shift or preset. The report shows the score and a simulation-time timeline of separation warnings, go-arounds, assignment outcomes, and emergency events.
- **Trigger emergency** alternates a priority landing request and a 15-second runway inspection closure. The **Emergencies** checkbox attempts an event every 30 simulation seconds. Priority aircraft show red markers and a PRIORITY label in graphical radar, or `!` in character displays. Land the priority aircraft to resolve its request. A closure blocks landing clearances, shows CLOSED on radar, and reopens automatically; all event timers stop while paused. Events remain pending when traffic or runway conditions prevent them.
- **Save scenario / Load scenario** use portable JSON files containing aircraft, runway status, traffic and environment settings, speed, safety thresholds, and selected aircraft. Loading validates the whole file before replacing the scene and always pauses it. A bad file leaves the current scene intact. Saves are for regular Sandbox sessions; active or completed shifts and collision scenes cannot be saved. Progress and shift scores are separate from scenario files. Generation and emergency scheduling restart after loading; an active inspection closure retains its remaining duration.

The **Flight strip** panel shows the selected aircraft's callsign, status, current and assigned altitude, heading, speed, and destination. Sandbox traffic receives either **LAND** or a **NORTH / EAST / SOUTH / WEST** exit assignment. Guide landing traffic through approach and landing; guide outbound traffic through the matching cyan gate on graphical radar. North/south gates are centered at x=350 and east/west gates at y=295, each spanning 160 logical pixels. Completion is checked when an aircraft clears the sector's 30-pixel outer margin. Exiting elsewhere or landing an outbound aircraft counts as a missed destination during a shift, with no assignment points. Priority landing requests change the destination to LAND. Scenario files preserve destinations; older saves receive assignments on load. Select aircraft with the existing mouse or keyboard shortcuts to review each strip, including in DOS and Teletext views.

Aircraft leaving the radar sector are removed automatically in Sandbox, so continuous traffic does not fill the aircraft limit with invisible targets.

The scrollable **Traffic strips** list shows every active aircraft's destination, status, assigned altitude, heading, and speed. Click a strip to select its aircraft for clearances; the selected strip is highlighted blue, and emergency aircraft show **PRIORITY**. The list also remains available beside DOS and Teletext radar views.

Enter a controller name on the main menu (or lesson menu) to use it in Lesson and Sandbox dialogue, the status bar, and lesson reports. Leave it blank to use **Controller**. The name is kept only while the app is open and does not change Story Mode's source-labeled case files. Lesson and Story completion is saved locally between sessions; use **Reset progress** on the main menu to clear it.

The case studies unlock chronologically through four documented 1990s runway events: **Detroit in dense fog (1990)**, **Los Angeles runway collision (1991)**, **St. Louis wrong-runway entry (1994)**, and **Providence surface confusion (1999)**. Each chapter uses a schematic runway and simplified choices rather than recreating exact movement tracks or procedures. Chapter IDs remain stable so saved completion progress stays compatible. Each chapter shows its NTSB identifier and an **Open NTSB report** button. **Retry checkpoint** restores the latest decision stage. Sources: [Detroit 1990](https://www.ntsb.gov/investigations/Pages/DCA91MA010.aspx), [Los Angeles 1991](https://www.ntsb.gov/investigations/Pages/DCA91MA018.aspx), [St. Louis 1994](https://www.ntsb.gov/investigations/Pages/CHI95MA044.aspx), and [Providence 1999](https://www.ntsb.gov/safety/safety-recs/RecLetters/A00_66_71.pdf).

Sandbox controls let you spawn or remove traffic, pause or resume, change simulation speed, and set simple weather, time, and traffic labels. Up to 30 unique aircraft can be active. Safety checks block invalid transmissions, and predicted separation warnings appear on radar. Lesson 3 pauses at the training safety boundary and offers a safe retry.

Switching to another app or minimizing LtATC automatically pauses gameplay in every mode. When you return, click **Resume** to continue. Moving focus between controls within LtATC does not pause the game.

In Lesson and Sandbox, training safety pauses critical traffic before it can continue into a collision. With training safety off, an airborne collision ends the session: the radar freezes, the explosion artwork marks the impact, and **Retry** / **Main menu** remain available. Retry starts a fresh session with safety on. Collisions use fixed game distances (12 logical pixels horizontally and 100 feet vertically), independently of configurable separation alerts or whether warnings are visible. Swept movement checks catch aircraft crossing between frames. Teletext and DOS show a text game-over banner. Story Mode's static case studies retain their documented outcomes.

Sandbox also exposes configurable separation thresholds. **Warn px** controls the predicted horizontal warning distance, **Critical px** controls the current horizontal critical distance, and **Vertical ft** controls the vertical filter for both. Critical distance cannot exceed warning distance. **Defaults** restores 80 px warning, 40 px critical, and 1,000 ft vertical separation. These are simplified simulation values, not operational separation minima; starting another mode restores the defaults.

During gameplay, press **Tab** or **Shift+Tab** to cycle forward or backward through all aircraft, **1–9** to select the matching numbered aircraft on the radar, and **0** to clear the selection. Use **Ctrl+Tab** or **Ctrl+Shift+Tab** to move keyboard focus among the controls. Aircraft-selection shortcuts work in Story, Lesson, and Sandbox modes; mouse selection still works.

Choose **View → Teletext Display** during gameplay to open the 40 × 25 character display. It includes **P100 Radar**, **P101 Traffic**, **P102 Runway**, and **P103 Alerts**; P100 is the initial page. Aircraft remain clickable on P100, and keyboard selection shortcuts continue to work in character-display mode. The bundled Bedstead font loads automatically on Windows, with Consolas used as a fallback. Bedstead is by Ben Harris and dedicated to the public domain (CC0); see the [Bedstead source and license](https://github.com/textmodes/bedstead).

Choose **View → DOS Console** for a separate 80 × 25 blue-screen tactical view with a traffic roster and a `C:\LTATC>` command prompt. Type `HELP` to see commands. `DIR` lists the game's four virtual files, and `TYPE RADAR.SCR`, `TYPE TRAFFIC.DAT`, `TYPE RUNWAY.DAT`, or `TYPE ALERTS.LOG` reads live game information. `CLS`, `VER`, `STATUS`, `SELECT <callsign>`, `PAUSE`, and `RESUME` are also supported; Up recalls prior commands. These are in-game commands, not operating-system commands. DOS mode uses Modern DOS 8x16 when installed, with a Consolas fallback. DOS mode and Teletext display are mutually exclusive. Modern DOS 8x16 is by Jayvee Enaguas and is released under CC0; see the [font's provenance and license](https://github.com/susam/pcface#modern-dos-font). The DOS font is not bundled with the game.

### Artwork and AI Transparency

KyotoBlazeDev hand-made the original LtATC artwork, including Mervyn, the game logo, and the aircraft sprites. The Training Manager pairs the developer's Mervyn illustration with an AI-assisted airport banner drawn by Codex using the Pixel Art MCP tools. See [the asset notes](assets/README.txt) for the files and usage.

AI-assisted development tools, including Codex, may assist with programming, debugging, and implementation under human supervision.

Codex created the documentation GIFs using PixelForge and Pillow. They feature KyotoBlazeDev's original Mervyn artwork and custom LtATC lettering inspired by UMC branding.

The developer retains creative control and responsibility for the project's design and published content.

Third-party resources, where applicable, are credited separately.

## License

Original LtATC source code is licensed under **GNU GPL-3.0-or-later**. See [LICENSE](LICENSE) for the full license text. This change applies to future distributions of the original code and does not revoke rights already granted under CC0-1.0 for earlier versions.

Third-party resources are **not automatically relicensed under GPL**. The bundled Bedstead font remains CC0, the separately referenced Modern DOS font remains CC0, and the startup photograph and its derivative are credited below under the Unsplash License. Respect the original licensing and attribution of each resource when redistributing or modifying the project.

## Image credits

Startup airport photograph by [Johannes Heel](https://unsplash.com/id/@j_heel?utm_source=unsplash&utm_medium=referral&utm_content=creditCopyText) on [Unsplash](https://unsplash.com/id/foto/sebuah-pesawat-besar-terbang-di-atas-landasan-pacu-XmLULwMRxcU?utm_source=unsplash&utm_medium=referral&utm_content=creditCopyText), used under the [Unsplash License](https://unsplash.com/id/lisensi). The project includes a resized PNG derivative for Tkinter alongside the downloaded source photograph.

## Code map

To try game over, open Sandbox, click **Collision demo**, then **Resume**. The demo replaces current traffic, switches training safety off, and sets two aircraft on a head-on course at 3,000 ft. Impact occurs after about four seconds at 1x speed. Turning training safety back on pauses them before collision. With safety off, heading and altitude commands may create predicted conflicts; numeric limits, aircraft-state checks, and runway availability checks still apply.

- `game/`: central `GameState` lifecycle, aircraft motion, clearances, runway, simulation, and safety rules
- `lessons/`: four reusable guided lessons
- `sandbox/`: free-play aircraft generation
- `story/`: characters, dialogue queue, four chapters, checkpoints, and in-memory progress
- `ui/`: Tkinter panels and radar presentation
- `assets/`: supplied artwork

`GameState` owns mode transitions, scene restarts, actor creation, and persisted completion progress. Repeated requests for the active lesson or chapter do nothing; Retry explicitly resets that scene. The core simulation is shared across all modes and independent of Tkinter. Aircraft positions in Story Mode are schematic and static; the decision studies are about reading documented risk and choosing a response, not recreating the exact event or training real-world procedures.

## Powered by Tcl/Tk

<img width="113" height="175" alt="pwrdLogo175" src="https://github.com/user-attachments/assets/50c4e081-63e5-4ea3-872f-29bd96990d5a" />

## Contributing

Before opening an issue or pull request, read the [contribution guide](CONTRIBUTING.md) and the [AI policy and disclosure requirements](AI_POLICY.md).

## Feedback
Bugs and pull requests are welcome; the Code of Conduct is now published. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for more details. The bugs are reported to issue if you find the issue. Also, pull requests are required with DCOs. Suggestions are welcome if you have any questions about feature requests. Security and policy are available in [SECURITY](SECURITY.md).
