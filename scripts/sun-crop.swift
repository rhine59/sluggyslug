import Foundation
import CoreImage
import ImageIO
import UniformTypeIdentifiers
// Supply ordered filenames and TL, TR, BR, BL corners in a 250 x 334 preview.
let files = Array(CommandLine.arguments.dropFirst(3))
let output = URL(fileURLWithPath: CommandLine.arguments[1])
let context = CIContext()
let corners = try JSONDecoder().decode([[[Double]]].self,from: Data(contentsOf:URL(fileURLWithPath:CommandLine.arguments[2])))
precondition(files.count == corners.count)
try FileManager.default.createDirectory(at:output,withIntermediateDirectories:true)
for (i,points) in corners.enumerated() {
 let orig=URL(fileURLWithPath:files[i])
 guard let photo=CIImage(contentsOf:orig, options:[.applyOrientationProperty:true]) else {fatalError("Image unreadable")}
 let w=photo.extent.width,h=photo.extent.height
 let vectors=points.map { CIVector(x:$0[0]*w/250,y:(334-$0[1])*h/334) }
 guard let filter=CIFilter(name:"CIPerspectiveCorrection") else {fatalError("Filter missing")}
 filter.setValue(photo,forKey:kCIInputImageKey)
 for (k,v) in zip(["inputTopLeft","inputTopRight","inputBottomRight","inputBottomLeft"],vectors){filter.setValue(v,forKey:k)}
 guard let result=filter.outputImage, let image=context.createCGImage(result,from:result.extent) else {fatalError("Correction failed")}
 let file=output.appendingPathComponent(String(format:"page-%02d.jpeg",i+1))
 let writer=CGImageDestinationCreateWithURL(file as CFURL,UTType.jpeg.identifier as CFString,1,nil)!
 CGImageDestinationAddImage(writer,image,[kCGImageDestinationLossyCompressionQuality:0.96] as CFDictionary)
 precondition(CGImageDestinationFinalize(writer))
 print(file.lastPathComponent,image.width,image.height)
}
