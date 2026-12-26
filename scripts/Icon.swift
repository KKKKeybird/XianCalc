// Native icon for the macOS bundle. Draw each size at its final scale.
import AppKit
let folder = URL(fileURLWithPath: CommandLine.arguments[1])
func rgb(_ r: CGFloat, _ g: CGFloat, _ b: CGFloat) -> NSColor {
    NSColor(srgbRed: r/255, green: g/255, blue: b/255, alpha: 1)
}
for size in [16, 32, 128, 256, 512] {
    for density in [1, 2] {
        let n = size*density
        let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: n, pixelsHigh: n,
                                     bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                                     isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0,
                                     bitsPerPixel: 0)!
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: bitmap)
        let canvas = NSGraphicsContext.current!.cgContext
        let factor = CGFloat(n) / 44
        canvas.scaleBy(x: factor, y: factor)
        canvas.translateBy(x: 4, y: 4)
        let path = NSBezierPath(roundedRect: NSRect(x: 0,y: 0,width: 36,height: 36), xRadius: 9, yRadius: 9)
        canvas.saveGState()
        canvas.setShadow(offset: CGSize(width:0,height:-0.7),blur:1.5,color:rgb(40,30,95).withAlphaComponent(0.32).cgColor)
        rgb(85,66,222).setFill()
        path.fill()
        canvas.restoreGState()
        NSGradient(starting:rgb(129,110,255),ending:rgb(64,48,205))!.draw(in:path,angle:-55)
        canvas.setStrokeColor(NSColor.white.cgColor)
        canvas.setLineWidth(2.7)
        canvas.setLineCap(.round)
        canvas.move(to:CGPoint(x:6,y:16))
        canvas.addCurve(to:CGPoint(x:16,y:26),control1:CGPoint(x:12,y:14),control2:CGPoint(x:12,y:26))
        canvas.addCurve(to:CGPoint(x:24,y:12),control1:CGPoint(x:20,y:26),control2:CGPoint(x:20,y:12))
        canvas.addCurve(to:CGPoint(x:30,y:21),control1:CGPoint(x:27,y:12),control2:CGPoint(x:28,y:17))
        canvas.strokePath()
        rgb(182,252,234).setFill()
        NSBezierPath(ovalIn:NSRect(x:9,y:8,width:4,height:4)).fill()
        NSGraphicsContext.restoreGraphicsState()
        let name = "icon_\(size)x\(size)" + (density == 2 ? "@2x" : "") + ".png"
        try bitmap.representation(using:.png,properties:[:])!.write(to:folder.appendingPathComponent(name))
    }
}
