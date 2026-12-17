/* LineOS Setup - Copyright (c) Line Inc. All rights reserved. - https://lineinc.ro

   Installer sidebar: the steps as a timeline, like a desktop installer:
   a check for every finished step, a filled ring for the current one.
   Only Qt Quick (no Qt Quick Controls), for LineOS and LineOS Lite. */
import io.calamares.ui 1.0
import io.calamares.core 1.0

import QtQuick 2.15
import QtQuick.Layouts 1.3

Rectangle {
    id: sideBar
    anchors.fill: parent
    gradient: Gradient {
        GradientStop { position: 0.0; color: "#13281d" }
        GradientStop { position: 1.0; color: "#09130e" }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 18
        anchors.rightMargin: 12
        spacing: 0

        Image {
            Layout.topMargin: 26
            Layout.alignment: Qt.AlignHCenter
            width: 64; height: 64
            sourceSize.width: 64; sourceSize.height: 64
            fillMode: Image.PreserveAspectFit
            source: "file:/" + Branding.imagePath(Branding.ProductLogo)
        }
        Text {
            Layout.topMargin: 10
            Layout.alignment: Qt.AlignHCenter
            Layout.bottomMargin: 2
            text: Branding.string(Branding.ProductName)
            color: "#ffffff"
            font.pixelSize: 17
            font.bold: true
        }
        Text {
            // "LineOS Lite 1.0" -> "1.0"; "LineOS 1.0 Cookie" -> "1.0 Cookie"
            Layout.alignment: Qt.AlignHCenter
            Layout.bottomMargin: 26
            text: Branding.string(Branding.VersionedName).replace(Branding.string(Branding.ProductName), "").trim()
            color: "#8fa597"
            font.pixelSize: 12
        }

        Repeater {
            id: steps
            model: ViewManager
            delegate: Item {
                Layout.fillWidth: true
                height: 36
                property bool current: index == ViewManager.currentStepIndex
                property bool done: index < ViewManager.currentStepIndex

                // line to the next step
                Rectangle {
                    visible: index < steps.count - 1
                    x: 9; y: 27; width: 2; height: 18
                    color: done ? "#39c653" : "#2c3c33"
                }
                Rectangle {
                    id: dot
                    x: 1; y: 9; width: 18; height: 18; radius: 9
                    color: done ? "#39c653" : "transparent"
                    border.width: 2
                    border.color: (current || done) ? "#39c653" : "#4b5d53"
                    Rectangle {
                        visible: current
                        anchors.centerIn: parent
                        width: 8; height: 8; radius: 4
                        color: "#39c653"
                    }
                    Text {
                        visible: done
                        anchors.centerIn: parent
                        text: "✓"
                        color: "#08150c"
                        font.pixelSize: 12
                        font.bold: true
                    }
                }
                Text {
                    anchors.left: dot.right
                    anchors.leftMargin: 12
                    anchors.right: parent.right
                    anchors.verticalCenter: dot.verticalCenter
                    text: display
                    elide: Text.ElideRight
                    color: current ? "#ffffff" : (done ? "#b8d6c0" : "#7d9184")
                    font.pixelSize: 13
                    font.bold: current
                }
            }
        }

        Item { Layout.fillHeight: true }

        Text {
            Layout.alignment: Qt.AlignHCenter
            Layout.bottomMargin: 16
            text: "lineinc.ro"
            color: "#5f7568"
            font.pixelSize: 11
        }
    }
}
