pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io

// Consumes JSON-lines from services/spotfire_backend.py. Null fields mean "unavailable".
Singleton {
    id: root
    readonly property string mode: (Quickshell.env("SPOTFIRE_MODE") || "sim")
    readonly property string scenario: (Quickshell.env("SPOTFIRE_SCENARIO") || "normal")
    readonly property bool simulated: frame.mode === "sim"

    property var frame: ({ mode: mode })
    property bool backendUp: false
    property var cpuHistory: []

    readonly property var cpu: frame.cpu || null
    readonly property var mem: frame.mem || null
    readonly property var net: frame.net || null
    readonly property var tempC: frame.temp_c === undefined ? null : frame.temp_c
    readonly property real memFrac: mem ? mem.used / mem.total : -1

    Process {
        id: proc
        running: true
        command: ["python3", Quickshell.shellPath("services/spotfire_backend.py"),
                  "--mode", root.mode, "--scenario", root.scenario]
        stdout: SplitParser {
            onRead: line => {
                try {
                    const f = JSON.parse(line)
                    root.frame = f
                    root.backendUp = true
                    if (f.cpu) {
                        const h = root.cpuHistory.concat([f.cpu.total])
                        root.cpuHistory = h.slice(-60)
                    }
                } catch (e) { console.warn("bad telemetry frame:", e) }
            }
        }
        onExited: root.backendUp = false
    }
    // Restart the backend if it dies, without hammering.
    Timer { interval: 3000; repeat: true; running: !root.backendUp && !proc.running; onTriggered: proc.running = true }
}
