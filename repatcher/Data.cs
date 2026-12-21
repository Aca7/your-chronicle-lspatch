using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Linq;
using System.Text;

namespace ChronicleRepatcher {
internal sealed class Translation {
    internal string Id, En, Ja, Ko;
}
internal sealed class TableMemory {
    internal string Name, IdHeader;
    internal Dictionary<string,List<Translation>> Fields = new Dictionary<string,List<Translation>>();
}
internal sealed class AssetProfile {
    internal string Name;
    internal HashSet<string> Hashes = new HashSet<string>();
    internal byte[] Bytes;
}
internal sealed class PatchData {
    internal string Version, UnityVersion;
    internal Dictionary<string,TableMemory> Tables = new Dictionary<string,TableMemory>();
    internal List<AssetProfile> Profiles = new List<AssetProfile>();
    internal HashSet<char> Hangul = new HashSet<char>();
    internal static string ReadString(BinaryReader r) {
        int n=r.ReadInt32(); if(n<0 || n>16*1024*1024) throw new InvalidDataException("잘못된 번역 데이터입니다.");
        byte[] b=r.ReadBytes(n); if(b.Length!=n) throw new EndOfStreamException();
        return new System.Text.UTF8Encoding(false,true).GetString(b);
    }
    internal static PatchData Load() {
        PatchData d=new PatchData();
        using(Stream resource=Assembly.GetExecutingAssembly().GetManifestResourceStream("data.gz"))
        using(GZipStream gzip=new GZipStream(resource,CompressionMode.Decompress))
        using(BinaryReader r=new BinaryReader(gzip)) {
            if(ReadString(r)!="YC-REPATCH-1") throw new InvalidDataException("번역 데이터 버전 오류");
            d.Version=ReadString(r);d.UnityVersion=ReadString(r);
            int count=r.ReadInt32();
            for(int i=0;i<count;i++) {
                TableMemory t=new TableMemory();t.Name=ReadString(r);t.IdHeader=ReadString(r);
                int fields=r.ReadInt32();
                for(int f=0;f<fields;f++) {
                    string name=ReadString(r); int rows=r.ReadInt32(); List<Translation> records=new List<Translation>(rows);
                    for(int j=0;j<rows;j++) records.Add(new Translation{Id=ReadString(r),En=ReadString(r),Ja=ReadString(r),Ko=ReadString(r)});
                    t.Fields.Add(name,records);
                }
                d.Tables.Add(t.Name,t);
            }
            count=r.ReadInt32();
            for(int i=0;i<count;i++) {
                AssetProfile p=new AssetProfile();p.Name=ReadString(r);
                int hashes=r.ReadInt32(); for(int j=0;j<hashes;j++)p.Hashes.Add(ReadString(r));
                int length=r.ReadInt32();if(length<0||length>150*1024*1024)throw new InvalidDataException("자산 데이터 크기 오류");
                p.Bytes=r.ReadBytes(length);if(p.Bytes.Length!=length)throw new EndOfStreamException();d.Profiles.Add(p);
            }
            foreach(char c in ReadString(r))d.Hangul.Add(c);
        }
        d.LoadUpdates();
        d.LoadRepairs();
        d.LoadCurrentReview();
        foreach(TableMemory table in d.Tables.Values)foreach(var field in table.Fields){
            if(table.Name=="backers"&&field.Key!="UpgradeName"&&field.Key!="UpgradeDescription")continue;
            foreach(Translation entry in field.Value){
                string ko=LanguageRules.NormalizePlaces(entry.Ko);
                if(ko!=entry.Ko&&ko.Any(c=>c>='가'&&c<='힣'&&!d.Hangul.Contains(c)))throw new InvalidDataException("장소명 한글 글리프 누락");
                entry.Ko=ko;
            }
        }
        return d;
    }
    private void LoadCurrentReview(){
        using(Stream stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("current-review.csv"))
        using(var reader=new StreamReader(stream,Encoding.UTF8,true)){
            var rows=Csv.Read(reader.ReadToEnd());
            if(rows.Count==0||!rows[0].Take(7).SequenceEqual(new[]{"table","id","field","en","ja","ko_before","ko"}))throw new InvalidDataException("현행 검토 번역 형식 오류");
            var seen=new HashSet<string>();
            foreach(var row in rows.Skip(1)){
                if(row.Count<7)throw new InvalidDataException("현행 검토 번역 열 누락");
                string key=String.Join("\0",row.Take(5));
                if(!seen.Add(key))throw new InvalidDataException("중복 현행 검토 번역");
                TableMemory table;List<Translation> field;
                if(!Tables.TryGetValue(row[0],out table)||!table.Fields.TryGetValue(row[2],out field))throw new InvalidDataException("현행 검토 대상 없음: "+row[0]+" / "+row[2]);
                if(!Engine.ValidSlots(row[3],row[4],row[6]))throw new InvalidDataException("현행 검토 변수 불일치: "+row[1]);
                if(row[6].Any(c=>c>='가'&&c<='힣'&&!Hangul.Contains(c)))throw new InvalidDataException("현행 검토 한글 글리프 누락: "+row[1]);
                var matches=field.Where(t=>t.Id==row[1]&&t.En==row[3]&&t.Ja==row[4]).ToList();
                if(matches.Count==0)field.Add(new Translation{Id=row[1],En=row[3],Ja=row[4],Ko=row[6]});
                else foreach(var entry in matches)entry.Ko=row[6];
            }
        }
        Version+=" / 아이템 명칭·미번역·대사 말투 검토 2026-12-21";
    }
    private void LoadRepairs(){
        using(Stream stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("ja-repairs.csv"))
        using(var reader=new StreamReader(stream,Encoding.UTF8,true)){
            var rows=Csv.Read(reader.ReadToEnd());
            if(rows.Count==0||!rows[0].Take(7).SequenceEqual(new[]{"table","id","field","en","ja","ko_before","ko"}))throw new InvalidDataException("일본어 검토 번역 형식 오류");
            var seen=new HashSet<string>();
            foreach(var row in rows.Skip(1)){
                if(row.Count<7)throw new InvalidDataException("일본어 검토 번역 열 누락");
                string key=String.Join("\0",row.Take(5));if(!seen.Add(key))throw new InvalidDataException("중복 일본어 검토 번역");
                TableMemory table;List<Translation> field;
                if(!Tables.TryGetValue(row[0],out table)||!table.Fields.TryGetValue(row[2],out field))throw new InvalidDataException("일본어 검토 대상 없음: "+row[0]);
                var matches=field.Where(t=>t.Id==row[1]&&t.En==row[3]&&t.Ja==row[4]).ToList();
                if(matches.Count==0||matches.Any(t=>t.Ko!=row[5]))throw new InvalidDataException("일본어 검토 이전 번역 불일치: "+row[1]);
                if(!Engine.ValidSlots(row[3],row[4],row[6]))throw new InvalidDataException("일본어 검토 변수 불일치: "+row[1]);
                if(row[6].Any(c=>c>='가'&&c<='힣'&&!Hangul.Contains(c)))throw new InvalidDataException("일본어 검토 한글 글리프 누락: "+row[1]);
                foreach(var entry in matches)entry.Ko=row[6];
            }
        }
        Version+=" / 일본어·도움말 용어 검토";
    }
    private void LoadUpdates(){
        using(Stream stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("updates.csv"))
        using(var reader=new StreamReader(stream,Encoding.UTF8,true)){
            var rows=Csv.Read(reader.ReadToEnd());
            if(rows.Count==0||!rows[0].Take(6).SequenceEqual(new[]{"table","id","field","en","ja","ko"}))throw new InvalidDataException("추가 번역 형식 오류");
            var seen=new HashSet<string>();
            foreach(var row in rows.Skip(1)){
                if(row.Count<6)throw new InvalidDataException("추가 번역 열 누락");
                string key=String.Join("\0",row.Take(5));if(!seen.Add(key))throw new InvalidDataException("중복 추가 번역");
                TableMemory table;List<Translation> field;
                if(!Tables.TryGetValue(row[0],out table)||!table.Fields.TryGetValue(row[2],out field))throw new InvalidDataException("추가 번역 대상 없음: "+row[0]+" / "+row[2]);
                if(!Engine.ValidSlots(row[3],row[4],row[5]))throw new InvalidDataException("추가 번역 변수 불일치: "+row[1]);
                if(row[5].Any(c=>c>='가'&&c<='힣'&&!Hangul.Contains(c)))throw new InvalidDataException("추가 번역의 한글 글리프 누락: "+row[1]);
                field.Add(new Translation{Id=row[1],En=row[3],Ja=row[4],Ko=row[5]});
            }
        }
        Version+=" + 2.8.2";
    }
}
}
