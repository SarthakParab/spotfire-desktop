# SPOTFIRE

A custom desktop shell for **Arch Linux + Hyprland**, inspired by [SPOTFIRE](https://uispace.org/spotfire.html): dark, instrument-panel styling, dense but readable, and no fake data. Built with [Quickshell](https://quickshell.org) (Qt 6 / QML) and a small Python backend.

> **Early stage (Milestone 1).** Right now SPOTFIRE is a status bar with live or simulated system readouts. The dashboard, launcher, notifications and quick settings are planned, not built. See [what works](#whats-working).

## What you get today

A top bar showing:

| Readout | Source |
|---|---|
| System designation, active workspace | Config file, Hyprland |
| CPU % with a short history graph | `/proc/stat` |
| Memory % | `/proc/meminfo` |
| Temperature | `/sys` thermal sensors |
| Network up/down speed | `/proc/net/dev`, default route |
| Date and time | System clock |

Two honesty rules apply everywhere:
- Anything the system can't report shows **N/A**. Values are never invented.
- Test data is always badged **SIMULATED** in the bar, so it can't be mistaken for real readings.

## Requirements

- Arch Linux with Hyprland running (the bar needs a Wayland compositor; the workspace readout needs Hyprland specifically)
- `quickshell` (check `pacman -Ss quickshell`; it may be in the AUR as `quickshell-git`)
- `python` 3.10 or newer (standard library only, nothing else to install)
- Optional fonts: `ttf-jetbrains-mono` and `inter-font`. Without them SPOTFIRE falls back to system fonts. The heading font, Bahnschrift, is Windows-only, so Arch uses the fallback.

## Quick start

```bash
git clone https://github.com/SarthakParab/spotfire-desktop.git
cd spotfire-desktop
./scripts/install.sh     # checks dependencies, asks before installing anything
./scripts/launch.sh      # starts in simulation mode
```

Start with simulation to confirm the bar renders, then switch to real data:

```bash
./scripts/launch.sh live             # real system readings
./scripts/launch.sh sim high_cpu     # test a scenario
./scripts/stop.sh                    # stop SPOTFIRE
```

SPOTFIRE runs **alongside** your normal Hyprland setup. It does not edit your Hyprland config, login manager or session files. If you already run another bar, you'll see two; stop the other one while testing.

### Simulation scenarios

`normal` · `high_cpu` · `high_mem` · `high_temp` · `net_down` · `net_congest` · `missing_sensors`

Useful for checking how warnings, colours and N/A states look without stressing your machine.

## Configuration

Edit the files in the install folder (`~/.config/quickshell/spotfire/config/`):

**`settings.json`**

| Key | Meaning | Default |
|---|---|---|
| `mode` | `"sim"` or `"live"` | `"sim"` |
| `scenario` | Simulation scenario | `"normal"` |
| `intervalSec` | Update interval in seconds | `1.0` |
| `systemDesignation` | Name shown in the bar | `"SF-01"` |

Arguments to `launch.sh` override this file. Restart SPOTFIRE after changing it.

**`theme.json`** holds colours, fonts and sizes. Theme changes are meant to apply live when you save the file.

## Troubleshooting

Run `./scripts/diagnostics.sh` and paste the output when reporting a problem. Common cases:

- **Nothing appears:** launch from a terminal inside your Hyprland session and read the errors. Check `quickshell --version` works.
- **"BACKEND DOWN" in the bar:** the Python backend is failing to start. Run `python3 services/spotfire_backend.py --mode live --count 2` by hand to see why.
- **Workspace shows N/A:** Hyprland isn't detected. Make sure you launched from inside the Hyprland session.
- **Everything says SIMULATED:** you're in simulation mode (the default). Use `./scripts/launch.sh live`.
- **Fonts look off:** install the optional fonts above.

## What's working

| Part | Status |
|---|---|
| Telemetry backend (live + simulated) | Unit-tested |
| Status bar, theme, components | Syntax-checked only; **not yet seen running** |
| Hyprland workspace readout, install script | Not yet verified on a real machine |
| Dashboard, launcher, notifications, quick settings, GPU, disk, processes | Planned |

Details are in [`docs/STATUS.md`](docs/STATUS.md). If you try it, a screenshot and the `diagnostics.sh` output are the most useful feedback.

## For developers

```bash
pip install pytest && pytest
```

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): how the shell and backend talk
- [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md): colours, fonts, components
- Layout: `modules/` (QML) · `services/` (Python backend) · `config/` · `scripts/` · `tests/`

## License

MIT, see [`LICENSE`](LICENSE).
