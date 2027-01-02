"""Make ZZF's monster files and quests from the player's own files (mhgu-mods).

usage: python prepare_voljang.py <player nativeNX folder> <output folder>

mhgu-mods breaks the head, arms and tail without a reward: this names a reward slot for each, which
content/monster_reward/voljang.json fills. The texts are in content/quest_text/voljang.json.
Its G-star 4 quest also hits twice as hard as the game's own, and MHGU Recomp gives both quests
half as much health again: this brings them to the level of the game's own quests. Both are sent
to the game's volcano island (map 19), with its Cool Drinks. One new quest has Voljang and then
Howling Zinogre in the Fortress Ruins (map 71), like the game's own quests with two monsters in
waves. Another one is Voljang alone in Frontier's volcanic arena (map 72).
Howling Zinogre's three quests, in the Ancient Ruins (map 70), come down to the game's level too.
mhgu-mods gives his G Rank materials in every rank: each rank gets its own ones.
Doragyurosu's three quests move to the Great Forest Peak (map 73) with the same health and attack,
and pay the materials of content/item/doragyurosu.json by rank, High Rank also some Low Rank ones.
The whites of his skin come down, as in his armour; the reds of his rage stay. The rock his breath
shatters gets the colour of stone: Frontier's texture is white and its arena's light tints it.
Varusaburosu's three quests, in Voljang's volcanic arena, get the same health and attack too. His
blood and gem stay out of Low Rank.
The older monsters' sounds get Frontier's groups and limits, as mhgu-mods' converter writes them
since 2026-12-23: they all shared one place, so a footstep cut the roar or the lightning before it.
Voljang's and Howling Zinogre's thin pieces are seen from behind too, as in Frontier.
The files are the player's own: neither folder belongs in this repository.
"""

import json
import struct
import sys
from pathlib import Path

from fix_weapon_models import ENTRY, MATERIALS, both_sides, fix_archive, stored

TEXTS = Path(__file__).resolve().parent.parent / "content" / "quest_text" / "voljang.json"
PARTS = 0x1BBC291E  # GU's resource types: a monster's parts table (.dtp), a text (.gmd),
MESSAGE = 0x242BB29A
QUEST = 0x1BBFD18E  # a quest's data (.ext), its links (.qdl), where a monster stands
LINK = 0x00E0BB1C
SPOT = 0x2553701D
SUPPLIES = 0x54539AEE  # and what the blue box holds
CARVES = 0x33A84E14  # and what a monster's body and tail give
REWARDS = 0x5B3C302D  # and what completing a quest gives
TEXTURE = 0x241F5DEB
SOUNDS = 0x1BCC4966  # and what each sound request of a monster plays (.srqr)
REQUEST, REQUESTS = 132, 52  # a request, and where the first one starts
ALONE_BANK, TWO_BANKS = (0, 6), (2, 0x4606)  # whose sounds share a limit: one bank's, one monster's
GROUPS = {  # and Frontier's number of each monster
    "em057_11": (*TWO_BANKS, 146),
    "em107_00": (*TWO_BANKS, 107),
    "em110_09": (*TWO_BANKS, 95),
    "em111_00": (*ALONE_BANK, 158),
    "em166_00": (*TWO_BANKS, 166),
}
WORN, COMMON, URGENT = 100, 50, 55  # how much a sound matters: as it was, and Frontier's two
CUES, MATTERS, LONE = 100, 67, 70  # sounds of a bank; the first ones that go before the others
# (roars, mostly) and that stop the one before
MARKED = 256  # added to a second bank's request once it belongs to one monster
SKIN = "em110_09\\tex\\em110_09_"  # Doragyurosu's textures; number 06 is a flash of light
FLASH = SKIN + "06"
ROCK = "effect\\frontier_em110_09\\t2"
STONE = (104, 96, 84)  # the colour that white becomes; the texture's greys go down to a quarter
GREY = 180  # and the grey that gets that quarter
RGBA = bytes([1, 7, 1, 0])  # one picture and its smaller copies, in plain RGBA bytes
DIM = 0.35  # how much pure white loses
ROWS = 77  # where the break rows of a .dtp start: part, hits, hits, reward slot
BREAKS = {(0, 2): 1, (2, 1): 2, (1, 1): 2, (6, 2): 3}  # head, one arm, other arm, tail
LABEL = 40  # where the label of a .gmd starts; the texts follow it
LINES = 7  # texts of a quest
LINKS = 12  # in a quest's links: the first place's name
NOBODY = "em000_00"  # how an empty place ends
FULL = 100  # what the chances of a row of rewards add up to
QUEST_ID, KIND, MAP = 12, 16, 20  # in a quest's data; kind 5 has waves
BOTH = 29  # 1: both objectives are needed
FIRST = 31  # objectives: kind, monster, how many
MONEY = 49  # nine numbers: the fee, nothing, the reward and what follows from it
BOSSES, BOSS = 100, 13  # rows: monster, ...
HEALTH, ATTACK = 105, 106  # the first row's ranks: rows of the game's em_nando_tbl
WAVES = 178  # how many monsters each wave brings: 0 is one at a time
ARRIVALS = 179  # rows of 5: when a monster comes (0: from the start or with its wave)
VOLJANG, ZINOGRE = 0x6F, 0xB39
VOLJANG_SPOT, ZINOGRE_SPOT = "em111_00", "b_m70em057_11"  # how their places end
DORA_SPOT = "em110_09"
POSITION = 0x14  # in a place
FIRST_CARVE = 26  # rows of 4: chance, how many, item
HIGH_ITEM = {  # Zinogre's G Rank material: its High Rank one
    1240: 1239,
    1243: 1242,
    1246: 1245,
    1249: 1248,
    1251: 1250,
    1254: 1253,
    1257: 1256,
}
LOW_ITEM = {  # and its Low Rank one; there is no jewel: he gives his plate
    1240: 1238,
    1243: 1241,
    1246: 1244,
    1249: 1247,
    1251: 1250,
    1254: 1252,
    1256: 1255,
    1257: 1255,
}
# What mhgu-mods gives for Doragyurosu in every rank, and what each rank of ZZF gives instead
DORA_ITEMS = {  # Low Rank, High Rank, G Rank
    21313: (22954, 22954, 32820),
    21314: (22959, 22957, 32820),
    21315: (22958, 22959, 25423),
    21316: (22955, 22961, 32816),
    21317: (22954, 22960, 32820),
    21318: (22957, 22955, 25423),
    21319: (22956, 22956, 32816),
    21320: (22956, 22961, 32820),
    21321: (22956, 22960, 22963),
    21337: (22954, 22961, 32816),
    21338: (22955, 22960, 32816),
    21339: (22957, 22961, 22963),
    21444: (22958, 22962, 26114),
    24351: (22955, 22962, 22963),
    25423: (22956, 22960, 32820),
    26114: (22954, 22961, 32816),
}
DORA_LOW, DORA_HIGH, DORA_G = (
    {theirs: ours[rank] for theirs, ours in DORA_ITEMS.items()} for rank in range(3)
)
VARU_LOW = {  # Varusaburosu's blood and gem, and the G Rank carves mhgu-mods puts first
    31185: 31184,
    31186: 31188,
    31189: 31183,
    31190: 31184,
    31191: 31184,
    31192: 31188,
    31193: 31187,
    31194: 31188,
}
FIRST_REWARD = 24  # rows of 4: item, how many, chance
# GU pays the first monster in one row, the second in the other, and in a third what is always given
MAIN, SECOND_LANE, FIXED_LANE = "rem_7", "rem_8", "rem_9"
ROLLS, ALWAYS, FIXED = 8, 3, 4  # where a table says how each roll goes; one always given; how many
SUPPLY_ROWS, SUPPLY_COUNT = 8, 40  # item and quantity
COOL_DRINK = struct.pack("<2H", 23, 1)
VOLCANO, VOLCANO_SPOT = 19, (226.0, -23.0, 2647.0)  # where the game's own quests put theirs
RUINS, ARENA = 71, 72
PEAK, PEAK_SPOT = 73, (-300.0, 0.0, -500.0)
SPOTS = {VOLJANG_SPOT: VOLCANO_SPOT, DORA_SPOT: PEAK_SPOT}
RANK_TABLES = {  # what their bodies and quests give in each rank: how the name ends
    "_s0_em057_11": LOW_ITEM,
    "_s1_em057_11": LOW_ITEM,
    "_s2_em057_11": HIGH_ITEM,
    "rem_700001": LOW_ITEM,
    "rem_700002": HIGH_ITEM,
    "_s0_em110_09": DORA_LOW,
    "_s1_em110_09": DORA_LOW,
    "_s2_em110_09": DORA_HIGH,
    "_s3_em110_09": DORA_G,
    "_s4_em110_09": DORA_G,
    "rem_700008": DORA_LOW,
    "rem_700009": DORA_HIGH,
    "rem_700007": DORA_G,
    "_s0_em007_11": VARU_LOW,
    "_s1_em007_11": VARU_LOW,
    "rem_700013": VARU_LOW,
}
# Rank 122 is x12.8. The game's G-star 4 quests go from 97 (x6.2) to 120, and Voljang's own hits
# are about 40 % stronger than its monsters': 105 (x7.0) leaves it a little above their Rajang.
# MHGU Recomp takes a quest number like 11000012 for a village quest and multiplies its health by
# 1.5 in the Hub ([Village Quests] HubHP): 30 (x1.0) and 52 (x1.66) give back mhgu-mods' x1.5 and
# x2.5, in line with the game's own 7-star and G-star 4 quests. Howling Zinogre has Voljang's health
# (7200) and hits a little harder than the game's Zinogre, whose 3-star quest is x0.76 and x1.26.
# Doragyurosu and Varusaburosu have that health too, and the same ranks as him.
RANKS = {  # quest: rank: mhgu-mods' value, ZZF's
    11000011: {HEALTH: (47, 30)},
    11000012: {HEALTH: (80, 52), ATTACK: (122, 105)},
    11000001: {HEALTH: (24, 10), ATTACK: (26, 20)},
    11000002: {HEALTH: (47, 30)},
    11000003: {HEALTH: (80, 52), ATTACK: (122, 105)},
    11000008: {HEALTH: (24, 10), ATTACK: (26, 20)},
    11000009: {HEALTH: (47, 30)},
    11000007: {HEALTH: (80, 52), ATTACK: (122, 105)},
    11000013: {HEALTH: (24, 10), ATTACK: (26, 20)},
    11000014: {HEALTH: (47, 30)},
    11000015: {HEALTH: (80, 52), ATTACK: (122, 105)},
}
MAPS = {11000011: VOLCANO, 11000012: VOLCANO, 11000007: PEAK, 11000008: PEAK, 11000009: PEAK}
NOT_HOT = tuple(str(quest) for quest in RANKS if MAPS.get(quest) != VOLCANO)
# New quest: Voljang's quest and Zinogre's it is made from, health and attack. Recomp leaves these
# numbers alone; the health is the middle of the game's own 7-star quests with two monsters.
PAIRS = {
    11020011: (11000011, 11000002, 36, 69),
}
PAY = {11020011: (2200, 0, 21300, 2400, 2130, 0, 240, 1130, 110)}  # as the game's 10740, in waves
# The Hunter's Road of Frontier: in the Fortress Ruins, one monster after another. The quests it is
# made from, in order, and where each monster stands.
ROADS = {
    11020016: (
        (11000002, (0, 16, 900)),
        (11000011, (-600, 16, -1100)),
        (11000009, (600, 16, -1100)),
    ),
    11020017: (
        (11000003, (0, 16, 900)),
        (11000012, (-600, 16, -1100)),
        (11000007, (600, 16, -1100)),
    ),
}
# Health and attack: the game's 7-star hunts of three have 37, and G-star 4 ones 65 to 78
ROAD_RANKS = {11020016: (36, 69), 11020017: (58, 102)}
PAY[11020016] = (2800, 0, 27300, 2400, 2730, 0, 240, 1490, 150)  # as its quest 10743
PAY[11020017] = (4700, 0, 46200, 5100, 3700, 0, 510, 2180, 220)  # and 11488
ALONE = {11020013: (11000012, 80, 105)}  # the G-star 4 quest again, free of that x1.5
SOURCES = {x for pair in PAIRS.values() for x in pair[:2]} | {x for x, *_ in ALONE.values()}
SOURCES |= {x for road in ROADS.values() for x, _ in road}
HAVE_SLOTS = "em057_11", "em110_09", "em007_11"  # monsters whose breaks have reward slots already
LOOSE = {QUEST: ".ext", LINK: ".qdl", MESSAGE: ".gmd"}  # files that also go outside the archive


def entries(archive: bytes) -> list[tuple[str, int, bytes]]:
    """Name, resource type and contents of all that an archive holds."""
    found: list[tuple[str, int, bytes]] = []

    def keep(name: str, kind: int, data: bytes) -> bytes:
        found.append((name, kind, data))
        return data

    fix_archive(archive, keep)
    if len(found) != struct.unpack_from("<H", archive, 6)[0]:
        raise ValueError("an archive entry is not compressed as the game does")
    return found


def pack(files: dict[str, tuple[int, bytes]]) -> bytes:
    """A GU archive (version 17, like the game's quests)."""
    table, body = bytearray(), bytearray()
    start = -(-(12 + ENTRY * len(files)) // 0x8000) * 0x8000
    for name, (kind, data) in files.items():
        blob = stored(data)
        table += struct.pack(
            "<64s4I", name.encode(), kind, len(blob), 0x40000000 | len(data), start + len(body)
        )
        body += blob
    head = struct.pack("<4sHHI", b"ARC\0", 17, len(files), 0) + table
    return head.ljust(start, b"\0") + bytes(body)


def reward_breaks(data: bytes, breaks: dict[tuple[int, int], int]) -> bytes:
    """The parts table with the reward slot of each part and its hits."""
    rows = [ROWS + 4 * i for i in range(data[8])] if data[:4] == b"DTP\0" else []
    if {(data[at], data[at + 1]) for at in rows} != set(breaks):
        raise ValueError("not the parts table of Voljang or Inagami")
    out = bytearray(data)
    for at in rows:
        out[at + 3] = breaks[data[at], data[at + 1]]
    return bytes(out)


def quest_text(data: bytes, text: dict[str, str]) -> bytes:
    count, length, label = struct.unpack_from("<I4xII", data, 24)
    start = LABEL + label + 1
    fields = data[start:].decode("utf-8").split("\0")
    if count != LINES or len(data) != start + length or len(fields) != LINES + 1:
        raise ValueError("not a quest text")
    fields[0], fields[1], fields[4] = text["title"], text["client"], text["objective"]
    fields[2] = text["description"].replace("\n", "\r\n")
    if "failure" in text:  # else the game's own line stays
        fields[5] = text["failure"].replace("\n", "\r\n")
    body = "\0".join(fields).encode("utf-8")
    out = bytearray(data[:start]) + body
    struct.pack_into("<I", out, 32, len(body))
    return bytes(out)


def quest_data(data: bytes) -> bytes:
    (quest,) = struct.unpack_from("<I", data, QUEST_ID)
    out = bytearray(data)
    for at, (theirs, ours) in RANKS.get(quest, {}).items():
        if data[at] not in (theirs, ours):
            raise ValueError("not the quest data ZZF knows")
        out[at] = ours
    out[MAP] = MAPS.get(quest, out[MAP])
    return bytes(out)


def moved(data: bytes, spot: tuple[float, float, float]) -> bytes:
    return data[:POSITION] + struct.pack("<3f", *spot) + data[POSITION + 12 :]


def of_rank(data: bytes, first: int, items: dict[int, int]) -> bytes:
    """The table with the items of another rank: one every 4 bytes, starting at the first."""
    out = bytearray(data)
    for at in range(first, len(data) - 1, 4):
        (item,) = struct.unpack_from("<H", data, at)
        struct.pack_into("<H", out, at, items.get(item, item))
    return bytes(out)


def cool_drinks(data: bytes) -> bytes:
    """Four Cool Drinks in the first free rows of the blue box, as the game does on that map."""
    rows = [SUPPLY_ROWS + 4 * i for i in range(SUPPLY_COUNT)]
    if any(data[at : at + 4] == COOL_DRINK for at in rows):
        return data
    out = bytearray(data)
    for at in [at for at in rows if not any(data[at : at + 4])][:4]:
        out[at : at + 4] = COOL_DRINK
    return bytes(out)


def pair_data(data: bytes, quest: int, zinogre: bytes) -> bytes:
    """Voljang's quest with Howling Zinogre after him: hunt all, he comes once the body is gone."""
    _, _, health, attack = PAIRS[quest]
    row = zinogre[BOSSES : BOSSES + BOSS]
    if data[BOSSES] != VOLJANG or struct.unpack_from("<H", row)[0] != ZINOGRE:
        raise ValueError("not the quest data ZZF knows")
    out = bytearray(data)
    struct.pack_into("<I", out, QUEST_ID, quest)
    struct.pack_into("<9I", out, MONEY, *PAY[quest])
    out[KIND], out[MAP], out[BOTH], out[WAVES] = 5, RUINS, 0, 0
    out[FIRST : FIRST + 9] = bytes((3,)).ljust(9, b"\0")
    out[BOSSES + BOSS : BOSSES + 2 * BOSS] = row
    out[ARRIVALS : ARRIVALS + 10] = bytes(10)
    for at in (HEALTH, HEALTH + BOSS):
        out[at : at + 2] = bytes((health, attack))
    return bytes(out)


def alone_archive(voljang: bytes, quest: int) -> dict[str, tuple[int, bytes]]:
    """What the archive of Voljang's quest in the volcanic arena holds, by name."""
    source, health, attack = ALONE[quest]
    old, new = str(source), str(quest)
    out = {}
    for theirs, kind, original in entries(voljang):
        name, content = theirs.replace(old, new), original
        if kind in LOOSE:
            content = content.replace(old.encode(), new.encode())
        if kind == QUEST:
            data = bytearray(content)
            if data[BOSSES] != VOLJANG:
                raise ValueError("not the quest data ZZF knows")
            struct.pack_into("<I", data, QUEST_ID, quest)
            data[MAP], data[HEALTH], data[ATTACK] = ARENA, health, attack
            content = bytes(data)
        out[name] = (kind, change(name, kind, content))
    return out


def fixed_rewards(table: bytes) -> bytes:
    """A table that always gives some of the items of another: GU rolls the second row less."""
    count = table[ROLLS + 1]
    rows = table[FIRST_REWARD : FIRST_REWARD + 4 * count] + b"\0\0\0\xff"
    out = table[:ROLLS] + (bytes([ALWAYS, count]) * FIXED).ljust(FIRST_REWARD - ROLLS, b"\0")
    out += rows * FIXED
    if not count or len(out) > len(table):
        raise ValueError("not the rewards ZZF knows")
    return out.ljust(len(table), b"\0")


def pair_archive(voljang: bytes, zinogre: bytes, quest: int) -> dict[str, tuple[int, bytes]]:
    """What the archive of a quest with both monsters holds, by name."""
    theirs = entries(zinogre)
    data = next(content for _, kind, content in theirs if kind == QUEST)
    spot = next(x for x in theirs if x[0].endswith(ZINOGRE_SPOT))
    pay = next(x[2] for x in theirs if x[1] == REWARDS and MAIN in x[0])
    pay = of_rank(pay, FIRST_REWARD, HIGH_ITEM)  # his table has G Rank materials in every rank
    old, new = str(PAIRS[quest][0]), str(quest)
    lanes = {  # empty in Voljang's own quest: the new name and what it gives now
        f"{SECOND_LANE}{old[3:]}": (f"{SECOND_LANE}{new[3:]}", pay),
        f"{FIXED_LANE}{old[3:]}": (f"{FIXED_LANE}{new[3:]}", fixed_rewards(pay)),
    }
    out = {}
    for source, kind, original in entries(voljang):
        name, content = source.replace(old, new), original
        if kind in LOOSE:
            content = content.replace(old.encode(), new.encode())
        if kind == QUEST:
            content = pair_data(content, quest, data)
        elif kind == LINK:  # the first row names Voljang's place, the second an empty one
            content = content[:32] + ZINOGRE_SPOT.encode().ljust(16, b"\0") + content[48:]
            for lane, (his_lane, _) in lanes.items():
                if content.count(lane.encode()) != 1:
                    raise ValueError("not the quest links ZZF knows")
                content = content.replace(lane.encode(), his_lane.encode())
        elif kind == MESSAGE:
            content = change(name, kind, content)
        elif (lane := name.rpartition("\\")[2]) in lanes:
            name, content = name.replace(lane, lanes[lane][0]), lanes[lane][1]
        elif name.endswith(VOLJANG_SPOT):
            content = moved(content, (0, 16, 900))
        out[name] = (kind, content)
        if name.endswith(VOLJANG_SPOT):
            out[spot[0]] = (SPOT, moved(spot[2], (-600, 16, -1100)))
    return out


def even_rewards(tables: list[bytes]) -> tuple[bytes, bytes]:
    """Rewards of several monsters alike: a row rolled among all, and one item of each always."""
    rolled, always, heads = b"", b"", b""
    end = b"\0\0\0\xff"
    for i, table in enumerate(tables):
        count = table[ROLLS + 1]
        rows = [struct.unpack_from("<H2B", table, FIRST_REWARD + 4 * j) for j in range(count)]
        if not rows or sum(row[2] for row in rows) != FULL:
            raise ValueError("not the rewards ZZF knows")
        always += b"".join(struct.pack("<H2B", *row) for row in rows) + end
        heads += bytes((ALWAYS, count))
        share = FULL // len(tables) + (i < FULL % len(tables))
        chances = [max(row[2] * share // FULL, 1) for row in rows]
        rest = share - sum(chances)
        if rest < 0:
            raise ValueError("too many rewards for one table")
        for j, (item, many, _) in enumerate(rows):
            rolled += struct.pack("<H2B", item, many, chances[j] + (j < rest))
    first = bytes((1, len(rolled) // 4)).ljust(FIRST_REWARD - ROLLS, b"\0") + rolled + end
    second = heads.ljust(FIRST_REWARD - ROLLS, b"\0") + always
    size = len(tables[0])
    if ROLLS + max(len(first), len(second)) > size:
        raise ValueError("not the rewards ZZF knows")
    head = tables[0][:ROLLS]
    return (head + first).ljust(size, b"\0"), (head + second).ljust(size, b"\0")


def road_data(data: bytes, quest: int, bosses: list[bytes]) -> bytes:
    """As the game's arena quests: hunt all, and each comes once the body before is gone."""
    out = bytearray(data)
    struct.pack_into("<I", out, QUEST_ID, quest)
    struct.pack_into("<9I", out, MONEY, *PAY[quest])
    out[KIND], out[MAP], out[BOTH], out[WAVES] = 5, RUINS, 0, 0
    out[FIRST : FIRST + 9] = bytes((3,)).ljust(9, b"\0")
    out[ARRIVALS : ARRIVALS + 5 * len(bosses)] = bytes(5 * len(bosses))
    for i, row in enumerate(bosses):
        out[BOSSES + BOSS * i : BOSSES + BOSS * (i + 1)] = row
        out[HEALTH + BOSS * i : HEALTH + BOSS * i + 2] = bytes(ROAD_RANKS[quest])
    return bytes(out)


def road_archive(archives: dict[int, bytes], quest: int) -> dict[str, tuple[int, bytes]]:
    """What the archive of a quest with several monsters, one after another, holds, by name."""
    bosses, pays, places = [], [], {}
    for source, spot in ROADS[quest]:
        for name, kind, data in entries(archives[source]):
            if kind == QUEST:
                bosses.append(data[BOSSES : BOSSES + BOSS])
            elif kind == REWARDS and MAIN in name:
                pays.append(change(name, REWARDS, data))
            elif kind == SPOT and not name.endswith(NOBODY):
                places[name] = SPOT, moved(data, spot)
    rolled, always = even_rewards(pays)
    source = ROADS[quest][0][0]
    lanes = {
        f"{lane}{source % 10**5:05}": (f"{lane}{quest % 10**5:05}", pay)
        for lane, pay in ((MAIN, rolled), (SECOND_LANE, rolled), (FIXED_LANE, always))
    }

    def renamed(links: bytes) -> bytes:
        out = bytearray(links)
        for i, place in enumerate(places):  # rows of 20: type and name
            name = place.rpartition("\\")[2].encode()
            out[LINKS + 20 * i : LINKS + 20 * i + 16] = name.ljust(16, b"\0")
        links = bytes(out)
        for lane, (ours, _) in lanes.items():
            if lane.encode() not in links:
                raise ValueError("not the quest links ZZF knows")
            links = links.replace(lane.encode(), ours.encode())
        return links

    out = dict(places)
    for theirs, kind, original in entries(archives[source]):
        name, content = theirs.replace(str(source), str(quest)), original
        if kind in LOOSE:
            content = content.replace(str(source).encode(), str(quest).encode())
        if kind == QUEST:
            content = road_data(content, quest, bosses)
        elif kind == LINK:
            content = renamed(content)
        elif kind == MESSAGE:
            content = change(name, kind, content)
        elif (lane := name.rpartition("\\")[2]) in lanes:
            name, content = name.replace(lane, lanes[lane][0]), lanes[lane][1]
        out.setdefault(name, (kind, content))
    return out


def pixels(texture: bytes) -> tuple[bytearray, range]:
    """A copy of the texture and where each of its pixels starts, up to the end of the file."""
    size = int.from_bytes(texture[16:20], "little")
    if texture[:4] != b"TEX\0" or texture[12:16] != RGBA or not 0 < size <= len(texture) - 24:
        raise ValueError("not the texture ZZF knows")
    return bytearray(texture), range(len(texture) - size, len(texture), 4)


def dimmed(texture: bytes) -> bytes:
    """The more white in a colour, the darker it gets: pale tones come down, pure ones stay."""
    # Only for the game's own file: a second pass would darken it again.
    out, starts = pixels(texture)
    for i in starts:
        r, g, b = out[i : i + 3]
        keep = 1 - DIM * min(r, g, b) / 255
        out[i : i + 3] = bytes((round(r * keep), round(g * keep), round(b * keep)))
    return bytes(out)


def stony(texture: bytes) -> bytes:
    """A pale grey rock in the colour of stone, with more contrast."""
    out, starts = pixels(texture)
    for i in starts:
        light = 0.25 + 0.75 * max(out[i] - GREY, 0) / (255 - GREY)
        out[i : i + 3] = bytes(round(c * light) for c in STONE)
    return bytes(out)


def sound_requests(data: bytes, group: tuple[int, int, int], second: bool) -> bytes:
    """Frontier's groups, priorities and limits; a second bank's requests come twice: the second
    time, 256 higher, they belong to one monster, as newer plugins ask for them."""
    (count,) = struct.unpack_from("<I", data, 8)
    table, end = bytearray(), REQUESTS + REQUEST * count
    scope, slot, species = group
    if all(data[at + 20] in (COMMON, URGENT) for at in range(REQUESTS, end, REQUEST)):
        return data  # written by a newer converter
    for mark in (0, MARKED) if second else (0,):
        for at in range(REQUESTS, end, REQUEST):
            row = bytearray(data[at : at + REQUEST])
            number = struct.unpack_from("<H", row)[0] - 4096
            if number not in range(CUES) or row[12] or row[20] != WORN or row[24] != 1:
                raise ValueError("not the sound requests ZZF knows")
            struct.pack_into("<H", row, 0, 4096 + number + mark)
            shared = second and not mark
            keys = (slot, 0, 0) if shared else (slot, species, 30 if number >= LONE else 0)
            row[12] = 1 if shared else scope
            struct.pack_into("<3h", row, 14, *keys)
            row[20], row[24] = URGENT if number >= MATTERS else COMMON, 1 if number >= LONE else 22
            table += row
    grown = len(table) - (end - REQUESTS)
    out = bytearray(data[:REQUESTS] + table + data[end:])
    struct.pack_into("<I", out, 8, len(table) // REQUEST)
    for at in (*range(32, REQUESTS, 4), REQUESTS + len(table)):  # places in the file
        struct.pack_into("<I", out, at, struct.unpack_from("<I", out, at)[0] + grown)
    return bytes(out)


def sounds(name: str, data: bytes) -> bytes:
    *_, monster, bank = name.split("\\")
    return sound_requests(data, GROUPS[monster], bank == "plus") if monster in GROUPS else data


def change(name: str, kind: int, data: bytes) -> bytes:
    if kind == SOUNDS:
        data = sounds(name, data)
    if kind == PARTS and not any(x in name for x in HAVE_SLOTS):
        return reward_breaks(data, BREAKS)
    if kind == MATERIALS:
        data = both_sides(name, data)
    if kind == TEXTURE:
        if name == ROCK:
            data = stony(data)
        elif SKIN in name and not name.endswith(FLASH):
            data = dimmed(data)
        return data
    if kind == QUEST:
        return quest_data(data)
    if kind == MESSAGE:  # its name ends in questData_<quest>_<language>
        _, quest, language = name.rsplit("_", 2)
        return quest_text(data, json.loads(TEXTS.read_text(encoding="utf-8"))[quest][language])
    if kind == SPOT:
        data = next((moved(data, at) for end, at in SPOTS.items() if name.endswith(end)), data)
    if kind in (CARVES, REWARDS):
        first = FIRST_CARVE + 2 if kind == CARVES else FIRST_REWARD
        items = next((x for end, x in RANK_TABLES.items() if name.endswith(end)), {})
        data = of_rank(data, first, items)
    if kind == SUPPLIES and not name.endswith(NOT_HOT):
        return cool_drinks(data)
    return data


def prepared(path: str, data: bytes) -> bytes:
    file = Path(path)
    kind = QUEST if file.suffix == ".ext" else MESSAGE
    out = fix_archive(data, change) if file.suffix == ".arc" else change(file.stem, kind, data)
    if out == data:
        raise ValueError(f"{path}: nothing to change, is it an original mhgu-mods file?")
    return out


def main() -> int:
    try:
        source, target = map(Path, sys.argv[1:])
    except ValueError:
        print(__doc__)
        return 2
    if source.resolve() == target.resolve():
        print("the output folder must be another one")
        return 2
    quests = json.loads(TEXTS.read_text(encoding="utf-8"))
    files = [source / f"arc/enemy/{x}.arc" for x in ("em111_00", *HAVE_SLOTS)]
    files += [source / f"loc/quest/questData/questData_{quest}.ext" for quest in RANKS]
    for quest in map(str, RANKS):
        texts = quests[quest]
        files.append(source / f"loc/arc/quest/q{quest}.arc")
        files += [source / f"{x}/quest/questData/questData_{quest}_{x}.gmd" for x in texts]
    done = {file.relative_to(source): prepared(str(file), file.read_bytes()) for file in files}
    archives = {x: (source / f"loc/arc/quest/q{x}.arc").read_bytes() for x in SOURCES}
    made = {q: pair_archive(archives[a], archives[b], q) for q, (a, b, *_) in PAIRS.items()}
    made |= {q: alone_archive(archives[a], q) for q, (a, *_) in ALONE.items()}
    made |= {q: road_archive(archives, q) for q in ROADS}
    for number, inside in made.items():
        done[Path(f"loc/arc/quest/q{number}.arc")] = pack(inside)
        for entry, (kind, data) in inside.items():
            if kind in LOOSE:
                done[Path(entry.replace("\\", "/") + LOOSE[kind])] = data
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
