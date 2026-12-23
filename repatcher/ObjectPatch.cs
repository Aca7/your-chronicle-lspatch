using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Text;
using AssetsTools.NET;
using AssetsTools.NET.Extra;

namespace ChronicleRepatcher {
internal sealed class UiRule {
    internal long Id;
    internal string GameObject,KoHash;
    internal HashSet<string> Sources=new HashSet<string>();
}
internal sealed class UiCatalog {
    internal Dictionary<string,List<UiRule>> Files=new Dictionary<string,List<UiRule>>();
    internal static UiCatalog Load(){
        var result=new UiCatalog();
        using(Stream stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("ui-sources.gz"))
        using(var gzip=new GZipStream(stream,CompressionMode.Decompress))
        using(var r=new BinaryReader(gzip)){
            if(PatchData.ReadString(r)!="YC-UI-1")throw new InvalidDataException("UI 매칭 데이터 오류");
            int count=r.ReadInt32();
            for(int i=0;i<count;i++){
                string file=PatchData.ReadString(r);var rule=new UiRule{Id=r.ReadInt64(),GameObject=PatchData.ReadString(r),KoHash=PatchData.ReadString(r)};
                int sources=r.ReadInt32();for(int j=0;j<sources;j++)rule.Sources.Add(PatchData.ReadString(r));
                List<UiRule> rules;if(!result.Files.TryGetValue(file,out rules)){rules=new List<UiRule>();result.Files.Add(file,rules);}rules.Add(rule);
            }
        }
        return result;
    }
}
internal sealed class ScriptResolver {
    private readonly AssetsManager manager;
    private readonly string folder;
    private readonly Dictionary<string,AssetsFile> files=new Dictionary<string,AssetsFile>(StringComparer.OrdinalIgnoreCase);
    internal ScriptResolver(AssetsManager manager,string folder){this.manager=manager;this.folder=folder;}
    internal bool Matches(AssetsFile owner,AssetFileInfo component,byte[] raw,string expectedClass){
        if(raw.Length<28||component.GetTypeId(owner)!=114)return false;
        int fileId=BitConverter.ToInt32(raw,16);long pathId=BitConverter.ToInt64(raw,20);
        AssetsFile scripts=owner;
        if(fileId!=0){
            if(fileId<1||fileId>owner.Metadata.Externals.Count)return false;
            string name=owner.Metadata.Externals[fileId-1].PathName.Replace('\\','/');
            // Resolve only sibling asset files, never arbitrary external paths.
            if(name!=Path.GetFileName(name))return false;
            if(!files.TryGetValue(name,out scripts)){
                string path=Path.Combine(folder,name);if(!File.Exists(path))return false;
                scripts=manager.LoadAssetsFile(path,false).file;files.Add(name,scripts);
            }
        }
        AssetFileInfo script=scripts.GetAssetInfo(pathId);
        if(script==null||script.GetTypeId(scripts)!=115)return false;
        byte[] bytes=Engine.Raw(scripts,script);int at;
        try {
            string name=Engine.UnityString(bytes,0,out at);
            if(at+20>bytes.Length)return false;
            byte[] properties=bytes.Skip(at+4).Take(16).ToArray();at+=20;
            string className=Engine.UnityString(bytes,at,out at);
            string space=Engine.UnityString(bytes,at,out at);
            string assembly=Engine.UnityString(bytes,at,out at);
            if(assembly.EndsWith(".dll",StringComparison.OrdinalIgnoreCase))assembly=assembly.Substring(0,assembly.Length-4);
            return name==expectedClass&&className==expectedClass&&space=="TMPro"&&assembly=="Unity.TextMeshPro"&&properties.SequenceEqual(owner.Metadata.TypeTreeTypes[component.TypeIdOrIndex].TypeHash.data??new byte[0]);
        }catch(InvalidDataException){return false;}catch(DecoderFallbackException){return false;}
    }
}
internal sealed partial class Engine {
    private void PatchReviewedUi(AssetsFile file,string asset,ScriptResolver scripts,Dictionary<long,byte[]> changes,PatchResult result){
        List<List<string>> rows;
        using(Stream stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("static-review.csv"))
        using(var reader=new StreamReader(stream,Encoding.UTF8,true))rows=Csv.Read(reader.ReadToEnd());
        if(rows.Count==0||!rows[0].Take(4).SequenceEqual(new[]{"asset","object","before","after"}))throw new InvalidDataException("정적 문구 검토 형식 오류");
        var rules=new Dictionary<string,string>();
        foreach(var row in rows.Skip(1)){
            if(row.Count<4)throw new InvalidDataException("정적 문구 검토 열 누락");
            if(row[0]!=asset)continue;
            string key=row[1]+"\0"+row[2];
            if(rules.ContainsKey(key))throw new InvalidDataException("중복 정적 문구 검토");
            if(row[3].Any(c=>c>='가'&&c<='힣'&&!data.Hangul.Contains(c)))throw new InvalidDataException("정적 문구 한글 글리프 누락");
            rules.Add(key,row[3]);
        }
        if(rules.Count==0)return;
        foreach(var info in file.GetAssetsOfType(114)){
            byte[] raw=changes.ContainsKey(info.PathId)?changes[info.PathId]:Raw(file,info);
            if(!scripts.Matches(file,info,raw,"TextMeshProUGUI"))continue;
            string go=GameObjectName(file,raw);
            if(!rules.Keys.Any(k=>k.StartsWith(go+"\0",StringComparison.Ordinal)))continue;
            int start,end;string current;
            try{current=UiText(raw,out start,out end);}
            catch(InvalidDataException){result.Skip("검토 UI 필드 구조 변경: "+asset+" #"+info.PathId);continue;}
            catch(DecoderFallbackException){result.Skip("검토 UI 인코딩 변경: "+asset+" #"+info.PathId);continue;}
            if(LanguageRules.IsUiControlSymbol(current))continue;
            string replacement;
            if(rules.TryGetValue(go+"\0"+current,out replacement)&&current!=replacement){
                changes[info.PathId]=ReplaceScript(raw,start,end,replacement);result.UiChanged++;
            }
        }
    }
    private static bool NewBadge(string asset,UiRule rule){return (asset=="level1"||asset=="sharedassets1.assets")&&rule.GameObject=="[Text (TMP)]new"&&rule.KoHash==Hash(Encoding.UTF8.GetBytes("신규"));}
    private static string DesiredUiText(string asset,UiRule rule,string ko){return LanguageRules.NormalizeReviewedUi(asset,rule.GameObject,NewBadge(asset,rule)?"New":LanguageRules.NormalizeUi(ko));}
    private static bool SameExternals(AssetsFile a,AssetsFile b){return a.Metadata.Externals.Select(x=>x.PathName+"\0"+x.Guid+"\0"+x.Type).SequenceEqual(b.Metadata.Externals.Select(x=>x.PathName+"\0"+x.Guid+"\0"+x.Type));}
    private static bool CompatibleType(AssetsFile a,AssetFileInfo x,AssetsFile b,AssetFileInfo y){
        if(x==null||y==null||x.GetTypeId(a)!=y.GetTypeId(b))return false;
        if(a.Header.Version<16||b.Header.Version<16)return false;
        TypeTreeType at=a.Metadata.TypeTreeTypes[x.TypeIdOrIndex],bt=b.Metadata.TypeTreeTypes[y.TypeIdOrIndex];
        return (at.TypeHash.data??new byte[0]).SequenceEqual(bt.TypeHash.data??new byte[0]);
    }
    private static string ObjectName(AssetsFile f,AssetFileInfo info){int end;return UnityString(Raw(f,info),info.GetTypeId(f)==114?28:0,out end);}
    private static string GameObjectName(AssetsFile f,byte[] component){
        if(component.Length<12)return null;
        if(BitConverter.ToInt32(component,0)!=0)return null;
        AssetFileInfo go=f.GetAssetInfo(BitConverter.ToInt64(component,4));
        if(go==null||go.GetTypeId(f)!=1)return null;
        byte[] raw=Raw(f,go);if(raw.Length<8)return null;int count=BitConverter.ToInt32(raw,0);
        if(count<0||count>(raw.Length-8)/12)return null;
        int end;return UnityString(raw,8+count*12,out end);
    }
    private static int ReadUiInt(byte[] raw,ref int at){
        if(at<0||at>raw.Length-4)throw new InvalidDataException("UI 필드 범위 오류");
        int value=BitConverter.ToInt32(raw,at);at+=4;return value;
    }
    private static void ReadUiBool(byte[] raw,ref int at){int value=ReadUiInt(raw,ref at);if(value!=0&&value!=1)throw new InvalidDataException("UI bool 형식 변경");}
    private static string UiText(byte[] raw,out int start,out int end){
        // Parse the inherited Unity UI fields, including variable name/event data.
        // TMP's suffix is opaque: added fields and current references are preserved.
        int at;UnityString(raw,28,out at);at+=12+16;ReadUiBool(raw,ref at);
        at+=16;ReadUiBool(raw,ref at);int calls=ReadUiInt(raw,ref at);
        if(calls<0||calls>1024)throw new InvalidDataException("UI 이벤트 형식 변경");
        for(int i=0;i<calls;i++){
            at+=12;UnityString(raw,at,out at);UnityString(raw,at,out at);
            int mode=ReadUiInt(raw,ref at);if(mode<0||mode>6)throw new InvalidDataException("UI 이벤트 모드 변경");
            at+=12;UnityString(raw,at,out at);at+=8;UnityString(raw,at,out at);
            ReadUiBool(raw,ref at);int state=ReadUiInt(raw,ref at);if(state<0||state>2)throw new InvalidDataException("UI 이벤트 상태 변경");
        }
        start=at;string text=UnityString(raw,at,out end);
        at=end;ReadUiBool(raw,ref at);
        if(at>raw.Length-24)throw new InvalidDataException("TMP 폰트 참조 누락");
        return text;
    }
    private void CheckFont(string inputData){
        var manager=new AssetsManager();
        try{
            AssetProfile profile=data.Profiles.Single(p=>p.Name=="sharedassets0.assets");
            AssetsFile donor=manager.LoadAssetsFile(new MemoryStream(profile.Bytes,false),"font-template",false,null).file;
            AssetsFile target=manager.LoadAssetsFile(Path.Combine(inputData,profile.Name),false).file;
            FontChanges(donor,target,new ScriptResolver(manager,inputData));
        }finally{manager.UnloadAll(true);}
    }
    private static Dictionary<long,byte[]> FontChanges(AssetsFile donor,AssetsFile target,ScriptResolver scripts){
        if(target.Header.Endianness)throw new InvalidDataException("지원하지 않는 폰트 바이트 순서입니다.");
        long[] ids={2,18,568};string[] oldNames={"NotoSansSC-Light SDF Material","NotoSansSC-Light SDF Atlas","NotoSansSC-Light SDF"};
        var mapped=new Dictionary<long,AssetFileInfo>();
        for(int i=0;i<ids.Length;i++){
            AssetFileInfo a=donor.GetAssetInfo(ids[i]);string desired=ObjectName(donor,a);
            var matches=target.GetAssetsOfType(a.GetTypeId(donor)).Where(x=>{string name=ObjectName(target,x);return name==oldNames[i]||name==desired;}).ToList();
            if(matches.Count!=1)throw new InvalidDataException("대상 폰트를 유일하게 찾을 수 없습니다: "+oldNames[i]);
            AssetFileInfo b=matches[0];
            if(!CompatibleType(donor,a,target,b))throw new InvalidDataException("한글 폰트 객체 구조 또는 참조가 변경됐습니다: "+ids[i]);
            mapped.Add(ids[i],b);
        }
        if(!scripts.Matches(target,mapped[568],Raw(target,mapped[568]),"TMP_FontAsset"))throw new InvalidDataException("폰트 스크립트의 클래스 또는 구조를 확인할 수 없습니다. 게임 파일 무결성을 검사해 주세요.");
        int aend,bend;byte[] am=Raw(donor,donor.GetAssetInfo(2)),bm=Raw(target,mapped[2]);UnityString(am,0,out aend);UnityString(bm,0,out bend);
        if(am.Length<aend+12||bm.Length<bend+12)throw new InvalidDataException("폰트 셰이더 참조가 없습니다.");
        AssetFileInfo shader=target.GetAssetInfo(BitConverter.ToInt64(bm,bend+4));if(BitConverter.ToInt32(bm,bend)!=0||shader==null||shader.GetTypeId(target)!=48)throw new InvalidDataException("폰트 셰이더를 확인할 수 없습니다.");
        mapped.Add(BitConverter.ToInt64(am,aend+4),shader);
        var replacements=ids.ToDictionary(id=>id,id=>Raw(donor,donor.GetAssetInfo(id)));
        using(Stream stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("font-pointers.csv"))
        using(var reader=new StreamReader(stream,Encoding.UTF8,true)){
            foreach(var row in Csv.Read(reader.ReadToEnd()).Skip(1)){
                long id=Int64.Parse(row[0]),reference=Int64.Parse(row[2]);int at=Int32.Parse(row[1]);byte[] bytes=replacements[id];
                if(Hash(Raw(donor,donor.GetAssetInfo(id)))!=row[3]||at<0||at>bytes.Length-12||BitConverter.ToInt32(bytes,at)!=0||BitConverter.ToInt64(bytes,at+4)!=reference||!mapped.ContainsKey(reference))throw new InvalidDataException("내장 폰트 참조 목록 오류");
                Buffer.BlockCopy(BitConverter.GetBytes(mapped[reference].PathId),0,bytes,at+4,8);
            }
        }
        Buffer.BlockCopy(Raw(target,mapped[568]),0,replacements[568],0,28);
        return replacements.ToDictionary(p=>mapped[p.Key].PathId,p=>p.Value);
    }
    private void PatchAsset(string input,string output,AssetProfile profile,UiCatalog ui,PatchResult result){
        var manager=new AssetsManager();var changes=new Dictionary<long,byte[]>();
        try{
            AssetsFile target=manager.LoadAssetsFile(input,false).file;
            var scripts=new ScriptResolver(manager,Path.GetDirectoryName(input));
            if(target.Header.Endianness)throw new InvalidDataException("지원하지 않는 바이트 순서: "+Path.GetFileName(input));
            if(profile!=null){
                AssetsFile donor=manager.LoadAssetsFile(new MemoryStream(profile.Bytes,false),"template-"+profile.Name,false,null).file;
                if(profile.Name=="sharedassets0.assets"){
                    foreach(var change in FontChanges(donor,target,scripts)){
                        byte[] current=Raw(target,target.GetAssetInfo(change.Key));
                        if(!current.SequenceEqual(change.Value)){changes.Add(change.Key,change.Value);result.FontChanged++;}
                    }
                }
                PatchUi(donor,target,profile.Name,ui,scripts,changes,result);
            }
            PatchReviewedUi(target,Path.GetFileName(input),scripts,changes,result);
            PatchTables(target,changes,result);
            if(changes.Count>0){foreach(var change in changes)target.GetAssetInfo(change.Key).SetNewData(change.Value);using(var writer=new AssetsFileWriter(output))target.Write(writer,0);result.Staged.Add(Path.GetFileName(input));}
        }finally{manager.UnloadAll(true);}
        if(File.Exists(output))VerifyWrittenResource(input,output,changes);
    }
    private static void PatchUi(AssetsFile donor,AssetsFile target,string name,UiCatalog catalog,ScriptResolver scripts,Dictionary<long,byte[]> changes,PatchResult result){
        List<UiRule> rules;if(!catalog.Files.TryGetValue(name,out rules))return;
        var byId=rules.ToDictionary(r=>r.Id);
        var sources=new Dictionary<string,List<UiRule>>();
        foreach(UiRule r in rules){
            AssetFileInfo info=donor.GetAssetInfo(r.Id);if(info==null)continue;int end;string old=UnityString(Raw(donor,info),88,out end);
            string desired=DesiredUiText(name,r,old);
            if(old!=desired&&Hash(Encoding.UTF8.GetBytes(old))==r.KoHash){r.Sources.Add(r.KoHash);r.Sources.Add(Hash(Encoding.UTF8.GetBytes(desired)));}
        }
        foreach(UiRule r in rules)foreach(string hash in r.Sources){List<UiRule> list;if(!sources.TryGetValue(hash,out list)){list=new List<UiRule>();sources.Add(hash,list);}list.Add(r);}
        foreach(AssetFileInfo info in target.GetAssetsOfType(114)){
            if(changes.ContainsKey(info.PathId))continue;
            byte[] current=Raw(target,info);int start,end;string text;
            if(!scripts.Matches(target,info,current,"TextMeshProUGUI"))continue;
            try{text=UiText(current,out start,out end);}catch(InvalidDataException){result.Skip("UI 필드 구조 변경: "+name+" #"+info.PathId);continue;}catch(DecoderFallbackException){result.Skip("UI 문자열 형식 변경: "+name+" #"+info.PathId);continue;}
            if(text.Length>4096)continue;
            if(LanguageRules.IsUiControlSymbol(text))continue;
            string hash=Hash(Encoding.UTF8.GetBytes(text));List<UiRule> candidates;
            if(!sources.TryGetValue(hash,out candidates)){
                UiRule known;if(byId.TryGetValue(info.PathId,out known)&&hash!=known.KoHash)result.Skip("UI 문구 변경·원문 유지: "+name+" #"+info.PathId);
                continue;
            }
            string go;try{go=GameObjectName(target,current);}catch(InvalidDataException){result.Skip("UI 객체 형식 변경: "+name+" #"+info.PathId);continue;}catch(DecoderFallbackException){result.Skip("UI 객체 이름 인코딩 변경: "+name+" #"+info.PathId);continue;}
            string replacement=null;bool ambiguous=false;
            foreach(UiRule rule in candidates){
                AssetFileInfo source=donor.GetAssetInfo(rule.Id);
                if(go!=rule.GameObject||source==null)continue;
                byte[] old=Raw(donor,source);
                int oldEnd;string ko=UnityString(old,88,out oldEnd);
                if(Hash(Encoding.UTF8.GetBytes(ko))!=rule.KoHash)continue;
                ko=DesiredUiText(name,rule,ko);
                if(replacement!=null&&replacement!=ko){ambiguous=true;break;}replacement=ko;
            }
            if(replacement==null||ambiguous){result.Skip("UI 매칭 불명확·원문 유지: "+name+" #"+info.PathId);continue;}
            if(text!=replacement){changes.Add(info.PathId,ReplaceScript(current,start,end,replacement));result.UiChanged++;}
        }
    }
}
}
