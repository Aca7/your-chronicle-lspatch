using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
namespace ChronicleRepatcher {
internal static class Csv {
    internal static List<List<string>> Read(string text) {
        List<List<string>> rows=new List<List<string>>();List<string> row=new List<string>();StringBuilder cell=new StringBuilder();bool quoted=false;
        for(int i=0;i<text.Length;i++) {
            char c=text[i];
            if(c=='"') {
                if(quoted && i+1<text.Length && text[i+1]=='"'){cell.Append('"');i++;}
                else if(quoted || cell.Length==0)quoted=!quoted;
                else cell.Append(c);
            } else if(!quoted && c==','){row.Add(cell.ToString());cell.Length=0;}
            else if(!quoted && (c=='\r'||c=='\n')){
                if(c=='\r'&&i+1<text.Length&&text[i+1]=='\n')i++;
                row.Add(cell.ToString());cell.Length=0;rows.Add(row);row=new List<string>();
            } else cell.Append(c);
        }
        if(quoted)throw new InvalidDataException("CSV의 따옴표가 닫히지 않았습니다.");
        if(cell.Length>0 || row.Count>0){row.Add(cell.ToString());rows.Add(row);}
        return rows;
    }
    internal static string Write(List<List<string>> rows) {
        StringBuilder b=new StringBuilder();
        foreach(List<string> row in rows){for(int i=0;i<row.Count;i++){
            if(i>0)b.Append(',');string s=row[i];
            if(s.IndexOfAny(new char[]{',','"','\r','\n'})>=0)b.Append('"').Append(s.Replace("\"","\"\"")).Append('"');else b.Append(s);
        }b.Append('\n');}return b.ToString();
    }
}
}
