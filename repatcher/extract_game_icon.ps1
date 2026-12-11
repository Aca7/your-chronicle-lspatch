param([string]$GameExe='', [string]$Output='')
$ErrorActionPreference='Stop'
if(-not $GameExe){$GameExe=Join-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) 'YourChronicle.exe'}
if(-not $Output){$Output=Join-Path $PSScriptRoot 'YourChronicle.ico'}
Add-Type -TypeDefinition @'
using System;
using System.IO;
using System.Collections.Generic;
using System.ComponentModel;
using System.Runtime.InteropServices;
public static class ChronicleIconExtractor {
    private delegate bool EnumNames(IntPtr module,IntPtr type,IntPtr name,IntPtr data);
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)] private static extern IntPtr LoadLibraryEx(string name,IntPtr file,uint flags);
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)] private static extern bool EnumResourceNames(IntPtr module,IntPtr type,EnumNames callback,IntPtr data);
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)] private static extern IntPtr FindResource(IntPtr module,IntPtr name,IntPtr type);
    [DllImport("kernel32.dll",SetLastError=true)] private static extern IntPtr LoadResource(IntPtr module,IntPtr resource);
    [DllImport("kernel32.dll")] private static extern IntPtr LockResource(IntPtr resource);
    [DllImport("kernel32.dll")] private static extern uint SizeofResource(IntPtr module,IntPtr resource);
    [DllImport("kernel32.dll")] private static extern bool FreeLibrary(IntPtr module);
    private static byte[] Read(IntPtr module,IntPtr name,int type){
        IntPtr resource=FindResource(module,name,new IntPtr(type));
        if(resource==IntPtr.Zero)throw new Win32Exception(Marshal.GetLastWin32Error());
        byte[] bytes=new byte[checked((int)SizeofResource(module,resource))];
        IntPtr address=LockResource(LoadResource(module,resource));
        if(address==IntPtr.Zero)throw new Win32Exception(Marshal.GetLastWin32Error());
        Marshal.Copy(address,bytes,0,bytes.Length);return bytes;
    }
    public static int Extract(string executable,string output){
        IntPtr module=LoadLibraryEx(executable,IntPtr.Zero,2);
        if(module==IntPtr.Zero)throw new Win32Exception(Marshal.GetLastWin32Error());
        byte[] group=null;
        EnumNames callback=(m,t,n,d)=>{group=Read(m,n,14);return false;};
        EnumResourceNames(module,new IntPtr(14),callback,IntPtr.Zero);
        if(group==null){FreeLibrary(module);throw new InvalidDataException("No icon group in game executable");}
        int count=BitConverter.ToUInt16(group,4);
        if(count==0||group.Length!=6+count*14){FreeLibrary(module);throw new InvalidDataException("Invalid icon group");}
        var images=new List<byte[]>();
        for(int i=0;i<count;i++)images.Add(Read(module,new IntPtr(BitConverter.ToUInt16(group,6+i*14+12)),3));
        FreeLibrary(module);
        using(var stream=File.Create(output))using(var writer=new BinaryWriter(stream)){
            writer.Write((ushort)0);writer.Write((ushort)1);writer.Write((ushort)count);
            int offset=6+count*16;
            for(int i=0;i<count;i++){
                writer.Write(group,6+i*14,8);writer.Write(images[i].Length);writer.Write(offset);offset+=images[i].Length;
            }
            foreach(byte[] bytes in images)writer.Write(bytes);
        }
        return count;
    }
}
'@
$gamePath=(Resolve-Path -LiteralPath $GameExe).Path
$frames=[ChronicleIconExtractor]::Extract($gamePath,[IO.Path]::GetFullPath($Output))
Write-Output "Extracted $frames original icon frames: $Output"
