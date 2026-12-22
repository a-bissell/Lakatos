"""Rebuild crossing.gif on Windows with Python 3.9+ and .NET Framework 4.

Run python -B -S experiments/micromaze/render_gif.py at the repository root.
No installed packages, web services or external data files are required.
"""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from domains.micromaze.cases import geometry


def main():
    maze = geometry()
    result = maze.controller("binary", [21]).solve()
    trace = result.traces[2]
    blind = maze.controller("blind").solve().horizon
    assert maze.w == 6 and len(maze.rows) == 5 and trace["states"][0] == (7, 25)
    assert len(trace["actions"]) == result.horizon == maze.full == 15
    assert trace["states"][-1] == maze.goals
    for i, command in enumerate(trace["actions"]):
        assert maze.step(trace["states"][i], command) == trace["states"][i+1]
        assert int(trace["readings"][i]) == (21 in trace["states"][i])
    positions = [cell for pair in trace["states"] for cell in pair]
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework/v4.0.30319/csc.exe"
    with TemporaryDirectory() as folder:
        source = Path(folder) / "Replay.cs"
        binary = Path(folder) / "Replay.exe"
        target = Path(folder) / "crossing.gif"
        source.write_text(RENDERER, encoding="ascii")
        subprocess.run([compiler, "/nologo", "/optimize+", "/r:System.Drawing.dll",
                        "/out:" + str(binary), source], check=True)
        subprocess.run([binary, target, "".join(maze.rows), ",".join(map(str, maze.goals)),
                        ",".join(map(str, positions)), trace["actions"], "".join(trace["readings"]),
                        ",".join(map(str, trace["counts"])), str(blind)], check=True)
        (HERE / target.name).write_bytes(target.read_bytes())


# GDI+ canvas with a stable indexed palette so static text never flickers.
RENDERER = r"""
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;

public class CrossingReplay {
    const int W=940, H=628, X=70, Y=142, S=76;
    const int Ink=0x192D41, Slate=0x536577, Paper=0xFAF9F3, Grid=0xD7DDDC;
    const int Gold=0xF4BE3D, Amber=0x855900, Teal=0x08685E, White=0xFFFFFF;
    static readonly int[] robot = { 0xE65A3A, 0x2662CB };
    static readonly string[] dirs = {"Up","Right","Down","Left"};
    Graphics g;
    int[] goals, positions, counts;
    string grid, actions, bits;
    int blind;
    static Color C(int hex) {return Color.FromArgb(255,(hex>>16)&255,(hex>>8)&255,hex&255);}
    static Color Mix(Color a, Color b, int i, int n) {
        return Color.FromArgb((a.R*(n-i)+b.R*i)/n,(a.G*(n-i)+b.G*i)/n,(a.B*(n-i)+b.B*i)/n);
    }
    void Text(string s, float x, float y, int size, int col, bool bold=false, int anchor=0) {
        using (var f = new Font("Segoe UI", size, bold ? FontStyle.Bold : FontStyle.Regular, GraphicsUnit.Pixel))
        using (var b = new SolidBrush(C(col)))
        using (var fmt = new StringFormat()) {
            fmt.Alignment = (StringAlignment)anchor;
            fmt.LineAlignment = StringAlignment.Center;
            fmt.FormatFlags = StringFormatFlags.NoWrap;
            g.DrawString(s, f, b, new PointF(x,y), fmt);
        }
    }
    void Box(int col, int x, int y, int w, int h) {
        using (var b = new SolidBrush(C(col))) g.FillRectangle(b,x,y,w,h);
    }
    void Line(Color col, float w, float x, float y, float x2, float y2) {
        using(var p = new Pen(col,w)) {
            p.StartCap = p.EndCap = LineCap.Round; g.DrawLine(p,x,y,x2,y2);
        }
    }
    void Disk(int col, float x, float y, int r) {
        using (var b = new SolidBrush(C(col))) g.FillEllipse(b,x-r,y-r,2*r,2*r);
    }
    void Arrow(int d, int x, int y, float r, float w, int color) {
        int dx=new int[]{0,1,0,-1}[d], dy=new int[]{-1,0,1,0}[d];
        float a=dx*r,b=dy*r;
        Line(C(color),w,x-a,y-b,x+a,y+b);
        for(int s=-1;s<=1;s+=2) Line(C(color),w,x+a,y+b,x+.15f*a+s*.85f*b,y+.15f*b-s*.85f*a);
    }
    int CX(int z) {return X+(z%6)*S+S/2;}
    int CY(int z) {return Y+(z/6)*S+S/2;}
    int Dir(int i) {return "URDL".IndexOf(actions[i]);}
    void Draw(int i, float t) {
        int n=actions.Length;
        bool end=i==n, lit=bits[i]=='1';
        g.Clear(C(Paper));
        g.SmoothingMode=SmoothingMode.AntiAlias;
        g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
        Text("LAKATOS    /    CROSSING",36,25,14,Teal,true);
        Text("Two robots, one sensor",34,61,36,Ink,true);
        for(int k=0;k<3;k++) {
            int xx=597+121*k;
            Text(new string[]{"ONE BIT","FULL VIEW","BLIND"}[k],xx,25,13,Slate,true,1);
            Text((k==2?blind:n).ToString(),xx,53,28,k==0?Teal:Ink,true,1);
            Text("pulses",xx,77,13,Slate,false,1);
            if(k>0) Box(Grid,xx-61,19,1,64);
        }
        Box(Grid,36,95,W-72,2);
        for(int x=0;x<6;x++) Text(((char)('A'+x)).ToString(),CX(x),121,15,Slate,true,1);
        for(int y=0;y<5;y++) Text((y+1).ToString(),47,CY(6*y),15,Slate,true,1);
        Box(Grid,X-1,Y-1,6*S+2,5*S+2);
        for(int z=0;z<grid.Length;z++){
            int x=CX(z),y=CY(z);
            int fill=grid[z]=='#'?Ink:z==21?(lit?0xFFE193:0xFFF3CE):White;
            Box(fill,x-S/2+1,y-S/2+1,S-2,S-2);
            if(z==21) {
                using(var p = new Pen(C(Gold),lit?5:3))g.DrawRectangle(p,x-34,y-34,68,68);
                Disk(Gold,x,y,12); Disk(fill,x,y,6);
            }
        }
        for(int j=0;j<2;j++){
            int x=CX(goals[j]),y=CY(goals[j]);
            using(var p = new Pen(C(robot[j]),3)) g.DrawRectangle(p,x-29,y-29,58,58);
            Text(j==0?"A":"B",x,y-1,25,robot[j],true,1);
        }
        for(int j=0;j<2;j++) {
            int z=positions[2*i+j], q=end?z:positions[2*i+2+j];
            float x=CX(z)+(CX(q)-CX(z))*t, y=CY(z)+(CY(q)-CY(z))*t;
            for(int k=0;k<i;k++) {
                int a=positions[2*k+j],b=positions[2*k+j+2];
                Line(Mix(C(White),C(robot[j]),k+4,i+11),5,CX(a),CY(a),CX(b),CY(b));
            }
            Line(Mix(C(White),C(robot[j]),2,3),5,CX(z),CY(z),x,y);
            Disk(White,x,y,25);
            Disk(robot[j],x,y,22);
            Text(j==0?"A":"B",x,y-1,24,White,true,1);
        }
        Text(end?"PULSES COMPLETE":"SHARED PULSE",567,151,15,Slate,true);
        Text(Math.Min(i+1,n).ToString("00")+" / "+n,903,151,18,Slate,true,2);
        Disk(end?Teal:Ink,599,213,32);
        if(end) {
            Line(C(White),5,585,213,596,224); Line(C(White),5,596,224,614,202);
        } else Arrow(Dir(i),599,213,15,4,White);
        Text(end?"Both arrived":dirs[Dir(i)],646,210,32,Ink,true);
        Box(Grid,568,267,335,2);
        Text("D4 DETECTOR",567,297,15,Amber,true);
        Text(end?"Final reading":"Before motion",903,297,16,Slate,false,2);
        Box(lit?Gold:0xFFF0C7,569,322,54,48);
        Text(bits[i].ToString(),596,345,29,Ink,true,1);
        Text(lit?"Occupied":"Clear",640,345,26,Ink,true);
        Box(Grid,568,395,335,2);
        Text("POSSIBLE PAIRS",567,425,15,Slate,true);
        Text(counts[i].ToString(),903,423,26,Teal,true,2);
        for(int k=0;k<16;k++)Box(k<counts[i]?Teal:0xDCE6E1,569+k*21,452,18,18);
        Text("Circles move. Squares mark goals.",567,505,18,Slate);
        for(int k=0;k<n;k++){
            int x=36+k*58;
            Box(k==i?Ink:k<i?0xDCEBE5:0xEAEEEF,x,552,54,46);
            Arrow(Dir(k),x+27,575,10,3,k==i?White:k<i?Teal:Slate);
        }
    }

    readonly List<Color> palette = new List<Color>();
    readonly Dictionary<int,byte> cache = new Dictionary<int,byte>();
    byte Index(int rgb) {
        byte ix;
        if(cache.TryGetValue(rgb,out ix))return ix;
        int best=Int32.MaxValue;
        for(int k=0;k<palette.Count;k++) {
            Color a=palette[k];
            int r=a.R-((rgb>>16)&255),g=a.G-((rgb>>8)&255),b=a.B-(rgb&255);
            int score=r*r+g*g+b*b;
            if(score<best){best=score;ix=(byte)k;}
        }
        cache.Add(rgb,ix);
        return ix;
    }
    void Gradient(int a,int b,int n){
        for(int i=0;i<=n;i++)palette.Add(Mix(C(a),C(b),i,n));
    }
    byte[] previous=new byte[W*H];
    void Encode(BinaryWriter gif, Bitmap b, int delay, bool first){
        var rect = new Rectangle(0,0,W,H);
        var raw=b.LockBits(rect,ImageLockMode.ReadOnly,PixelFormat.Format32bppRgb);
        int[] buffer=new int[W*H];
        Marshal.Copy(raw.Scan0,buffer,0,buffer.Length);
        b.UnlockBits(raw);
        byte[] px=new byte[buffer.Length];
        // Reuse the previous frame at unchanged pixels via transparent palette index 255.
        for(int k=0;k<px.Length;k++){
            byte current=Index(buffer[k]&0xFFFFFF);
            px[k]=!first && current==previous[k] ? (byte)255 : current;
            previous[k]=current;
        }
        using(var indexed=new Bitmap(W,H,PixelFormat.Format8bppIndexed))
        using(var stream=new MemoryStream()){
            ColorPalette p=indexed.Palette;
            for(int k=0;k<256;k++)p.Entries[k]=palette[k%palette.Count];
            indexed.Palette=p;
            var dst=indexed.LockBits(rect,ImageLockMode.WriteOnly,PixelFormat.Format8bppIndexed);
            Marshal.Copy(px,0,dst.Scan0,px.Length);
            indexed.UnlockBits(dst);
            indexed.Save(stream,ImageFormat.Gif);
            // Keep GDI+'s compressed image data, sharing its global palette across frames.
            byte[] bytes=stream.ToArray();
            int offset=13+3*256;
            if((bytes[10]&135)!=135)throw new Exception("Expected 256 colors");
            if(first){
                bytes[4]=(byte)'9';
                gif.Write(bytes,0,offset);
                gif.Write(new byte[]{33,255,11});
                gif.Write(System.Text.Encoding.ASCII.GetBytes("NETSCAPE2.0"));
                gif.Write(new byte[]{3,1,0,0,0});
            }
            if(bytes[offset]==33 && bytes[offset+1]==249)offset+=8;
            if(bytes[offset]!=44 || bytes[bytes.Length-1]!=59)throw new Exception("Bad frame");
            gif.Write(new byte[]{33,249,4,(byte)(first?4:5),(byte)delay,0,255,0});
            gif.Write(bytes,offset,bytes.Length-offset-1);
        }
    }
    public void Render(string path,string board,int[] targets,int[] trace,string commands,
                       string readings,int[] possible,int noVision){
        grid=board; goals=targets; positions=trace; actions=commands;
        bits=readings; counts=possible; blind=noVision;
        foreach(int c in new int[]{Grid,Gold,0xFFF3CE,0xFFE193,0xFFF0C7,0xDCE6E1,0xDCEBE5,0xEAEEEF})
            palette.Add(C(c));
        foreach(int c in new int[]{Teal,Ink,Slate,Amber})Gradient(Paper,c,18);
        foreach(int c in robot) Gradient(White,c,45);
        Gradient(White,Ink,20); Gradient(White,Teal,14); Gradient(Ink,Gold,14);
        using(var gif=new BinaryWriter(File.Create(path)))
        using(var b=new Bitmap(W,H,PixelFormat.Format32bppRgb))
        using(g=Graphics.FromImage(b)) {
            for(int i=0;i<=actions.Length;i++){
                bool end=i==actions.Length;
                for(int s=0;s<(end?1:5);s++) {
                    float t=s/5f;
                    Draw(i,t*t*(3-2*t));
                    g.Flush();
                    int delay=end?220:s!=0?6:i==0?115:bits[i]=='1'?105:54;
                    Encode(gif,b,delay,i==0 && s==0);
                }
            }
            gif.Write((byte)59);
        }
    }
    static int[] Numbers(string s){return Array.ConvertAll(s.Split(','), int.Parse);}
    public static void Main(string[] args) {
        new CrossingReplay().Render(args[0],args[1],Numbers(args[2]),Numbers(args[3]),
                                    args[4],args[5],Numbers(args[6]),int.Parse(args[7]));
    }
}
"""


if __name__ == "__main__":
    main()
