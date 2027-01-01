"""tools/prepare_voljang.py, on made-up files."""

import json
import struct
import zlib
from pathlib import Path

import pytest
from fix_weapon_models import ENTRY, SIZE, fix_archive
from prepare_voljang import (
    ARENA,
    BOSS,
    BOSSES,
    CARVES,
    DORA_G,
    DORA_HIGH,
    DORA_LOW,
    LINK,
    MESSAGE,
    PARTS,
    PAY,
    PEAK,
    PEAK_SPOT,
    QUEST,
    REWARDS,
    ROWS,
    RUINS,
    SOUNDS,
    SPOT,
    SUPPLIES,
    TEXTURE,
    VARU_LOW,
    VOLCANO,
    VOLJANG,
    ZINOGRE,
    alone_archive,
    change,
    entries,
    pack,
    pair_archive,
    prepared,
    road_archive,
)
from test_fix_weapon_models import archive

CONTENT = Path(__file__).resolve().parent.parent / "content"


def parts(*rows: tuple[int, int]) -> bytes:
    data = bytearray(ROWS)
    data[:4], data[8] = b"DTP\0", len(rows)
    for part, hits in rows:
        data += bytes((part, hits, hits, 0))
    return bytes(data) + b"rest"


def text(*fields: str) -> bytes:
    label, body = b"questData_1", ("\0".join(fields) + "\0").encode()
    head = struct.pack("<4s20x4I", b"GMD\0", len(fields), 0, len(body), len(label))
    return head + label + b"\0" + body


def test_each_broken_part_gets_its_reward_slot() -> None:
    before = parts((0, 2), (2, 1), (1, 1), (6, 2))
    after = change("em111", PARTS, before)
    assert [after[ROWS + 4 * i + 3] for i in range(4)] == [1, 2, 2, 3]
    assert [i for i, (a, b) in enumerate(zip(before, after, strict=True)) if a != b] == [
        ROWS + 4 * i + 3 for i in range(4)
    ]


def test_another_monster_is_refused() -> None:
    with pytest.raises(ValueError, match="Voljang"):
        change("em001", PARTS, parts((0, 2), (3, 1)))
    with pytest.raises(ValueError, match="Voljang"):
        change("em001", PARTS, b"none")


def test_quest_text_changes_and_the_game_s_own_lines_stay() -> None:
    before = text("t", "c", "d", "No sub", "o", "Time up", "None")
    after = change("spa\\quest\\questData_11000011_spa", MESSAGE, before)
    start = 41 + struct.unpack_from("<I", after, 36)[0]
    assert struct.unpack_from("<I", after, 32)[0] == len(after) - start
    fields = after[start:].decode().split("\0")
    assert (fields[3], fields[5], fields[6], fields[7]) == ("No sub", "Time up", "None", "")
    assert fields[4] == "Abate un Voljang" and "\r\n" in fields[2]
    with pytest.raises(ValueError, match="quest text"):
        change("questData_11000011_spa", MESSAGE, text("t", "c"))


def test_quest_ranks_change_and_nothing_else() -> None:
    def ranks(number: int, map_id: int, *ranks: int) -> bytes:
        return struct.pack("<12xI4xB84x3B111x", number, map_id, *ranks)

    for number, theirs, ours in (
        (11000011, (16, 47, 69, 62), (19, 30, 69, 62)),
        (11000012, (16, 80, 122, 118), (19, 52, 105, 118)),
        (11000001, (70, 24, 26, 20), (70, 10, 20, 20)),
        (11020013, (72, 24, 26, 20), (72, 24, 26, 20)),
        (11000008, (16, 24, 26, 20), (PEAK, 10, 20, 20)),
        (11000009, (16, 47, 69, 62), (PEAK, 30, 69, 62)),
        (11000007, (16, 80, 122, 118), (PEAK, 52, 105, 118)),
        (11000013, (ARENA, 24, 26, 20), (ARENA, 10, 20, 20)),
        (11000014, (ARENA, 47, 69, 62), (ARENA, 30, 69, 62)),
        (11000015, (ARENA, 80, 122, 118), (ARENA, 52, 105, 118)),
    ):
        after = change("questData_x", QUEST, ranks(number, *theirs))
        assert after == ranks(number, *ours)
        assert change("questData_x", QUEST, after) == after
    with pytest.raises(ValueError, match="quest data"):
        change("questData_11000012", QUEST, ranks(11000012, 16, 80, 7, 118))


def test_an_archive_with_nothing_of_voljang_is_refused() -> None:
    with pytest.raises(ValueError, match="nothing to change"):
        prepared("arc/x.arc", archive((5, b"other")))


def test_archive_keeps_the_rest_and_the_new_size() -> None:
    raw = parts((0, 2), (2, 1), (1, 1), (6, 2))
    before = archive((5, b"other"), (PARTS, raw))
    after = fix_archive(before, lambda _name, kind, data: data + b"++" if kind == PARTS else data)
    head = 8 if before[8] else 12
    for i, (old, new) in enumerate(((b"other", b"other"), (raw, raw + b"++"))):
        _, size, flags, at = struct.unpack_from("<4I", after, head + ENTRY * i + 64)
        assert zlib.decompress(after[at : at + size]) == new and flags & SIZE == len(new), old


def quest(number: int, *monsters: tuple[int, int, int]) -> bytes:
    data = bytearray(369)
    struct.pack_into("<I", data, 12, number)
    for i, (monster, health, attack) in enumerate(monsters):
        struct.pack_into("<HB2x2B", data, BOSSES + BOSS * i, monster, 0, health, attack)
    return bytes(data)


def test_voljang_s_quests_go_to_the_volcano_with_cool_drinks() -> None:
    after = change("questData_11000012", QUEST, quest(11000012, (VOLJANG, 80, 122)))
    assert after[20] == VOLCANO
    place = change("quest\\boss\\setEmMain\\b_m16em111_00", SPOT, bytes(32))
    assert struct.unpack_from("<3f", place, 0x14) == (226.0, -23.0, 2647.0)
    assert change("b_m00em000_00", SPOT, bytes(32)) == bytes(32)
    box = struct.pack("<8x2H", 1716, 3) + bytes(156)
    after = change("supp_11000011", SUPPLIES, box)
    assert struct.unpack_from("<12H", after, 8) == (1716, 3, *(23, 1) * 4, 0, 0)
    assert change("supp_11000011", SUPPLIES, after) == after


def test_a_quest_with_both_monsters() -> None:
    lines = text("t", "c", "d", "No sub", "o", "Time up", "None").replace(b"questData_1\0", b"")
    lines = lines[:36] + struct.pack("<I", 0) + b"\0" + lines[40:]
    name = "questData_11000011"
    his = struct.pack("<8x2B14x", 1, 1) + struct.pack("<H2B", 1240, 1, 100)
    voljang = pack(
        {
            "quest\\boss\\setEmMain\\b_m16em111_00": (SPOT, bytes(32)),
            f"loc\\quest\\questData\\{name}": (QUEST, quest(11000011, (VOLJANG, 47, 69))),
            "loc\\quest\\questLink\\questLink_11000011": (
                LINK,
                bytes(192) + b"rem_800011" + b"rem_900011",
            ),
            "quest\\rem\\rem_700011": (REWARDS, b"his"),
            "quest\\rem\\rem_800011": (REWARDS, bytes(28)),
            "quest\\rem\\rem_900011": (REWARDS, bytes(28)),
            f"spa\\quest\\questData\\{name}_spa": (MESSAGE, lines),
            "quest\\supp\\supp_11000011": (SUPPLIES, bytes(168)),
        }
    )
    zinogre = pack(
        {
            "quest\\boss\\setEmMain\\b_m70em057_11": (SPOT, bytes(32)),
            "loc\\quest\\questData\\q": (QUEST, quest(11000002, (ZINOGRE, 47, 69))),
            "quest\\rem\\rem_700002": (REWARDS, his.ljust(184, b"\0")),
        }
    )
    number = 11020011
    files = pair_archive(voljang, zinogre, number)
    assert not any("11000011" in name for name in files)
    assert "quest\\supp\\supp_11020011" in files
    assert "quest\\boss\\setEmMain\\b_m70em057_11" in files
    # each monster has its own row of rewards, his with High Rank materials
    assert files["quest\\rem\\rem_700011"][1] == b"his"
    row = struct.pack("<H2B", 1239, 1, 100)
    assert files["quest\\rem\\rem_820011"][1][24:28] == row
    # and four that are always given, as the game rolls the second row less
    fixed = files["quest\\rem\\rem_920011"][1]
    assert (len(fixed), fixed[8:24]) == (184, bytes([3, 1] * 4 + [0] * 8))
    assert fixed[24:].rstrip(b"\0") == (row + b"\0\0\0\xff") * 4
    assert files["loc\\quest\\questLink\\questLink_11020011"][1].endswith(b"rem_820011rem_920011")
    data = files["loc\\quest\\questData\\questData_11020011"][1]
    assert struct.unpack_from("<I", data, 12)[0] == number
    # Zinogre waits: a quest with waves, hunt all, one monster at a time
    assert (data[16], data[20], data[29], data[178]) == (5, RUINS, 0, 0)
    assert data[31:40] == b"\3" + bytes(8)
    assert [data[BOSSES + BOSS * i + 5 : BOSSES + BOSS * i + 7] for i in (0, 1)] == [
        b"\x24\x45"
    ] * 2
    assert data[179:189] == bytes(10)
    assert struct.unpack_from("<9I", data, 49) == PAY[11020011]
    assert b"Voljang" in files["spa\\quest\\questData\\questData_11020011_spa"][1]
    assert [(n, k, d) for n, (k, d) in files.items()] == entries(pack(files))
    with pytest.raises(ValueError, match="quest data"):
        pair_archive(pack({"q": (QUEST, quest(1, (5, 1, 1)))}), zinogre, 11020011)


def test_a_road_of_three_monsters_one_after_another() -> None:
    number = 11020016
    kinds = {11000002: (ZINOGRE, "b_m70em057_11"), 11000011: (VOLJANG, "b_m16em111_00")}
    kinds[11000009] = (0x96E, "b_m16em110_09")
    archives = {}
    for source, (monster, place) in kinds.items():
        lanes = [f"rem_{lane}{source % 10**5:05}" for lane in (7, 8, 9)]
        links = bytes(192) + "".join(lanes).encode()
        pay = struct.pack("<8x2B14x", 1, 2) + struct.pack("<H2BH2B", source % 1000, 1, 90, 7, 1, 10)
        archives[source] = pack(
            {
                f"quest\\boss\\setEmMain\\{place}": (SPOT, bytes(32)),
                "quest\\boss\\setEmMain\\b_m00em000_00": (SPOT, bytes(32)),
                f"loc\\quest\\questData\\questData_{source}": (
                    QUEST,
                    quest(source, (monster, 47, 69)),
                ),
                f"loc\\quest\\questLink\\questLink_{source}": (LINK, links),
                **{f"quest\\rem\\{x}": (REWARDS, pay.ljust(184, b"\0")) for x in lanes},
            }
        )
    files = road_archive(archives, number)
    assert not any(str(source) in name for source in kinds for name in files)
    data = files[f"loc\\quest\\questData\\questData_{number}"][1]
    assert (data[16], data[20], data[29], data[178]) == (5, RUINS, 0, 0)
    assert data[31:40] == b"\3" + bytes(8)
    found = [struct.unpack_from("<HB2x2B", data, BOSSES + BOSS * i) for i in range(4)]
    assert found == [(monster, 0, 36, 69) for monster, _ in kinds.values()] + [(0, 0, 0, 0)]
    links = files[f"loc\\quest\\questLink\\questLink_{number}"][1]
    assert [links[12 + 20 * i :][:13].decode() for i in range(3)] == [x for _, x in kinds.values()]
    assert links.endswith(b"rem_720016rem_820016rem_920016")
    # the same chance of each monster's things, and one of each always
    rolled, always = (files[f"quest\\rem\\rem_{x}20016"][1] for x in (7, 9))
    rows = [struct.unpack_from("<H2B", rolled, 24 + 4 * i) for i in range(6)]
    assert [rows[i][2] + rows[i + 1][2] for i in (0, 2, 4)] == [34, 33, 33]
    assert always[8:24] == bytes([3, 2] * 3 + [0] * 10)


def test_zinogre_gives_the_materials_of_each_rank() -> None:
    rows = struct.pack("<26x2BH2BH4B", 12, 1, 1240, 68, 1, 1251, 255, 255, 0, 0)
    high = change("enemy\\hagi\\hagi_s2_em057_11", CARVES, rows)
    assert struct.unpack("<26x2BH2BH4B", high) == (12, 1, 1239, 68, 1, 1250, 255, 255, 0, 0)
    low = change("enemy\\hagi\\hagi_s1_em057_11", CARVES, rows)
    assert struct.unpack("<26x2BH2BH4B", low) == (12, 1, 1238, 68, 1, 1250, 255, 255, 0, 0)
    assert change("enemy\\hagi\\hagi_s4_em057_11", CARVES, rows) == rows
    pay = struct.pack("<24xH2BH2B", 1240, 1, 30, 1256, 1, 4)
    for number, plate in (("1", 1255), ("2", 1256), ("3", 1256)):
        after = change(f"quest\\rem\\rem_70000{number}", REWARDS, pay)
        assert struct.unpack("<24xH2BH2B", after) == (1237 + int(number), 1, 30, plate, 1, 4)


def test_doragyurosu_gives_the_materials_of_each_rank() -> None:
    items = json.loads((CONTENT / "item" / "doragyurosu.json").read_text(encoding="utf-8"))
    rarity = {item["id"]: item["rarity"] for item in items["items"]}
    low, high, g_rank = (
        {number for number, value in rarity.items() if value in rarities}
        for rarities in ((3,), (6,), (7, 8))
    )
    assert set(DORA_LOW.values()) == low
    assert high < set(DORA_HIGH.values()) <= high | low
    assert set(DORA_G.values()) == g_rank
    rows = struct.pack("<26x2BH", 22, 1, 24351)
    pay = struct.pack("<24xH2B", 26114, 1, 22)
    for rank, body, quest_, items_ in (
        ("low", 1, 8, DORA_LOW),
        ("high", 2, 9, DORA_HIGH),
        ("g", 4, 7, DORA_G),
    ):
        carve = change(f"enemy\\hagi\\hagi_s{body}_em110_09", CARVES, rows)
        assert struct.unpack("<26x2BH", carve) == (22, 1, items_[24351]), rank
        paid = change(f"quest\\rem\\rem_70000{quest_}", REWARDS, pay)
        assert struct.unpack("<24xH2B", paid) == (items_[26114], 1, 22), rank


def test_varusaburosu_keeps_his_blood_and_gem_out_of_low_rank() -> None:
    low_rank, fang = 3, 31184
    items = json.loads((CONTENT / "item" / "varusaburosu.json").read_text(encoding="utf-8"))
    rarity = {item["id"]: item["rarity"] for item in items["items"]}
    assert {number for number, value in rarity.items() if value > low_rank} == set(VARU_LOW)
    assert {rarity[number] for number in VARU_LOW.values()} == {low_rank}
    rows = struct.pack("<26x2BH", 5, 1, 31186)
    low = change("enemy\\hagi\\hagi_s1_em007_11", CARVES, rows)
    assert struct.unpack("<26x2BH", low) == (5, 1, 31188)
    pay = struct.pack("<24xH2B", 31185, 1, 15)
    assert struct.unpack("<24xH2B", change("quest\\rem\\rem_700013", REWARDS, pay))[0] == fang
    for name, kind, data in (
        ("enemy\\hagi\\hagi_s2_em007_11", CARVES, rows),
        ("quest\\rem\\rem_700014", REWARDS, pay),
        ("enemy\\dt_base\\em007_11_dtbparts", PARTS, parts((6, 2))),
    ):
        assert change(name, kind, data) == data


def test_doragyurosu_stands_on_the_peak_and_keeps_its_breaks() -> None:
    place = change("quest\\boss\\setEmMain\\b_m16em110_09", SPOT, bytes(32))
    assert struct.unpack_from("<3f", place, 0x14) == PEAK_SPOT
    slots = parts((0, 2), (5, 2))
    assert change("enemy\\dt_base\\em110_09_dtbparts", PARTS, slots) == slots


@pytest.mark.parametrize("number", [11000001, 11000008, 11000013])
def test_quests_away_from_the_heat_get_no_cool_drinks(number: int) -> None:
    box = struct.pack("<8x2H", 1716, 3) + bytes(156)
    assert change(f"quest\\supp\\supp_{number}", SUPPLIES, box) == box


def test_doragyurosu_s_pale_tones_come_down_and_his_reds_stay() -> None:
    head = b"TEX\0" + bytes(8) + bytes([1, 7, 1, 0]) + struct.pack("<II", 12, 0)
    skin = head + bytes([255, 255, 255, 9, 240, 60, 0, 8, 200, 180, 100, 7])
    name = "enemy\\em110\\em110_09\\tex\\em110_09_"
    assert change(name + "04", TEXTURE, skin) == head + bytes(
        [166, 166, 166, 9, 240, 60, 0, 8, 173, 155, 86, 7]
    )
    assert change(name + "06", TEXTURE, skin) == skin  # his flash
    assert change("effect\\frontier_em110_09\\t0", TEXTURE, skin) == skin
    with pytest.raises(ValueError, match="texture"):
        change(name + "04", TEXTURE, skin[:14] + b"\2" + skin[15:])


def test_the_rock_doragyurosu_shatters_is_stone() -> None:
    head = b"TEX\0" + bytes(8) + bytes([1, 7, 1, 0]) + struct.pack("<II", 8, 0)
    rock = change("effect\\frontier_em110_09\\t2", TEXTURE, head + bytes([255] * 4 + [180] * 4))
    assert rock == head + bytes([104, 96, 84, 255, 26, 24, 21, 180])


def test_a_quest_archive_must_be_whole_and_voljang_s() -> None:
    archive = bytearray(pack({"q": (QUEST, quest(11000012, (5, 1, 1)))}))
    with pytest.raises(ValueError, match="quest data"):
        alone_archive(bytes(archive), 11020013)
    (at,) = struct.unpack_from("<I", archive, (8 if archive[8] else 12) + 76)
    archive[at] = 0
    with pytest.raises(ValueError, match="compressed"):
        entries(bytes(archive))


def test_voljang_alone_in_the_volcanic_arena() -> None:
    name = "loc\\quest\\questData\\questData_11000012"
    link = b"\0questData_11000012\0"
    voljang = pack(
        {
            "quest\\boss\\setEmMain\\b_m16em111_00": (SPOT, bytes(32)),
            name: (QUEST, quest(11000012, (VOLJANG, 80, 122))),
            "loc\\quest\\questLink\\questLink_11000012": (LINK, link),
            "quest\\supp\\supp_11000012": (SUPPLIES, bytes(168)),
        }
    )
    number = 11020013
    files = alone_archive(voljang, number)
    data = files[name.replace("11000012", "11020013")][1]
    assert (struct.unpack_from("<I", data, 12)[0], data[20]) == (number, ARENA)
    assert data[BOSSES + 5 : BOSSES + 7] == bytes((80, 105))
    link = files["loc\\quest\\questLink\\questLink_11020013"][1]
    assert link == b"\0questData_11020013\0"
    assert "quest\\supp\\supp_11020013" in files  # the link asks for it: else the blue box is empty


def requests(count: int, limit: int = 1) -> bytes:
    """A .srqr as the old converter wrote it, with one row for each sound."""
    end = 52 + 132 * count
    head = struct.pack("<4sII20x5I", b"SRQR", 5, count, end, *[end + 32] * 4)
    table = b"".join(
        struct.pack("<H10xBx3hBBxxB107x", 4096 + i, 0, 0, 0, 1, 100, 1, limit) for i in range(count)
    )
    return head + table + struct.pack("<I28s", end + 4, b"sound")


def test_sounds_get_frontiers_groups_and_limits() -> None:
    made = change("sound\\se\\em\\em057_11\\plus", SOUNDS, requests(100))
    rows = [made[52 + 132 * i : 184 + 132 * i] for i in range(200)]
    seen = [
        (struct.unpack_from("<H", x)[0], x[12], struct.unpack_from("<3h", x, 14), x[20], x[24])
        for x in rows
    ]
    assert seen[42] == (4096 + 42, 1, (0x4606, 0, 0), 50, 22)
    assert seen[142] == (4096 + 256 + 42, 2, (0x4606, 146, 0), 50, 22)
    assert seen[199] == (4096 + 256 + 99, 2, (0x4606, 146, 30), 55, 1)
    end = 52 + 132 * 200
    assert struct.unpack_from("<I", made, 8) == (200,)
    assert struct.unpack_from("<5I", made, 32) == (end, *[end + 32] * 4)
    assert made[end:] == struct.pack("<I28s", end + 4, b"sound") and len(made) == end + 32

    base = change("sound\\se\\em\\em111_00\\base", SOUNDS, requests(100))
    assert struct.unpack_from("<I", base, 8) == (100,)
    assert base[52 + 12] == 0 and struct.unpack_from("<3h", base, 66) == (6, 158, 0)
    other = requests(100)
    assert change("sound\\se\\em\\em007_11\\base", SOUNDS, other) == other
    assert change("sound\\se\\em\\em057_11\\plus", SOUNDS, made) == made  # right already
    with pytest.raises(ValueError, match="sound requests"):
        change("sound\\se\\em\\em057_11\\plus", SOUNDS, requests(100, 22))
