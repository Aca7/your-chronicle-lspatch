using System.Buffers.Binary;
using System.Text;
using AssetsTools.NET;
using AssetsTools.NET.Extra;

if (args.Length != 3)
    throw new ArgumentException("usage: dotnet run -- <input> <output> <scene>");

var input = args[0];
var output = args[1];
var scene = args[2];
if (!File.Exists(input))
    throw new FileNotFoundException("input scene not found", input);
if (File.Exists(output))
    throw new IOException($"refusing to overwrite output: {output}");

var labels = scene switch
{
    "level0" => new Dictionary<long, (string Old, string New)>
    {
        [268] = ("Your Chronicle PC", "Your Chronicle"),
    },
    "level1" => new Dictionary<long, (string Old, string New)>
    {
        [9127] = ("Level", "레벨"),
        [9216] = ("PDEF", "물·방"),
        [9221] = ("MATK", "마·공"),
        [9249] = ("PATK", "물·공"),
        [9336] = ("Level", "레벨"),
        [9346] = ("Default Skill", "기본 스킬"),
        [9380] = ("Level", "레벨"),
        [9391] = ("General", "일반"),
        [9404] = ("Name", "이름"),
        [9457] = ("Name", "이름"),
        [9528] = ("Name", "이름"),
        [9638] = ("Name", "이름"),
        [9645] = ("Preferred Skill", "장착 스킬"),
        [9682] = ("Name", "이름"),
        [9723] = ("MDEF", "마·방"),
        [9809] = ("Name", "이름"),
        [9863] = ("Name", "이름"),
        [9864] = ("Level", "레벨"),
    },
    _ => throw new ArgumentException("scene must be level0 or level1"),
};

var manager = new AssetsManager();
var instance = manager.LoadAssetsFile(input, false);
var file = instance.file;
var changed = 0;
foreach (var info in file.GetAssetsOfType(114))
{
    if (!labels.TryGetValue(info.PathId, out var label))
        continue;

    var reader = file.Reader;
    reader.Position = info.GetAbsoluteByteOffset(file);
    var raw = reader.ReadBytes(checked((int)info.ByteSize));
    if (raw.Length < 92)
        throw new InvalidDataException($"path {info.PathId} is too short for m_Name");

    var oldLength = BinaryPrimitives.ReadInt32LittleEndian(raw.AsSpan(88, 4));
    var oldEnd = checked(92 + oldLength);
    if (oldLength < 0 || oldEnd > raw.Length)
        throw new InvalidDataException($"path {info.PathId} has an invalid m_Name length");

    var oldValue = Encoding.UTF8.GetString(raw, 92, oldLength);
    if (oldValue == label.New)
        continue;
    if (oldValue != label.Old)
        throw new InvalidDataException($"path {info.PathId} expected {label.Old}, found {oldValue}");

    var encoded = Encoding.UTF8.GetBytes(label.New);
    var patched = new byte[raw.Length - oldLength + encoded.Length];
    Buffer.BlockCopy(raw, 0, patched, 0, 88);
    BinaryPrimitives.WriteInt32LittleEndian(patched.AsSpan(88, 4), encoded.Length);
    Buffer.BlockCopy(encoded, 0, patched, 92, encoded.Length);
    Buffer.BlockCopy(raw, oldEnd, patched, 92 + encoded.Length, raw.Length - oldEnd);
    info.SetNewData(patched);
    Console.WriteLine($"path={info.PathId} {oldValue} -> {label.New}");
    changed++;
}

if (changed == 0)
    throw new InvalidOperationException("no scene labels changed");

using var writer = new AssetsFileWriter(output);
file.Write(writer, 0);
Console.WriteLine($"patched={changed} output={output} bytes={new FileInfo(output).Length}");
