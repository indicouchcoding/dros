import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: win
    title: "DrOS Update"
    width: 860
    height: 640
    minimumWidth: 640
    minimumHeight: 520
    visible: true
    color: ink

    readonly property color ink: "#0B1630"
    readonly property color surface: "#121C3A"
    readonly property color text: "#F2F5FF"
    readonly property color dim: "#AAB3D6"
    readonly property color cobalt: "#4B5CFF"
    readonly property color aurora: "#14C7A8"
    readonly property color comet: "#A6F04A"
    readonly property string st: updater.state
    property bool showLog: false

    // A glossy XP/7-era button in DrOS colors
    component GlossButton: Button {
        id: b
        property bool primary: true
        font.pixelSize: 15
        font.weight: Font.DemiBold
        padding: 0
        implicitHeight: 42
        implicitWidth: Math.max(140, label.implicitWidth + 44)
        focusPolicy: Qt.StrongFocus
        contentItem: Label { id: label; text: b.text; color: "white"; font: b.font; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
        background: Rectangle {
            radius: 9
            border.width: b.visualFocus ? 2 : 1
            border.color: b.visualFocus ? win.comet : Qt.rgba(1, 1, 1, 0.28)
            gradient: Gradient {
                GradientStop { position: 0.0; color: b.primary ? Qt.lighter(win.cobalt, b.hovered ? 1.45 : 1.3) : (b.hovered ? "#3a4880" : "#2c3766") }
                GradientStop { position: 0.5; color: b.primary ? (b.hovered ? Qt.lighter(win.cobalt, 1.1) : win.cobalt) : (b.hovered ? "#2a3670" : "#212a55") }
                GradientStop { position: 1.0; color: b.primary ? Qt.darker(win.cobalt, 1.4) : "#161d3d" }
            }
            Rectangle {  // the glass highlight on the top half
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: 1 }
                height: parent.height / 2 - 1
                radius: 8
                color: Qt.rgba(1, 1, 1, b.down ? 0.06 : 0.16)
            }
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 32
        spacing: 22

        // ---- header ----
        RowLayout {
            spacing: 16
            Image { source: assets + "dros-update.svg"; sourceSize: Qt.size(56, 56); Layout.preferredWidth: 56; Layout.preferredHeight: 56
                    visible: status === Image.Ready }
            ColumnLayout {
                spacing: 2
                Label { text: "DrOS Update"; color: win.text; font.family: "Outfit"; font.bold: true; font.pixelSize: 32 }
                Label { text: "DrOS, your apps and your drivers, all in one place."; color: win.dim; font.pixelSize: 14 }
            }
        }

        // ---- status ----
        Rectangle {
            Layout.fillWidth: true
            implicitHeight: statusRow.implicitHeight + 48
            radius: 16
            color: Qt.rgba(0.07, 0.11, 0.23, 0.9)
            border.color: win.st === "error" ? "#ff8a80" : (win.st === "restart" ? win.comet : Qt.rgba(1, 1, 1, 0.1))

            RowLayout {
                id: statusRow
                anchors.fill: parent
                anchors.margins: 24
                spacing: 20

                Item {
                    Layout.preferredWidth: 48; Layout.preferredHeight: 48
                    BusyIndicator { anchors.fill: parent; running: win.st === "checking" || win.st === "installing"; visible: running }
                    Rectangle {
                        anchors.fill: parent; radius: 24
                        visible: !(win.st === "checking" || win.st === "installing")
                        color: win.st === "error" ? "#7a2a2a" : (win.st === "available" ? win.cobalt : win.aurora)
                        Label {
                            anchors.centerIn: parent; color: "white"; font.pixelSize: 24; font.bold: true
                            text: win.st === "error" ? "!" : (win.st === "available" ? updater.count : (win.st === "restart" ? "↻" : "✓"))
                        }
                    }
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 4
                    Label {
                        Layout.fillWidth: true; wrapMode: Text.WordWrap
                        color: win.text; font.pixelSize: 22; font.weight: Font.DemiBold
                        text: ({
                            checking: "Checking for updates…",
                            uptodate: "You're up to date",
                            available: updater.count === 1 ? "1 update is ready" : updater.count + " updates are ready",
                            installing: "Installing updates…",
                            done: "Updates installed",
                            restart: "Restart to finish",
                            error: "Updates didn't finish"
                        })[win.st] || ""
                    }
                    Label {
                        Layout.fillWidth: true; wrapMode: Text.WordWrap
                        color: win.dim; font.pixelSize: 14
                        text: ({
                            checking: "This takes a few seconds.",
                            uptodate: "Last checked at " + updater.lastChecked + ".",
                            available: "Install them now, or keep using your PC and install later.",
                            installing: "You can keep using your PC. Don't turn it off until this finishes.",
                            done: "Everything is up to date.",
                            restart: "Some updates, like the system core or graphics drivers, start working after a restart.",
                            error: updater.error
                        })[win.st] || ""
                    }
                }

                RowLayout {
                    spacing: 10
                    GlossButton { text: "Install now"; visible: win.st === "available"; onClicked: updater.install() }
                    GlossButton { text: "Restart now"; visible: win.st === "restart"; onClicked: updater.restart() }
                    GlossButton { text: "Later"; primary: false; visible: win.st === "restart"; onClicked: Qt.quit() }
                    GlossButton { text: "Try again"; visible: win.st === "error"; onClicked: updater.check() }
                    GlossButton { text: "Check for updates"; primary: false
                                  visible: win.st === "uptodate" || win.st === "done"; onClicked: updater.check() }
                }
            }
        }

        // ---- graphics driver ----
        Rectangle {
            Layout.fillWidth: true
            visible: updater.driverStatus === "available" || updater.driverStatus === "legacy"
            implicitHeight: driverRow.implicitHeight + 36
            radius: 16
            color: Qt.rgba(0.08, 0.30, 0.27, 0.35)
            border.color: Qt.rgba(0.08, 0.78, 0.66, 0.45)
            RowLayout {
                id: driverRow
                anchors.fill: parent
                anchors.margins: 18
                spacing: 16
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 3
                    Label {
                        Layout.fillWidth: true; wrapMode: Text.WordWrap; color: win.text; font.pixelSize: 16; font.weight: Font.DemiBold
                        text: updater.driverStatus === "available" ? "Graphics driver available" : "Your graphics card uses the built-in driver"
                    }
                    Label {
                        Layout.fillWidth: true; wrapMode: Text.WordWrap; color: win.dim; font.pixelSize: 13
                        text: updater.driverStatus === "available"
                              ? "NVIDIA's own driver for your " + updater.driverGpu + " gives the best gaming performance. It needs a restart afterwards."
                              : "Your " + updater.driverGpu + " is older than NVIDIA's current driver supports, so DrOS uses the open-source driver that comes with Linux."
                    }
                }
                GlossButton {
                    text: "Install driver"
                    visible: updater.driverStatus === "available"
                    enabled: win.st !== "installing" && win.st !== "checking"
                    onClicked: updater.installDriver()
                }
            }
        }

        // ---- what's in the update / install details ----
        Rectangle {
            id: details
            Layout.fillWidth: true
            Layout.fillHeight: true
            radius: 16
            color: Qt.rgba(0.03, 0.06, 0.14, 0.85)
            border.color: Qt.rgba(1, 1, 1, 0.08)
            visible: win.st === "available" || win.showLog || win.st === "installing" || win.st === "error"

            ScrollView {
                id: scroller
                anchors.fill: parent
                anchors.margins: 18
                clip: true

                ColumnLayout {
                    width: scroller.availableWidth
                    spacing: 14

                    Repeater {
                        model: (win.st === "available" && !win.showLog) ? updater.groups : []
                        delegate: ColumnLayout {
                            required property var modelData
                            Layout.fillWidth: true
                            spacing: 4
                            Label { text: modelData.title + "  (" + modelData.items.length + ")"; color: win.text; font.pixelSize: 15; font.weight: Font.DemiBold }
                            Repeater {
                                model: modelData.items
                                delegate: Label { required property string modelData; text: modelData; color: win.dim; font.pixelSize: 13; font.family: "monospace"; Layout.fillWidth: true; elide: Text.ElideRight }
                            }
                        }
                    }

                    TextEdit {
                        Layout.fillWidth: true
                        visible: win.st !== "available" || win.showLog
                        readOnly: true
                        selectByMouse: true
                        wrapMode: TextEdit.WrapAnywhere
                        color: win.dim
                        font.family: "monospace"
                        font.pixelSize: 12
                        text: updater.log || (win.st === "error" ? updater.error : "Starting…")
                        onTextChanged: Qt.callLater(function () { scroller.ScrollBar.vertical.position = 1.0 - scroller.ScrollBar.vertical.size })
                    }
                }
            }
        }

        Item { Layout.fillHeight: true; visible: !details.visible }

        RowLayout {
            Layout.fillWidth: true
            Label {
                text: win.showLog ? "Hide details" : "Show details"
                visible: updater.log.length > 0 && win.st !== "installing" && win.st !== "error"
                color: "#8FEBFF"; font.pixelSize: 13; font.underline: true
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: win.showLog = !win.showLog }
            }
            Item { Layout.fillWidth: true }
            Label {
                text: "Open in terminal"
                visible: win.st === "error"
                color: "#8FEBFF"; font.pixelSize: 13; font.underline: true
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: updater.openTerminal() }
            }
        }
    }
}
