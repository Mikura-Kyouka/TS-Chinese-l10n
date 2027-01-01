using System;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Security.Cryptography;
using System.Runtime.InteropServices;
using System.Xml.Linq;

static partial class Patch {
    [DllImport("kernel32")] static extern uint GetACP();

    static byte[] Bytes(XElement item) { return Convert.FromBase64String(item.Value); }

    static string Hex(byte[] bytes) { return BitConverter.ToString(bytes).Replace("-","").ToLowerInvariant(); }

    static byte[] Hash(string path) {
        using (var digest = SHA256.Create())
        using (var file = File.OpenRead(path)) return digest.ComputeHash(file);
    }

    public static void CheckGame(string root, string game) {
        string expected = (string)Read(Path.Combine(root,"TS-Chinese","data")).Elements("input")
            .Single(e => (string)e.Attribute("name") == "Game.exe").Attribute("sha");
        foreach (var dir in new[]{root,game})
            if (Hex(Hash(Path.Combine(dir,"Game.exe"))) != expected) throw new InvalidDataException("Game.exe");
    }

    public static XElement Read(string data) {
        using (var source = File.OpenRead(Path.Combine(data,"patch.dat")))
        using (var input = new DeflateStream(source, CompressionMode.Decompress)) {
            var plan = XElement.Load(input);
            if ((string)plan.Attribute("format") != "1" || plan.Elements("mission").Count() != 57 ||
                plan.Elements("brief").Count() != 56 || plan.Elements("prompt").Count() != 246 ||
                plan.Elements("label").Count() != 467) throw new InvalidDataException("patch.dat");
            return plan;
        }
    }

    static void Validate(XElement plan, string root) {
        if (GetACP() != 936) throw new InvalidOperationException("需要系统代码页 936 / Windows code page 936 required.");
        foreach (var name in new[]{"expand99.mix","ecache98.mix","ecache99.mix","maps03.mix","movies03.mix"})
            if (File.Exists(Path.Combine(root,name))) throw new InvalidDataException("Unexpected "+name);
        foreach (var entry in plan.Elements("input")) {
            string name = (string)entry.Attribute("name");
            string path = Path.Combine(root,name);
            if (!File.Exists(path) && (int)entry.Attribute("optional") == 1) continue;
            if (Hex(Hash(path)) != (string)entry.Attribute("sha"))
                throw new InvalidDataException("请使用 ModDB 上的 EA 免费版 / Expected EA freeware: "+name);
        }
        using (var digest = SHA256.Create()) {
            var paths = plan.Elements("mission").Select(e => (string)e.Attribute("name"))
                .Where(n => n.StartsWith("FS")).OrderBy(n => n,StringComparer.Ordinal);
            var hashes = paths.SelectMany(n => Hash(Path.Combine(root,n+".MAP"))).ToArray();
            if (Hex(digest.ComputeHash(hashes)) != (string)plan.Attribute("maps"))
                throw new InvalidDataException("Firestorm maps");
        }
    }

    public static void Prepare(string root, string data, string game) {
        var plan = Read(data);
        Validate(plan,root);
        string dest = Path.Combine(Path.GetDirectoryName(game),"build-"+Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(dest);
        try {
            var basic = File.ReadAllBytes(Path.Combine(root,"TIBSUN.MIX"));
            var extra = File.ReadAllBytes(Path.Combine(root,"expand01.mix"));
            Language(plan,root,dest);
            Images(plan,root,dest,basic);
            Tables(plan,dest,basic,extra);
            Names(plan,root,dest,basic,extra);
            foreach (var entry in plan.Elements("input")) {
                string name = (string)entry.Attribute("name");
                if (name == "Game.exe" || name.EndsWith(".dll",StringComparison.OrdinalIgnoreCase) && name != "Language.dll") {
                    string path = Path.Combine(root,name);
                    if (File.Exists(path)) File.Copy(path,Path.Combine(dest,name));
                }
            }
            foreach (string name in new[]{"Game.exe.manifest","ddraw.dll","ddraw.ini","ts_l10n.dll"})
                File.Copy(Path.Combine(data,name),Path.Combine(dest,name));
            File.Copy(Path.Combine(data,"version.txt"),Path.Combine(dest,"patch-version.txt"));
            Directory.Move(dest,game);
        } finally {
            if (Directory.Exists(dest)) Directory.Delete(dest,true);
        }
    }
}
