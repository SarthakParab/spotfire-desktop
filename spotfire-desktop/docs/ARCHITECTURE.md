# Architecture
- **Frontend:** Quickshell/QML. `Telemetry` singleton spawns one backend process and parses JSON lines. `Theme` singleton loads `config/theme.json` (hot-reloaded).
- **Backend:** `services/spotfire_backend.py`, stdlib only (procfs/sysfs). One long-lived process, no per-tick subprocesses.
- **Protocol v1:** one JSON object per line: `v, mode ("live"|"sim"), scenario, tick, cpu{total,cores[],freq_mhz}, mem{total,used}, load[], uptime_s, net{iface,connected,down_bps,up_bps,congested}, temp_c`. `null` = unavailable.
- **Decisions:** stdout JSON-lines over stdin/socket for simplicity and testability; simulation lives in the backend so the QML path is identical in both modes; no psutil yet (not needed for current metrics).
- Hyprland stays the compositor; workspace info via `Quickshell.Hyprland`.
