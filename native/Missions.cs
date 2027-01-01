using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;

// Keep the console separate from the windowless double-click entry.
static class Missions {
    static readonly string root = AppDomain.CurrentDomain.BaseDirectory;
    static readonly string[] prefixes = { "GDI", "NOD", "FSGDI", "FSNOD" };
    static readonly string[] campaigns = {
        "泰伯利亚之日 · GDI", "泰伯利亚之日 · Nod", "火风暴 · GDI", "火风暴 · Nod"
    };
    static readonly string[] levels = { "easy", "normal", "hard" };
    static readonly string[] names = { "简单", "普通", "困难" };
    static readonly bool terminal = !Console.IsOutputRedirected && !Console.IsInputRedirected;

    static void Header(string title) {
        if (terminal) {
            Console.Clear();
            Console.ForegroundColor = ConsoleColor.Green;
        }
        Console.WriteLine("  战役选关  /  " + title);
        if (terminal) Console.ResetColor();
        Console.WriteLine("  " + new string('-', 46));
    }

    static string Ask(string prompt) {
        Console.Write("\n  " + prompt + " > ");
        string line = Console.ReadLine();
        return line == null ? "Q" : line.Trim().ToUpperInvariant();
    }

    static int Run(bool check) {
        string exe = Path.Combine(root, "TS-Chinese.exe");
        if (!File.Exists(exe)) throw new FileNotFoundException("找不到 TS-Chinese.exe");
        var maps = Patch.Read(Path.Combine(root, "TS-Chinese", "data")).Elements("mission")
            .Select(e => new {
                Id = (string)e.Attribute("name"),
                Title = Regex.Replace(Encoding.GetEncoding(936).GetString(
                    Convert.FromBase64String(e.Value)), @"^(GDI|Nod) \d{2}：", "")
            }).ToArray();
        if (maps.Any(m => !Regex.IsMatch(m.Id, @"\A(?:FS)?(?:GDI|NOD)[0-9]{1,2}[A-D]?\z")) ||
            maps.Select(m => m.Id).Distinct().Count() != maps.Length)
            throw new InvalidDataException("任务目录异常");

        int side = -1;
        while (true) {
            string id = null;
            int number;
            if (side < 0) {
                Header("选择战役");
                for (int i = 0; i < campaigns.Length; ++i)
                    Console.WriteLine("  [{0}]  {1}", i + 1, campaigns[i]);
                Console.WriteLine("\n  也可直接输入任务编号，例如 GDI3B 或 FSNOD03。");
                string key = Ask("战役序号 / 任务编号 / Q 退出");
                if (key == "Q") return 0;
                if (Int32.TryParse(key, out number) && number >= 1 && number <= campaigns.Length) {
                    side = number - 1;
                    continue;
                }
                id = key;
            } else {
                Header(campaigns[side]);
                var list = maps.Where(m => m.Id.StartsWith(prefixes[side], StringComparison.Ordinal)).ToArray();
                for (int i = 0; i < list.Length; ++i)
                    Console.WriteLine("  {0,2}   {1,-9} {2}", i + 1, list[i].Id, list[i].Title);
                string key = Ask("列表序号 / 任务编号 / 0 返回 / Q 退出");
                if (key == "Q") return 0;
                if (key == "0") { side = -1; continue; }
                id = Int32.TryParse(key, out number) && number >= 1 && number <= list.Length
                    ? list[number - 1].Id : key;
            }
            var selected = maps.FirstOrDefault(m => m.Id == id);
            if (selected == null) {
                if (Ask("未找到任务，回车重选，Q 退出") == "Q") return 0;
                continue;
            }
            side = Array.FindIndex(prefixes, p => selected.Id.StartsWith(p, StringComparison.Ordinal));
            Header(campaigns[side]);
            Console.WriteLine("  {0}   {1}\n", selected.Id, selected.Title);
            Console.WriteLine("  [1] 简单    [2] 普通    [3] 困难");
            Console.WriteLine("\n  实验功能。中途开局不会还原之前的分支选择。");
            string difficulty;
            do {
                difficulty = Ask("难度（回车默认普通）/ 0 返回 / Q 退出");
                if (difficulty == "") difficulty = "2";
            } while (difficulty != "Q" && difficulty != "0" && difficulty != "1" &&
                     difficulty != "2" && difficulty != "3");
            if (difficulty == "Q") return 0;
            if (difficulty == "0") continue;
            int level = difficulty[0] - '1';
            string confirm = Ask(names[level] + " · " + selected.Id + "  回车开始 / 0 重选 / Q 退出");
            if (confirm == "Q") return 0;
            if (confirm != "") continue;
            string args = "--mission " + selected.Id + " --difficulty " + levels[level];
            Console.WriteLine("  TS-Chinese.exe " + args);
            var start = new ProcessStartInfo(exe, (check ? "--check " : "") + args) {
                WorkingDirectory = root, UseShellExecute = false
            };
            using (var child = Process.Start(start)) {
                child.WaitForExit();
                if (child.ExitCode != 0) {
                    if (check) return child.ExitCode;
                    if (Ask("启动失败，请检查游戏是否已退出。回车返回 / Q 退出") == "Q") return 1;
                }
            }
        }
    }

    static int Main(string[] args) {
        if (args.Length > 1 || (args.Length == 1 && args[0] != "--check")) return 1;
        try {
            if (Console.IsOutputRedirected)
                Console.SetOut(new StreamWriter(Console.OpenStandardOutput(), new UTF8Encoding(false)) {
                    AutoFlush = true
                });
            return Run(args.Length == 1);
        } catch (Exception e) {
            Console.Error.WriteLine(e.Message);
            if (terminal) Ask("按回车退出");
            return 1;
        }
    }
}
