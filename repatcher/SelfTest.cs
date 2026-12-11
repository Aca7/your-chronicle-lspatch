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
        index=new FieldIndex(new List<Translation>{new Translation{Id="x",En="same English",Ja="火魔術の先生",Ko="불 마법 교관"}});
        Check(index.Match("x","changed English","火魔術の先生")=="불 마법 교관","Japanese source remains authoritative");
        Check(index.Match("x","same English","水魔術の先生")==null,"same English cannot override changed Japanese");
        entries=new List<Translation>{new Translation{Id="x",En="A",Ja="同",Ko="첫째"},new Translation{Id="x",En="B",Ja="同",Ko="둘째"}};
        index=new FieldIndex(entries);
        Check(index.Match("x","B","同")=="둘째","English may disambiguate identical Japanese context");
        Check(index.Match("x","C","同")==null,"ambiguous Japanese with unknown context rejected");
        string context=FieldIndex.RowPrefix+"name\0About Magic City\0魔法都市について\0";
        index=new FieldIndex(new List<Translation>{new Translation{Id="x",En=context,Ja="",Ko="본문"}});
        Check(index.Match("x",context,"")=="본문","blank-source legacy fields match exact row context");
        Check(index.Match("x",context+"different","")==null,"changed row context is not matched");
        Check(Engine.ValidSlots("Editing filters","{0}のフィルタリング","{0} 필터링 편집"),"Japanese placeholders can be authoritative when English omits them");
        Check(!Engine.ValidSlots("{0}","{0}","{1}"),"changed placeholders rejected");
        Check(!Engine.ValidSlots("{0}","変数なし","{0}"),"English placeholders cannot override Japanese source");
        Check(Engine.ValidSlots("1 + {[(multiplier)*.25] / 100}","formula","1 + {[(배율)*0.25] / 100}"),"literal math braces are not format placeholders");
        Check(!Engine.ValidSlots("{0:N2} {1}","{0:N2} {1}","{0:N2} {2}"),"numeric format placeholders remain checked");
        var data=PatchData.Load();
        var names=data.Tables["[Translation]Upgrade_Action_Name"].Fields;
        Check(names["name"].Single(t=>t.Id=="tournament9win4").Ko=="그림힐트와 대화하기 4/4","Grimhild canonical character name");
        Check(names["name"].Single(t=>t.Id=="tournament3win1").Ko=="일사와 대화하기 1/4","character name particle residue");
        foreach(var entry in names["description"].Where(t=>t.Ja=="続いては、古典魔法派のエルイシア様、お願いします！"))Check(entry.Ko=="이어서, 고전 마법파의 엘루이시아 님, 부탁드립니다!","Japanese introduction despite conflicting English source");
        foreach(var table in data.Tables.Values)foreach(var field in table.Fields.Values)foreach(var entry in field){
            if(entry.Ja.Contains("剛腕の剣士"))Check(!entry.Ko.Contains("근육질 검사")&&!entry.Ko.Contains("강골의 검사")&&!entry.Ko.Contains("우람한 검사"),"swordsman honorific consistency");
            if(entry.Ja.Contains("エルイシア"))Check(!entry.Ko.Contains("엘이시아")&&!entry.Ko.Contains("엘루시아"),"Eluisia character name consistency");
        }
        string[] elementKeys={"fire","water","wind","earth","thunder","ice","light","dark"};
        string[] elementNames={"불","물","바람","땅","번개","얼음","빛","어둠"};
        for(int i=0;i<elementKeys.Length;i++)Check(data.Tables["[Translation]Attribute_Name"].Fields["name"].Single(t=>t.Id==elementKeys[i]).Ko==elementNames[i],"help attribute "+elementKeys[i]);
        string[] classKeys={"fire","water","wind","earth"};
        for(int i=0;i<classKeys.Length;i++){
            foreach(string level in new[]{"Primary","Intermediate","Advanced"})Check(data.Tables["[Translation]Dungeon_DungeonName"].Fields["name"].Single(t=>t.Id==classKeys[i]+"MagicClass"+level).Ko.StartsWith(elementNames[i]+" 마법 수업 - "),"class and help terminology");
            for(int level=1;level<=3;level++)Check(data.Tables["[Translation]Dungeon_EnemyName"].Fields["name"].Single(t=>t.Id==classKeys[i]+"MagicTeacher"+level).Ko==elementNames[i]+" 마법 교관","teacher and help terminology");
        }
    }
}
}
