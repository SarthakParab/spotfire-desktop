pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io

// Consumes JSON-lines from services/spotfire_backend.py. Null fields mean "unavailable".
// Precedence for mode/scenario: environment (launch.sh args) > config/settings.json > defaults.
Singleton {
    id: root

    property var settings: ({})
    property bool settingsReady: false
    readonly property string mode: Quickshell.env("SPOTFIRE_MODE") || settings.mode || "sim"
    readonly property string scenario: Quickshell.env("SPOTFIRE_SCENARIO") || settings.scenario || "normal"
    readonly property real intervalSec: (typeof settings.intervalSec === "number" && settings.intervalSec > 0) ? settings.intervalSec : 1.0
    readonly property string designation: settings.systemDesignation || "SF-01"
    readonly property bool simulated: frame.mode === "sim"

    property var frame: ({ mode: mode })
    property bool backendUp: false
    property int failures: 0
    property string backendError: ""
    property var cpuHistory: []

    function num(v) { return typeof v === "number" && isFinite(v) }

    readonly property var cpu: (frame.cpu && num(frame.cpu.total)) ? frame.cpu : null
    readonly property var mem: frame.mem || null
    readonly property var net: frame.net || null
    readonly property var tempC: num(frame.temp_c) ? frame.temp_c : null
    readonly property real memFrac: (mem && num(mem.total) && num(mem.used) && mem.total > 0)
                                    ? Math.max(0, Math.min(1, mem.used / mem.total)) : -1

    FileView {
        path: Quickshell.shellPath("config/settings.json")
        onLoaded: {
            try { root.settings = JSON.parse(text()) }
            catch (e) { console.warn("settings.json invalid, using defaults:", e) }
            root.settingsReady = true
        }
        onLoadFailed: error => { console.warn("settings.json unreadable, using defaults:", error); root.settingsReady = true }
    }

    Process {
        id: proc
        running: root.settingsReady
        command: ["python3", Quickshell.shellPath("services/spotfire_backend.py"),
                  "--mode", root.mode, "--scenario", root.scenario, "--interval", String(root.intervalSec)]
        stdout: SplitParser {
            onRead: line => {
                try {
                    const f = JSON.parse(line)
                    root.frame = f
                    root.backendUp = true
                    root.failures = 0
                    root.backendError = ""
                    if (f.cpu && root.num(f.cpu.total)) {
                        root.cpuHistory = root.cpuHistory.concat([f.cpu.total]).slice(-60)
                    }
                } catch (e) { console.warn("bad telemetry frame:", e, "| line:", String(line).slice(0, 200)) }
            }
        }
        onExited: (code, status) => {
            root.backendUp = false
            root.failures += 1
            root.backendError = "backend exited (code " + code + ")"
            // Exponential backoff: 3s, 6s, 12s ... capped at 30s.
            retry.interval = Math.min(30000, 3000 * Math.pow(2, root.failures - 1))
            retry.restart()
        }
    }
    Timer { id: retry; repeat: false; onTriggered: proc.running = true }
}
