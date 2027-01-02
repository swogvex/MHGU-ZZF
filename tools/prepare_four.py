"""Make the quests of 0.7.29's monsters from the player's own files.

usage: python prepare_four.py <a pack's nativeNX folder> <player-files nativeNX folder> <output>

Run it once for each pack: the one of Inagami, Hyujikiki, Toa Tesukatora and
Keoaruboru, the one of the three Espinas, Disufiroa's, and what ZZF's patches in sdk build for Shen
Gaoren, for Yama Tsukami and for Zerureusu: one High Rank quest each, and ZZF adds the other ranks.
Only the quests of that pack are made.
The first one has seven quests, High and G Rank only, with Chinese texts. ZZF adds seven:
each monster in Low Rank and the last three in High Rank. The second folder is ZZF's own player
files: from Varusaburosu's quests come the texts the game writes in each language and what the blue
box holds.
Each rank pays its own materials (content/item), in the quest, the carves and the breaks (Inagami's
and Disufiroa's paid nothing). The quests at night are played by day, and Keoaruboru waits in area 1
of the fort, where the siege weapons are. The pack of the Espinas has six quests, G Rank only, on
maps numbered as two of ZZF's: they go to ZZF's Great Forest, Ancient Tower and Great Forest Peak,
in every rank. Its monsters never leave the area they start in: their plugins, which come closed,
have no such thing. Disufiroa's pack has one quest, G Rank as in Frontier, which has none in the
other ranks for it nor for Elzelion: from that quest come the two of Disufiroa and, as Elzelion has
no pack of quests, its three.
The files are the player's own: no folder belongs in this repository.
"""

import json
import struct
import sys
from functools import partial
from pathlib import Path
from typing import NamedTuple

from fix_weapon_models import MATERIALS, both_sides, fix_archive
from prepare_voljang import (
    ALWAYS,
    ATTACK,
    BOSSES,
    CARVES,
    FIRST_CARVE,
    FIRST_REWARD,
    FIXED_LANE,
    FULL,
    HEALTH,
    LINK,
    LOOSE,
    MAIN,
    MAP,
    MESSAGE,
    MONEY,
    PARTS,
    PEAK,
    PEAK_SPOT,
    QUEST,
    QUEST_ID,
    REWARDS,
    ROLLS,
    ROWS,
    SECOND_LANE,
    SOUNDS,
    SPOT,
    SUPPLIES,
    SUPPLY_COUNT,
    SUPPLY_ROWS,
    entries,
    of_rank,
    pack,
    quest_text,
    reward_breaks,
    sounds,
)

TEXTS = Path(__file__).resolve().parent.parent / "content" / "quest_text"
LOW, HIGH, G = 0, 1, 2
MODEL = {LOW: 11000013, HIGH: 11000014, G: 11000015}  # Varusaburosu's quest of each rank
RANK_BYTES = (  # where a quest's data says its rank: star, group, what is gathered
    (18, 2),
    (26, 1),
    (46, 3),
    (165, 3),
)
PARTS_RANK = 107  # the first row's rank for the health of the parts
BREAK_COUNT = 8  # in a parts table
AREA = 12  # in a place: its area
FORT, FORT_AREA = 80, 1
NIGHT = 100  # a map's number at night is this much higher
AMMO = struct.pack("<2H", 1730, 10)  # Ballista Ammo, one row for each hunter
HUNTERS = 4
OTHERS = 41500000  # the quests of the Espinas' pack are above this number
FOREST, TOWER, WORLDS_END, TOWER_TOP = 74, 75, 76, 81
SUBQUEST = b"rem_530034", b"rem_000000"  # these quests have none, so its table goes

Pay = tuple[int, int, int, int]  # fee, reward, Wycademy points and HR points


class Quest(NamedTuple):
    source: int  # the pack's quest it is made from
    monster: str
    rank: int
    health: int = 0  # rows of the game's em_nando_tbl; 0: as the pack has them
    attack: int = 0
    parts: int = 0
    pay: Pay | None = None
    star: int = 0  # 0: as the pack has it
    sure: int = 1  # how many of the first thing it pays it always gives


G3_PAY = (2200, 21600, 1730, 1010)  # as Hyujikiki's; the Espinas' pack paid as in G-star 4
G1_PAY = (1100, 10800, 870, 450)  # as the game's elder dragons of G-star 1
HARD_PAY = (3800, 37800, 3030, 2400)  # as the game's hardest hunts of G-star 4
# Health: Low about 4320 and High about 10800, as ZZF's other monsters. Attack: the rows of the
# game's own elder dragons (22 and 82) and, for Hyujikiki, of its 7-star Rajang (72). Parts: x0.4
# and x0.85 of what they take in G Rank. They pay as the game's elder dragons of the same star,
# and Hyujikiki as its other monsters.
QUESTS = {
    11020018: Quest(11021736, "inagami", LOW, 7, 22, 100, (1300, 12900, 1290, 700)),
    11021736: Quest(11021736, "inagami", HIGH, 22, 82, 1),
    11023318: Quest(11023318, "inagami", G),
    11020019: Quest(11021101, "hyujikiki", LOW, 25, 22, 100, (1200, 11100, 1110, 560)),
    11020020: Quest(11021101, "hyujikiki", HIGH, 69, 72, 1, (1600, 15600, 1560, 800)),
    11021101: Quest(11021101, "hyujikiki", G),
    11021102: Quest(11021102, "hyujikiki", G),
    11020021: Quest(11025884, "toa_tesukatora", LOW, 2, 22, 100, (1300, 12900, 1290, 700)),
    11020022: Quest(11025884, "toa_tesukatora", HIGH, 9, 82, 1, (1800, 18000, 1800, 1000)),
    11025884: Quest(11025884, "toa_tesukatora", G, sure=3),  # "the Guild pays with more materials"
    11025485: Quest(11025485, "toa_tesukatora", G),
    11020023: Quest(11026043, "keoaruboru", LOW, 2, 22, 100, (1500, 15000, 1500, 840)),
    11020024: Quest(11026043, "keoaruboru", HIGH, 9, 82, 1, (2000, 19200, 1920, 1000)),
    11026043: Quest(11026043, "keoaruboru", G),
    11020025: Quest(41500004, "espinas", LOW, 21, 22, 100, (1200, 11100, 1110, 560)),
    11020026: Quest(41500004, "espinas", HIGH, 57, 72, 1, (1600, 15600, 1560, 800)),
    11020027: Quest(41500004, "espinas", G, pay=G3_PAY),
    11020028: Quest(41500001, "espinas", G),
    11020029: Quest(41500005, "orange_espinas", LOW, 21, 22, 100, (1200, 11100, 1110, 560)),
    11020030: Quest(41500005, "orange_espinas", HIGH, 57, 72, 1, (1600, 15600, 1560, 800)),
    11020031: Quest(41500005, "orange_espinas", G, pay=G3_PAY),
    11020032: Quest(41500002, "orange_espinas", G),
    11020033: Quest(41500006, "white_espinas", LOW, 21, 22, 100, (1200, 11100, 1110, 560)),
    11020034: Quest(41500006, "white_espinas", HIGH, 57, 72, 1, (1600, 15600, 1560, 800)),
    11020035: Quest(41500006, "white_espinas", G, pay=G3_PAY),
    11020036: Quest(41500003, "white_espinas", G),
    11020037: Quest(11023602, "elzelion", G, 60, 81, 84, G1_PAY, 11),
    11020038: Quest(11023602, "elzelion", G, 107, 108, 97),
    11020039: Quest(11023602, "elzelion", G, 132, 117, 95, HARD_PAY),
    11020040: Quest(11023602, "disufiroa", G),
    11020041: Quest(11023602, "disufiroa", G, 90, 124, 120, HARD_PAY),
    11020043: Quest(11020042, "shen_gaoren", LOW, 17, 22, 100, (1500, 15000, 1500, 840)),
    11020042: Quest(11020042, "shen_gaoren", HIGH, 48, 82, 1, (2000, 19200, 1920, 1000)),
    11020046: Quest(11020045, "yama_tsukami", LOW, 17, 22, 100, (1500, 15000, 1500, 840)),
    11020045: Quest(11020045, "yama_tsukami", HIGH, 48, 82, 1, (2000, 19200, 1920, 1000)),
    11020048: Quest(11020049, "zerureusu", LOW, 7, 22, 100, (1300, 12900, 1290, 700)),
    11020049: Quest(11020049, "zerureusu", HIGH, 22, 82, 1, (1800, 18000, 1800, 1000)),
    11020050: Quest(11020049, "zerureusu", G, 107, 108, 97, HARD_PAY, 14),
}
ARCHIVES = {
    "inagami": "em129_00",
    "hyujikiki": "em210_00",
    "toa_tesukatora": "em150_00",
    "keoaruboru": "em160_00",
    "espinas": "em180_15",
    "orange_espinas": "em181_15",
    "white_espinas": "em190_15",
    "disufiroa": "em107_00",
    "elzelion": "em166_00",
    "shen_gaoren": "em019_02",
    "yama_tsukami": "em019_03",
    "zerureusu": "em122_00",
}
NO_PACK = "elzelion"  # its archive comes from its own converter, and its quests from Disufiroa's
G1, G1_REWARDS = 11, bytes((60, 75, 34))  # G-star 1, and what its quests say at 165
G4 = 14
SPECIES = 32, BOSSES  # where a quest's data names its monster
# Where they wait: map, area and position. Frontier's area of the tower for the orange Espinas is
# not known
PLACES = {
    "espinas": (FOREST, 7, (-1738.0, 0.0, -38.0)),
    "orange_espinas": (TOWER, 4, (605.0, 20.0, 33.0)),
    "white_espinas": (PEAK, 1, PEAK_SPOT),
    "disufiroa": (WORLDS_END, 1, (0.0, -17.0, 0.0)),
    "elzelion": (TOWER_TOP, 1, (-123.0, 0.0, -1179.0)),
}
Row = tuple[int, int, int]  # item, how many, chance


class Parts(NamedTuple):
    """An Espinas' materials: 20000 + Frontier's number, and in G Rank the pack's own numbers."""

    low: tuple[int, ...]  # scale, carapace, spike, scalp
    high: tuple[int, ...]  # its own part, horn, tail, ruby
    g: range  # scale, carapace, spike, scalp, tail, ruby and others
    g_chances: tuple[int, ...]
    g_carved: tuple[int, int]  # the last two things its body gives


ESPINAS = {
    "espinas": Parts(
        (21046, 21047, 21048, 21049),
        (23720, 21052, 21050, 21051),
        range(43501, 43515),
        (8, 10, 10, 6, 7, 4, 7, 8, 6, 7, 6, 8, 6, 7),
        (43508, 43514),
    ),
    "orange_espinas": Parts(
        (21053, 21054, 21055, 21056),
        (21060, 21059, 21057, 21058),
        range(43515, 43531),
        (8, 10, 10, 6, 7, 4, 7, 7, 6, 6, 4, 5, 5, 5, 5, 5),
        (43523, 43526),
    ),
    "white_espinas": Parts(
        (21868, 21869, 21870, 21871),
        (21875, 21874, 21872, 21873),
        range(43531, 43546),
        (8, 10, 10, 6, 7, 4, 7, 7, 6, 6, 6, 6, 6, 6, 5),
        (43539, 43540),
    ),
}
# What a quest pays; its first row's item is also given for sure. In Inagami's High Rank that is his
# proof, as in Frontier
PAID: dict[tuple[str, int], tuple[Row, ...]] = {
    ("inagami", LOW): ((50000, 1, 30), (50001, 1, 28), (50002, 1, 22), (50003, 1, 20)),
    ("inagami", HIGH): (
        (29585, 1, 2),
        (29630, 1, 26),
        (29631, 1, 24),
        (29632, 1, 20),
        (29633, 1, 18),
        (29635, 1, 7),
        (29634, 1, 3),
    ),
    ("inagami", G): (
        (29636, 1, 28),
        (29637, 1, 26),
        (29638, 1, 15),
        (29639, 1, 14),
        (29641, 1, 14),
        (29640, 1, 3),
    ),
    ("hyujikiki", LOW): ((50004, 1, 28), (50005, 1, 28), (50006, 1, 24), (50007, 1, 20)),
    ("hyujikiki", HIGH): ((50008, 1, 34), (50009, 1, 34), (50010, 1, 28), (50011, 1, 4)),
    ("hyujikiki", G): (
        (29650, 1, 22),
        (29651, 1, 22),
        (29652, 1, 12),
        (29653, 1, 12),
        (29656, 1, 10),
        (29657, 1, 10),
        (29658, 1, 10),
        (29659, 1, 2),
    ),
    ("toa_tesukatora", LOW): ((32826, 1, 32), (32827, 1, 30), (32828, 1, 26), (32832, 1, 12)),
    ("toa_tesukatora", HIGH): ((50012, 1, 56), (32831, 1, 24), (32830, 1, 16), (32829, 1, 4)),
    ("toa_tesukatora", G): (
        (29660, 1, 40),
        (29661, 1, 38),
        (29662, 1, 16),
        (29663, 1, 3),
        (29667, 1, 3),
    ),
    ("keoaruboru", LOW): ((50013, 1, 30), (50014, 1, 28), (50015, 1, 24), (50016, 1, 18)),
    ("keoaruboru", HIGH): ((50017, 1, 36), (50018, 1, 34), (50019, 1, 26), (50020, 1, 4)),
    ("disufiroa", G): (
        (26780, 1, 28),
        (26781, 1, 28),
        (26782, 1, 20),
        (26783, 1, 20),
        (26784, 1, 4),
    ),
    ("elzelion", G): (
        (34356, 1, 22),
        (34357, 1, 22),
        (34358, 1, 14),
        (34360, 1, 9),
        (34361, 1, 9),
        (34362, 1, 9),
        (34363, 1, 9),
        (34359, 1, 3),
        (34355, 1, 3),
    ),
    ("shen_gaoren", LOW): ((50021, 1, 38), (50022, 1, 34), (50023, 1, 28)),
    ("shen_gaoren", HIGH): (
        (21867, 1, 12),
        (20543, 1, 24),
        (20544, 1, 20),
        (20545, 1, 16),
        (20546, 1, 14),
        (20981, 1, 14),
    ),
    ("yama_tsukami", LOW): ((50024, 1, 38), (50025, 1, 34), (50026, 1, 28)),
    ("yama_tsukami", HIGH): (
        (22207, 1, 12),
        (20588, 1, 24),
        (20590, 1, 22),
        (20983, 1, 21),
        (20984, 1, 21),
    ),
    ("zerureusu", LOW): ((50027, 1, 40), (50028, 1, 36), (50029, 1, 24)),
    ("zerureusu", HIGH): (
        (28175, 1, 12),
        (28142, 1, 26),
        (28143, 1, 24),
        (28144, 1, 14),
        (28149, 1, 12),
        (28148, 1, 9),
        (28145, 1, 3),
    ),
    ("zerureusu", G): (
        (28134, 1, 28),
        (28135, 1, 26),
        (28141, 1, 14),
        (28140, 1, 13),
        (28138, 1, 13),
        (28136, 1, 4),
        (28137, 1, 2),
    ),
    ("keoaruboru", G): ((29680, 1, 40), (29681, 1, 40), (29682, 1, 17), (29683, 1, 3)),
    **{
        (monster, rank): tuple(
            (item, 1, chance) for item, chance in zip(items, chances, strict=True)
        )
        for monster, parts in ESPINAS.items()
        for rank, items, chances in (
            (LOW, parts.low, (26, 26, 26, 22)),
            (HIGH, parts.high, (34, 32, 30, 4)),
            (G, parts.g, parts.g_chances),
        )
    },
}
# What the pack's bodies and tails give, and what they give instead in the ranks it left out
CARVED: dict[tuple[str, int], dict[int, int]] = {
    ("inagami", LOW): {29630: 50000, 29631: 50001, 29632: 50002, 29633: 50003, 29634: 50002},
    ("inagami", G): {29630: 29636, 29631: 29637, 29632: 29638, 29633: 29639, 29634: 29640},
    ("hyujikiki", LOW): {
        29650: 50004,
        29651: 50005,
        29652: 50006,
        29653: 50007,
        29654: 50006,
        29656: 50005,
        29657: 50007,
        29658: 50007,
        29659: 50007,
    },
    ("hyujikiki", HIGH): {
        29650: 50008,
        29651: 50009,
        29652: 50010,
        29653: 50011,
        29654: 50010,
        29656: 50009,
        29657: 50010,
        29658: 50009,
        29659: 50011,
    },
    ("toa_tesukatora", LOW): {
        29660: 32826,
        29661: 32827,
        29662: 32828,
        29663: 32828,
        29666: 32832,
        29667: 32828,
    },
    ("toa_tesukatora", HIGH): {
        29660: 50012,
        29661: 32831,
        29662: 32830,
        29663: 32829,
        29666: 50012,
        29667: 32829,
    },
    ("shen_gaoren", LOW): {20543: 50021, 20544: 50022, 20545: 50023, 20546: 50023, 20981: 50021},
    ("yama_tsukami", LOW): {20588: 50024, 20590: 50025, 20983: 50026, 20984: 50024},
    ("zerureusu", LOW): {28142: 50027, 28143: 50028, 28144: 50029, 28145: 50029, 28146: 50028},
    ("zerureusu", G): {number: number for number in (28134, 28135, 28136, 28137, 28138)},
    ("keoaruboru", LOW): {29680: 50013, 29681: 50014, 29682: 50015, 29683: 50016, 29684: 50014},
    ("keoaruboru", HIGH): {29680: 50017, 29681: 50018, 29682: 50017, 29683: 50019, 29684: 50018},
    **{
        (monster, rank): {
            before: items[i]
            for before, i in zip((*parts.g[:6], *parts.g_carved), order, strict=True)
        }
        for monster, parts in ESPINAS.items()
        for rank, items, order in (
            (LOW, parts.low, (0, 1, 2, 3, 0, 1, 2, 0)),
            (HIGH, parts.high, (0, 1, 0, 1, 2, 3, 0, 1)),
        )
    },
}
# Its parts by the joints they cover: 6 the tail, 0 the head, 2 to 5 the legs
INAGAMI_BREAKS = {(6, 2): 1, (0, 2): 2, (2, 2): 3, (3, 2): 3, (4, 2): 3, (5, 2): 3}
CARVE_RANKS = {"_s0_": LOW, "_s1_": LOW, "_s2_": HIGH}  # the game's other tables are G Rank


# Disufiroa's pack has no row at all: the head and the wings, which its model shows broken, get one
DISUFIROA_BREAKS = bytes((0, 2, 2, 1, 1, 2, 2, 2))  # part, hits, hits, reward slot
TAIL_SPOT = struct.pack("<BBxxfxBxx", 1, 2, 160, 255)
CORPSE_SPOT = struct.pack("<BBxxfxBxx", 0, 4, 400, 2)
CORPSE_WIDE = struct.pack("<BBxxfxBxx", 0, 4, 760, 18)  # its author's later build_carve01.py


def one(files: list[tuple[str, int, bytes]], kind: int, part: str = "") -> bytes:
    found = [data for name, its, data in files if its == kind and part in name]
    if len(found) != 1:
        raise ValueError("not a quest archive ZZF knows")
    return found[0]


def by_number(files: list[tuple[str, int, bytes]]) -> list[tuple[str, int, bytes]]:
    """The Espinas' quests, with their rewards named after the quest as in all the others."""
    number = struct.unpack_from("<I", one(files, QUEST), QUEST_ID)[0]
    lanes = {f"rem_{number // 10000}{number % 10}{lane}": lane for lane in (7, 8, 9)}

    def named(text: str) -> str:
        for old, lane in lanes.items():
            text = text.replace(old, f"rem_{lane}{number % 10**5:05}")
        return text

    return [
        (
            named(name),
            kind,
            named(data.decode("latin-1")).encode("latin-1") if kind == LINK else data,
        )
        for name, kind, data in files
    ]


def of_elzelion(files: list[tuple[str, int, bytes]]) -> list[tuple[str, int, bytes]]:
    """Disufiroa's quest with the other monster in its place."""
    old, new = ARCHIVES["disufiroa"], ARCHIVES[NO_PACK]
    return [
        (
            name.replace(old, new),
            kind,
            data.replace(old.encode(), new.encode()) if kind == LINK else data,
        )
        for name, kind, data in files
    ]


def rewards(table: bytes, rows: tuple[Row, ...], how: int) -> bytes:
    """A table of the same size that gives those rows: how 1 rolls them, ALWAYS gives them."""
    if sum(chance for *_, chance in rows) != FULL:
        raise ValueError("the chances of a reward table must add up to 100")
    out = table[:ROLLS] + bytes((how, len(rows))).ljust(FIRST_REWARD - ROLLS, b"\0")
    out += b"".join(struct.pack("<H2B", *row) for row in rows) + b"\0\0\0\xff"
    if len(out) > len(table):
        raise ValueError("too many rewards for one table")
    return out.ljust(len(table), b"\0")


def with_ammo(box: bytes) -> bytes:
    """A stack of Ballista Ammo for each hunter in the first free rows of the blue box."""
    out = bytearray(box)
    rows = (SUPPLY_ROWS + 4 * i for i in range(SUPPLY_COUNT))
    for at in [at for at in rows if not any(box[at : at + 4])][:HUNTERS]:
        out[at : at + 4] = AMMO
    return bytes(out)


def quest_data(data: bytes, number: int, model: bytes) -> bytes:
    """The pack's quest in the rank asked for, on ZZF's map."""
    quest = QUESTS[number]
    out = bytearray(data)
    struct.pack_into("<I", out, QUEST_ID, number)
    out[MAP] %= NIGHT
    if quest.rank != G or quest.star == G4:  # or its source is of High Rank
        for at, size in RANK_BYTES:
            out[at : at + size] = model[at : at + size]
        out[BOSSES + 12] = model[BOSSES + 12]  # and the monster's own row
    if quest.star == G1:
        out[18], out[165:168] = G1, G1_REWARDS
    if quest.monster == NO_PACK:
        for at in SPECIES:
            struct.pack_into("<H", out, at, int(ARCHIVES[NO_PACK][2:5]))
    if quest.health:
        out[HEALTH], out[ATTACK], out[PARTS_RANK] = quest.health, quest.attack, quest.parts
    if quest.pay:
        fee, reward, points, hr = quest.pay
        struct.pack_into("<9I", out, MONEY, fee, 0, reward, 0, points, 0, 0, hr, 0)
    return bytes(out)


def renamed(name: str, old: str, new: str) -> str:
    for lane in (MAIN, SECOND_LANE, FIXED_LANE):
        name = name.replace(f"{lane}{old[3:]}", f"{lane}{new[3:]}")
    return name.replace(old, new)


def quest_archive(
    source: list[tuple[str, int, bytes]], number: int, model: list[tuple[str, int, bytes]]
) -> dict[str, tuple[int, bytes]]:
    """What the archive of one of ZZF's quests holds, by name."""
    quest = QUESTS[number]
    texts = json.loads((TEXTS / f"{quest.monster}.json").read_text(encoding="utf-8"))[str(number)]
    source = of_elzelion(source) if quest.monster == NO_PACK else source
    old, new, game = str(quest.source), str(number), str(MODEL[quest.rank]).encode()
    data = one(source, QUEST)
    if struct.unpack_from("<I", data, QUEST_ID)[0] != quest.source:
        raise ValueError("not the quest data ZZF knows")
    fort = data[MAP] % NIGHT == FORT
    place = PLACES.get(quest.monster)
    paid = PAID[quest.monster, quest.rank]
    sure = ((paid[0][0], quest.sure, FULL),)
    out: dict[str, tuple[int, bytes]] = {}
    for before, kind, theirs in source:
        name, content = renamed(before, old, new), theirs
        if kind == QUEST:
            content = quest_data(theirs, number, one(model, QUEST))
            content = content.replace(old.encode(), new.encode())
            if place:
                content = content[:MAP] + bytes([place[0]]) + content[MAP + 1 :]
        elif kind == LINK:
            content = renamed(theirs.decode("latin-1"), old, new).encode("latin-1")
            content = content.replace(*SUBQUEST)
        elif kind == MESSAGE:
            language = name.rpartition("_")[2]
            content = one(model, MESSAGE, f"_{language}").replace(game, new.encode())
            content = quest_text(content, texts[language])
        elif kind == REWARDS and MAIN in name:
            content = rewards(theirs, paid, 1)
        elif kind == REWARDS and FIXED_LANE in name:
            content = rewards(theirs, sure, ALWAYS)
        elif kind == SUPPLIES:
            content = one(model, SUPPLIES)
            if fort:
                content = with_ammo(content)
        elif kind == SPOT and fort and ARCHIVES[quest.monster] in name:
            content = theirs[:AREA] + struct.pack("<I", FORT_AREA) + theirs[AREA + 4 :]
        elif kind == SPOT and place and ARCHIVES[quest.monster] in name:
            content = struct.pack("<12sI4s3f", theirs, place[1], theirs[AREA + 4 :], *place[2])
        out[name] = (kind, content)
    return out


def disufiroa_parts(data: bytes) -> bytes:
    spots = TAIL_SPOT + CORPSE_SPOT
    if data[BREAK_COUNT] or not data.startswith(spots, ROWS):
        raise ValueError("not the parts table of Disufiroa ZZF knows")
    out = bytearray(data[:ROWS] + DISUFIROA_BREAKS + TAIL_SPOT + CORPSE_WIDE)
    out[BREAK_COUNT] = len(DISUFIROA_BREAKS) // 4
    return bytes(out) + data[ROWS + len(spots) :]


def change(monster: str, name: str, kind: int, data: bytes) -> bytes:
    if kind == PARTS and monster == "inagami":
        return reward_breaks(data, INAGAMI_BREAKS)
    if kind == PARTS and monster == "disufiroa":
        return disufiroa_parts(data)
    if kind == MATERIALS:
        return both_sides(name, data)
    if kind == SOUNDS:
        return sounds(name, data)
    if kind != CARVES or (monster, LOW) not in CARVED:
        return data
    known = CARVED[monster, LOW].keys() | CARVED.get((monster, G), {}).values() | {0}
    if any(item not in known for _, item in struct.iter_unpack("<2H", data[FIRST_CARVE:])):
        raise ValueError(f"{name}: not the carves of the pack ZZF knows")
    rank = next((rank for end, rank in CARVE_RANKS.items() if end in name), G)
    return of_rank(data, FIRST_CARVE + 2, CARVED.get((monster, rank), {}))


def main() -> int:
    try:
        theirs, ours, target = map(Path, sys.argv[1:])
    except ValueError:
        print(__doc__)
        return 2
    if target.resolve() in (theirs.resolve(), ours.resolve()):
        print("the output folder must be another one")
        return 2

    def read(root: Path, number: int) -> list[tuple[str, int, bytes]]:
        return entries((root / f"loc/arc/quest/q{number}.arc").read_bytes())

    models = {rank: read(ours, number) for rank, number in MODEL.items()}
    quests = {
        number: quest
        for number, quest in QUESTS.items()
        if (theirs / f"loc/arc/quest/q{quest.source}.arc").exists()
    }
    if not quests:
        raise ValueError(f"no quest ZZF knows in {theirs}")
    sources = {quest.source: read(theirs, quest.source) for quest in quests.values()}
    sources = {
        number: by_number(files) if number > OTHERS else files for number, files in sources.items()
    }
    done = {}
    for number, quest in quests.items():
        inside = quest_archive(sources[quest.source], number, models[quest.rank])
        done[f"loc/arc/quest/q{number}.arc"] = pack(inside)
        for name, (kind, data) in inside.items():
            if kind in LOOSE:
                done[name.replace("\\", "/") + LOOSE[kind]] = data
    for monster in dict.fromkeys(quest.monster for quest in quests.values()):
        name = ARCHIVES[monster]
        file = f"arc/enemy/{name}.arc"
        root = ours if monster == NO_PACK else theirs
        if monster == NO_PACK and not (root / file).exists():
            print(f"{file} is not in player-files: put it there and run this again")
            continue
        data = (root / file).read_bytes()
        done[file] = fix_archive(data, partial(change, monster))
    root = target.resolve()
    if not all((root / name).resolve().is_relative_to(root) for name in done):
        raise ValueError("a quest archive names a file outside the output folder")
    for name, data in done.items():  # written only once every file is right
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        (target / name).write_bytes(data)
    print(f"{len(done)} files prepared")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
