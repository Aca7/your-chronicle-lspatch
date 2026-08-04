using System.Buffers.Binary;
using System.Globalization;
using System.Text;
using AssetsTools.NET;
using AssetsTools.NET.Extra;

if (args.Length is < 3 or > 4)
    throw new ArgumentException("usage: dotnet run -- <input> <output> <scene> [manifest]");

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
        [258] = ("Cloud load", "클라우드 불러오기"),
        [259] = ("Update log", "업데이트 기록"),
        [260] = ("Import save", "저장 불러오기"),
        [262] = ("Load Manual", "수동 불러오기"),
        [263] = ("New game", "새 게임"),
        [264] = ("Show", "표시"),
        [265] = ("New backup", "새 백업"),
        [266] = ("Longest", "최장 기록"),
        [271] = ("Layout", "레이아웃"),
        [272] = ("Language", "언어"),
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
        [9046] = ("Dungeon", "던전"),
        [9048] = ("Main Menu", "메인 메뉴"),
        [9049] = ("Log", "기록"),
        [9050] = ("Other", "기타"),
        [9052] = ("Click to Start", "클릭하여 시작"),
        [9053] = ("Shortcut", "단축키"),
        [9057] = ("Shortcut", "단축키"),
        [9058] = ("Log", "기록"),
        [9059] = ("Close", "닫기"),
        [9063] = ("Statistics", "통계"),
        [9065] = ("Loop", "반복"),
        [9162] = ("Dungeon", "던전"),
        [9164] = ("Back", "뒤로"),
        [9165] = ("Area", "지역"),
        [9166] = ("Skill List", "스킬 목록"),
        [9167] = ("Skill List", "스킬 목록"),
        [9168] = ("Skill List", "스킬 목록"),
        [9169] = ("Skill List", "스킬 목록"),
        [9170] = ("Skill List", "스킬 목록"),
        [9171] = ("Skill List", "스킬 목록"),
        [9196] = ("Close", "닫기"),
        [9237] = ("Close", "닫기"),
        [9302] = ("Close", "닫기"),
        [9337] = ("Language", "언어"),
        [9338] = ("Language", "언어"),
        [9364] = ("Action", "행동력"),
        [9371] = ("Action", "행동력"),
        [9374] = ("Action", "행동력"),
        [9405] = ("Quest", "퀘스트"),
        [9406] = ("Close", "닫기"),
        [9436] = ("Shortcut", "단축키"),
        [9474] = ("Quit Game", "게임 종료"),
        [9518] = ("Party", "파티"),
        [9523] = ("Skill List", "스킬 목록"),
        [9524] = ("Party", "파티"),
        [9530] = ("Close", "닫기"),
        [9580] = ("Announce", "공지"),
        [9583] = ("Close", "닫기"),
        [9584] = ("Skill List", "스킬 목록"),
        [9605] = ("Skill Filter", "스킬 필터"),
        [9635] = ("Inventory", "인벤토리"),
        [9647] = ("Close", "닫기"),
        [9653] = ("Back", "뒤로"),
        [9667] = ("Start Screen", "시작 화면"),
        [9676] = ("Statistics", "통계"),
        [9698] = ("Dungeon", "던전"),
        [9699] = ("Other", "기타"),
        [9700] = ("Loop", "반복"),
        [9703] = ("Loop", "반복"),
        [9778] = ("Show", "표시"),
        [9798] = ("Story Menu", "스토리 메뉴"),
        [9828] = ("Close", "닫기"),
        [9860] = ("Routine Menu", "일과 메뉴"),
    },
    // These are the TextMeshProUGUI components used by the PC party/status
    // prefabs. Their serialized visible m_text string starts at byte 88 in
    // this Unity 6000.0.58f2 MonoBehaviour data.
    "sharedassets1" => new Dictionary<long, (string Old, string New)>
    {
        [14054] = ("Level", "레벨"),
        [15049] = ("PDEF", "물·방"),
        [15104] = ("MATK", "마·공"),
        [15347] = ("PATK", "물·공"),
        [16079] = ("Level", "레벨"),
        [16141] = ("Default Skill", "기본 스킬"),
        [16470] = ("Level", "레벨"),
        [16522] = ("Name", "이름"),
        [16642] = ("Name", "이름"),
        [17383] = ("Name", "이름"),
        [18045] = ("Name", "이름"),
        [18973] = ("Name", "이름"),
        [19160] = ("Preferred Skill", "장착 스킬"),
        [19592] = ("Name", "이름"),
        [20033] = ("MDEF", "마·방"),
        [20339] = ("Name", "이름"),
        [21102] = ("Name", "이름"),
        [21552] = ("Level", "레벨"),
        [21553] = ("Name", "이름"),
        [14505] = ("Area", "지역"),
        [14506] = ("Back", "뒤로"),
        [14514] = ("Dungeon", "던전"),
        [14570] = ("Skill List", "스킬 목록"),
        [14832] = ("Close", "닫기"),
        [15256] = ("Close", "닫기"),
        [15751] = ("Close", "닫기"),
        [15766] = ("Show", "표시"),
        [15767] = ("Show", "표시"),
        [16106] = ("Language", "언어"),
        [16107] = ("Language", "언어"),
        [16383] = ("Action", "행동력"),
        [16460] = ("Action", "행동력"),
        [16489] = ("Action", "행동력"),
        [16675] = ("Close", "닫기"),
        [16680] = ("Quest", "퀘스트"),
        [17104] = ("Shortcut", "단축키"),
        [17421] = ("Quit Game", "게임 종료"),
        [17940] = ("Party", "파티"),
        [17962] = ("Skill List", "스킬 목록"),
        [18015] = ("Close", "닫기"),
        [18083] = ("Party", "파티"),
        [18492] = ("Close", "닫기"),
        [18493] = ("Skill List", "스킬 목록"),
        [18704] = ("Skill Filter", "스킬 필터"),
        [18967] = ("Inventory", "인벤토리"),
        [19191] = ("Close", "닫기"),
        [19302] = ("Back", "뒤로"),
        [19444] = ("Start Screen", "시작 화면"),
        [19510] = ("Statistics", "통계"),
        [19797] = ("Loop", "반복"),
        [19811] = ("Loop", "반복"),
        [19838] = ("Other", "기타"),
        [19843] = ("Dungeon", "던전"),
        [20536] = ("Level Up", "레벨 업"),
        [20591] = ("Action", "행동력"),
        [20592] = ("Action", "행동력"),
        [20593] = ("Action", "행동력"),
        [20594] = ("Action", "행동력"),
        [20610] = ("Load", "불러오기"),
        [20845] = ("Story Menu", "스토리 메뉴"),
        [21361] = ("Save", "저장"),
        [21370] = ("Close", "닫기"),
        [21439] = ("Level Up", "레벨 업"),
        [21564] = ("Routine Menu", "일과 메뉴"),
    },
    "sharedassets0" => new Dictionary<long, (string Old, string New)>
    {
        [490] = ("中文", "한국어"),
        [636] = ("Back", "뒤로"),
    },
    "manifest" => new Dictionary<long, (string Old, string New)>(),
    "raw-manifest" => new Dictionary<long, (string Old, string New)>(),
    "rect-manifest" => new Dictionary<long, (string Old, string New)>(),
    "int-manifest" => new Dictionary<long, (string Old, string New)>(),
    _ => throw new ArgumentException("scene must be level0, level1, sharedassets0, sharedassets1, manifest, raw-manifest, rect-manifest, or int-manifest"),
};

var rectPositions = new Dictionary<long, (float Old, float New)>();
var intFields = new Dictionary<long, (int Offset, int Old, int New)>();
var rawFields = new Dictionary<long, byte[]>();

if (args.Length == 4)
{
    if (scene == "rect-manifest")
    {
        foreach (var line in File.ReadLines(args[3]))
        {
            if (string.IsNullOrWhiteSpace(line))
                continue;
            var fields = line.Split('\t');
            if (fields.Length != 3)
                throw new InvalidDataException($"invalid rect manifest line: {line}");
            var pathId = long.Parse(fields[0], CultureInfo.InvariantCulture);
            var oldValue = float.Parse(fields[1], CultureInfo.InvariantCulture);
            var newValue = float.Parse(fields[2], CultureInfo.InvariantCulture);
            rectPositions.Add(pathId, (oldValue, newValue));
        }
    }
    else if (scene == "int-manifest")
    {
        foreach (var line in File.ReadLines(args[3]))
        {
            if (string.IsNullOrWhiteSpace(line))
                continue;
            var fields = line.Split('\t');
            if (fields.Length != 4)
                throw new InvalidDataException($"invalid int manifest line: {line}");
            var pathId = long.Parse(fields[0], CultureInfo.InvariantCulture);
            var offset = int.Parse(fields[1], CultureInfo.InvariantCulture);
            var oldValue = int.Parse(fields[2], CultureInfo.InvariantCulture);
            var newValue = int.Parse(fields[3], CultureInfo.InvariantCulture);
            intFields.Add(pathId, (offset, oldValue, newValue));
        }
    }
    else if (scene == "raw-manifest")
    {
        foreach (var line in File.ReadLines(args[3]))
        {
            if (string.IsNullOrWhiteSpace(line))
                continue;
            var fields = line.Split('\t');
            if (fields.Length != 2)
                throw new InvalidDataException($"invalid raw manifest line: {line}");
            rawFields.Add(long.Parse(fields[0], CultureInfo.InvariantCulture), Convert.FromBase64String(fields[1]));
        }
    }
    else if (scene != "manifest")
        throw new ArgumentException("a manifest is only valid with scene=manifest, scene=raw-manifest, scene=rect-manifest, or scene=int-manifest");
    else
    {
        foreach (var line in File.ReadLines(args[3]))
        {
            if (string.IsNullOrWhiteSpace(line))
                continue;
            var fields = line.Split('\t');
            if (fields.Length != 3)
                throw new InvalidDataException($"invalid manifest line: {line}");
            var pathId = long.Parse(fields[0]);
            var oldValue = Encoding.UTF8.GetString(Convert.FromBase64String(fields[1]));
            var newValue = Encoding.UTF8.GetString(Convert.FromBase64String(fields[2]));
            labels.Add(pathId, (oldValue, newValue));
        }
    }
}

var manager = new AssetsManager();
var instance = manager.LoadAssetsFile(input, false);
var file = instance.file;
var changed = 0;
if (scene == "raw-manifest")
{
    foreach (var info in file.AssetInfos)
    {
        if (!rawFields.TryGetValue(info.PathId, out var raw))
            continue;

        info.SetNewData(raw);
        Console.WriteLine($"path={info.PathId} raw bytes={raw.Length}");
        changed++;
    }
}
else if (scene == "int-manifest")
{
    foreach (var info in file.GetAssetsOfType(114))
    {
        if (!intFields.TryGetValue(info.PathId, out var field))
            continue;

        var reader = file.Reader;
        reader.Position = info.GetAbsoluteByteOffset(file);
        var raw = reader.ReadBytes(checked((int)info.ByteSize));
        if (raw.Length < field.Offset + 4)
            throw new InvalidDataException($"path {info.PathId} is too short for int field at {field.Offset}");

        var oldValue = BinaryPrimitives.ReadInt32LittleEndian(raw.AsSpan(field.Offset, 4));
        if (oldValue == field.New)
            continue;
        if (oldValue != field.Old)
            throw new InvalidDataException($"path {info.PathId} offset {field.Offset} expected {field.Old}, found {oldValue}");

        BinaryPrimitives.WriteInt32LittleEndian(raw.AsSpan(field.Offset, 4), field.New);
        info.SetNewData(raw);
        Console.WriteLine($"path={info.PathId} offset={field.Offset} {oldValue} -> {field.New}");
        changed++;
    }
}
else if (scene == "rect-manifest")
{
    foreach (var info in file.GetAssetsOfType(224))
    {
        if (!rectPositions.TryGetValue(info.PathId, out var position))
            continue;

        var reader = file.Reader;
        reader.Position = info.GetAbsoluteByteOffset(file);
        var raw = reader.ReadBytes(checked((int)info.ByteSize));
        const int anchoredPositionXOffset = 84;
        if (raw.Length < anchoredPositionXOffset + 4)
            throw new InvalidDataException($"path {info.PathId} is too short for RectTransform");

        var oldValue = BitConverter.Int32BitsToSingle(BinaryPrimitives.ReadInt32LittleEndian(raw.AsSpan(anchoredPositionXOffset, 4)));
        if (Math.Abs(oldValue - position.New) < 0.0001f)
            continue;
        if (Math.Abs(oldValue - position.Old) >= 0.0001f)
            throw new InvalidDataException($"path {info.PathId} expected x={position.Old.ToString(CultureInfo.InvariantCulture)}, found {oldValue.ToString(CultureInfo.InvariantCulture)}");

        BinaryPrimitives.WriteInt32LittleEndian(raw.AsSpan(anchoredPositionXOffset, 4), BitConverter.SingleToInt32Bits(position.New));
        info.SetNewData(raw);
        Console.WriteLine($"path={info.PathId} x={oldValue.ToString(CultureInfo.InvariantCulture)} -> {position.New.ToString(CultureInfo.InvariantCulture)}");
        changed++;
    }
}
else
{
    foreach (var info in file.GetAssetsOfType(114))
    {
        if (!labels.TryGetValue(info.PathId, out var label))
            continue;

        var reader = file.Reader;
        reader.Position = info.GetAbsoluteByteOffset(file);
        var raw = reader.ReadBytes(checked((int)info.ByteSize));
        if (raw.Length < 92)
            throw new InvalidDataException($"path {info.PathId} is too short for serialized text");

        var fieldOffset = 88;
        var oldLength = BinaryPrimitives.ReadInt32LittleEndian(raw.AsSpan(fieldOffset, 4));
        var oldEnd = checked(fieldOffset + 4 + oldLength);
        if (oldLength < 0 || oldEnd > raw.Length)
            throw new InvalidDataException($"path {info.PathId} has an invalid serialized string length");

        var oldValue = Encoding.UTF8.GetString(raw, fieldOffset + 4, oldLength);
        if (oldValue == label.New)
            continue;
        if (oldValue != label.Old)
            throw new InvalidDataException($"path {info.PathId} expected {label.Old}, found {oldValue}");

        var encoded = Encoding.UTF8.GetBytes(label.New);
        var oldPaddedEnd = checked((oldEnd + 3) & ~3);
        var newPaddedEnd = checked(((fieldOffset + 4 + encoded.Length) + 3) & ~3);
        var patched = new byte[raw.Length - (oldPaddedEnd - (fieldOffset + 4)) + (newPaddedEnd - (fieldOffset + 4))];
        Buffer.BlockCopy(raw, 0, patched, 0, fieldOffset);
        BinaryPrimitives.WriteInt32LittleEndian(patched.AsSpan(fieldOffset, 4), encoded.Length);
        Buffer.BlockCopy(encoded, 0, patched, fieldOffset + 4, encoded.Length);
        Buffer.BlockCopy(raw, oldPaddedEnd, patched, newPaddedEnd, raw.Length - oldPaddedEnd);
        info.SetNewData(patched);
        Console.WriteLine($"path={info.PathId} {oldValue} -> {label.New}");
        changed++;
    }
}

if (changed == 0)
    throw new InvalidOperationException("no scene labels changed");

using var writer = new AssetsFileWriter(output);
file.Write(writer, 0);
Console.WriteLine($"patched={changed} output={output} bytes={new FileInfo(output).Length}");
