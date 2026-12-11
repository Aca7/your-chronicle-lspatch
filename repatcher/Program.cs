using System;
using System.ComponentModel;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Security.Principal;
using System.Diagnostics;
using System.Text;
using System.Text.RegularExpressions;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly:AssemblyTitle("Your Chronicle 한국어패치기")]
[assembly:AssemblyVersion("0.2.4.0")]
[assembly:AssemblyFileVersion("0.2.4.0")]

namespace ChronicleRepatcher {
internal static class Program {
    [STAThread] internal static int Main(string[] args){
        AppDomain.CurrentDomain.AssemblyResolve+=(sender,e)=>{
            if(new AssemblyName(e.Name).Name!="AssetsTools.NET")return null;
            using(Stream s=Assembly.GetExecutingAssembly().GetManifestResourceStream("AssetsTools.NET.dll")){
                byte[] b=new byte[s.Length];int offset=0,n;while((n=s.Read(b,offset,b.Length-offset))>0)offset+=n;return Assembly.Load(b);
            }
        };
        return Run(args);
    }
    [MethodImpl(MethodImplOptions.NoInlining)] private static int Run(string[] args){
        string report=null;for(int i=0;i<args.Length-1;i++)if(args[i]=="--report")report=args[i+1];
        bool gui=args.Length>0&&(args[0]=="--gui"||args[0]=="--gui-apply");
        bool cli=args.Length>0&&args[0].StartsWith("--")&&!gui;
        try {
            if(args.Length>0&&args[0]=="--self-test"){SelfTest.Run();Save(report,"PASS: CSV, field matching, ambiguity and placeholder fixtures");return 0;}
            if(args.Length>0&&args[0]=="--stage"){
                if(args.Length<3)throw new ArgumentException("--stage <Data folder> <new output folder> [--report path]");
                var result=new Engine(PatchData.Load()).Stage(Path.GetFullPath(args[1]),Path.GetFullPath(args[2]));Save(report,result.Summary());return 0;
            }
            if(args.Length>0&&args[0]=="--apply"){
                if(args.Length<2)throw new ArgumentException("--apply <game folder>");
                var result=new Engine(PatchData.Load()).Apply(args[1],s=>{});Save(report,result.Summary());return 0;
            }
            Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
            var form=new MainForm(args.Length>1&&gui?args[1]:LocateGame());
            if(args.Length>1&&args[0]=="--gui-apply")form.Shown+=(s,e)=>form.BeginApply();
            Application.Run(form);return 0;
        }catch(Exception e){Save(report,"ERROR: "+(cli?e.ToString():e.Message));if(!cli)MessageBox.Show(e.Message,"한국어패치기",MessageBoxButtons.OK,MessageBoxIcon.Error);return 1;}
    }
    private static void Save(string path,string value){if(path!=null)File.WriteAllText(path,value,new UTF8Encoding(true));Console.WriteLine(value);}
    internal static bool Administrator(){return new WindowsPrincipal(WindowsIdentity.GetCurrent()).IsInRole(WindowsBuiltInRole.Administrator);}
    private static bool IsGame(string p){return !String.IsNullOrEmpty(p)&&File.Exists(Path.Combine(p,"YourChronicle.exe"));}
    internal static string LocateGame(){
        string here=Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);if(IsGame(here))return here;
        if(IsGame(Environment.CurrentDirectory))return Environment.CurrentDirectory;
        string steam=Registry.GetValue(@"HKEY_CURRENT_USER\Software\Valve\Steam","SteamPath",null) as string;
        if(steam!=null){
            string p=Path.Combine(steam,"steamapps","common","YourChronicle");if(IsGame(p))return p;
            string libraries=Path.Combine(steam,"steamapps","libraryfolders.vdf");
            if(File.Exists(libraries))foreach(Match m in Regex.Matches(File.ReadAllText(libraries),"\"path\"\\s+\"([^\"]+)\"")){
                p=Path.Combine(m.Groups[1].Value.Replace("\\\\","\\"),"steamapps","common","YourChronicle");if(IsGame(p))return p;
            }
        }
        return "";
    }
}
internal sealed class MainForm:Form {
    private readonly TextBox path=new TextBox(),details=new TextBox();
    private readonly Button apply=new Button(),browse=new Button();
    private readonly Label state=new Label();
    private readonly ProgressBar progress=new ProgressBar();
    internal MainForm(string game){
        using(Stream icon=Assembly.GetExecutingAssembly().GetManifestResourceStream("YourChronicle.ico"))Icon=new Icon(icon);
        Text="Your Chronicle 한국어패치기";AutoScaleMode=AutoScaleMode.Dpi;Font=new Font("맑은 고딕",9F);ClientSize=new Size(570,330);FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;StartPosition=FormStartPosition.CenterScreen;BackColor=Color.White;
        var title=new Label{Text="한국어패치기",Font=new Font("맑은 고딕",17F,FontStyle.Bold),Location=new Point(22,18),Size=new Size(440,36)};
        var subtitle=new Label{Text="일본어 원문 · 도움말 용어 기준 번역 · Windows 전용",Location=new Point(24,60),Size=new Size(530,25)};
        path.SetBounds(24,94,425,27);path.Text=game;
        browse.Text="폴더 변경";browse.SetBounds(458,92,87,30);browse.Click+=(s,e)=>{using(var picker=new FolderBrowserDialog()){picker.Description="YourChronicle.exe가 있는 게임 폴더를 선택하세요.";picker.SelectedPath=path.Text;if(picker.ShowDialog(this)==DialogResult.OK)path.Text=picker.SelectedPath;}};
        state.SetBounds(24,136,520,25);state.Text="게임을 종료한 뒤 한국어패치 적용을 눌러 주세요.";
        details.SetBounds(24,164,521,81);details.Multiline=true;details.ReadOnly=true;details.BorderStyle=BorderStyle.None;details.BackColor=Color.FromArgb(245,247,249);details.ScrollBars=ScrollBars.Vertical;
        details.Text="새 클라이언트에서 호환되는 번역과 UI만 복원합니다.\r\n새 문구와 확인할 수 없는 항목은 원문을 유지합니다.\r\n원본 번역: gilsek / Windows 호환·추가 번역: Aca7";
        progress.SetBounds(24,255,521,5);progress.Style=ProgressBarStyle.Marquee;progress.Visible=false;
        apply.Text="한국어패치 적용";apply.SetBounds(338,275,207,35);apply.Click+=ApplyClicked;
        var notice=new LinkLabel{Text="출처 · 라이선스",Location=new Point(24,284),AutoSize=true};notice.LinkClicked+=(s,e)=>ShowNotice();
        Controls.AddRange(new Control[]{title,subtitle,path,browse,state,details,progress,apply,notice});
    }
    private void ShowNotice(){
        var text=new StringBuilder();foreach(string name in new[]{"NOTICE.txt","Pretendard-OFL.txt"})using(Stream stream=Assembly.GetExecutingAssembly().GetManifestResourceStream(name))using(var r=new StreamReader(stream))text.AppendLine(r.ReadToEnd()).AppendLine();
        using(var dialog=new Form{Text="출처 및 라이선스",ClientSize=new Size(640,440),StartPosition=FormStartPosition.CenterParent}){
            dialog.Controls.Add(new TextBox{Multiline=true,ReadOnly=true,ScrollBars=ScrollBars.Vertical,Dock=DockStyle.Fill,Text=text.ToString().Replace("\r\n","\n").Replace("\n","\r\n"),Font=Font,SelectionStart=0});dialog.ShowDialog(this);
        }
    }
    internal void BeginApply(){ApplyClicked(this,EventArgs.Empty);}
    private void ApplyClicked(object sender,EventArgs e){
        if(!File.Exists(Path.Combine(path.Text,"YourChronicle.exe"))){MessageBox.Show(this,"게임 폴더를 먼저 선택해 주세요.");return;}
        if(Engine.GameRunning()){MessageBox.Show(this,"게임을 저장하고 완전히 종료해 주세요.");return;}
        if(!Program.Administrator()){
            try{Process.Start(new ProcessStartInfo(Assembly.GetExecutingAssembly().Location,"--gui-apply \""+path.Text.Replace("\"","")+"\""){UseShellExecute=true,Verb="runas"});Close();}
            catch(Win32Exception){state.Text="관리자 권한 요청이 취소되었습니다.";}return;
        }
        apply.Enabled=false;browse.Enabled=false;path.Enabled=false;progress.Visible=true;ControlBox=false;state.Text="검사 및 복원 중...";
        string target=path.Text;var worker=new BackgroundWorker();
        worker.DoWork+=(s,args)=>{args.Result=new Engine(PatchData.Load()).Apply(target,message=>BeginInvoke((Action)(()=>state.Text=message)));};
        worker.RunWorkerCompleted+=(s,args)=>{apply.Enabled=true;browse.Enabled=true;path.Enabled=true;progress.Visible=false;ControlBox=true;
            if(args.Error!=null){state.Text="적용하지 못했습니다.";details.Text=args.Error.Message;}
            else{var result=(PatchResult)args.Result;state.Text=result.Files==0?(result.Skipped>0?"변경 없음. 건너뛴 항목을 확인해 주세요.":"이미 적용된 상태입니다."):(result.Skipped>0?"호환되는 항목 적용 완료. 일부 문구는 원문을 유지했습니다.":"적용 완료. 게임을 실행하셔도 됩니다.");details.Text=result.Summary();}
            worker.Dispose();};
        worker.RunWorkerAsync();
    }
}
}
