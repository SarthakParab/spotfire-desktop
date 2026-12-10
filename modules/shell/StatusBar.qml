import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Hyprland
import qs.modules.core
import qs.modules.components

PanelWindow {
    id: win
    anchors { top: true; left: true; right: true }
    implicitHeight: Theme.barHeight
    color: Theme.bg
    // Reserve space so windows don't overlap the bar.
    exclusiveZone: Theme.barHeight

    SystemClock { id: clock; precision: SystemClock.Seconds }

    function pct(v) { return v < 0 ? "" : Math.round(v * 100) + "%" }
    function rate(b) {
        return b < 1024 ? b + " B/s" : b < 1048576 ? (b / 1024).toFixed(0) + " K/s" : (b / 1048576).toFixed(1) + " M/s"
    }

    Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: Theme.border }

    RowLayout {
        anchors { fill: parent; leftMargin: Theme.pad; rightMargin: Theme.pad }
        spacing: 18

        Text {
            text: "SPOTFIRE"
            color: Theme.accent
            font.family: Theme.fontHeading; font.pixelSize: 15; font.letterSpacing: 3; font.bold: true
        }
        Readout { label: "Sys"; value: Telemetry.designation }
        // Workspace id from Hyprland IPC (unverified on real hardware; empty when not under Hyprland).
        Readout { label: "WS"; value: Hyprland.focusedWorkspace ? String(Hyprland.focusedWorkspace.id) : "" }

        Item { Layout.fillWidth: true }

        // Unmistakable simulation marker.
        Rectangle {
            visible: Telemetry.simulated
            color: "transparent"; border.color: Theme.warn; border.width: 1
            implicitWidth: simTxt.implicitWidth + 12; implicitHeight: 18
            Text {
                id: simTxt; anchors.centerIn: parent
                text: "SIMULATED · " + (Telemetry.frame.scenario || "").toUpperCase()
                color: Theme.warn; font.family: Theme.fontMono; font.pixelSize: Theme.fontSmall
            }
        }

        Readout {
            visible: !Telemetry.backendUp && Telemetry.failures > 0
            label: "Backend"; value: "DOWN"; valueColor: Theme.crit
        }
        Readout {
            label: "CPU"
            value: Telemetry.cpu ? win.pct(Telemetry.cpu.total) : ""
            valueColor: Telemetry.cpu ? Theme.levelColor(Telemetry.cpu.total, 0.7, 0.9) : Theme.text
        }
        Sparkline { values: Telemetry.cpuHistory; visible: Telemetry.cpuHistory.length > 1 }
        Readout {
            label: "Mem"; value: win.pct(Telemetry.memFrac)
            valueColor: Theme.levelColor(Telemetry.memFrac, 0.8, 0.92)
        }
        Readout {
            label: "Temp"
            value: Telemetry.tempC === null ? "" : Telemetry.tempC.toFixed(0) + "°C"
            valueColor: Telemetry.tempC === null ? Theme.text : Theme.levelColor(Telemetry.tempC, 75, 90)
        }
        Readout {
            label: "Net"
            value: !Telemetry.net ? "" : (!Telemetry.net.connected ? "DOWN"
                   : "↓" + win.rate(Telemetry.net.down_bps) + " ↑" + win.rate(Telemetry.net.up_bps))
            valueColor: Telemetry.net && !Telemetry.net.connected ? Theme.crit : Theme.text
        }
        Readout { label: "Date"; value: Qt.formatDateTime(clock.date, "ddd dd MMM  HH:mm:ss") }
    }
}
