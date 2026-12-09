# Implementation status
| Feature | State |
|---|---|
| Python sim backend + scenarios | Automated-tested |
| Live collectors (cpu, mem, load, uptime, net, temp) | Automated-tested (parsers, unavailable states); real-machine validation required |
| Theme + components + status bar QML | Syntax-checked with qmllint only; rendering **not** verified; requires real-machine validation |
| Hyprland workspace readout | Requires real-machine validation |
| install/launch/stop/diagnostics scripts | Syntax-checked (`bash -n`); not run on Arch |
| Dashboard, launcher, notifications, quick settings, GPU, disk, processes | Planned |
| backup/update/rollback scripts | Planned (install.sh does timestamped backup) |
