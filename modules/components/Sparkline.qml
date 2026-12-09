import QtQuick
import qs.modules.core

// Minimal history graph; values in 0..1.
Canvas {
    id: c
    property var values: []
    property color stroke: Theme.accent
    implicitWidth: 60; implicitHeight: 16
    onValuesChanged: requestPaint()
    onPaint: {
        const ctx = getContext("2d"); ctx.clearRect(0, 0, width, height)
        const v = values; if (!v || v.length < 2) return
        ctx.strokeStyle = stroke; ctx.lineWidth = 1; ctx.beginPath()
        for (let i = 0; i < v.length; i++) {
            const x = i / (v.length - 1) * width, y = height - 1 - v[i] * (height - 2)
            i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)
        }
        ctx.stroke()
    }
}
