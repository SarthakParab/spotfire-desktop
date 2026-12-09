# SPOTFIRE

Original Linux desktop shell for Arch + Hyprland, built with Quickshell (Qt 6 / QML) and a Python telemetry backend.
Design reference: https://uispace.org/spotfire.html

**Status: Milestone 1.** Global status bar + theme system + simulation/live telemetry. See `docs/STATUS.md`.

## Run
```
./scripts/install.sh          # checks deps, asks before installing, backs up existing install
./scripts/launch.sh           # simulation mode (default)
./scripts/launch.sh live      # real telemetry
./scripts/launch.sh sim high_cpu
```
Scenarios: normal, high_cpu, high_mem, high_temp, net_down, net_congest, missing_sensors.
Simulated data is always badged `SIMULATED` in the bar. Unavailable metrics show `N/A`, never invented values.

## Layout
`modules/` QML (core theme/telemetry, components, shell) · `services/` Python backend · `config/` theme + settings · `tests/` pytest · `docs/` architecture and status.

## Develop
`pip install pytest && pytest` · see `docs/ARCHITECTURE.md`.
