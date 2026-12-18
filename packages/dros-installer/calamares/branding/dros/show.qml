/* DrOS installer slideshow: shown while DrOS is being installed. */
import QtQuick
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Timer {
        interval: 8000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Rectangle { anchors.fill: parent; color: "#0B1630" }
        Image { anchors.fill: parent; source: "slide1.png"; fillMode: Image.PreserveAspectFit; smooth: true }
    }

    Slide {
        Rectangle { anchors.fill: parent; color: "#0B1630" }
        Image { anchors.fill: parent; source: "slide2.png"; fillMode: Image.PreserveAspectFit; smooth: true }
    }

    Slide {
        Rectangle { anchors.fill: parent; color: "#0B1630" }
        Image { anchors.fill: parent; source: "slide3.png"; fillMode: Image.PreserveAspectFit; smooth: true }
    }

    Slide {
        Rectangle { anchors.fill: parent; color: "#0B1630" }
        Image { anchors.fill: parent; source: "slide4.png"; fillMode: Image.PreserveAspectFit; smooth: true }
    }

    Slide {
        Rectangle { anchors.fill: parent; color: "#0B1630" }
        Image { anchors.fill: parent; source: "slide5.png"; fillMode: Image.PreserveAspectFit; smooth: true }
    }

    function onActivate() { presentation.currentSlide = 0; }
    function onLeave() { }
}
