using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Threading;
using System.Windows.Forms;

// No setup window. Only failures require attention.
static class StartChinese {
    static readonly string root = AppDomain.CurrentDomain.BaseDirectory;
    static readonly string patch = Path.Combine(root, "TS-Chinese");
    static readonly string data = Path.Combine(patch, "data");
    static readonly string game = Path.Combine(patch, "game");

    static void Require(string folder, string names) {
        foreach (string name in names.Split(' ')) {
            string path = Path.Combine(folder, name);
            if (!File.Exists(path)) throw new FileNotFoundException("缺少文件 / Missing file\n" + path);
        }
    }

    static void Prepare() {
        var start = new ProcessStartInfo(Path.Combine(data, @"python\python.exe"),
                                         "-B -X utf8 -m tools.install") {
            WorkingDirectory = data, UseShellExecute = false, CreateNoWindow = true,
            RedirectStandardError = true, StandardErrorEncoding = Encoding.UTF8
        };
        using (var process = Process.Start(start)) {
            string error = process.StandardError.ReadToEnd();
            process.WaitForExit();
            if (process.ExitCode != 0) throw new InvalidOperationException(error);
        }
    }

    [STAThread]
    static int Main(string[] args) {
        bool check = Array.IndexOf(args, "--check") >= 0;
        bool prepareOnly = Array.IndexOf(args, "--prepare-only") >= 0;
        try {
            Require(data, @"version.txt python\python.exe tools\install.py bin\ddraw.dll bin\ddraw.ini bin\ts_l10n.dll");
            if (check) return 0;
            Require(root, "Game.exe");
            bool acquired;
            using (var guard = new Mutex(true, @"Local\TS-Chinese-" + root.ToUpperInvariant().GetHashCode(), out acquired)) {
                if (!acquired) return 2;
                if (!Directory.Exists(game)) Prepare();
                Require(game, "Game.exe Language.dll SUN.INI ddraw.dll ddraw.ini ts_l10n.dll ts-names.tsv expand99.mix ecache98.mix ecache99.mix MISSION.INI MISSION1.INI BATTLE.INI BATTLEFS.INI TUTORIAL.INI patch-version.txt");
                if (File.ReadAllText(Path.Combine(data, "version.txt")) != File.ReadAllText(Path.Combine(game, "patch-version.txt")))
                    throw new InvalidOperationException("请先备份旧版中文目录。\nBack up the previous Chinese folder before updating.");
                if (!prepareOnly) {
                    using (var child = Process.Start(new ProcessStartInfo(Path.Combine(game, "Game.exe")) {
                        WorkingDirectory = game, UseShellExecute = false
                    })) child.WaitForExit();
                }
            }
            return 0;
        } catch (Exception e) {
            if (check || prepareOnly) Console.Error.WriteLine(e.Message);
            else MessageBox.Show(e.Message, "TS-Chinese", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}
