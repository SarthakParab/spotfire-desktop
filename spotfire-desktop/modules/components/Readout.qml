import QtQuick
import qs.modules.core

// Label + monospaced value. value === "" renders the explicit unavailable state.
Row {
    id: r
    property string label: ""
    property string value: ""
    property color valueColor: Theme.text
    spacing: 7
    SectionTag { label: r.label; anchors.verticalCenter: parent.verticalCenter }
    Text {
        anchors.verticalCenter: parent.verticalCenter
        text: r.value === "" ? "N/A" : r.value
        color: r.value === "" ? Theme.textDim : r.valueColor
        font.family: Theme.fontMono; font.pixelSize: Theme.fontBase
    }
}
