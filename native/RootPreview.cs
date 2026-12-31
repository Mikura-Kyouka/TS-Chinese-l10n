// Disposable EA preview only. The adjacent manifest also affects direct starts.
using System;
using System.Diagnostics;
using System.IO;
using System.Security.Cryptography;
using System.Threading;

static class RootPreview {
    static int Main() {
        string root = AppDomain.CurrentDomain.BaseDirectory;
        string game = Path.Combine(root, "Game.exe");
        string patch = Path.Combine(root, "TS-Chinese");
        string log = Path.Combine(patch, "modules.log");
        using (var hash = SHA256.Create())
        using (var input = File.OpenRead(game)) {
            if (BitConverter.ToString(hash.ComputeHash(input)).Replace("-", "").ToLowerInvariant()
                != "bb26c4c7ad134a6f21f936f11f128816b2489a1917ecb0aa0e302ca31e1c86d5") return 1;
        }
        var start = new ProcessStartInfo(game) { WorkingDirectory = patch, UseShellExecute = false };
        start.EnvironmentVariables["TS_CHINESE_REDIRECT"] = "root";
        File.WriteAllText(log, "Starting root Game.exe\r\n");
        try {
            using (var child = Process.Start(start)) {
                var seen = new System.Collections.Generic.HashSet<string>();
                for (int i = 0; i < 120 && !child.WaitForExit(250); i++) {
                    child.Refresh();
                    foreach (ProcessModule m in child.Modules) {
                        string name = m.ModuleName.ToLowerInvariant();
                        if (name == "game.exe" || name == "ddraw.dll" || name == "language.dll"
                            || name == "ts_l10n.dll" || name == "blowfish.dll") {
                            if (seen.Add(m.FileName)) File.AppendAllText(log, m.FileName + "\r\n");
                        }
                    }
                    if (seen.Count >= 5) break;
                }
                child.WaitForExit();
                File.AppendAllText(log, "Exit " + child.ExitCode + "\r\n");
                return child.ExitCode;
            }
        } catch (Exception error) {
            File.AppendAllText(log, error.Message);
            return 2;
        }
    }
}
