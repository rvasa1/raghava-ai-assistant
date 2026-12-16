import AppKit
import ErickClient
import Testing
@testable import ErickApp

@Test func connectedRestingLabelWithClosedMicShowsIdleTemplate() {
    let activity = MenuBarActivity(label: BuddyState(label: "Listening"), microphoneOpen: false)
    #expect(activity.displayLabel == .idle)
    #expect(!activity.isActive)
    #expect(StatusIcon.image(running: activity.isActive).isTemplate)
}

/// Brightness of the running icon's spine, drawn in the given appearance.
@MainActor private func runningSpineBrightness(_ name: NSAppearance.Name) -> CGFloat {
    let img = StatusIcon.image(running: true)
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 18, pixelsHigh: 18, bitsPerSample: 8,
                               samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                               colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    NSAppearance(named: name)!.performAsCurrentDrawingAppearance {
        img.draw(in: NSRect(x: 0, y: 0, width: 18, height: 18))
    }
    NSGraphicsContext.restoreGraphicsState()
    // The spine runs down x 3.5-6 from y 3 to 15: its middle is pixel (4, 9).
    let c = rep.colorAt(x: 4, y: 9)!.usingColorSpace(.deviceRGB)!
    #expect(c.alphaComponent > 0.5)
    return c.brightnessComponent
}

@MainActor @Test func runningIconStaysVisibleOnLightAndDarkMenuBars() {
    #expect(!StatusIcon.image(running: true).isTemplate)
    #expect(runningSpineBrightness(.darkAqua) > 0.6)
    #expect(runningSpineBrightness(.aqua) < 0.4)
}

@Test(arguments: [BuddyState.idle, .listening])
func openMicShowsListeningEvenBeforeBrainUpdatesLabel(label: BuddyState) {
    let activity = MenuBarActivity(label: label, microphoneOpen: true)
    #expect(activity.displayLabel == .listening)
    #expect(activity.isActive)
}

@Test(arguments: [BuddyState.thinking, .working, .waiting])
func tasksKeepTheirStatusWithTheMicClosed(label: BuddyState) {
    let activity = MenuBarActivity(label: label, microphoneOpen: false)
    #expect(activity.displayLabel == label)
    #expect(activity.isActive)
}

@Test func pausedTaskKeepsItsLabelAndReflectsWhetherTheMicIsOpen() {
    let closed = MenuBarActivity(label: .paused, microphoneOpen: false)
    let open = MenuBarActivity(label: .paused, microphoneOpen: true)
    #expect(closed.displayLabel == .paused)
    #expect(!closed.isActive)
    #expect(open.isActive)
}
