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
internal sealed partial class Engine {
    private static bool NewBadge(string asset,UiRule rule){return (asset=="level1"||asset=="sharedassets1.assets")&&rule.GameObject=="[Text (TMP)]new"&&rule.KoHash==Hash(Encoding.UTF8.GetBytes("신규"));}
    private static string DesiredUiText(string asset,UiRule rule,string ko){return NewBadge(asset,rule)?"New":LanguageRules.NormalizePlaces(ko);}
    private static bool SameExternals(AssetsFile a,AssetsFile b){return a.Metadata.Externals.Select(x=>x.PathName+"\0"+x.Guid+"\0"+x.Type).SequenceEqual(b.Metadata.Externals.Select(x=>x.PathName+"\0"+x.Guid+"\0"+x.Type));}
    private static bool CompatibleType(AssetsFile a,AssetFileInfo x,AssetsFile b,AssetFileInfo y){
        if(x==null||y==null||x.GetTypeId(a)!=y.GetTypeId(b))return false;
        if(a.Header.Version<16||b.Header.Version<16)return false;
        TypeTreeType at=a.Metadata.TypeTreeTypes[x.TypeIdOrIndex],bt=b.Metadata.TypeTreeTypes[y.TypeIdOrIndex];
        return (at.TypeHash.data??new byte[0]).SequenceEqual(bt.TypeHash.data??new byte[0])&&(at.ScriptIdHash.data??new byte[0]).SequenceEqual(bt.ScriptIdHash.data??new byte[0]);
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
    private static bool SameScript(AssetsFile a,byte[] ar,AssetsFile b,byte[] br){
        if(ar.Length<28||br.Length<28)return false;
        int af=BitConverter.ToInt32(ar,16),bf=BitConverter.ToInt32(br,16);
        if(BitConverter.ToInt64(ar,20)!=BitConverter.ToInt64(br,20))return false;
        if(af==0||bf==0)return af==bf;
        return af>0&&bf>0&&af<=a.Metadata.Externals.Count&&bf<=b.Metadata.Externals.Count&&a.Metadata.Externals[af-1].PathName==b.Metadata.Externals[bf-1].PathName;
    }
    private void CheckFont(string inputData){
        var manager=new AssetsManager();
        try{
            AssetProfile profile=data.Profiles.Single(p=>p.Name=="sharedassets0.assets");
            AssetsFile donor=manager.LoadAssetsFile(new MemoryStream(profile.Bytes,false),"font-template",false,null).file;
            AssetsFile target=manager.LoadAssetsFile(Path.Combine(inputData,profile.Name),false).file;
            ValidateFont(donor,target);
        }finally{manager.UnloadAll(true);}
    }
    private static void ValidateFont(AssetsFile donor,AssetsFile target){
        if(target.Header.Endianness||target.Metadata.Externals.Count<donor.Metadata.Externals.Count||!donor.Metadata.Externals.Select((x,i)=>x.PathName==target.Metadata.Externals[i].PathName&&x.Guid.Equals(target.Metadata.Externals[i].Guid)).All(x=>x))throw new InvalidDataException("폰트 참조 형식이 변경되어 한글 폰트를 안전하게 적용할 수 없습니다.");
        long[] ids={2,18,568};string[] oldNames={"NotoSansSC-Light SDF Material","NotoSansSC-Light SDF Atlas","NotoSansSC-Light SDF"};
        for(int i=0;i<ids.Length;i++){
            AssetFileInfo a=donor.GetAssetInfo(ids[i]),b=target.GetAssetInfo(ids[i]);
            if(!CompatibleType(donor,a,target,b))throw new InvalidDataException("한글 폰트 객체 구조 또는 참조가 변경됐습니다: "+ids[i]);
            string name=ObjectName(target,b);if(name!=oldNames[i]&&name!=ObjectName(donor,a))throw new InvalidDataException("대상 폰트 객체가 변경됐습니다: "+name);
        }
        if(!SameScript(donor,Raw(donor,donor.GetAssetInfo(568)),target,Raw(target,target.GetAssetInfo(568))))throw new InvalidDataException("폰트 스크립트 참조가 변경됐습니다.");
        int aend,bend;byte[] am=Raw(donor,donor.GetAssetInfo(2)),bm=Raw(target,target.GetAssetInfo(2));UnityString(am,0,out aend);UnityString(bm,0,out bend);
        if(am.Length<aend+12||bm.Length<bend+12||!am.Skip(aend).Take(12).SequenceEqual(bm.Skip(bend).Take(12)))throw new InvalidDataException("폰트 셰이더 참조가 변경됐습니다.");
        AssetFileInfo shader=target.GetAssetInfo(BitConverter.ToInt64(bm,bend+4));if(BitConverter.ToInt32(bm,bend)!=0||shader==null||shader.GetTypeId(target)!=48)throw new InvalidDataException("폰트 셰이더를 확인할 수 없습니다.");
        foreach(AssetFileInfo info in donor.GetAssetsOfType(114)){
            if(!CompatibleType(donor,info,donor,donor.GetAssetInfo(568)))continue;
            string name=ObjectName(donor,info);if(info.PathId==568||!name.EndsWith("SDF",StringComparison.Ordinal)&&!name.Contains("SDF -"))continue;
            AssetFileInfo current=target.GetAssetInfo(info.PathId);
            if(!CompatibleType(donor,info,target,current)||ObjectName(target,current)!=name)throw new InvalidDataException("대체 폰트 참조가 변경됐습니다: "+name);
        }
    }
    private void PatchAsset(string input,string output,AssetProfile profile,UiCatalog ui,PatchResult result){
        var manager=new AssetsManager();var changes=new Dictionary<long,byte[]>();
        try{
            AssetsFile target=manager.LoadAssetsFile(input,false).file;
            if(target.Header.Endianness)throw new InvalidDataException("지원하지 않는 바이트 순서: "+Path.GetFileName(input));
            if(profile!=null){
                AssetsFile donor=manager.LoadAssetsFile(new MemoryStream(profile.Bytes,false),"template-"+profile.Name,false,null).file;
                if(profile.Name=="sharedassets0.assets"){
                    ValidateFont(donor,target);
                    foreach(long id in new long[]{2,18,568}){
                        byte[] expected=Raw(donor,donor.GetAssetInfo(id)),current=Raw(target,target.GetAssetInfo(id));
                        if(id==568)Buffer.BlockCopy(current,0,expected,0,28);
                        if(!current.SequenceEqual(expected)){changes.Add(id,expected);result.FontChanged++;}
                    }
                }
                PatchUi(donor,target,profile.Name,ui,changes,result);
            }
            PatchTables(target,changes,result);
            if(changes.Count>0){foreach(var change in changes)target.GetAssetInfo(change.Key).SetNewData(change.Value);using(var writer=new AssetsFileWriter(output))target.Write(writer,0);result.Staged.Add(Path.GetFileName(input));}
        }finally{manager.UnloadAll(true);}
        if(File.Exists(output))VerifyWrittenResource(input,output,changes);
    }
    private static void PatchUi(AssetsFile donor,AssetsFile target,string name,UiCatalog catalog,Dictionary<long,byte[]> changes,PatchResult result){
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
            byte[] current=Raw(target,info);int end;string text;
            try{text=UnityString(current,88,out end);}catch(InvalidDataException){continue;}catch(DecoderFallbackException){continue;}
            if(text.Length>4096)continue;
            string hash=Hash(Encoding.UTF8.GetBytes(text));List<UiRule> candidates;
            if(!sources.TryGetValue(hash,out candidates)){
                UiRule known;if(byId.TryGetValue(info.PathId,out known)&&hash!=known.KoHash)result.Skip("UI 문구 변경·원문 유지: "+name+" #"+info.PathId);
                continue;
            }
            string go;try{go=GameObjectName(target,current);}catch(InvalidDataException){result.Skip("UI 객체 형식 변경: "+name+" #"+info.PathId);continue;}catch(DecoderFallbackException){result.Skip("UI 객체 이름 인코딩 변경: "+name+" #"+info.PathId);continue;}
            string replacement=null;bool ambiguous=false;
            foreach(UiRule rule in candidates){
                AssetFileInfo source=donor.GetAssetInfo(rule.Id);
                if(go!=rule.GameObject||!CompatibleType(donor,source,target,info))continue;
                byte[] old=Raw(donor,source);if(!SameScript(donor,old,target,current))continue;
                int oldEnd;string ko=UnityString(old,88,out oldEnd);
                if(Hash(Encoding.UTF8.GetBytes(ko))!=rule.KoHash)continue;
                ko=DesiredUiText(name,rule,ko);
                if(replacement!=null&&replacement!=ko){ambiguous=true;break;}replacement=ko;
            }
            if(replacement==null||ambiguous){result.Skip("UI 매칭 불명확·원문 유지: "+name+" #"+info.PathId);continue;}
            if(text!=replacement){changes.Add(info.PathId,ReplaceScript(current,88,end,replacement));result.UiChanged++;}
        }
    }
}
}
