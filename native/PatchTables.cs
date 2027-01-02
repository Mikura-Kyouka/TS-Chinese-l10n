using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using System.Collections.Generic;
using System.Xml.Linq;

// Preserve the original bytes in untouched sections, including non-ASCII comments.
static partial class Patch {
    static readonly Encoding Raw = Encoding.GetEncoding(28591);

    static Dictionary<string,string> Labels(XElement plan, string tag, string attr) {
        return plan.Elements(tag).ToDictionary(e => (string)e.Attribute(attr), e => Raw.GetString(Bytes(e)));
    }

    static void Tables(XElement plan, string dest, byte[] basic, byte[] extra) {
        var titles = Labels(plan,"mission","name");
        var brief = Labels(plan,"brief","name");
        var campaigns = Labels(plan,"campaign","name");
        var prompts = Labels(plan,"prompt","id");
        for (int side = 0; side < 2; side++) {
            string ini = side == 0 ? Raw.GetString(basic,23580315,23821) : Raw.GetString(extra,704835,12577);
            var lines = ini.Split(new[]{"\r\n"},StringSplitOptions.None).ToList();
            string section = "";
            for (int i = 0; i < lines.Count; i++) {
                string line = lines[i];
                if (line.StartsWith("[") && line.EndsWith("]"))
                    section = line.Substring(1,line.Length-2).ToUpperInvariant();
                if (line.StartsWith("Name=") && section.EndsWith(".MAP")) {
                    lines[i] = "Name=" + titles[section.Substring(0,section.Length-4)];
                    titles.Remove(section.Substring(0,section.Length-4));
                }
                if (line.StartsWith("1=") && brief.ContainsKey(section)) {
                    int j = i+1;
                    while (j < lines.Count && lines[j].StartsWith((j-i+1)+"=")) j++;
                    lines.RemoveRange(i+1,j-i-1);
                    lines[i] = brief[section];
                    brief.Remove(section);
                }
            }
            File.WriteAllBytes(Path.Combine(dest,side == 0 ? "MISSION.INI" : "MISSION1.INI"),
                               Raw.GetBytes(String.Join("\r\n",lines)));
            string battles = side == 0 ? Raw.GetString(basic,23579335,668) : Raw.GetString(extra,704260,260);
            var rows = battles.TrimEnd().Split(new[]{"\r\n"},StringSplitOptions.None);
            for (int i = 0; i < rows.Length; i++) {
                if (rows[i].StartsWith("[")) section = rows[i].Trim('[',']');
                if (rows[i].StartsWith("Description=")) {
                    rows[i] = "Description=" + campaigns[section];
                    campaigns.Remove(section);
                }
            }
            File.WriteAllBytes(Path.Combine(dest,side == 0 ? "BATTLE.INI" : "BATTLEFS.INI"),
                               Raw.GetBytes(String.Join("\r\n",rows)+"\r\n"));
        }
        var table = Raw.GetString(extra,730491,22762).Split(new[]{"\r\n"},StringSplitOptions.None);
        for (int i = 0; i < table.Length; i++) {
            string key = table[i].Split('=')[0];
            if (!prompts.ContainsKey(key)) continue;
            table[i] = key+"="+prompts[key];
            prompts.Remove(key);
        }
        if (titles.Count+brief.Count+campaigns.Count+prompts.Count != 0)
            throw new InvalidDataException("Unmatched campaign entries");
        File.WriteAllBytes(Path.Combine(dest,"TUTORIAL.INI"),Raw.GetBytes(String.Join("\r\n",table)));
    }

    static void Units(string data, List<string> ids, Dictionary<string,string> names) {
        var categories = new[]{"INFANTRYTYPES","VEHICLETYPES","AIRCRAFTTYPES","BUILDINGTYPES","SUPERWEAPONTYPES"};
        string section = "";
        foreach (var raw in data.Split('\n')) {
            string line = raw.Split(';')[0].Trim();
            if (line.StartsWith("[") && line.EndsWith("]")) {
                section = line.Substring(1,line.Length-2).ToUpperInvariant();
                continue;
            }
            int pos = line.IndexOf('=');
            if (pos < 0) continue;
            string key = line.Substring(0,pos).Trim().ToUpperInvariant();
            string value = line.Substring(pos+1).Trim();
            if (ids != null && categories.Contains(section)) {
                string id = value.ToUpperInvariant();
                if (!ids.Contains(id)) ids.Add(id);
            }
            if (key == "NAME") names[section] = value;
        }
    }

    static string NameRows(string map, List<string> ids, Dictionary<string,string> active, ref int total) {
        var byName = new SortedDictionary<string,string>(StringComparer.Ordinal);
        foreach (string id in ids) {
            string name;
            if (active.TryGetValue(id,out name) && name.Length > 0 && !byName.ContainsKey(name))
                byName.Add(name,id);
        }
        var rows = new StringBuilder();
        foreach (var item in byName) {
            rows.Append(map).Append('\t').Append(item.Key).Append("\tUNIT/").Append(item.Value).Append('\n');
            total++;
        }
        return rows.ToString();
    }

    static void Names(XElement plan, string root, string dest, byte[] basic, byte[] extra) {
        var ids = new List<string>();
        var defaults = new Dictionary<string,string>();
        Units(Raw.GetString(basic,22483288,239098),ids,defaults);
        int index = 0, total = 0;
        var maps = new List<string>();
        foreach (string file in new[]{"MAPS01.MIX","MAPS02.MIX"}) {
            var chunks = Raw.GetString(File.ReadAllBytes(Path.Combine(root,file)))
                .Split(new[]{"[Digest]\r\n"},StringSplitOptions.None);
            foreach (string chunk in chunks.Take(chunks.Length-1)) {
                var start = Regex.Match(chunk, @"\[[a-zA-Z0-9_]+\]\r\n");
                if (!start.Success) throw new InvalidDataException("Map boundary");
                maps.Add(chunk.Substring(start.Index));
            }
        }
        if (maps.Count != 39) throw new InvalidDataException("Campaign map count");
        var result = new SortedDictionary<string,string>(StringComparer.Ordinal);
        foreach (var entry in plan.Elements("mission")) {
            string map = (string)entry.Attribute("name");
            if (index == 39) Units(Raw.GetString(extra,648612,34803),ids,defaults);
            if (index == 0 || index == 39) {
                string rules = index == 0 ? "SKIRMISH" : "FS_SKIRMISH";
                result.Add(rules,NameRows(rules,ids,defaults,ref total));
            }
            var active = new Dictionary<string,string>(defaults);
            Units(index < 39 ? maps[index] : Raw.GetString(File.ReadAllBytes(Path.Combine(root,map+".MAP"))),
                  null, active);
            result.Add(map,NameRows(map,ids,active,ref total));
            index++;
        }
        if (total != 13794 || index != 57) throw new InvalidDataException("Sidebar routes: "+total);
        File.WriteAllBytes(Path.Combine(dest,"ts-names.tsv"),Raw.GetBytes(String.Concat(result.Values)));
    }
}
