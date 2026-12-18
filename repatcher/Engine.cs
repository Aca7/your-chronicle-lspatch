using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using AssetsTools.NET;
using AssetsTools.NET.Extra;

namespace ChronicleRepatcher {
internal sealed class FieldIndex {
    private readonly Dictionary<string,string>[] maps={new Dictionary<string,string>(),new Dictionary<string,string>(),new Dictionary<string,string>(),new Dictionary<string,string>()};
    private readonly Dictionary<string,string> contexts=new Dictionary<string,string>();
    private readonly Dictionary<string,string> pairs=new Dictionary<string,string>();
    internal const string RowPrefix="\u001eROW\u001f";
    internal static string Compact(string s){return Regex.Replace(s,@"\s+","");}
    internal static string Typography(string s){s=s.ToLowerInvariant().Replace('’','\'');s=Regex.Replace(s,@"\b(\w+)'s\b","$1");return Regex.Replace(s,@"[^\w{}]+"," ").Trim();}
    internal FieldIndex(List<Translation> entries){foreach(Translation t in entries){if(t.En.StartsWith(RowPrefix,StringComparison.Ordinal)){Put(contexts,t.Id+"\0"+t.En,t.Ko);continue;}if(t.Ja.Length>0)Put(pairs,t.Id+"\0"+Compact(t.Ja)+"\0"+Compact(t.En),t.Ko);Add(0,t.Id,t.En,t.Ko);Add(1,t.Id,t.Ja,t.Ko);Add(2,t.Id,t.En,t.Ko);Add(3,t.Id,t.Ja,t.Ko);}}
    private static void Put(Dictionary<string,string> map,string key,string ko){string old;if(map.TryGetValue(key,out old)){if(old!=ko)map[key]=null;}else map.Add(key,ko);}
    private void Add(int map,string id,string text,string ko){
        if(text.Length==0)return;string key=id+"\0"+(map<2?Compact(text):Typography(text));string old;
        if(maps[map].TryGetValue(key,out old)){if(old!=ko)maps[map][key]=null;}else maps[map].Add(key,ko);
    }
    internal string Match(string id,string en,string ja){
        if(en.StartsWith(RowPrefix,StringComparison.Ordinal)){string ko;return contexts.TryGetValue(id+"\0"+en,out ko)?ko:null;}
        // Japanese is authoritative. An unchanged English cell cannot authorize
        // an old translation when the Japanese source has changed.
        if(ja.Length>0){
            string value;
            if(pairs.TryGetValue(id+"\0"+Compact(ja)+"\0"+Compact(en),out value)&&value!=null)return value;
            return maps[1].TryGetValue(id+"\0"+Compact(ja),out value)?value:null;
        }
        for(int i=0;i<4;i+=2){string text=en;if(text.Length==0)continue;
            string value;if(maps[i].TryGetValue(id+"\0"+(i<2?Compact(text):Typography(text)),out value)&&value!=null)return value;
        }return null;
    }
}
internal sealed class Group {internal string Name;internal int En=-1,Ja=-1,Zh=-1;}
internal sealed class PatchResult {
    internal int Tables,Matched,Changed,Original,Files,UiChanged,FontChanged,Skipped;
    internal List<string> Notes=new List<string>();
    internal List<string> Staged=new List<string>();
    internal Dictionary<string,string> Inputs=new Dictionary<string,string>();
    internal void Skip(string note){Skipped++;if(Notes.Count<8&&!Notes.Contains(note))Notes.Add(note);}
    internal void AddTable(PatchResult r){Tables+=r.Tables;Matched+=r.Matched;Changed+=r.Changed;Original+=r.Original;Skipped+=r.Skipped;foreach(string note in r.Notes)if(Notes.Count<8&&!Notes.Contains(note))Notes.Add(note);}
    internal string Summary(){return "번역표 "+Tables+"개 확인 / 기존 번역 "+Matched+"개 대조\r\n한글 복원 "+Changed+"개 / 신규·변경 문구 원문 유지 "+Original+"개\r\nUI 복원 "+UiChanged+"개 / 폰트 객체 "+FontChanged+"개 / 호환 안 되는 항목 건너뜀 "+Skipped+"개\r\n교체할 파일 "+Files+"개"+(Notes.Count==0?"":"\r\n"+String.Join("\r\n",Notes));}
}
internal sealed partial class Engine {
    private readonly PatchData data;
    private readonly Dictionary<string,Dictionary<string,FieldIndex>> indices=new Dictionary<string,Dictionary<string,FieldIndex>>();
    internal Engine(PatchData d){data=d;foreach(TableMemory t in d.Tables.Values){var fields=new Dictionary<string,FieldIndex>(StringComparer.OrdinalIgnoreCase);foreach(var f in t.Fields)fields.Add(f.Key,new FieldIndex(f.Value));indices.Add(t.Name,fields);}}
    internal static string Hash(string path){using(var s=File.OpenRead(path))using(var h=SHA256.Create())return Hex(h.ComputeHash(s));}
    internal static string Hash(byte[] bytes){using(var h=SHA256.Create())return Hex(h.ComputeHash(bytes));}
    private static string Hex(byte[] b){return BitConverter.ToString(b).Replace("-","").ToLowerInvariant();}
    internal static bool GameRunning(){return Process.GetProcessesByName("YourChronicle").Length>0;}
    private static string Cell(List<string> row,int index){return index>=0 && index<row.Count?row[index]:"";}
    private static string Clean(string s){return s.TrimStart('\ufeff').Trim();}
    private static bool Hangul(string s){return s.Any(c=>c>='가'&&c<='힣');}
    private static List<Group> Groups(List<string> headers){
        var result=new Dictionary<string,Group>(StringComparer.OrdinalIgnoreCase);
        for(int i=0;i<headers.Count;i++){
            string h=Clean(headers[i]);Match m=Regex.Match(h,@"^(US|EN|JP|JA|CN|ZH)[ _.-]+(.+)$",RegexOptions.IgnoreCase);string lang,name;
            if(m.Success){lang=m.Groups[1].Value;name=m.Groups[2].Value;}
            else {m=Regex.Match(h,@"^(.+?)[_ .-]?(US|EN|JP|JA|CN|ZH)$",RegexOptions.IgnoreCase);if(!m.Success)continue;name=m.Groups[1].Value.Trim(' ','_','.','-');lang=m.Groups[2].Value;}
            Group g;if(!result.TryGetValue(name,out g)){g=new Group{Name=name};result.Add(name,g);}
            lang=lang.ToUpperInvariant();if(lang=="US"||lang=="EN")g.En=i;else if(lang=="JP"||lang=="JA")g.Ja=i;else g.Zh=i;
        }
        foreach(Group g in result.Values)if(g.En<0)g.En=headers.FindIndex(h=>String.Equals(Clean(h),g.Name,StringComparison.OrdinalIgnoreCase));
        return result.Values.Where(g=>g.Zh>=0&&(g.En>=0||g.Ja>=0)).ToList();
    }
    private static string RowContext(List<string> row,List<Group> groups){
        if(!groups.Any(g=>Cell(row,g.En).Length>0||Cell(row,g.Ja).Length>0))return "";
        var b=new StringBuilder(FieldIndex.RowPrefix);foreach(Group g in groups.OrderBy(x=>x.Name,StringComparer.OrdinalIgnoreCase))b.Append(g.Name.ToLowerInvariant()).Append('\0').Append(Cell(row,g.En)).Append('\0').Append(Cell(row,g.Ja)).Append('\0');return b.ToString();
    }
    private static string[] Slots(string s){return Regex.Matches(s,@"(?<!\{)\{\d+(?:,\s*-?\d+)?(?::[^{}]*)?\}(?!\})").Cast<Match>().Select(m=>m.Value).OrderBy(x=>x,StringComparer.Ordinal).ToArray();}
    private static bool SameSlots(string a,string b){return Slots(a).SequenceEqual(Slots(b));}
    internal static bool ValidSlots(string en,string ja,string ko){return ja.Length>0?SameSlots(ja,ko):en.Length==0||SameSlots(en,ko);}
    private static byte[] XorKey(string name,string script,out string plain){
        if(!name.StartsWith("[Translation]",StringComparison.Ordinal)){plain=script.TrimStart('\ufeff');return null;}
        byte[] b=Convert.FromBase64String(script), known=Encoding.ASCII.GetBytes("id,US na");
        if(b.Length<known.Length)throw new InvalidDataException("번역 데이터가 너무 짧습니다: "+name);
        byte[] key=new byte[known.Length];for(int i=0;i<key.Length;i++)key[i]=(byte)(b[i]^known[i]);
        for(int i=0;i<b.Length;i++)b[i]^=key[i%key.Length];
        plain=new UTF8Encoding(false,true).GetString(b).TrimStart('\ufeff');return key;
    }
    private static string Encode(string plain,byte[] key){if(key==null)return plain;byte[] b=Encoding.UTF8.GetBytes(plain);for(int i=0;i<b.Length;i++)b[i]^=key[i%key.Length];return Convert.ToBase64String(b);}
    internal static string UnityString(byte[] raw,int at,out int end){
        if(at<0||at+4>raw.Length)throw new InvalidDataException("TextAsset 문자열 헤더 오류");
        int length=BitConverter.ToInt32(raw,at);if(length<0||length>raw.Length-at-4)throw new InvalidDataException("TextAsset 문자열 크기 오류");
        end=checked((at+4+length+3)&~3);if(end>raw.Length)throw new InvalidDataException("TextAsset 문자열 정렬 오류");
        return new UTF8Encoding(false,true).GetString(raw,at+4,length);
    }
    private static string TextScript(byte[] raw,out string name,out int start,out int end){int first;name=UnityString(raw,0,out first);start=first;return UnityString(raw,start,out end);}
    private static byte[] ReplaceScript(byte[] raw,int start,int end,string text){
        byte[] value=Encoding.UTF8.GetBytes(text);int newEnd=checked((start+4+value.Length+3)&~3);
        byte[] result=new byte[checked(raw.Length+newEnd-end)];Buffer.BlockCopy(raw,0,result,0,start);Buffer.BlockCopy(BitConverter.GetBytes(value.Length),0,result,start,4);Buffer.BlockCopy(value,0,result,start+4,value.Length);Buffer.BlockCopy(raw,end,result,newEnd,raw.Length-end);return result;
    }
    internal PatchResult Stage(string inputData,string output){
        if(Directory.Exists(output))throw new IOException("임시 폴더가 이미 있습니다.");
        foreach(string file in new[]{"resources.assets","sharedassets0.assets"})if(!File.Exists(Path.Combine(inputData,file)))throw new FileNotFoundException("필수 게임 자산이 없습니다: "+file);
        // Font references must be compatible; unrelated file changes are allowed.
        CheckFont(inputData);
        Directory.CreateDirectory(output);PatchResult result=new PatchResult();
        UiCatalog ui=UiCatalog.Load();
        foreach(string name in new[]{"resources.assets","sharedassets0.assets","sharedassets1.assets","level0","level1"}){
            string path=Path.Combine(inputData,name);if(!File.Exists(path)){result.Skip("없는 UI 자산 건너뜀: "+name);continue;}result.Inputs.Add(name,Hash(path));
            PatchAsset(path,Path.Combine(output,name),data.Profiles.FirstOrDefault(p=>p.Name==name),ui,result);
        }
        result.Files=result.Staged.Count;
        return result;
    }
    private void PatchTables(AssetsFile file,Dictionary<long,byte[]> changes,PatchResult overall){
            foreach(AssetFileInfo info in file.GetAssetsOfType(49)){
              var result=new PatchResult();
              try {
                byte[] originalRaw=Raw(file,info);int nameEnd;string name=UnityString(originalRaw,0,out nameEnd);
                if(!data.Tables.ContainsKey(name)&&!name.StartsWith("[Translation]",StringComparison.Ordinal))continue;
                int scriptStart,scriptEnd;string script=TextScript(originalRaw,out name,out scriptStart,out scriptEnd);
                string plain;byte[] key=XorKey(name,script,out plain);
                List<List<string>> rows=Csv.Read(plain);if(rows.Count==0)throw new InvalidDataException("빈 번역표: "+name);
                List<string> headers=rows[0];List<Group> groups=Groups(headers);
                if(groups.Count==0)throw new InvalidDataException("번역 열 구조가 바뀌었습니다: "+name);
                int idIndex=headers.FindIndex(h=>Regex.IsMatch(Clean(h),@"^(id|version)(?:\(|$)",RegexOptions.IgnoreCase));
                Dictionary<string,FieldIndex> memory;indices.TryGetValue(name,out memory);
                if(memory!=null&&data.Tables[name].IdHeader.Length>0&&idIndex<0)throw new InvalidDataException("ID 열 없음: "+name);
                int initial=result.Changed;var allowed=new HashSet<string>();
                List<List<string>> original=rows.Select(r=>new List<string>(r)).ToList();
                result.Tables++;
                for(int i=1;i<rows.Count;i++){
                    List<string> row=rows[i];string id=Cell(row,idIndex);
                    foreach(Group g in groups){
                        string en=Cell(row,g.En),ja=Cell(row,g.Ja),old=Cell(row,g.Zh);bool blank=en.Length==0&&ja.Length==0;
                        FieldIndex field;string ko=memory!=null&&memory.TryGetValue(g.Name,out field)?field.Match(id,blank?RowContext(row,groups):en,ja):null;
                        if(blank&&ko==null)continue;
                        if(ko!=null&&!ValidSlots(en,ja,ko))ko=null;
                        if(ko!=null)result.Matched++;
                        else {ko=Hangul(old)?old:(ja.Length>0?ja:en);result.Original++;}
                        if(ko.Any(c=>c>='가'&&c<='힣'&&!data.Hangul.Contains(c))){ko=ja.Length>0?ja:en;result.Skip("내장 폰트 범위 밖 문구 원문 유지: "+name);}
                        if(ko.Replace("\r\n","\n")==old.Replace("\r\n","\n"))ko=old;
                        if(old!=ko){while(row.Count<=g.Zh)row.Add("");row[g.Zh]=ko;allowed.Add(i+":"+g.Zh);result.Changed++;}
                        if(name=="backers"&&(g.Name=="UpgradeName"||g.Name=="UpgradeDescription")&&g.En>=0){while(row.Count<=g.En)row.Add("");if(row[g.En]!=ko){row[g.En]=ko;allowed.Add(i+":"+g.En);}}
                    }
                }
                if(name=="backers"){int version;if(Int32.TryParse(rows[0][0],out version)&&version!=Int32.MaxValue){rows[0][0]=Int32.MaxValue.ToString();allowed.Add("0:0");}}
                for(int i=0;i<rows.Count;i++)for(int j=0;j<Math.Max(rows[i].Count,original[i].Count);j++)if(Cell(rows[i],j)!=Cell(original[i],j)&&!allowed.Contains(i+":"+j))throw new InvalidDataException("번역 외의 데이터가 변경되었습니다: "+name);
                if(initial!=result.Changed||allowed.Count>0)changes.Add(info.PathId,ReplaceScript(originalRaw,scriptStart,scriptEnd,Encode(Csv.Write(rows),key)));
                overall.AddTable(result);
              }catch(InvalidDataException e){overall.Skip("번역표 건너뜀: "+info.PathId+" "+e.Message);}
               catch(FormatException){overall.Skip("번역표 암호화 형식 변경: "+info.PathId);}
               catch(DecoderFallbackException){overall.Skip("번역표 인코딩 변경: "+info.PathId);}
            }
    }
    internal static byte[] Raw(AssetsFile f,AssetFileInfo info){f.Reader.Position=info.GetAbsoluteByteOffset(f);return f.Reader.ReadBytes(checked((int)info.ByteSize));}
    private static void VerifyWrittenResource(string input,string output,Dictionary<long,byte[]> changes){
        AssetsManager m=new AssetsManager();
        try {
            AssetsFileInstance a=m.LoadAssetsFile(input,false),b=m.LoadAssetsFile(new FileStream(output,FileMode.Open,FileAccess.Read,FileShare.Read),"verified-output",false,null);
            if(a.file.AssetInfos.Count!=b.file.AssetInfos.Count)throw new InvalidDataException("자산 개수가 달라졌습니다.");
            if(a.file.Metadata.UnityVersion!=b.file.Metadata.UnityVersion||a.file.Header.Version!=b.file.Header.Version||!SameExternals(a.file,b.file))throw new InvalidDataException("클라이언트 자산 메타데이터 변경 오류");
            var byId=b.file.AssetInfos.ToDictionary(x=>x.PathId);
            foreach(AssetFileInfo info in a.file.AssetInfos){AssetFileInfo other;if(!byId.TryGetValue(info.PathId,out other)||info.GetTypeId(a.file)!=other.GetTypeId(b.file))throw new InvalidDataException("자산 ID가 변경되었습니다.");
                byte[] expected;if(!changes.TryGetValue(info.PathId,out expected))expected=Raw(a.file,info);
                if(!expected.SequenceEqual(Raw(b.file,other)))throw new InvalidDataException("검증한 객체 이외의 자산 변경 오류: "+info.PathId);
            }
        } finally {m.UnloadAll(true);}
    }
    internal PatchResult Apply(string game,Action<string> status){
        game=Path.GetFullPath(game);string input=Path.Combine(game,"YourChronicle_Data");
        if(!File.Exists(Path.Combine(game,"YourChronicle.exe")))throw new DirectoryNotFoundException("YourChronicle.exe가 있는 폴더를 선택해 주세요.");
        if(GameRunning())throw new InvalidOperationException("게임을 저장하고 완전히 종료한 뒤 다시 눌러 주세요.");
        string stage=Path.Combine(input,".yc-repatch-"+Guid.NewGuid().ToString("N"));
        try {
            status("현재 자산에서 번역을 복원하고 검증하고 있습니다...");PatchResult result=Stage(input,stage);
            if(GameRunning())throw new InvalidOperationException("게임이 실행되어 적용을 중단했습니다.");
            foreach(var pair in result.Inputs)if(Hash(Path.Combine(input,pair.Key))!=pair.Value)throw new IOException("검사 중 게임 파일이 변경됐습니다. Steam 업데이트가 끝난 뒤 다시 실행하세요.");
            status("검증 완료. 변경 파일을 적용하고 있습니다...");
            foreach(string name in result.Staged){string candidate=Path.Combine(stage,name),target=Path.Combine(input,name),hash=Hash(candidate);File.Replace(candidate,target,null);if(Hash(target)!=hash)throw new IOException("적용 후 검증 실패: "+name);}
            return result;
        } finally {if(Directory.Exists(stage))Directory.Delete(stage,true);}
    }
}
}
