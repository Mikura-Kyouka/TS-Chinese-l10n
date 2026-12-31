using System;
using System.ComponentModel;
using System.IO;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Xml.Linq;

// Edit a private resource-only copy. Never execute the source library.
static partial class Patch {
    [DllImport("kernel32", CharSet=CharSet.Unicode, SetLastError=true)]
    static extern IntPtr LoadLibraryEx(string path, IntPtr reserved, uint flags);
    [DllImport("kernel32")] static extern bool FreeLibrary(IntPtr module);
    [DllImport("kernel32", SetLastError=true)] static extern IntPtr FindResourceW(IntPtr module, IntPtr id, IntPtr type);
    [DllImport("kernel32")] static extern int SizeofResource(IntPtr module, IntPtr resource);
    [DllImport("kernel32")] static extern IntPtr LoadResource(IntPtr module, IntPtr resource);
    [DllImport("kernel32")] static extern IntPtr LockResource(IntPtr resource);
    [DllImport("kernel32", CharSet=CharSet.Unicode, SetLastError=true)]
    static extern IntPtr BeginUpdateResource(string path, bool delete);
    [DllImport("kernel32", SetLastError=true)]
    static extern bool UpdateResourceW(IntPtr handle, IntPtr type, IntPtr id, ushort lang, byte[] data, int size);
    [DllImport("kernel32", SetLastError=true)] static extern bool EndUpdateResourceW(IntPtr handle, bool discard);

    static IntPtr Check(IntPtr p) {
        if (p == IntPtr.Zero) throw new Win32Exception();
        return p;
    }

    static void Field(BinaryReader r, BinaryWriter w, string key, Dictionary<string,byte[]> edits) {
        ushort n = r.ReadUInt16();
        if (n == 65535) {
            w.Write(n);
            w.Write(r.ReadUInt16());
            return;
        }
        byte[] text;
        if (key != null && edits.TryGetValue(key, out text)) {
            while (n != 0) n = r.ReadUInt16();
            w.Write(text);
            edits.Remove(key);
        } else {
            while (n != 0) {
                w.Write(n);
                n = r.ReadUInt16();
            }
        }
        w.Write((ushort)0);
    }

    static byte[] Translate(byte[] source, int kind, int id, Dictionary<string,byte[]> edits) {
        using (var r = new BinaryReader(new MemoryStream(source)))
        using (var buffer = new MemoryStream())
        using (var w = new BinaryWriter(buffer)) {
            if (kind == 6) {
                for (int i = 0; i < 16; i++) {
                    byte[] text = r.ReadBytes(2*r.ReadUInt16());
                    string key = "string." + (16*(id-1)+i);
                    if (edits.ContainsKey(key)) {
                        text = edits[key];
                        edits.Remove(key);
                    }
                    w.Write((ushort)(text.Length/2));
                    w.Write(text);
                }
            } else {
                bool ext = BitConverter.ToUInt32(source, 0) == 0xffff0001;
                uint style = BitConverter.ToUInt32(source, ext ? 12 : 0);
                int count = BitConverter.ToUInt16(source, ext ? 16 : 8);
                string prefix = "dialog." + id + ".";
                w.Write(r.ReadBytes(ext ? 26 : 18));
                Field(r,w,null,edits);
                Field(r,w,null,edits);
                Field(r,w,prefix+"title",edits);
                if ((style & 64) != 0) {
                    w.Write(r.ReadBytes(ext ? 6 : 2));
                    Field(r,w,null,edits);
                }
                for (int i = 0; i < count; i++) {
                    while (r.BaseStream.Position%4 != 0) r.ReadByte();
                    while (buffer.Position%4 != 0) w.Write((byte)0);
                    byte[] item = r.ReadBytes(ext ? 24 : 18);
                    w.Write(item);
                    uint control = ext ? BitConverter.ToUInt32(item,20) : BitConverter.ToUInt16(item,16);
                    Field(r,w,null,edits);
                    Field(r,w,prefix+i+"."+control,edits);
                    ushort n = r.ReadUInt16();
                    w.Write(n);
                    w.Write(r.ReadBytes(ext ? n : Math.Max(0,n-2)));
                }
            }
            w.Write(r.ReadBytes(source.Length));
            if (edits.Count != 0) throw new InvalidDataException("Unmatched language resource");
            return buffer.ToArray();
        }
    }

    static void Language(XElement plan, string root, string dest) {
        string path = Path.Combine(root,"Language.dll");
        string target = Path.Combine(dest,"Language.dll");
        var edits = new Dictionary<Tuple<int,int>,Dictionary<string,byte[]>>();
        foreach (var label in plan.Elements("label")) {
            string key = (string)label.Attribute("key");
            string[] pieces = key.Split('.');
            bool dialog = pieces[0] == "dialog";
            int id = int.Parse(pieces[1]);
            var block = Tuple.Create(dialog ? 5 : 6, dialog ? id : id/16+1);
            if (!edits.ContainsKey(block)) edits[block] = new Dictionary<string,byte[]>();
            edits[block].Add(key, Bytes(label));
        }
        File.Copy(path,target);
        File.SetAttributes(target, FileAttributes.Normal);
        IntPtr module = Check(LoadLibraryEx(path,IntPtr.Zero,0x22));
        try {
            IntPtr handle = Check(BeginUpdateResource(target,false));
            bool done = false;
            try {
                foreach (var pair in edits) {
                    int type = pair.Key.Item1, id = pair.Key.Item2;
                    IntPtr info = Check(FindResourceW(module,(IntPtr)id,(IntPtr)type));
                    byte[] raw = new byte[SizeofResource(module,info)];
                    Marshal.Copy(Check(LockResource(Check(LoadResource(module,info)))),raw,0,raw.Length);
                    if (type == 5 && id == 163) {
                        if (raw.Length < 404 || BitConverter.ToUInt32(raw,392) != 1227 ||
                            BitConverter.ToUInt16(raw,398) != 130)
                            throw new InvalidDataException("Keyboard description");
                        raw[376] = 0;
                        raw[380] = 0x50;
                        raw[381] = 0x41;
                        raw[398] = 131;
                    }
                    byte[] result = Translate(raw,type,id,pair.Value);
                    if (!UpdateResourceW(handle,(IntPtr)type,(IntPtr)id,1033,result,result.Length))
                        throw new Win32Exception();
                }
                done = true;
            } finally {
                if (!EndUpdateResourceW(handle,!done) && done) throw new Win32Exception();
            }
        } finally { FreeLibrary(module); }
    }
}
