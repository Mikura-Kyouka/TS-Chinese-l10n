using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Xml.Linq;

static partial class Patch {
    static byte[] Decode(byte[] source, ref int pos, int count) {
        var bytes = new byte[count];
        for (int i = 0; i < count;) {
            byte value = source[pos++];
            int repeat = 1;
            if (value >= 192) {
                repeat = value & 63;
                value = source[pos++];
            }
            if (repeat == 0 || repeat > count-i) throw new InvalidDataException("PCX");
            while (repeat-- > 0) bytes[i++] = value;
        }
        return bytes;
    }

    static byte[] Button(byte[] source, XElement item, byte[] rgb) {
        int w = (int)item.Attribute("w"), h = (int)item.Attribute("h");
        int x = (int)item.Attribute("x"), y = (int)item.Attribute("y");
        byte[] pixels = new byte[3*w*h];
        for (int j = 0; j < h; j++)
            for (int c = 0; c < 3; c++)
                Buffer.BlockCopy(source, ((y+j)*3+c)*640+x, pixels, (j*3+c)*w, w);
        var layers = Bytes(item.Element("pixels"));
        for (int i = 0; i < layers.Length; i += 4) {
            int id = BitConverter.ToUInt16(layers, i), a = layers[i+2], t = layers[i+3];
            for (int c = 0; c < 3; c++) {
                int k = (id/w*3+c)*w + id%w;
                pixels[k] = (byte)((pixels[k]*(255-a)*(255-t)/255 + rgb[c]*t)/255);
            }
        }
        using (var data = new MemoryStream())
        using (var output = new BinaryWriter(data)) {
            output.Write(0x0801050a);
            output.Write(0);
            foreach (int n in new[] {w-1, h-1, w, h}) output.Write((ushort)n);
            data.Position = 65;
            output.Write((byte)3);
            output.Write((ushort)w);
            output.Write((ushort)1);
            data.Position = 128;
            for (int i = 0; i < pixels.Length;) {
                int end = Math.Min(i+63, (i/w+1)*w);
                int j = i+1;
                while (j < end && pixels[i] == pixels[j]) j++;
                if (j > i+1 || pixels[i] >= 192) output.Write((byte)(192+j-i));
                output.Write(pixels[i]);
                i = j;
            }
            return data.ToArray();
        }
    }

    static byte[] Sheet(XElement plan, XElement sheet, byte[] archive) {
        int start = (int)sheet.Attribute("start"), pos = start+128;
        byte bg = (byte)(int)sheet.Attribute("bg");
        var image = Decode(archive, ref pos, 640*160);
        foreach (var tile in plan.Elements("tile")) {
            if ((string)tile.Attribute("page") != (string)sheet.Attribute("page")) continue;
            int n = (int)tile.Attribute("slot")+1;
            int offset = n/45*18*640 + n%45*14;
            var ink = Bytes(tile);
            if (ink.Length != 144) throw new InvalidDataException("Dialog glyph size");
            for (int j = 0; j < 18; j++)
                for (int i = 0; i < 14; i++)
                    image[offset+640*j+i] = (byte)(bg + (j >= 2 && j < 14 && i < 12 &&
                        ink[(j-2)*12+i] != 0 ? 1 : 0));
        }
        using (var output = new MemoryStream()) {
            output.Write(archive, start, 128);
            foreach (byte value in image) {
                if (value >= 192) output.WriteByte(193);
                output.WriteByte(value);
            }
            output.Write(archive, pos, 769);
            return output.ToArray();
        }
    }

    static void Mix(string target, Dictionary<uint, byte[]> entries) {
        using (var output = new BinaryWriter(File.Create(target))) {
            output.Write(0);
            output.Write((ushort)entries.Count);
            output.Write(entries.Values.Sum(x => x.Length));
            int offset = 0;
            var ids = entries.Keys.OrderBy(x => unchecked((int)x)).ToArray();
            foreach (uint id in ids) {
                output.Write(id);
                output.Write(offset);
                output.Write(entries[id].Length);
                offset += entries[id].Length;
            }
            foreach (uint id in ids) output.Write(entries[id]);
        }
    }

    static void Images(XElement plan, string root, string dest, byte[] archive) {
        var menu = File.ReadAllBytes(Path.Combine(root, "GMENU.MIX"));
        var entries = new Dictionary<uint, byte[]>();
        foreach (var group in plan.Elements("button").GroupBy(x => (int)x.Attribute("start"))) {
            int pos = group.Key+128;
            var source = Decode(menu, ref pos, 640*400*3);
            foreach (var button in group)
                foreach (var state in button.Elements("state"))
                    entries.Add((uint)state.Attribute("id"), Button(source, button, Bytes(state)));
        }
        if (entries.Count != 44) throw new InvalidDataException("Menu images");
        Mix(Path.Combine(dest, "expand99.mix"), entries);
        entries.Clear();
        foreach (var sheet in plan.Elements("sheet"))
            entries.Add((uint)sheet.Attribute("id"), Sheet(plan, sheet, archive));
        foreach (var font in plan.Elements("font")) {
            int length = (int)font.Attribute("size");
            byte[] blob = Bytes(font.Element("append"));
            var data = new byte[length+blob.Length];
            Buffer.BlockCopy(archive, (int)font.Attribute("start"), data, 0, length);
            foreach (var edit in font.Elements("write"))
                Bytes(edit).CopyTo(data, (int)edit.Attribute("at"));
            if ((string)font.Attribute("alignAscii") == "1") {
                if (length != 14796 || BitConverter.ToUInt16(data, 12) != 785)
                    throw new InvalidDataException("Unexpected GRAD6FNT metrics");
                for (int i = 33; i < 127; ++i) {
                    int pos = 785 + 2*i;
                    if (data[pos] + data[pos+1] >= 12)
                        throw new InvalidDataException("No spare row in GRAD6FNT");
                    data[pos]++;
                }
            }
            blob.CopyTo(data, length);
            entries.Add((uint)font.Attribute("id"), data);
            Mix(Path.Combine(dest, length == 71960 ? "ecache99.mix" : "ecache98.mix"), entries);
            entries.Clear();
        }
    }
}
