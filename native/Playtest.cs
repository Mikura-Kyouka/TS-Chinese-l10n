using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Drawing;
using System.Windows.Forms;
using System.Reflection;
using System.Linq;
using System.Threading.Tasks;

class Playtest : Form {
    static readonly string root = AppDomain.CurrentDomain.BaseDirectory;
    static readonly string game = Path.Combine(root, "game");
    static readonly string python = Path.Combine(root, @"data\python\python.exe");
    static readonly string versionFile = Path.Combine(root, "data", "version.txt");
    static readonly string version = File.Exists(versionFile) ? File.ReadAllText(versionFile).Trim() : "01";
    bool preparing;
    static readonly string[] required = "Game.exe ddraw.dll ts_l10n.dll Language.dll expand99.mix ecache98.mix ecache99.mix MISSION.INI MISSION1.INI BATTLE.INI BATTLEFS.INI TUTORIAL.INI".Split(' ');
    static string[] Read(string lang) {
        using (var input = new StreamReader(Assembly.GetExecutingAssembly().GetManifestResourceStream(lang), Encoding.UTF8))
            return input.ReadToEnd().Replace("\r", "").Split(new[]{"\n## "}, StringSplitOptions.None)
                .Select(x => x.Trim().TrimStart('#',' ').Replace("\n","\r\n")).ToArray();
    }
    readonly string[][] guides = { Read("zh"), Read("en") };
    readonly string[][] choices = {new[]{"未测试","正常","有问题","不确定"},new[]{"Untested","OK","Issue","Unsure"}};
    readonly ListBox list = new ListBox();
    readonly TextBox body = new TextBox(), notes = new TextBox();
    readonly ComboBox status = new ComboBox();
    readonly Button play = new Button(), export = new Button(), shots = new Button(), language = new Button();
    readonly Label heading = new Label(), hint = new Label();
    readonly string[] remarks = new string[8];
    readonly int[] results = new int[8];
    int idx, lang;
    bool updating, dirty;
    Process running;
    string L(string zh,string en) {return lang == 0 ? zh : en;}
    void Set(Control c,int x,int y,int w,int h) {c.SetBounds(x,y,w,h); Controls.Add(c);}
    public Playtest() {
        Text = "TS  /  中文试玩   ·   " + version;
        Font = new Font("Microsoft YaHei UI",10);
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = new Size(890,586);
        BackColor = Color.FromArgb(242,245,242);
        Set(heading,22,12,620,44);
        heading.Font = new Font(Font.FontFamily,15,FontStyle.Bold);
        heading.ForeColor = Color.FromArgb(20,64,54);
        Set(language,744,16,120,32);
        Set(list,22,72,250,411);
        list.IntegralHeight=false;
        list.DrawMode=DrawMode.OwnerDrawFixed;
        list.ItemHeight=48;
        list.DrawItem += (s,e) => {
            if(e.Index < 0) return;
            bool on = (e.State & DrawItemState.Selected) != 0;
            e.Graphics.FillRectangle(on ? Brushes.DarkSlateGray : Brushes.White,e.Bounds);
            var rect = e.Bounds;
            rect.Inflate(-9,0);
            TextRenderer.DrawText(e.Graphics,list.Items[e.Index].ToString(),Font,rect,on?Color.White:Color.Black,
                TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis | TextFormatFlags.SingleLine);
        };
        Set(body,292,72,572,228);
        body.Multiline=true; body.ReadOnly=true; body.ScrollBars=ScrollBars.Vertical; body.BackColor=Color.White;
        Set(hint,292,310,400,36);
        Set(status,704,314,160,32); status.DropDownStyle=ComboBoxStyle.DropDownList;
        Set(notes,292,351,572,132);
        notes.Multiline=true; notes.ScrollBars=ScrollBars.Vertical;
        Set(play,22,504,250,54);
        Set(shots,292,504,272,54);
        Set(export,580,504,284,54);
        play.FlatStyle=FlatStyle.Flat; play.BackColor=Color.FromArgb(13,94,73); play.ForeColor=Color.White;
        foreach(Control c in new Control[]{body,hint,notes,export,language,status,shots}) c.Anchor=AnchorStyles.Top|AnchorStyles.Left;
        language.Anchor=AnchorStyles.Top|AnchorStyles.Right;
        body.Anchor=AnchorStyles.Top|AnchorStyles.Left|AnchorStyles.Right;
        notes.Anchor=AnchorStyles.Top|AnchorStyles.Bottom|AnchorStyles.Left|AnchorStyles.Right;
        status.Anchor=AnchorStyles.Top|AnchorStyles.Right;
        list.Anchor=AnchorStyles.Top|AnchorStyles.Bottom|AnchorStyles.Left;
        play.Anchor=shots.Anchor=AnchorStyles.Bottom|AnchorStyles.Left;
        export.Anchor=AnchorStyles.Bottom|AnchorStyles.Left|AnchorStyles.Right;
        MinimumSize=Size;
        list.SelectedIndexChanged += delegate { if(!updating && list.SelectedIndex>=0) {idx=list.SelectedIndex; Page();} };
        language.Click += delegate {lang=1-lang; Populate();};
        notes.TextChanged += delegate {if(!updating){remarks[idx]=notes.Text; dirty=true;}};
        status.SelectedIndexChanged += delegate {if(!updating){results[idx]=status.SelectedIndex; dirty=true;}};
        play.Click += async delegate {await Launch();};
        export.Click += delegate {Save();};
        shots.Click += delegate {
            try {var dir=Directory.CreateDirectory(Path.Combine(game,"Screenshots")); Process.Start("explorer.exe", "\"" + dir.FullName + "\"");}
            catch(Exception e){MessageBox.Show(e.Message);}
        };
        FormClosing += (s,e) => {
            if(preparing){e.Cancel=true;return;}
            if(!dirty) return;
            var answer=MessageBox.Show(L("关闭前导出反馈吗？","Export feedback before closing?"),Text,MessageBoxButtons.YesNoCancel);
            e.Cancel=answer==DialogResult.Cancel || (answer==DialogResult.Yes && !Save());
        };
        Populate();
    }
    void Populate() {
        updating=true;
        heading.Text=guides[lang][0].Split('\r')[0];
        language.Text=L("English","简体中文");
        play.Text=NeedsSetup()?L("选择英文版并开始","Select English game"):L("启动游戏","Launch game");
        shots.Enabled=Directory.Exists(game);
        export.Text=L("导出反馈 (.txt)","Export feedback (.txt)");
        shots.Text=L("打开截图文件夹","Open screenshots");
        hint.Text=L("备注   ·   场景、原文、建议或截图文件名","Notes   ·   Scene, text, suggestion or screenshot");
        list.Items.Clear(); list.Items.Add(L("开始前先看这里","Start here"));
        foreach(var section in guides[lang].Skip(1)) list.Items.Add(section.Split('\r')[0]);
        status.Items.Clear(); status.Items.AddRange(choices[lang]);
        list.SelectedIndex=idx;
        Page();
    }
    void Page(){
        updating=true;
        body.Text=guides[lang][idx];
        notes.Text=remarks[idx]??"";
        status.SelectedIndex=results[idx];
        status.Enabled=idx!=0;
        updating=false;
    }
    string Report(){
        var report=new StringBuilder("TS-ZH " + version + " / English 2.03\r\n");
        for(int i=0;i<remarks.Length;i++){
            if(i==0 && String.IsNullOrWhiteSpace(remarks[i]))continue;
            report.AppendLine(list.Items[i]+"  "+(i==0?"":choices[lang][results[i]]));
            report.AppendLine(remarks[i]).AppendLine();
        }
        return report.ToString();
    }
    bool Save(){
        using(var dialog=new SaveFileDialog()){
            dialog.Filter="TXT|*.txt"; dialog.FileName="TS-ZH-"+version+"-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+".txt";
            if(dialog.ShowDialog()!=DialogResult.OK)return false;
            try{File.WriteAllText(dialog.FileName,Report(),Encoding.UTF8); dirty=false; return true;}
            catch(Exception e){MessageBox.Show(e.Message);return false;}
        }
    }
    static string Missing(){return String.Join(", ",required.Where(f=>!File.Exists(Path.Combine(game,f))));}
    static bool NeedsSetup(){return !Directory.Exists(game) && File.Exists(python);}
    static string Prepare(string source) {
        var start=new ProcessStartInfo(python,"-B -X utf8 -m tools.install \"" + source + "\""){
            WorkingDirectory=Path.Combine(root,"data"), UseShellExecute=false,
            CreateNoWindow=true, RedirectStandardError=true, StandardErrorEncoding=Encoding.UTF8
        };
        using(var child=Process.Start(start)){
            string error=child.StandardError.ReadToEnd();
            child.WaitForExit();
            return child.ExitCode==0 ? null : error;
        }
    }
    async Task Launch(){
        try {
            if(running!=null && !running.HasExited)return;
            if(NeedsSetup()){
                using(var dialog=new OpenFileDialog()){
                    dialog.Title=L("选择 ModDB 上 EA 免费版 SUN 目录中的 Game.exe","Select Game.exe in the ModDB EA freeware SUN folder");
                    dialog.Filter="Game.exe|Game.exe";
                    if(dialog.ShowDialog()!=DialogResult.OK)return;
                    var source=Path.GetDirectoryName(dialog.FileName);
                    preparing=true;
                    play.Enabled=language.Enabled=false;
                    play.Text=L("正在生成中文副本…","Preparing game…");
                    string error;
                    try {error=await Task.Run(()=>Prepare(source));}
                    finally {preparing=false; play.Enabled=language.Enabled=true; Populate();}
                    if(error!=null){
                        MessageBox.Show(L("准备失败。请检查英文版文件、系统代码页 936 和可用空间。\n",
                                          "Check English files, Windows code page 936 and disk space.\n")+error);
                        return;
                    }
                }
            }
            string missing=Missing();
            if(missing.Length>0){MessageBox.Show(L("试玩目录缺少文件\n","Missing files\n")+missing);return;}
            running=Process.Start(new ProcessStartInfo(Path.Combine(game,"Game.exe")){WorkingDirectory=game,UseShellExecute=false});
            play.Enabled=false;
            running.Exited += delegate { if(IsHandleCreated) BeginInvoke(new Action(()=>{play.Enabled=true;})); };
            running.EnableRaisingEvents=true;
        } catch(Exception e){play.Enabled=true; MessageBox.Show(e.Message);}
    }
    [STAThread] static int Main(string[] args){
        Application.EnableVisualStyles();
        using(var app=new Playtest()){
            if(args.Contains("--check")){
                if((!NeedsSetup() && Missing().Length>0) || app.list.Items.Count!=8)return 1;
                app.list.SelectedIndex=3; app.notes.Text="简报"; app.status.SelectedIndex=2;
                app.lang=1; app.Populate(); app.list.SelectedIndex=1;
                if(!app.Report().Contains("简报") || !app.Report().Contains("Issue") || app.list.Items.Count!=8)return 2;
                app.dirty=false;
                return 0;
            }
            Application.Run(app);
        }
        return 0;
    }
}
