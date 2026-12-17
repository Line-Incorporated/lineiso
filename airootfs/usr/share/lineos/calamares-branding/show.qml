/* LineOS installer slideshow - Copyright (c) Line Inc. All rights reserved.
 * https://lineinc.ro
 *
 * Based on the Calamares slideshow API 2 example:
 *   SPDX-FileCopyrightText: 2015 Teo Mrnjavac <teo@kde.org>
 *   SPDX-FileCopyrightText: 2018 Adriaan de Groot <groot@kde.org>
 *   SPDX-License-Identifier: GPL-3.0-or-later
 */

import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation
{
    id: presentation

    function nextSlide() {
        presentation.goToNextSlide();
    }

    Timer {
        id: advanceTimer
        interval: 20000
        running: true
        repeat: true
        onTriggered: nextSlide()
    }

    component LineSlide: Slide {
        property string image
        property string heading
        property string body
        anchors.fill: parent
        Rectangle {
            anchors.fill: parent
            color: "#2a2e32"
            Image {
                anchors.fill: parent
                source: image
                sourceSize.width: 1200
                fillMode: Image.PreserveAspectCrop
                asynchronous: true
            }
            Rectangle {
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                height: 120
                color: "#cc000000"
                Column {
                    anchors.centerIn: parent
                    spacing: 8
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: heading
                        color: "#39c653"
                        font.pixelSize: 26
                    }
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: body
                        color: "#ffffff"
                        font.pixelSize: 16
                    }
                }
            }
        }
    }

    LineSlide {
        image: "file:///usr/share/lineos/backgrounds/lineos-wallpaper-01.jpg"
        heading: "Welcome to LineOS 1.0 Cookie"
        body: "Sit back and relax while LineOS is installed on your computer."
    }
    LineSlide {
        image: "file:///usr/share/lineos/backgrounds/lineos-wallpaper-04.jpg"
        heading: "Made by Line Inc."
        body: "A clean, fast KDE Plasma desktop that is ready to use."
    }
    LineSlide {
        image: "file:///usr/share/lineos/backgrounds/lineos-wallpaper-09.jpg"
        heading: "Official LineOS wallpapers"
        body: "Right-click the desktop, choose Desktop and Wallpaper, and pick one from LineOS."
    }
    LineSlide {
        image: "file:///usr/share/lineos/backgrounds/lineos-wallpaper-11.jpg"
        heading: "Help and support"
        body: "Documentation, support and contact: https://lineinc.ro"
    }

    function onActivate() { }
    function onLeave() { }
}
