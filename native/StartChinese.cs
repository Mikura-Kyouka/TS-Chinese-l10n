using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Windows.Forms;

// No setup window. Only failures require attention.
static class StartChinese {
    static readonly string root = AppDomain.CurrentDomain.BaseDirectory;
    static readonly string patch = Path.Combine(root, "TS-Chinese");
    static readonly string data = Path.Combine(patch, "data");
    static readonly string game = Path.Combine(patch, "game");

    static string Mission(string[] args) {
        string id = null;
        int level = -1;
        for (int i = 0; i < args.Length; i++) {
            string key = args[i];
            if (key == "--check" || key == "--prepare-only") continue;
            if (i + 1 >= args.Length) throw new ArgumentException("Missing value: " + key);
            string value = args[++i];
            if (key == "--mission" && id == null) {
                id = value.ToUpperInvariant();
                if (id.EndsWith(".MAP", StringComparison.Ordinal)) id = id.Substring(0,id.Length-4);
            } else if (key == "--difficulty" && level < 0) {
                level = Array.IndexOf(new[]{"easy","normal","hard"}, value.ToLowerInvariant());
                if (level < 0) throw new ArgumentException("难度 / Difficulty: easy, normal, hard");
            } else throw new ArgumentException("无效或重复参数 / Invalid or repeated option: " + key);
        }
        if (id == null && level < 0) return null;
        if (id == null || !Patch.Read(data).Elements("mission").Any(m => (string)m.Attribute("name") == id))
            throw new ArgumentException("需要有效的战役编号 / Expected --mission GDI1A, NOD10A, FSNOD03 ...");
        return (level < 0 ? 1 : level) + ":" + id + ".MAP";
    }

    static void Require(string folder, string names) {
        foreach (string name in names.Split(' ')) {
            string path = Path.Combine(folder, name);
            if (!File.Exists(path)) throw new FileNotFoundException("缺少文件 / Missing file\n" + path);
        }
    }

    [STAThread]
    static int Main(string[] args) {
        bool check = Array.IndexOf(args, "--check") >= 0;
        bool prepareOnly = Array.IndexOf(args, "--prepare-only") >= 0;
        try {
            Require(data, @"version.txt patch.dat ddraw.dll ddraw.ini ts_l10n.dll Game.exe.manifest");
            string mission = Mission(args);
            if (check) { Patch.Read(data); return 0; }
            Require(root, "Game.exe SUN.INI");
            bool acquired;
            using (var guard = new Mutex(true, @"Local\TS-Chinese-" + root.ToUpperInvariant().GetHashCode(), out acquired)) {
                if (!acquired) return 2;
                if (!Directory.Exists(game)) Patch.Prepare(root,data,game);
                Require(game, "Game.exe Language.dll ddraw.dll ddraw.ini ts_l10n.dll ts-names.tsv expand99.mix ecache98.mix ecache99.mix MISSION.INI MISSION1.INI BATTLE.INI BATTLEFS.INI TUTORIAL.INI patch-version.txt");
                if (File.ReadAllText(Path.Combine(data, "version.txt")) != File.ReadAllText(Path.Combine(game, "patch-version.txt")))
                    throw new InvalidOperationException("请先备份旧版中文目录。\nBack up the previous Chinese folder before updating.");
                Patch.CheckGame(root,game);
                if (!prepareOnly) {
                    var start = new ProcessStartInfo(Path.Combine(game, "Game.exe")) {
                        WorkingDirectory = game, UseShellExecute = false
                    };
                    start.EnvironmentVariables["TS_CHINESE_REDIRECT"] = "1";
                    start.EnvironmentVariables.Remove("TS_CHINESE_MISSION");
                    if (mission != null) start.EnvironmentVariables["TS_CHINESE_MISSION"] = mission;
                    using (var child = Process.Start(start)) child.WaitForExit();
                }
            }
            return 0;
        } catch (Exception e) {
            if (check || prepareOnly) Console.Error.WriteLine(e);
            else MessageBox.Show(e.Message, "TS-Chinese", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}
