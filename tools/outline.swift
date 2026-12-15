// Converts text to SVG path outlines with CoreText, so display type in the
// profile artwork renders identically on every platform (SVGs shown through
// <img> cannot load web fonts). macOS only. Usage:
//   swift tools/outline.swift < tools/texts.json > tools/outlines.json
import CoreGraphics
import CoreText
import Foundation

struct Item: Codable {
    let id: String
    let text: String
    let font: String
    let size: Double
    let tracking: Double?
}

struct Outline: Codable {
    let d: String
    let w: Double
}

let input = FileHandle.standardInput.readDataToEndOfFile()
let items = try JSONDecoder().decode([Item].self, from: input)
var result: [String: Outline] = [:]

for item in items {
    let font = CTFontCreateWithName(item.font as CFString, CGFloat(item.size), nil)
    let resolved = CTFontCopyPostScriptName(font) as String
    if resolved != item.font {
        FileHandle.standardError.write("warning: \(item.font) resolved to \(resolved)\n".data(using: .utf8)!)
    }
    var attrs: [NSAttributedString.Key: Any] = [
        NSAttributedString.Key(kCTFontAttributeName as String): font
    ]
    if let tracking = item.tracking {
        attrs[NSAttributedString.Key(kCTKernAttributeName as String)] = tracking
    }
    let line = CTLineCreateWithAttributedString(
        NSAttributedString(string: item.text, attributes: attrs))
    var d = ""
    for run in CTLineGetGlyphRuns(line) as! [CTRun] {
        let count = CTRunGetGlyphCount(run)
        var glyphs = [CGGlyph](repeating: 0, count: count)
        var positions = [CGPoint](repeating: .zero, count: count)
        CTRunGetGlyphs(run, CFRange(location: 0, length: 0), &glyphs)
        CTRunGetPositions(run, CFRange(location: 0, length: 0), &positions)
        let runAttrs = CTRunGetAttributes(run) as NSDictionary
        let runFont = runAttrs[kCTFontAttributeName as String] as! CTFont
        for i in 0..<count {
            guard let path = CTFontCreatePathForGlyph(runFont, glyphs[i], nil) else { continue }
            let ox = positions[i].x
            let oy = positions[i].y
            path.applyWithBlock { element in
                let e = element.pointee
                func p(_ k: Int) -> String {
                    String(format: "%.1f %.1f", e.points[k].x + ox, -(e.points[k].y + oy))
                }
                switch e.type {
                case .moveToPoint: d += "M" + p(0)
                case .addLineToPoint: d += "L" + p(0)
                case .addQuadCurveToPoint: d += "Q" + p(0) + " " + p(1)
                case .addCurveToPoint: d += "C" + p(0) + " " + p(1) + " " + p(2)
                case .closeSubpath: d += "Z"
                @unknown default: break
                }
            }
        }
    }
    let width = CTLineGetTypographicBounds(line, nil, nil, nil)
    result[item.id] = Outline(d: d, w: (width * 10).rounded() / 10)
}

let encoder = JSONEncoder()
encoder.outputFormatting = [.sortedKeys]
FileHandle.standardOutput.write(try encoder.encode(result))
