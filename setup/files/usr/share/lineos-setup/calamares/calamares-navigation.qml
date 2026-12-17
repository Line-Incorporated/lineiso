/* LineOS Setup - Copyright (c) Line Inc. All rights reserved. - https://lineinc.ro

   Installer buttons: Cancel on the left, Back and Continue on the right.
   Only Qt Quick (no Qt Quick Controls), for LineOS and LineOS Lite. */
import io.calamares.ui 1.0
import io.calamares.core 1.0

import QtQuick 2.15

Rectangle {
    id: navigationBar
    height: 64
    color: "#f4f6f5"

    Rectangle { anchors.top: parent.top; width: parent.width; height: 1; color: "#dde3df" }

    // "&Next" -> "Next": the & marks a keyboard shortcut in widget buttons
    function plain(t) { return (t || "").replace(/&(?!&)/g, "").replace(/&&/g, "&") }

    component NavButton: Rectangle {
        id: btn
        property alias label: caption.text
        property bool primary: false
        signal clicked()
        height: 36
        width: Math.max(110, caption.implicitWidth + 40)
        radius: 9
        opacity: enabled ? 1.0 : 0.45
        color: primary ? (area.containsMouse ? "#45d260" : "#39c653")
                       : (area.containsMouse ? "#e7ece9" : "#ffffff")
        border.width: primary ? 0 : 1
        border.color: "#cfd8d2"
        Text {
            id: caption
            anchors.centerIn: parent
            color: btn.primary ? "#08150c" : "#1d2420"
            font.pixelSize: 14
            font.bold: btn.primary
        }
        MouseArea {
            id: area
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: if (btn.enabled) btn.clicked()
        }
    }

    NavButton {
        anchors.left: parent.left
        anchors.leftMargin: 24
        anchors.verticalCenter: parent.verticalCenter
        label: navigationBar.plain(ViewManager.quitLabel)
        enabled: ViewManager.quitEnabled
        visible: ViewManager.quitVisible
        onClicked: ViewManager.quit()
    }

    Row {
        anchors.right: parent.right
        anchors.rightMargin: 24
        anchors.verticalCenter: parent.verticalCenter
        spacing: 10
        visible: ViewManager.backAndNextVisible
        NavButton {
            label: navigationBar.plain(ViewManager.backLabel)
            enabled: ViewManager.backEnabled
            onClicked: ViewManager.back()
        }
        NavButton {
            primary: true
            label: navigationBar.plain(ViewManager.nextLabel)
            enabled: ViewManager.nextEnabled
            onClicked: ViewManager.next()
        }
    }
}
