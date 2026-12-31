"""tools/prepare_four.py, on made-up files."""

import json
import struct
from pathlib import Path

import pytest
from prepare_four import (
    AMMO,
    ARCHIVES,
    AREA,
    BREAK_COUNT,
    CARVED,
    CORPSE_SPOT,
    FORT_AREA,
    G1,
    G1_REWARDS,
    HIGH,
    HUNTERS,
    LOW,
    PAID,
    PLACES,
    QUESTS,
    SPECIES,
    TAIL_SPOT,
    TEXTS,
    G,
    by_number,
    change,
    quest_archive,
    rewards,
    with_ammo,
)
from prepare_voljang import (
    ALWAYS,
    BOSSES,
    CARVES,
    FULL,
    LINK,
    MESSAGE,
    MONEY,
    PARTS,
    QUEST,
    REWARDS,
    ROWS,
    SPOT,
    SUPPLIES,
    SUPPLY_COUNT,
    SUPPLY_ROWS,
    entries,
    pack,
)
from test_prepare_voljang import parts, text

CONTENT = Path(__file__).resolve().parent.parent / "content"
RARITIES = {LOW: {3}, HIGH: {5, 6}, G: {7, 8}}
QUEST_SIZE, TABLE_SIZE = 369, 184
LANGUAGES = ("eng", "fre", "ger", "ita", "spa", "chT", "chS")


def rarity(monster: str) -> dict[int, int]:
    file = json.loads((CONTENT / "item" / f"{monster}.json").read_text(encoding="utf-8"))
    return {item["id"]: item["rarity"] for item in file["items"]}


def data(number: int, star: int, on_map: int, rank: int) -> bytes:
    out = bytearray(QUEST_SIZE)
    struct.pack_into("<I", out, 12, number)
    out[18], out[20] = star, on_map
    out[46:49] = out[165:168] = bytes([rank]) * 3
    out[BOSSES + 12] = rank
    return bytes(out)


def source(number: int, name: str, on_map: int) -> list[tuple[str, int, bytes]]:
    lanes = [f"rem_{lane}{number % 10**5:05}" for lane in (7, 8, 9)]
    files = {
        f"loc\\quest\\questData\\questData_{number}": (QUEST, data(number, 14, on_map, 4)),
        f"loc\\quest\\questLink\\questLink_{number}": (LINK, "".join(lanes).encode()),
        f"quest\\boss\\setEmMain\\b_m80{name}": (SPOT, bytes(48)),
        "quest\\boss\\setEmMain\\b_m00em000_00": (SPOT, bytes(48)),
        f"quest\\supp\\supp_{number}": (SUPPLIES, b"theirs"),
        **{f"quest\\rem\\{lane}": (REWARDS, bytes(TABLE_SIZE)) for lane in lanes},
        **{f"{x}\\quest\\questData_{number}_{x}": (MESSAGE, text(*"abcdefg")) for x in LANGUAGES},
    }
    return entries(pack(files))


def model(number: int, star: int, rank: int) -> list[tuple[str, int, bytes]]:
    files = {
        f"loc\\quest\\questData\\questData_{number}": (QUEST, data(number, star, 73, rank)),
        f"quest\\supp\\supp_{number}": (SUPPLIES, bytes(SUPPLY_ROWS + 4 * SUPPLY_COUNT)),
        **{
            f"{x}\\quest\\questData_{number}_{x}": (
                MESSAGE,
                text("t", "c", "d", "No sub", "o", "Time up", "None"),
            )
            for x in LANGUAGES
        },
    }
    return entries(pack(files))


def test_a_low_rank_quest_is_made_from_the_g_rank_one() -> None:
    number = 11020023
    files = quest_archive(source(11026043, "em160_00", 80), number, model(11000013, 3, 1))
    assert not any("11026043" in name or "26043" in name for name in files)
    made = files[f"loc\\quest\\questData\\questData_{number}"][1]
    assert struct.unpack_from("<I", made, 12)[0] == number
    assert (made[18], made[46], made[165], made[BOSSES + 12]) == (3, 1, 1, 1)
    assert (made[105], made[106], made[107]) == (2, 22, 100)
    assert struct.unpack_from("<9I", made, MONEY) == (1500, 0, 15000, 0, 1500, 0, 0, 840, 0)
    links = files[f"loc\\quest\\questLink\\questLink_{number}"][1]
    assert links == b"rem_720023rem_820023rem_920023"
    # the monster waits where the siege weapons are, with ammunition for four hunters
    assert files["quest\\boss\\setEmMain\\b_m80em160_00"][1][AREA] == FORT_AREA
    assert not any(files["quest\\boss\\setEmMain\\b_m00em000_00"][1])
    assert files[f"quest\\supp\\supp_{number}"][1].count(AMMO) == HUNTERS
    fields = files[f"spa\\quest\\questData_{number}_spa"][1].decode().split("\0")
    assert "No sub" in fields and "Time up" not in fields and "None" in fields


def test_a_g_rank_quest_keeps_the_pack_s_numbers_and_is_played_by_day() -> None:
    number = 11021101
    files = quest_archive(source(number, "em210_00", 178), number, model(11000015, 14, 4))
    made = files[f"loc\\quest\\questData\\questData_{number}"][1]
    assert (made[18], made[20], made[105], made[BOSSES + 12]) == (14, 78, 0, 4)
    assert not files["quest\\boss\\setEmMain\\b_m80em210_00"][1][AREA]
    assert AMMO not in files[f"quest\\supp\\supp_{number}"][1]
    with pytest.raises(ValueError, match="quest data"):
        quest_archive(source(11021102, "em210_00", 78), number, model(11000015, 14, 4))


def test_an_espinas_waits_on_zzf_s_map_and_its_rewards_follow_the_quest() -> None:
    old, number = 41500005, 11020029
    files = [
        (name.replace("rem_", "rem_41505").replace("00005", ""), kind, content)
        for name, kind, content in source(old, "em181_15", 73)
        if kind == REWARDS
    ] + [
        (name, kind, b"rem_415057rem_530034" if kind == LINK else content)
        for name, kind, content in source(old, "em181_15", 73)
        if kind != REWARDS
    ]
    made = quest_archive(by_number(files), number, model(11000013, 3, 1))
    assert {name for name, (kind, _) in made.items() if kind == REWARDS} == {
        f"quest\\rem\\rem_{lane}20029" for lane in (7, 8, 9)
    }
    assert made[f"loc\\quest\\questLink\\questLink_{number}"][1] == b"rem_720029rem_000000"
    on_map, area, spot = PLACES["orange_espinas"]
    assert made[f"loc\\quest\\questData\\questData_{number}"][1][20] == on_map
    waits = made["quest\\boss\\setEmMain\\b_m80em181_15"][1]
    assert struct.unpack_from("<I", waits, AREA) == (area,)
    assert struct.unpack_from("<3f", waits, 20) == spot


def test_every_quest_pays_the_materials_of_its_rank() -> None:
    assert set(PAID) == {(quest.monster, quest.rank) for quest in QUESTS.values()}
    for (monster, rank), rows in PAID.items():
        rarities = rarity(monster)
        assert {rarities[item] for item, *_ in rows} <= RARITIES[rank]
        table = rewards(bytes(TABLE_SIZE), rows, 1)
        assert len(table) == TABLE_SIZE and table[8:10] == bytes((1, len(rows)))
    assert (
        rewards(bytes(TABLE_SIZE), ((50000, 1, FULL),), ALWAYS)[24:32]
        == b"\x50\xc3\1\x64\0\0\0\xff"
    )
    with pytest.raises(ValueError, match="add up"):
        rewards(bytes(TABLE_SIZE), ((50000, 1, 99),), 1)


def test_every_body_gives_the_materials_of_its_rank() -> None:
    for (monster, rank), changed in CARVED.items():
        rarities = rarity(monster)
        assert {rarities[item] for item in changed.values()} <= RARITIES[rank]
    rows = struct.pack("<26x2BH2BH4B", 12, 1, 29630, 68, 1, 29634, 255, 255, 0, 0)
    for name, items in (("s0", (50000, 50002)), ("s2", (29630, 29634)), ("s4", (29636, 29640))):
        after = change("inagami", f"enemy\\hagi\\hagi_{name}_em129_00", CARVES, rows)
        assert struct.unpack("<26x2BH2BH4B", after)[2:6:3] == items
    assert change("inagami", "other", QUEST, rows) == rows
    with pytest.raises(ValueError, match="carves"):
        change("keoaruboru", "enemy\\hagi\\hagi_s0_em160_00", CARVES, rows)


def test_each_part_of_inagami_gets_its_reward_slot() -> None:
    before = parts(*((part, 2) for part in (0, 2, 3, 4, 5, 6)))
    after = change("inagami", "em129_00_dtbparts", PARTS, before)
    assert [after[ROWS + 4 * i + 3] for i in range(6)] == [2, 3, 3, 3, 3, 1]
    assert change("keoaruboru", "em160_00_dtbparts", PARTS, before) == before
    with pytest.raises(ValueError, match="parts table"):
        change("inagami", "em129_00_dtbparts", PARTS, parts((0, 2)))


def test_the_head_and_the_wings_of_disufiroa_pay_their_break() -> None:
    theirs = b"DTP\0".ljust(ROWS, b"\0") + TAIL_SPOT + CORPSE_SPOT + bytes(24)
    made = change("disufiroa", "em107_00_dtbparts", PARTS, theirs)
    assert made[ROWS:].startswith(bytes((0, 2, 2, 1, 1, 2, 2, 2)) + TAIL_SPOT)
    assert (made[BREAK_COUNT], len(made)) == (2, len(theirs) + 8)
    with pytest.raises(ValueError, match="parts table"):
        change("disufiroa", "em107_00_dtbparts", PARTS, made)


def test_a_full_blue_box_gets_no_ammunition() -> None:
    full = b"\1" * (SUPPLY_ROWS + 4 * SUPPLY_COUNT)
    assert with_ammo(full) == full


def test_every_quest_has_its_texts_and_its_row() -> None:
    for monster in ARCHIVES:
        mine = {number for number, quest in QUESTS.items() if quest.monster == monster}
        texts = json.loads((TEXTS / f"{monster}.json").read_text(encoding="utf-8"))
        table = json.loads((CONTENT / "quest" / f"{monster}.json").read_text(encoding="utf-8"))
        assert {int(number) for number in texts} == mine
        assert {quest["quest_id"] for quest in table["quests"]} == mine


def test_a_g_rank_quest_keeps_its_star_under_another_number() -> None:
    files = quest_archive(source(41500004, "em180_15", 71), 11020027, model(11000015, 13, 4))
    g3 = files["loc\\quest\\questData\\questData_11020027"][1]
    assert (g3[18], struct.unpack_from("<I", g3, MONEY)[0]) == (14, 2200)  # the made-up source's


def test_elzelion_s_quests_come_from_disufiroa_s() -> None:
    files = source(11023602, "em107_00", 72)
    links = f"loc\\quest\\questLink\\questLink_{11023602}"
    files = [(n, k, d + b"b_m72em107_00" if n == links else d) for n, k, d in files]
    number = 11020037
    made = quest_archive(files, number, model(11000015, 13, 4))
    data = made[f"loc\\quest\\questData\\questData_{number}"][1]
    assert [struct.unpack_from("<H", data, at)[0] for at in SPECIES] == [166, 166]
    assert (data[18], data[20], data[165:168]) == (G1, PLACES["elzelion"][0], G1_REWARDS)
    assert made[f"loc\\quest\\questLink\\questLink_{number}"][1].endswith(b"b_m72em166_00")
    assert struct.unpack_from("<I", made["quest\\boss\\setEmMain\\b_m80em166_00"][1], AREA) == (1,)
    own = quest_archive(files, 11020040, model(11000015, 13, 4))
    data = own["loc\\quest\\questData\\questData_11020040"][1]
    assert (data[18], data[20]) == (14, PLACES["disufiroa"][0])
