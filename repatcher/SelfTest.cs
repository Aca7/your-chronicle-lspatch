using System;
using System.Collections.Generic;
using System.Linq;
namespace ChronicleRepatcher {
internal static class SelfTest {
    private static void Check(bool ok,string message){if(!ok)throw new Exception("검증 실패: "+message);}
    internal static void Run(){
        string csv="id,name,description\r\na,\"hello, world\",\"line1\r\nline2 \"\"quote\"\"\"\r\nb,,end\r\n";
        var rows=Csv.Read(csv);var again=Csv.Read(Csv.Write(rows));Check(rows.Count==3,"CSV row count");Check(rows.SelectMany(x=>x).SequenceEqual(again.SelectMany(x=>x)),"CSV quoted multiline roundtrip");
        var entries=new List<Translation>();for(int i=1;i<=10;i++)entries.Add(new Translation{Id="father",En="Dragon liquor "+i+"/10",Ja="父 "+i+"/10",Ko="아버지 "+i+"/10"});
        var index=new FieldIndex(entries);for(int i=1;i<=10;i++)Check(index.Match("father","Dragon’s liquor "+i+"/10","")=="아버지 "+i+"/10","possessive and dialogue sequence");
        Check(index.Match("other","Dragon liquor 1/10","")==null,"never cross IDs");
        Check(index.Match("father","Dragon's liquor 11/0","")==null,"dialogue numbers cannot merge across punctuation");
        entries=new List<Translation>{new Translation{Id="x",En="same",Ja="同",Ko="첫째"},new Translation{Id="x",En="same",Ja="同",Ko="둘째"}};
        Check(new FieldIndex(entries).Match("x","same","同")==null,"ambiguous translations rejected");
        Check(new FieldIndex(entries).Match("x","changed","different")==null,"no stale single-row fallback");
        string context=FieldIndex.RowPrefix+"name\0About Magic City\0魔法都市について\0";
        index=new FieldIndex(new List<Translation>{new Translation{Id="x",En=context,Ja="",Ko="본문"}});
        Check(index.Match("x",context,"")=="본문","blank-source legacy fields match exact row context");
        Check(index.Match("x",context+"different","")==null,"changed row context is not matched");
        Check(Engine.ValidSlots("Editing filters","{0}のフィルタリング","{0} 필터링 편집"),"Japanese placeholders can be authoritative when English omits them");
        Check(!Engine.ValidSlots("{0}","{0}","{1}"),"changed placeholders rejected");
        Check(Engine.ValidSlots("1 + {[(multiplier)*.25] / 100}","formula","1 + {[(배율)*0.25] / 100}"),"literal math braces are not format placeholders");
        Check(!Engine.ValidSlots("{0:N2} {1}","{0:N2} {1}","{0:N2} {2}"),"numeric format placeholders remain checked");
    }
}
}
