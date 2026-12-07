using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Reflection;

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
        return d;
    }
}
}
