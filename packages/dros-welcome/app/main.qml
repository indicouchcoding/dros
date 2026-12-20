import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window

ApplicationWindow {
    id: win
    title: "Welcome to DrOS"
    width: 1040
    height: 700
    minimumWidth: 860
    minimumHeight: 620
    visible: true
    color: "#0B1630"

    readonly property color ink: "#0B1630"
    readonly property color surface: "#121C3A"
    readonly property color text: "#F2F5FF"
    readonly property color dim: "#AAB3D6"
    readonly property color cobalt: "#4B5CFF"
    readonly property color aurora: "#14C7A8"

    FontLoader { id: outfit; source: assets + "Outfit-Bold.ttf" }
    onActiveChanged: if (active) welcome.refresh()

    Image {
        anchors.fill: parent
        source: assets + "welcome-bg.png"
        fillMode: Image.PreserveAspectCrop
    }

    component Card: AbstractButton {
        id: card
        property string iconName
        property string heading
        property string detail
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.minimumHeight: 120
        focusPolicy: Qt.StrongFocus
        Accessible.name: heading
        Accessible.description: detail
        background: Rectangle {
            radius: 18
            color: card.down ? Qt.rgba(0.29, 0.36, 1, 0.32) : (card.hovered ? Qt.rgba(0.16, 0.22, 0.45, 0.85) : Qt.rgba(0.07, 0.11, 0.23, 0.78))
            border.width: card.visualFocus || card.hovered ? 2 : 1
            border.color: card.visualFocus || card.hovered ? win.cobalt : Qt.rgba(1, 1, 1, 0.10)
        }
        contentItem: RowLayout {
            spacing: 16
            Image {
                Layout.alignment: Qt.AlignVCenter
                source: "image://icon/" + card.iconName
                sourceSize: Qt.size(44, 44)
                Layout.preferredWidth: 44
                Layout.preferredHeight: 44
            }
            ColumnLayout {
                Layout.fillWidth: true
                Layout.alignment: Qt.AlignVCenter
                spacing: 6
                Label { text: card.heading; color: win.text; font.pixelSize: 18; font.weight: Font.DemiBold; Layout.fillWidth: true; elide: Text.ElideRight }
                Label { text: card.detail; color: win.dim; font.pixelSize: 14; wrapMode: Text.WordWrap; Layout.fillWidth: true; lineHeight: 1.15 }
            }
        }
        padding: 20
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 36
        spacing: 22

        RowLayout {
            spacing: 20
            Image { source: assets + "logo.png"; sourceSize: Qt.size(96, 96); Layout.preferredWidth: 96; Layout.preferredHeight: 96 }
            ColumnLayout {
                spacing: 4
                Label { text: "Welcome to DrOS"; color: win.text; font.family: outfit.name; font.pixelSize: 40 }
                Label {
                    text: welcome.live ? "You're trying DrOS live. Look around, then install it when you're ready."
                                       : "A new era for your PC. Here are a few places to start."
                    color: win.dim; font.pixelSize: 16
                }
            }
            Item { Layout.fillWidth: true }
        }

        Button {
            id: installBtn
            visible: welcome.live
            Layout.fillWidth: true
            Layout.preferredHeight: 64
            text: "Install DrOS on this computer"
            Accessible.name: text
            onClicked: welcome.installDrOS()
            contentItem: RowLayout {
                spacing: 14
                Item { Layout.fillWidth: true }
                Image { source: "image://icon/system-software-install"; sourceSize: Qt.size(30, 30) }
                Label { text: installBtn.text; color: "white"; font.pixelSize: 19; font.weight: Font.DemiBold }
                Item { Layout.fillWidth: true }
            }
            background: Rectangle {
                radius: 16
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0; color: installBtn.hovered ? "#5D6CFF" : win.cobalt }
                    GradientStop { position: 1; color: installBtn.hovered ? "#22D9BA" : win.aurora }
                }
                border.width: installBtn.visualFocus ? 3 : 0
                border.color: "white"
            }
        }

        GridLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            columns: 3
            uniformCellWidths: true
            uniformCellHeights: true
            rowSpacing: 16
            columnSpacing: 16

            Card { iconName: "dros-update|system-software-update"; heading: "Get updates"; detail: "DrOS Update: system, apps and drivers."; onClicked: welcome.updates() }
            Card { iconName: "plasmadiscover|plasma-discover|system-software-install"; heading: "Find apps"; detail: "Browse thousands of apps, Flatpaks included."; onClicked: welcome.apps() }
            Card { iconName: "preferences-desktop-theme-global"; heading: "Make it yours"; detail: "Colors, wallpaper, panels and widgets."; onClicked: welcome.personalize() }
            Card { iconName: "dro-bs|media-record"; heading: "DRO-BS"; detail: "Stream, record and capture your screen."; onClicked: welcome.droBS() }
            Card { iconName: "internet-web-browser"; heading: "Chat with Claude"; detail: "Your chats and projects, right where you left them, at claude.ai."; onClicked: welcome.claudeChat() }
            Card {
                iconName: "utilities-terminal"
                heading: welcome.hasClaudeCode ? "Claude Code" : "Get Claude Code"
                detail: welcome.hasClaudeCode ? "Open Claude Code in a terminal." : "Install Anthropic's coding agent with its official installer."
                onClicked: welcome.claudeCode()
            }
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 12
            CheckBox {
                id: atLogin
                checked: welcome.showAtLogin
                onToggled: welcome.showAtLogin = checked
                text: "Show this at login"
                spacing: 10
                indicator: Rectangle {
                    implicitWidth: 22; implicitHeight: 22
                    x: atLogin.leftPadding
                    y: (atLogin.height - height) / 2
                    radius: 6
                    color: atLogin.checked ? win.cobalt : "transparent"
                    border.width: 2
                    border.color: atLogin.checked ? win.cobalt : (atLogin.visualFocus ? win.text : win.dim)
                    Label { anchors.centerIn: parent; text: "\u2713"; color: "white"; font.pixelSize: 15; font.bold: true; visible: atLogin.checked }
                }
                contentItem: Label {
                    text: atLogin.text
                    color: win.dim
                    font.pixelSize: 14
                    leftPadding: atLogin.indicator.width + atLogin.spacing
                    verticalAlignment: Text.AlignVCenter
                }
            }
            Item { Layout.fillWidth: true }
            Button {
                id: helpBtn
                text: "Help and feedback"
                flat: true
                onClicked: welcome.help()
                contentItem: Label { text: helpBtn.text; color: helpBtn.hovered ? win.text : win.dim; font.pixelSize: 14; font.underline: helpBtn.hovered }
                background: Item {}
            }
            Button {
                id: closeBtn
                text: "Close"
                onClicked: Qt.quit()
                contentItem: Label { text: closeBtn.text; color: win.text; font.pixelSize: 14; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                background: Rectangle { implicitWidth: 96; implicitHeight: 40; radius: 12; color: closeBtn.hovered ? Qt.rgba(1,1,1,0.16) : Qt.rgba(1,1,1,0.08); border.color: closeBtn.visualFocus ? win.cobalt : "transparent"; border.width: 2 }
            }
        }
    }
}
