// Lays RealVision's stains, rust and graffiti over the shared texture of the houses. Plain C# 5: Windows' own PowerShell compiles it.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;

public static class RealVisionLook
{
    private const int Pad = 6;                 // the parts bleed this far out, so that distant views stay clean
    private const float Stain = 0.5f, Rust = 0.38f, Paint = 0.85f;

    /// <param name="kit">The AssetKit folder.</param>
    /// <param name="atlas">The folder with ESKAtlas_BaseColor.png and ESKAtlas_Normal.png; both are changed.</param>
    /// <param name="decals">The pack's CustomDecals/Ground folder.</param>
    public static int Apply(string kit, string atlas, string decals)
    {
        string colourFile = Path.Combine(atlas, "ESKAtlas_BaseColor.png"), normalFile = Path.Combine(atlas, "ESKAtlas_Normal.png");
        int cw, ch, nw, nh, done = 0;
        byte[] colour = Read(colourFile, out cw, out ch), normal = Read(normalFile, out nw, out nh);
        if (cw != nw || ch != nh) throw new InvalidDataException("The two textures of the houses differ in size.");
        foreach (string line in File.ReadAllLines(Path.Combine(kit, "realvision", "regions.txt")))
        {
            string[] part = line.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            if (part.Length != 5) continue;
            int x = int.Parse(part[1]), y = int.Parse(part[2]), w = int.Parse(part[3]), h = int.Parse(part[4]);
            if (x < Pad || y < Pad || x + w + Pad > cw || y + h + Pad > ch) throw new InvalidDataException("regions.txt does not fit this texture.");
            if (part[0] == "graffiti")
            {
                Graffiti(colour, cw, x, y, w, h, Scaled(Picture(decals, "Graff - 05"), Rectangle.Empty, w, h),
                    Scaled(Path.Combine(kit, "source", "601ab0.jpg"), new Rectangle(304, 263, 191, 87), w, h));
                Relief(colour, normal, cw, x, y, w, h);
                Bleed(normal, cw, x, y, w, h);
            }
            else if (part[0] == "stain") Weather(colour, cw, x, y, w, h, Scaled(Picture(decals, "Texture147 - Muddy Stain"), Rectangle.Empty, w, h), Stain);
            else if (part[0] == "rust") Weather(colour, cw, x, y, w, h, Scaled(Picture(decals, "Texture114 - Roof Rust"), Rectangle.Empty, w, h), Rust);
            else continue;
            Bleed(colour, cw, x, y, w, h); done++;
        }
        Write(colourFile, colour, cw, ch); Write(normalFile, normal, nw, nh);
        return done;
    }

    private static string Picture(string decals, string name) { return Path.Combine(decals, name, "_BaseColorMap.png"); }

    /// <summary>Darkens where the stain is opaque and dark, compared with the stain's own usual brightness.</summary>
    private static void Weather(byte[] px, int width, int x, int y, int w, int h, byte[] stain, float strength)
    {
        var seen = new List<float>();
        for (int i = 0; i < w * h; i++) if (stain[i * 4 + 3] > 40) seen.Add(Light(stain, i * 4));
        seen.Sort();
        float usual = seen.Count == 0 ? 0.5f : seen.Count % 2 == 1 ? seen[seen.Count / 2] : (seen[seen.Count / 2 - 1] + seen[seen.Count / 2]) * 0.5f;
        usual = Math.Max(0.05f, usual);
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++)
            {
                int s = (j * w + i) * 4, d = ((y + j) * width + x + i) * 4;
                float k = 1f - stain[s + 3] / 255f * strength * Math.Max(0f, Math.Min(1f, 1.15f - Light(stain, s) / usual * 0.55f));
                for (int c = 0; c < 3; c++) px[d + c] = Byte(px[d + c] * k);
            }
    }

    private static void Graffiti(byte[] px, int width, int x, int y, int w, int h, byte[] tags, byte[] wall)
    {
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++)
            {
                int s = (j * w + i) * 4, d = ((y + j) * width + x + i) * 4;
                float k = tags[s + 3] / 255f * Paint;
                for (int c = 0; c < 3; c++) px[d + c] = Byte(wall[s + c] * (1f - k) + tags[s + c] * k);
            }
    }

    /// <summary>The old notice must not stay visible as a relief under the new paint.</summary>
    private static void Relief(byte[] colour, byte[] normal, int width, int x, int y, int w, int h)
    {
        var l = new float[w * h];
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) l[j * w + i] = Light(colour, ((y + j) * width + x + i) * 4);
        Blur(l, w, h, 1); Blur(l, w, h, w);
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++)
            {
                int i0 = Math.Max(0, i - 1), i1 = Math.Min(w - 1, i + 1), j0 = Math.Max(0, j - 1), j1 = Math.Min(h - 1, j + 1);
                double nx = -2.0 * (l[j * w + i1] - l[j * w + i0]) / (i1 - i0), ny = 2.0 * (l[j1 * w + i] - l[j0 * w + i]) / (j1 - j0), n = Math.Sqrt(nx * nx + ny * ny + 1.0);
                int d = ((y + j) * width + x + i) * 4;
                normal[d + 2] = Byte((float)(nx / n * 127.5 + 127.5)); normal[d + 1] = Byte((float)(ny / n * 127.5 + 127.5)); normal[d] = Byte((float)(127.5 / n + 127.5));
            }
    }

    private static void Blur(float[] l, int w, int h, int step)
    {
        float[] from = (float[])l.Clone(), weight = { 0.054f, 0.244f, 0.404f, 0.244f, 0.054f };
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++)
            {
                float sum = 0f;
                for (int k = -2; k <= 2; k++)
                {
                    int a = step == 1 ? Math.Max(0, Math.Min(w - 1, i + k)) : i, b = step == 1 ? j : Math.Max(0, Math.Min(h - 1, j + k));
                    sum += from[b * w + a] * weight[k + 2];
                }
                l[j * w + i] = sum;
            }
    }

    private static void Bleed(byte[] px, int width, int x, int y, int w, int h)
    {
        for (int j = -Pad; j < h + Pad; j++)
            for (int i = -Pad; i < w + Pad; i++)
            {
                int a = Math.Max(0, Math.Min(w - 1, i)), b = Math.Max(0, Math.Min(h - 1, j));
                if (a != i || b != j) Buffer.BlockCopy(px, ((y + b) * width + x + a) * 4, px, ((y + j) * width + x + i) * 4, 4);
            }
    }

    private static float Light(byte[] px, int at) { return (px[at] + px[at + 1] + px[at + 2]) / 765f; }
    private static byte Byte(float v) { return (byte)Math.Max(0f, Math.Min(255f, v + 0.5f)); }

    private static byte[] Read(string file, out int w, out int h)
    {
        using (var from = new Bitmap(file)) { w = from.Width; h = from.Height; }
        return Scaled(file, Rectangle.Empty, w, h);
    }

    /// <summary>A picture, or a part of it, as B, G, R, A bytes in the size asked for.</summary>
    private static byte[] Scaled(string file, Rectangle part, int w, int h)
    {
        if (!File.Exists(file)) throw new FileNotFoundException("Not found: " + file);
        using (var from = new Bitmap(file))
        using (var to = new Bitmap(w, h, PixelFormat.Format32bppArgb))
        {
            if (part.IsEmpty) part = new Rectangle(0, 0, from.Width, from.Height);
            using (var g = Graphics.FromImage(to))
            using (var edge = new ImageAttributes())
            {
                bool same = part.Width == w && part.Height == h;
                g.CompositingMode = CompositingMode.SourceCopy;
                g.InterpolationMode = same ? InterpolationMode.NearestNeighbor : InterpolationMode.HighQualityBicubic;
                g.PixelOffsetMode = PixelOffsetMode.Half;
                edge.SetWrapMode(WrapMode.TileFlipXY);
                g.DrawImage(from, new Rectangle(0, 0, w, h), part.X, part.Y, part.Width, part.Height, GraphicsUnit.Pixel, edge);
            }
            var data = to.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
            var px = new byte[w * h * 4];
            for (int j = 0; j < h; j++) Marshal.Copy(new IntPtr(data.Scan0.ToInt64() + (long)j * data.Stride), px, j * w * 4, w * 4);
            to.UnlockBits(data);
            return px;
        }
    }

    private static void Write(string file, byte[] px, int w, int h)
    {
        using (var to = new Bitmap(w, h, PixelFormat.Format24bppRgb))
        {
            var data = to.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, PixelFormat.Format24bppRgb);
            var row = new byte[w * 3];
            for (int j = 0; j < h; j++)
            {
                for (int i = 0; i < w; i++) { int s = (j * w + i) * 4; row[i * 3] = px[s]; row[i * 3 + 1] = px[s + 1]; row[i * 3 + 2] = px[s + 2]; }
                Marshal.Copy(row, 0, new IntPtr(data.Scan0.ToInt64() + (long)j * data.Stride), row.Length);
            }
            to.UnlockBits(data);
            to.Save(file, ImageFormat.Png);
        }
    }
}
