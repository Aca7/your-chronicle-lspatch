using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;

namespace ChronicleRepatcher {
internal static class LanguageRules {
    private static readonly List<KeyValuePair<string,string>> Places=LoadPlaces();
    private static readonly Dictionary<string,string> ReviewedUi=LoadReviewedUi();
    private static Dictionary<string,string> LoadReviewedUi(){
        var result=new Dictionary<string,string>();
        using(Stream stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("static-review.csv"))
        using(var reader=new StreamReader(stream,Encoding.UTF8,true)){
            var rows=Csv.Read(reader.ReadToEnd());
            if(rows.Count==0||!rows[0].Take(4).SequenceEqual(new[]{"asset","object","before","after"}))throw new InvalidDataException("정적 문구 검토 형식 오류");
            foreach(var row in rows.Skip(1)){
                if(row.Count<4)throw new InvalidDataException("정적 문구 검토 열 누락");
                result.Add(row[0]+"\0"+row[1]+"\0"+row[2],row[3]);
            }
        }
        return result;
    }
    internal static string NormalizeReviewedUi(string asset,string gameObject,string text){
        string value;return ReviewedUi.TryGetValue(asset+"\0"+gameObject+"\0"+text,out value)?value:text;
    }
    private static List<KeyValuePair<string,string>> LoadPlaces(){
        var aliases=new Dictionary<string,string>();
        using(Stream stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("places.csv"))
        using(var reader=new StreamReader(stream,Encoding.UTF8,true)){
            var rows=Csv.Read(reader.ReadToEnd());
            if(rows.Count==0||!rows[0].Take(3).SequenceEqual(new[]{"source_term","canonical_ko","aliases"}))throw new InvalidDataException("장소명 용어집 형식 오류");
            foreach(var row in rows.Skip(1)){
                if(row.Count<3||row[1].Length==0)throw new InvalidDataException("장소명 용어집 누락");
                foreach(string alias in row[2].Split('|')){
                    if(alias.Length==0||alias==row[1]||aliases.ContainsKey(alias))throw new InvalidDataException("장소명 별칭 오류");
                    aliases.Add(alias,row[1]);
                }
            }
        }
        return aliases.OrderByDescending(x=>x.Key.Length).ToList();
    }
    internal static string NormalizePlaces(string value){foreach(var rule in Places)value=value.Replace(rule.Key,rule.Value);return value;}
    // These ASCII letters are drawn as pause bars and rotated drag handles.
    // They are functional UI symbols, not untranslated placeholder text.
    internal static bool IsUiControlSymbol(string value){return value=="ll"||value=="lll";}
    internal static string NormalizeUi(string value){return NormalizePlaces(value).Replace("화염구","파이어볼");}
}
}
