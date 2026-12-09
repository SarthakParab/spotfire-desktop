pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io

// Single source of truth for colours/fonts/sizes. Defaults are overridden by config/theme.json.
Singleton {
    id: root
    property color bg: "#0b0c0d"
    property color surface: "#16181a"
    property color surfaceAlt: "#202326"
    property color text: "#ece6da"
    property color textDim: "#8a9096"
    property color accent: "#d98a2b"
    property color ok: "#6f9a62"
    property color warn: "#d9a02b"
    property color crit: "#b84a3e"
    property color border: "#2c3033"
    property string fontHeading: "Bahnschrift, DIN Alternate, Inter, sans-serif"
    property string fontMono: "JetBrains Mono, monospace"
    property string fontBody: "Inter, sans-serif"
    property int barHeight: 34
    property int pad: 10
    property int fontSmall: 11
    property int fontBase: 13

    function levelColor(v, warnAt, critAt) {
        return v >= critAt ? crit : (v >= warnAt ? warn : ok)
    }

    FileView {
        path: Quickshell.shellPath("config/theme.json")
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            try {
                const j = JSON.parse(text())
                const c = j.colors || {}, f = j.fonts || {}, s = j.sizes || {}
                for (const k in c) if (k in root) root[k] = c[k]
                if (f.heading) root.fontHeading = f.heading + ", Inter, sans-serif"
                if (f.mono) root.fontMono = f.mono + ", monospace"
                if (f.body) root.fontBody = f.body + ", sans-serif"
                for (const k in s) if (k in root) root[k] = s[k]
            } catch (e) { console.warn("theme.json invalid:", e) }
        }
    }
}
