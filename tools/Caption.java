import java.io.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.util.*;
import jpsxdec.psxvideo.bitstreams.*;
import jpsxdec.psxvideo.encode.*;
import jpsxdec.psxvideo.mdec.*;
public class Caption {
  static Font face;
  static byte[] caption(byte[] bs, String text,int budget) throws Exception {
    var input=BitStreamUncompressor_STRv3.makeV3(bs);
    int q=input.getQuantizationScale();
    var original=new ParsedMdecImage(input,512,240);
    var image=new BufferedImage(512,240,BufferedImage.TYPE_INT_RGB);
    var g=image.createGraphics();
    g.setColor(new Color(9,11,25)); g.fillRect(0,208,512,32);
    g.setColor(Color.WHITE);
    g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_OFF);
    for(int size=20;size>=10;size--){
      g.setFont(face.deriveFont(12f).deriveFont(java.awt.geom.AffineTransform.getScaleInstance(size/10.,1)));
      int width=g.getFontMetrics().stringWidth(text);
      if(width<=470){g.drawString(text,(512-width)/2,229); break;}
      if(size==10)throw new IOException(text);
    }
    g.dispose();
    var points=new ArrayList<Point>();
    for(int x=0;x<32;x++)for(int y=13;y<15;y++)points.add(new Point(x,y));
    var enc=new MdecEncoder(original,new PsxYCbCrImage(image),points);
    int[] qs={q,q,q,q,q,q};
    for(var mb:enc)mb.setToFullEncode(qs);
    var comp=input.makeCompressor();
    byte[] data=comp.compress(enc.getStream());
    if(data.length>budget){
      var parsed=new ParsedMdecImage(BitStreamUncompressor_STRv3.makeV3(data),512,240);
      for(int cap:new int[]{50,38,30,24,20,16,12,8,6,4,2}){
        var codes=new ArrayList<MdecCode>();
        for(int x=0;x<32;x++)for(int y=0;y<15;y++)for(int n=0;n<6;n++){
          var block=parsed.getBlockCodes(x,y,n);
          int keep=Math.min(block.size()-1,y<13?cap:Math.max(24,cap));
          codes.addAll(block.subList(0,keep));codes.add(block.get(block.size()-1));
        }
        var it=codes.iterator();
        data=comp.compress(c->{c.setFrom(it.next());return c.isEOD();});
        if(data.length<=budget)break;
      }
    }
    if(data.length>budget)throw new IOException("Overflow "+data.length+"/"+budget);
    new ParsedMdecImage(BitStreamUncompressor_STRv3.makeV3(data),512,240);
    return data;
  }
  public static void main(String[] a) throws Exception{
    face=Font.createFont(Font.TRUETYPE_FONT,new File("tools/fonts/fusion-pixel-12px-proportional-latin.ttf"));
    var in=new DataInputStream(new BufferedInputStream(System.in));
    var out=new DataOutputStream(new BufferedOutputStream(System.out));
    while(true){
      int size=in.readInt(); if(size==0)break;
      String text=in.readUTF();
      byte[] bs=in.readNBytes(size);
      byte[] data=caption(bs,text,size);
      out.writeInt(data.length);out.write(data);
    }
    out.flush();
  }
}
