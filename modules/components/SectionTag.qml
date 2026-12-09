import QtQuick
import qs.modules.core

// Small technical label: "CPU" in dim caps with an accent tick.
Row {
    property string label: ""
    spacing: 5
    Rectangle { width: 2; height: 10; color: Theme.accent; anchors.verticalCenter: parent.verticalCenter }
    Text {
        text: parent.label.toUpperCase()
        color: Theme.textDim
        font.family: Theme.fontHeading; font.pixelSize: Theme.fontSmall; font.letterSpacing: 1.2
    }
}
