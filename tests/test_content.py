"""content/: the tables ZZF ships for the MHGU SDK."""

import json
import re
from collections import Counter
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest

CONTENT = Path(__file__).resolve().parent.parent / "content"
MAX_ROWS = 9  # rows under a heading on a control page
MAX_LINE = 38  # the smithy box (CONTRIBUTING.md, "Text and languages")
MAX_MATERIALS = 4  # the smithy has four rows
MAX_STYLE_LINE = 39  # the Change Style box
MAX_NOTE_LINE, MAX_NOTE_LINES = 46, 8  # a page of the Hunter's Notes
MAX_NOTICE = 54  # a quest notice: the longest one in Keoaruboru's plugin
# every language MHGU has: English for the rest, so nothing falls back to Chinese
LANGUAGES = {"default", "fre", "spa", "ger", "ita", "chT", "chS"}
COLOURS, FULL_BAR = 7, 450  # of a sharpness bar
GREEN, BLUE, WHITE = 3, 4, 5  # red is 0
LOW_RANK, HIGH_RANK, G_RANK = (
    (3,),
    (5, 6),
    (7, 8),
)  # rarities of materials, from 0 as GU stores them
G4, FULL = 4, 100  # the reward rank of G-star 4; what a reward group's weights add up to
MAX_QUEST_LINES = 7
ESPINAS = ("espinas", "orange_espinas", "white_espinas")
LOW_RANK_RARITY = 3  # these start in Low Rank, where GU has almost no blue


ZINOGRE_PARTS = range(1238, 1259)
TONFA_MODELS = (
    *(20, 24, 28, 40, 42, 49, 64, 69, 73, 88),
    *(105, 108, 109, 110, 118, 126, 144, 170),
)


def test_every_weapon_has_its_own_id_and_text_in_every_language() -> None:
    ids: list[int] = []
    for path in sorted((CONTENT / "equipment" / "weapon").rglob("*.json")):
        table = json.loads(path.read_text(encoding="utf-8"))
        assert path.parent.name == f"w{table['weapon']:02}"
        for weapon in table["equipments"]:
            ids.append(weapon["id"])
            for text in (weapon["name"], weapon["details"]):
                assert set(text) == LANGUAGES
                for value in text.values():
                    assert all(0 < len(x) <= MAX_LINE for x in value.split("\n")), value
    # the SDK's own numbers for these weapons: a save keeps them, so they never move
    prototypes = [4097, 4098, 4353, 4354, 4609, 4610, 4611, 4865, 4866, 4867]
    # mhgu-mods gives out 10000-49999 (its tools/weapon_ids.py), so ZZF starts at 50000
    tonfas = [50000 + model for model in TONFA_MODELS]
    magnet_spikes = [50300 + model for model in (2, 3, 5, 8, 19, 26, 37, 38, 39)]
    # game classes: 10000 + Frontier's number (Heavy Bowgun, Dual Blades, Long Sword, Horn, Axe)
    voljang = [13530, 24735, 24741, 24750, 24756]
    # ZZF's numbers: an Accel Axe per monster, two of Doragyurosu's, three thorn long swords
    own = [*range(50400, 50421)]
    doragyurosu = [
        *(10921, 10922, 10942, 10943, 10956, 10959, 14855, 14858, 14887, 14890, 14914, 14917),
        *(14997, 15000, 15035, 15038, 15054, 15057, 15090, 15093, 24300, 24690),
    ]
    varusaburosu = [12922, 12927, 22813, 22818, 22823, 22828, 25072]
    block = [*range(15219, 15237), *range(15245, 15253)]  # their pack's numbers, from Inagami on
    block += [13784, 13788, 13916, 13920, 25606, 26104, 26108, 26112, 26944, 26960]
    first_looks = [(852, 855, 858, 861, 864, 867, 870, 873), (188, 191, 194)]  # green Espinas
    first_looks += [(975, 987, 998, 1006, 1043, 1050, 1058, 1066), (241, 248)]  # orange
    first_looks += [(4085, 4088, 4091, 4094, 4097, 4100, 4103, 4106), (758, 760, 762)]  # white
    espinas = [10000 + number for group in first_looks for number in group]
    espinas += range(41501, 41544)  # their pack's numbers
    disufiroa = [11905, 19021, 19046, 19072, 21599, 22840]
    elzelion = [13859, *range(25872, 25877)]
    giants = [10720, 16783, 14113, 14109, 14394, 10316, 15899, 10101, 10877, 11018]  # Shen Gaoren
    giants += [16423, 10049, 15817, 14859, 14519, 10317, 14565, 10138, 15351, 10828, 10088]  # Yama
    light = [*range(19685, 19692), 19708, 12092, 12097, 12102, 21602]  # Zerureusu
    g_rank = disufiroa + elzelion
    classes = sorted(
        voljang + doragyurosu + varusaburosu + block + espinas + g_rank + giants + light
    )
    assert sorted(ids) == prototypes + classes + tonfas + magnet_spikes + own


def test_every_weapon_level_costs_materials_and_hits_harder() -> None:
    potion = 9  # what mhgu-mods' placeholder recipes ask for
    for path in sorted((CONTENT / "equipment" / "weapon").rglob("*.json")):
        for weapon in json.loads(path.read_text(encoding="utf-8"))["equipments"]:
            *steps, last = weapon["levels"]
            recipes = [weapon["forge_recipe"], *(level["upgrade_recipe"] for level in steps)]
            assert "upgrade_recipe" not in last
            for recipe in recipes:
                items = [item for item, _ in recipe["materials"]]
                assert 0 < len(items) == len(set(items)) <= MAX_MATERIALS and potion not in items
            attack = [level["attack"] for level in weapon["levels"]]
            assert attack == sorted(set(attack)), weapon["id"]


def top_colour(level: dict[str, Any]) -> tuple[int, int]:
    """The best sharpness colour a level shows (0 red ... 6 purple) and how long it is."""
    bar = 150 + 25 * level["sharpness_level"]  # GU's own bar length
    colour = next(i for i, end in enumerate(level["sharpness"]) if end >= bar)
    return colour, bar - level["sharpness"][colour - 1]


def test_every_upgrade_improves_the_sharpness_and_loses_nothing() -> None:
    for path in sorted((CONTENT / "equipment" / "weapon").rglob("*.json")):
        weapons = json.loads(path.read_text(encoding="utf-8"))["equipments"]
        becomes_another = {x["derived_from"]["from"] for x in weapons if "derived_from" in x}
        for weapon in weapons:
            levels = weapon["levels"]
            for key in ("slots", "affinity", "element_value"):
                values = [level.get(key, 0) for level in levels]
                assert values == sorted(values), (weapon["id"], key)
            if path.parent.name in ("w04", "w06"):  # no sharpness: each level loads as much or more
                loads = [level["load_shell_count"] for level in levels]
                assert all(a <= b for x, y in pairwise(loads) for a, b in zip(x, y, strict=True))
                for level, load in zip(
                    levels, loads, strict=True
                ):  # no shot with an empty magazine
                    usable = zip(level["load_enable_shell"], load, strict=True)
                    assert all(count for enabled, count in usable if enabled), weapon["id"]
                continue
            if path.parent.name == "w10":
                continue
            for level in levels:
                bounds = level["sharpness"]
                assert bounds == sorted(bounds)
                assert (len(bounds), bounds[-1]) == (COLOURS, FULL_BAR)
            tops = [top_colour(level) for level in levels]
            assert tops == sorted(set(tops)), weapon["id"]
            if weapon["rarity"] <= LOW_RANK_RARITY:
                assert tops[0][0] <= GREEN, weapon["id"]
            if weapon["id"] not in becomes_another:
                high_only = path.stem in HIGH_WEAPONS
                assert tops[-1][0] >= (BLUE if high_only else WHITE), weapon["id"]


def used_ranks(recipes: list[dict[str, Any]], monster: str = "voljang") -> set[int]:
    """The rarities of the monster's materials these recipes ask for."""
    file = json.loads((CONTENT / "item" / f"{monster}.json").read_text(encoding="utf-8"))
    rarity = {item["id"]: item["rarity"] for item in file["items"]}
    return {rarity[i] for recipe in recipes for i, _ in recipe["materials"] if i in rarity}


def test_voljang_weapons_ask_for_the_parts_of_their_rank() -> None:
    for path in sorted((CONTENT / "equipment" / "weapon").rglob("voljang.json")):
        weapon = json.loads(path.read_text(encoding="utf-8"))["equipments"][0]
        recipes = [weapon["forge_recipe"], *(x["upgrade_recipe"] for x in weapon["levels"][:-1])]
        assert used_ranks(recipes[:2]) <= set(HIGH_RANK), path
        assert used_ranks(recipes[3:]) <= set(G_RANK), path


def test_doragyurosu_weapons_climb_the_three_ranks() -> None:
    files = sorted((CONTENT / "equipment" / "weapon").rglob("doragyurosu.json"))
    classes = (0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 18)
    assert [path.parent.name for path in files] == [f"w{number:02}" for number in classes]
    *files, accel_axe = files  # ZZF's own: forged in High Rank
    weapon = json.loads(accel_axe.read_text(encoding="utf-8"))["equipments"][0]
    steps = [weapon["forge_recipe"], *(x["upgrade_recipe"] for x in weapon["levels"][:-1])]
    assert used_ranks(steps[:1], "doragyurosu") == {6}
    assert used_ranks(steps[1:2], "doragyurosu") <= set(HIGH_RANK)
    assert used_ranks(steps[3:], "doragyurosu") <= set(G_RANK)
    for path in files:
        weapons = json.loads(path.read_text(encoding="utf-8"))["equipments"]
        recipes = [
            recipe
            for weapon in weapons
            for recipe in (
                weapon["forge_recipe"],
                *(level["upgrade_recipe"] for level in weapon["levels"][:-1]),
            )
        ]
        step = LOW_RANK + HIGH_RANK  # the first level of High Rank still takes a Low Rank part
        ranks = (LOW_RANK, LOW_RANK, step, HIGH_RANK, G_RANK, G_RANK, G_RANK)
        for recipe, rank in zip(recipes, ranks, strict=True):
            used = used_ranks([recipe], "doragyurosu")
            assert used and used <= set(rank), (path, recipe)
            assert rank != step or len(used) > 1, path
        attack = [level["attack"] for weapon in weapons for level in weapon["levels"]]
        assert attack == sorted(set(attack)), path
        first, second = weapons  # the first one, at its last level, becomes the second
        assert (first["rarity"], second["rarity"]) == (3, 8)
        assert second["derived_from"] == {
            "from": first["id"],
            "level": len(first["levels"]),
            "recipe": second["derived_from"]["recipe"],
        }
        evolves = used_ranks([second["derived_from"]["recipe"]], "doragyurosu")
        assert evolves == {6, 7}, path  # forged from nothing it asks for G Rank parts alone


def test_varusaburosu_weapons_climb_the_three_ranks() -> None:
    files = sorted((CONTENT / "equipment" / "weapon").rglob("varusaburosu.json"))
    assert [path.parent.name for path in files] == [
        f"w{number:02}" for number in (0, 1, 2, 3, 4, 8, 10, 18)
    ]
    *files, accel_axe = files  # ZZF's own: forged in High Rank
    (weapon,) = json.loads(accel_axe.read_text(encoding="utf-8"))["equipments"]
    steps = [weapon["forge_recipe"], *(x["upgrade_recipe"] for x in weapon["levels"][:-1])]
    assert used_ranks(steps[:1], "varusaburosu") == {6}
    assert all(used_ranks([x], "varusaburosu") <= set(G_RANK) for x in steps[3:])
    for path in files:
        (weapon,) = json.loads(path.read_text(encoding="utf-8"))["equipments"]
        recipes = [weapon["forge_recipe"], *(x["upgrade_recipe"] for x in weapon["levels"][:-1])]
        used = [used_ranks([recipe], "varusaburosu") for recipe in recipes]
        assert all(ranks == set(LOW_RANK) for ranks in used[:2]), path
        assert used[2:4] == [{*LOW_RANK, 6}, {6}], path
        assert used[4] == {6, 7}, path
        assert all(ranks and ranks <= set(G_RANK) for ranks in used[5:]), path


NEW_WEAPONS = {  # monster: how many weapons
    "inagami": 19,
    "hyujikiki": 11,
    "toa_tesukatora": 5,
    "keoaruboru": 5,
    "zerureusu": 13,
}
G_WEAPONS = {"disufiroa": 7, "elzelion": 7}  # monsters met only in G Rank
HIGH_WEAPONS = {"shen_gaoren": 11, "yama_tsukami": 12}  # Low and High Rank: theirs stop there
HIGH_TOP_ATTACK = 220
WITH_ARMOUR = (*NEW_WEAPONS, *G_WEAPONS, *HIGH_WEAPONS)
ESPINAS_WEAPONS = {  # lines with two looks and weapons with one, for each Espinas
    "espinas": (12, 3),
    "orange_espinas": (11, 5),
    "white_espinas": (12, 3),
}


@pytest.mark.parametrize("monster", NEW_WEAPONS)
def test_low_rank_weapons_climb_the_three_ranks(monster: str) -> None:
    high = {5, 6}
    ranks = [{3}, {3}, {3, *high}, high, {*high, *G_RANK}, set(G_RANK), set(G_RANK)]
    weapons = [
        weapon
        for path in (CONTENT / "equipment" / "weapon").rglob(f"{monster}.json")
        for weapon in json.loads(path.read_text(encoding="utf-8"))["equipments"]
    ]
    assert len(weapons) == NEW_WEAPONS[monster]
    asked: set[int] = set()
    for weapon in weapons:
        assert weapon["rarity"] == LOW_RANK_RARITY
        recipes = [weapon["forge_recipe"], *(x["upgrade_recipe"] for x in weapon["levels"][:-1])]
        for recipe, rank in zip(recipes, ranks, strict=True):
            used = used_ranks([recipe], monster)
            assert used and used <= rank, weapon["id"]
            asked |= {item for item, _ in recipe["materials"]}
    items = json.loads((CONTENT / "item" / f"{monster}.json").read_text(encoding="utf-8"))["items"]
    assert {item["id"] for item in items} <= asked  # every part has its use


@pytest.mark.parametrize("monster", G_WEAPONS)
def test_g_rank_weapons_use_every_part_of_their_monster(monster: str) -> None:
    weapons = [
        weapon
        for path in (CONTENT / "equipment" / "weapon").rglob(f"{monster}.json")
        for weapon in json.loads(path.read_text(encoding="utf-8"))["equipments"]
    ]
    assert len(weapons) == G_WEAPONS[monster]
    asked: set[int] = set()
    for weapon in weapons:
        assert (weapon["rarity"], len(weapon["levels"])) == (10, 3)
        recipes = [weapon["forge_recipe"], *(x["upgrade_recipe"] for x in weapon["levels"][:-1])]
        for recipe in recipes:
            assert used_ranks([recipe], monster), weapon["id"]
            asked |= {item for item, _ in recipe["materials"]}
    items = json.loads((CONTENT / "item" / f"{monster}.json").read_text(encoding="utf-8"))["items"]
    assert {item["id"] for item in items} <= asked


@pytest.mark.parametrize("monster", HIGH_WEAPONS)
def test_weapons_of_the_giants_use_every_part_and_stop_in_high_rank(monster: str) -> None:
    weapons = {
        weapon["id"]: weapon
        for path in (CONTENT / "equipment" / "weapon").rglob(f"{monster}.json")
        for weapon in json.loads(path.read_text(encoding="utf-8"))["equipments"]
    }
    assert len(weapons) == HIGH_WEAPONS[monster]
    second = {w["derived_from"]["from"]: w for w in weapons.values() if "derived_from" in w}
    asked: set[int] = set()
    for number, weapon in weapons.items():
        two_looks = number in second or "derived_from" in weapon
        later = "derived_from" in weapon  # the second look: born in High Rank
        assert weapon["rarity"] == (7 if later else LOW_RANK_RARITY)
        assert len(weapon["levels"]) == (2 if later else 4 if two_looks else 5)
        assert weapon["levels"][-1]["attack"] <= HIGH_TOP_ATTACK
        recipes = [weapon["forge_recipe"], *(x["upgrade_recipe"] for x in weapon["levels"][:-1])]
        if number in second:
            after = second[number]
            assert after["derived_from"]["level"] == len(weapon["levels"])
            assert after["levels"][0]["attack"] > weapon["levels"][-1]["attack"]
            recipes.append(after["derived_from"]["recipe"])
        low, high = set(LOW_RANK), set(HIGH_RANK)
        ranks = [high] * len(recipes) if later else [low, low, low | high, *[high] * 3]
        for recipe, rank in zip(recipes, ranks, strict=False):
            used = used_ranks([recipe], monster)
            assert used and used <= rank, number
            asked |= {item for item, _ in recipe["materials"]}
    items = json.loads((CONTENT / "item" / f"{monster}.json").read_text(encoding="utf-8"))["items"]
    assert {item["rarity"] for item in items} == {*LOW_RANK, *HIGH_RANK}
    assert {item["id"] for item in items} <= asked


@pytest.mark.parametrize("monster", ESPINAS_WEAPONS)
def test_espinas_weapons_climb_the_three_ranks(monster: str) -> None:
    high = {5, 6}
    ranks = [{3}, {3}, {3, *high}, high, {*high, *G_RANK}, set(G_RANK), set(G_RANK)]
    weapons = {
        weapon["id"]: weapon
        for path in (CONTENT / "equipment" / "weapon").rglob(f"{monster}.json")
        for weapon in json.loads(path.read_text(encoding="utf-8"))["equipments"]
    }
    last = {w["derived_from"]["from"]: w for w in weapons.values() if "derived_from" in w}
    asked: set[int] = set()
    single = 0
    for number, weapon in weapons.items():
        if "derived_from" in weapon:
            assert (weapon["rarity"], len(weapon["levels"])) == (8, 3)
            assert used_ranks([weapon["forge_recipe"]], monster) <= set(G_RANK)
            continue
        assert weapon["rarity"] == LOW_RANK_RARITY
        recipes = [weapon["forge_recipe"], *(x["upgrade_recipe"] for x in weapon["levels"][:-1])]
        if number in last:
            second = last[number]
            assert (second["derived_from"]["level"], len(weapon["levels"])) == (4, 4)
            assert second["levels"][0]["attack"] > weapon["levels"][-1]["attack"]
            recipes += [second["derived_from"]["recipe"]]
            recipes += [x["upgrade_recipe"] for x in second["levels"][:-1]]
        else:
            single += 1
        for recipe, rank in zip(recipes, ranks, strict=True):
            used = used_ranks([recipe], monster)
            assert used and used <= rank, number
            asked |= {item for item, _ in recipe["materials"]}
    assert (len(last), single) == ESPINAS_WEAPONS[monster]
    items = json.loads((CONTENT / "item" / f"{monster}.json").read_text(encoding="utf-8"))["items"]
    assert {item["id"] for item in items} <= asked  # every part has its use


def test_rarity_attack_and_price_go_together_as_in_the_game() -> None:
    # rarity: first attack, price; from GU's own 1187 weapons
    bands = {
        1: ((80, 110), (680, 1200)),
        2: ((80, 120), (1020, 2600)),
        3: ((110, 140), (1900, 4444)),
        4: ((110, 170), (4000, 13000)),
        5: ((130, 190), (10000, 14000)),
        6: ((150, 210), (14000, 20000)),
        7: ((160, 250), (16000, 30000)),
        8: ((220, 280), (14000, 35000)),
        9: ((260, 300), (28000, 45000)),
        10: ((250, 320), (52000, 70000)),
    }
    first_high, first_g = 4, 8  # GU's rarity says in which rank a weapon is born
    monsters = ("voljang", "doragyurosu", "varusaburosu", *NEW_WEAPONS, *ESPINAS, *G_WEAPONS)
    monsters += tuple(HIGH_WEAPONS)
    for path in sorted((CONTENT / "equipment" / "weapon").rglob("*.json")):
        for weapon in json.loads(path.read_text(encoding="utf-8"))["equipments"]:
            rarity = weapon["rarity"]
            values = weapon["levels"][0]["attack"], weapon["price"]
            for value, (low, high) in zip(values, bands[rarity], strict=True):
                assert low <= value <= high, (weapon["id"], value)
            forge = weapon["forge_recipe"]
            upgrades = [x["upgrade_recipe"] for x in weapon["levels"][:-1]]
            forged, all_used = (
                {x for monster in monsters for x in used_ranks(recipes, monster)}
                for recipes in ([forge], [forge, *upgrades])
            )
            if rarity < first_high:
                assert forged <= set(LOW_RANK), weapon["id"]
            elif rarity < first_g:
                assert forged <= set(HIGH_RANK), weapon["id"]
                assert not all_used & set(LOW_RANK), weapon["id"]
            else:
                assert forged <= set(G_RANK), weapon["id"]


def test_the_step_to_a_new_rank_takes_parts_of_both() -> None:
    def rank(recipe: dict[str, Any], monster: str) -> list[int]:
        order = (LOW_RANK, HIGH_RANK, G_RANK)
        return [i for i, x in enumerate(order) if used_ranks([recipe], monster) & set(x)]

    for monster in (
        "voljang",
        "doragyurosu",
        "varusaburosu",
        *NEW_WEAPONS,
        *ESPINAS,
        *HIGH_WEAPONS,
    ):
        for path in sorted((CONTENT / "equipment" / "weapon").rglob("*.json")):
            for weapon in json.loads(path.read_text(encoding="utf-8"))["equipments"]:
                upgrades = [x["upgrade_recipe"] for x in weapon["levels"][:-1]]
                ranks = [rank(x, monster) for x in (weapon["forge_recipe"], *upgrades)]
                if not any(ranks):
                    continue  # another monster's
                for before, after in pairwise(ranks):
                    climbs = after[-1] > before[-1]
                    assert after == ([before[-1], after[-1]] if climbs else before[-1:]), path


def test_zinogre_weapons_ask_for_the_parts_of_their_rank() -> None:
    high, g_rank = {1239, 1242, 1245, 1248, 1253, 1256}, {1240, 1243, 1246, 1249, 1251, 1254, 1257}
    for path, number in (("w17/frontier_tonfa.json", 50170), ("w18/zinogre.json", 50401)):
        table = json.loads((CONTENT / "equipment" / "weapon" / path).read_text(encoding="utf-8"))
        weapon = next(x for x in table["equipments"] if x["id"] == number)
        recipes = [weapon["forge_recipe"], *(x["upgrade_recipe"] for x in weapon["levels"][:-1])]
        parts = [{i for i, _ in x["materials"] if i in ZINOGRE_PARTS} for x in recipes]
        assert all(p and p <= high for p in parts[:2])
        assert parts[2] & high and parts[2] & g_rank  # the step up to G Rank
        assert all(p and p <= g_rank for p in parts[3:])


def test_voljang_armour_has_whole_sets_that_reach_g_rank() -> None:
    skill_points, activates = 30, 10  # a set of GU's of this rarity; the points a skill needs
    for name, number, gunner in (("blademaster", 11877, False), ("gunner", 11878, True)):
        path = CONTENT / "equipment" / "armor" / f"voljang_{name}.json"
        parts = json.loads(path.read_text(encoding="utf-8"))["equipments"]
        assert [(part["id"], part["part"]) for part in parts] == [(number, i) for i in range(5)]
        points: Counter[int] = Counter()
        for part in parts:
            assert (part["gunner_wearable"], part["blade_wearable"]) == (gunner, not gunner)
            for text in (part["name"], part["details"]):
                assert set(text) == LANGUAGES
                for value in text.values():
                    assert all(0 < len(x) <= MAX_LINE for x in value.split("\n")), value
            points.update(dict(part["skills"]))
            *steps, last = part["levels"]
            recipes = [part["forge_recipe"], *(level["upgrade_recipe"] for level in steps)]
            assert "upgrade_recipe" not in last
            assert all(0 < len(recipe["materials"]) <= MAX_MATERIALS for recipe in recipes)
            defense = [level["defense"] for level in part["levels"]]
            assert defense == sorted(set(defense))
            assert part["levels"] == parts[0]["levels"]  # the SDK refuses a set with two ladders
            # as in GU: High Rank parts up to the limit break, G Rank ones after it
            high = next(i for i, level in enumerate(part["levels"]) if level.get("limit"))
            assert used_ranks(recipes[:high]) == set(HIGH_RANK)
            assert used_ranks(recipes[high:]) == set(G_RANK)
        assert points.total() == skill_points
        assert set(points.values()) == {activates}


def test_frontier_armour_has_whole_sets_of_its_ranks() -> None:
    sets = (  # file, number, gunners, skill points, first level past the limit
        ("veldora_blademaster", 10634, False, [10, 15], 7),
        ("veldora_gunner", 10635, True, [10, 15], 7),
        ("doragyurosu_z_blademaster", 12117, False, [10] * 4, 4),
        ("doragyurosu_z_gunner", 12118, True, [10] * 4, 4),
        ("varusaburosu_blademaster", 11656, False, [10] * 3, 7),
        ("varusaburosu_gunner", 11657, True, [10] * 3, 7),
        ("inagami_blademaster", 11550, False, [10, 10, 10, 15], 7),
        ("inagami_gunner", 11551, True, [10, 10, 10, 15], 7),
        ("inagami_g_blademaster", 11637, False, [10, 10, 10, 15], 5),
        ("inagami_g_gunner", 11638, True, [10, 10, 10, 15], 5),
        ("hyujikiki_blademaster", 11185, False, [10] * 4, 5),
        ("hyujikiki_gunner", 11186, True, [10] * 4, 5),
        ("toa_tesukatora_blademaster", 11875, False, [10, 10, 10, 15], 5),
        ("toa_tesukatora_gunner", 11876, True, [10, 10, 10, 15], 5),
        ("keoaruboru_blademaster", 11942, False, [10, 10, 15], 5),
        ("keoaruboru_gunner", 11943, True, [10] * 4, 5),
        ("disufiroa_blademaster", 14227, False, [10, 10, 15], 5),
        ("disufiroa_gunner", 14230, True, [10, 10, 15], 5),
        ("elzelion_blademaster", 22084, False, [10, 10, 15], 5),
        ("elzelion_gunner", 22087, True, [10, 10, 15], 5),
        ("shen_gaoren_blademaster", 10216, False, [10, 15, 15], 7),
        ("shen_gaoren_gunner", 10217, True, [10] * 3, 7),
        ("yama_tsukami_blademaster", 10220, False, [10, 10, 15], 7),
        ("yama_tsukami_gunner", 10221, True, [10] * 3, 7),
        ("zerureusu_blademaster", 14860, False, [10] * 3, 7),
        ("zerureusu_gunner", 14865, True, [10] * 3, 7),
    )
    born_in_high = ("veldora", "inagami_blademaster", "inagami_gunner", "zerureusu", *HIGH_WEAPONS)
    for name, number, gunner, skills, limit in sets:
        path = CONTENT / "equipment" / "armor" / f"{name}.json"
        parts = json.loads(path.read_text(encoding="utf-8"))["equipments"]
        assert [(part["id"], part["part"]) for part in parts] == [(number, i) for i in range(5)]
        points: Counter[int] = Counter()
        for part in parts:
            assert (part["gunner_wearable"], part["blade_wearable"]) == (gunner, not gunner)
            for text in (part["name"], part["details"]):
                assert set(text) == LANGUAGES
                for value in text.values():
                    assert all(0 < len(x) <= MAX_LINE for x in value.split("\n")), value
            points.update(dict(part["skills"]))
            levels = part["levels"]
            assert levels == parts[0]["levels"]  # the SDK refuses a set with two ladders
            assert [bool(x.get("limit")) for x in levels] == [
                i >= limit for i in range(len(levels))
            ]
            defense = [level["defense"] for level in levels]
            assert defense == sorted(set(defense))
            assert all("upgrade_recipe" in x for x in levels[:-1])
            assert "upgrade_recipe" not in levels[-1]
            varusa = name.startswith("varusaburosu")
            monster = next(
                (x for x in ("varusaburosu", *WITH_ARMOUR) if name.startswith(x)),
                "doragyurosu",
            )
            used = used_ranks([part["forge_recipe"]], monster)
            if varusa:  # its High Rank also gives the Low Rank ones
                assert used == {*LOW_RANK, 6}, name
            else:
                assert used and used <= set(
                    HIGH_RANK if name.startswith(born_in_high) else G_RANK
                ), name
        assert sorted(points.values()) == skills


def test_espinas_armour_has_whole_sets_of_its_ranks() -> None:
    folder = CONTENT / "equipment" / "armor"
    numbers = []
    for path in sorted(folder.glob("*espinas*.json")):
        parts = json.loads(path.read_text(encoding="utf-8"))["equipments"]
        mask, gunner = path.stem.endswith("_mask"), path.stem.endswith("_gunner")
        g_rank = "_g_" in path.stem
        monster = next(x for x in ("orange_espinas", "white_espinas", "espinas") if x in path.stem)
        numbers.append(parts[0]["id"])
        points = sum(n for part in parts for _, n in part["skills"] if n > 0)
        assert (15 if mask else 30) <= points <= (15 if mask else 45), path.name
        assert [part["part"] for part in parts] == list(range(1 if mask else 5))
        for part in parts:
            assert part["id"] == numbers[-1]
            assert (part["gunner_wearable"], part["blade_wearable"]) == (
                mask or gunner,
                not gunner,
            )
            assert len(part["skills"]) <= len(parts) + 4 * mask
            for text in (part["name"], part["details"]):
                assert set(text) == LANGUAGES
                for value in text.values():
                    assert all(0 < len(x) <= MAX_LINE for x in value.split("\n")), value
            levels = part["levels"]
            assert levels == parts[0]["levels"]  # the SDK refuses a set with two ladders
            defense = [level["defense"] for level in levels]
            assert defense == sorted(set(defense))
            assert [("upgrade_recipe" in x) for x in levels] == [True] * (len(levels) - 1) + [False]
            used = used_ranks([part["forge_recipe"]], monster)
            assert used and used <= set(G_RANK if g_rank else HIGH_RANK), path.name
    assert sorted(numbers) == [*range(10403, 10409), *range(41601, 41616)]


def test_hanging_armour_has_the_same_pieces_in_the_converter_and_the_tables() -> None:
    models = json.loads((CONTENT.parent / "converter" / "models.json").read_text("utf-8"))
    hangs = {
        part["name"]
        for entry in models
        for part in entry["parts"]
        if part["kind"] == "armour" and ("cape" in part or "hang" in part)
    }
    chains = {
        name
        for path in (CONTENT / "equipment" / "armor").glob("*.json")
        for part in json.loads(path.read_text(encoding="utf-8"))["equipments"]
        for name in part.get("chain", {}).values()
    }
    assert hangs == chains


@pytest.mark.parametrize(
    ("monster", "parts"),
    [
        ("doragyurosu", "12345"),
        ("varusaburosu", "1"),
        ("inagami", "123"),
        ("hyujikiki", "e123"),  # e: "capture"
        ("toa_tesukatora", "12"),
        ("keoaruboru", "123"),
        *((monster, "e1234") for monster in ESPINAS),
    ],
)
def test_breaks_pay_the_materials_of_each_rank(monster: str, parts: str) -> None:
    def table(name: str) -> Any:
        return json.loads((CONTENT / name / f"{monster}.json").read_text(encoding="utf-8"))

    rarity = {item["id"]: item["rarity"] for item in table("item")["items"]}
    rewards = table("monster_reward")["rewards"]
    assert [row["rank"] for row in rewards] == [1, 2, G4]
    for row, ranks in zip(rewards, (LOW_RANK, LOW_RANK + HIGH_RANK, G_RANK), strict=True):
        assert [group["condition"][-1] for group in row["groups"]] == list(parts)
        for group in row["groups"]:
            assert sum(entry["weight"] for entry in group["entries"]) == FULL
            paid = {rarity[entry["item"]] for entry in group["entries"]}
            assert paid <= set(ranks) and paid & set(ranks[-len(HIGH_RANK) :])


def test_simplified_chinese_holds_no_traditional_letters() -> None:
    # The ones a hand-made conversion left behind once.
    left = set("別報帥爐獸環睏結聾荊藝許說達們這為時會還個無龍")
    for path in CONTENT.rglob("*.json"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if '"chS":' in line:
                assert not left & set(line), f"{path.name}: {line.strip()}"


def test_every_style_has_text_and_controls_in_every_language() -> None:
    file = json.loads((CONTENT / "style" / "text.json").read_text(encoding="utf-8"))
    styles = file["styles"]
    assert [s["id"] for s in styles] == list(range(10, 19))  # mhgu-mods' style numbers
    for style in styles:
        for text in (style["name"], style["details"], style["manual"]):
            assert set(text) == LANGUAGES
        for value in style["details"].values():
            assert all(0 < len(x) <= MAX_STYLE_LINE for x in value.split("\r\n")), value
        for lines in style["manual"].values():
            for page in "\n".join(lines).split("\n\n"):
                heading, *rows = page.split("\n")
                assert "\u3010" in heading, heading
                assert 1 <= len(rows) <= MAX_ROWS, page
                if "\t" in page:  # a button page: the SDK refuses the whole manual otherwise
                    assert all(re.fullmatch(r"[^\t]+\t[^\t]+", row) for row in rows), page
        # the same buttons in every language; the Chinese lists are their author's own
        manual = [m for code, m in style["manual"].items() if not code.startswith("ch")]
        keys = [[sorted(re.findall(r"\{\w+\}", line)) for line in m] for m in manual]
        assert all(k == keys[0] for k in keys)
    # the Magnet Spike's, by their Chinese text in its plugin; Keoaruboru's by their English one
    assert file["prompts"]
    for source, text in file["prompts"].items():
        assert set(text) == LANGUAGES
        seen = [re.sub(r"</?COL[^>]*>", "", x) for x in text.values()]
        longest = MAX_NOTICE if source.isascii() else MAX_LINE
        assert all(0 < len(x) <= longest for x in seen), source


ITEM_LANGUAGES = LANGUAGES - {"default"} | {"eng"}  # the SDK's item tables name English


@pytest.mark.parametrize(
    ("monster", "numbers", "ranks"),
    [
        ("voljang", [31714, *range(33346, 33360)], HIGH_RANK + G_RANK),
        (
            "doragyurosu",
            [*range(22954, 22964), 25423, 26114, 32816, 32820],
            LOW_RANK + HIGH_RANK + G_RANK,
        ),
        ("varusaburosu", [*range(31183, 31195)], LOW_RANK + HIGH_RANK + G_RANK),
        (
            "inagami",
            [29585, *range(29630, 29643), *range(50000, 50004)],
            LOW_RANK + HIGH_RANK + G_RANK,
        ),
        (
            "hyujikiki",
            [*range(29650, 29660), *range(50004, 50012)],
            LOW_RANK + HIGH_RANK + G_RANK,
        ),
        (
            "toa_tesukatora",
            [*range(29660, 29668), *range(32826, 32833), 50012],
            LOW_RANK + HIGH_RANK + G_RANK,
        ),
        (
            "keoaruboru",
            [*range(29680, 29688), *range(50013, 50021)],
            LOW_RANK + HIGH_RANK + G_RANK,
        ),
        (
            "espinas",
            [*range(21046, 21053), 23720, *range(43501, 43515)],
            LOW_RANK + HIGH_RANK + G_RANK,
        ),
        (
            "orange_espinas",
            [*range(21053, 21061), *range(43515, 43531)],
            LOW_RANK + HIGH_RANK + G_RANK,
        ),
        (
            "white_espinas",
            [*range(21868, 21876), *range(43531, 43546)],
            LOW_RANK + HIGH_RANK + G_RANK,
        ),
    ],
)
def test_materials_fit_the_game(monster: str, numbers: list[int], ranks: tuple[int, ...]) -> None:
    path = CONTENT / "item" / f"{monster}.json"
    items = json.loads(path.read_text(encoding="utf-8"))["items"]
    # mhgu-mods' own numbers for these materials: a save keeps them, so they never move
    assert sorted(item["id"] for item in items) == numbers
    for item in items:
        assert item["rarity"] in ranks
        for text, lines, latin, chinese in (
            (item["name"], 1, 25, 8),
            (item["description"], 3, 36, 17),
        ):
            assert set(text) == ITEM_LANGUAGES
            for language, value in text.items():
                rows = value.split("\n")
                assert len(rows) <= lines, value
                limit = chinese if language[:2] == "ch" else latin
                assert all(0 < len(row) <= limit for row in rows), value


@pytest.mark.parametrize(
    "monster", ["inagami", "hyujikiki", "toa_tesukatora", "keoaruboru", *ESPINAS]
)
def test_quests_of_the_new_monsters_fit_the_game(monster: str) -> None:
    def table(name: str) -> Any:
        return json.loads((CONTENT / name / f"{monster}.json").read_text(encoding="utf-8"))

    stars = [quest["star"] for quest in table("quest")["quests"]]
    assert stars[:2] == [3, 7] and set(stars[2:]) <= {13, 14}
    for texts in table("quest_text").values():
        assert set(texts) == ITEM_LANGUAGES
        for language, text in texts.items():
            rows = text["description"].split("\n")
            assert len(rows) <= MAX_QUEST_LINES and all(
                len(x) <= (17 if language[:2] == "ch" else 40) for x in rows
            )


def test_voljang_quests_and_rewards_fit_the_game() -> None:
    def table(name: str) -> Any:
        return json.loads((CONTENT / name / "voljang.json").read_text(encoding="utf-8"))

    items = {item["id"]: item for item in table("item")["items"]}
    quests = {quest["quest_id"]: quest for quest in table("quest")["quests"]}
    assert {number: quest["star"] for number, quest in quests.items()} == {
        11000001: 3,
        11000002: 7,
        11000003: 14,
        11000007: 14,
        11000008: 3,
        11000009: 7,
        11000011: 7,
        11000012: 14,
        11000013: 3,
        11000014: 7,
        11000015: 14,
        11020011: 7,
        11020013: 14,
        11020016: 7,
        11020017: 14,
    }
    for texts in table("quest_text").values():
        assert set(texts) == ITEM_LANGUAGES
        for language, text in texts.items():
            rows = text["description"].split("\n")
            assert len(rows) <= MAX_QUEST_LINES and all(
                len(x) <= (17 if language[:2] == "ch" else 40) for x in rows
            )
    assert {int(number) for number in table("quest_text")} == set(quests)
    for row in table("monster_reward")["rewards"]:
        for group in row["groups"]:
            assert sum(entry["weight"] for entry in group["entries"]) == FULL
            for entry in group["entries"]:  # High Rank pays High Rank materials
                assert (items[entry["item"]]["rarity"] in G_RANK) == (row["rank"] == G4)


def test_howling_zinogre_s_breaks_pay_the_materials_of_each_rank() -> None:
    # GU's Zinogre: Shell to Plate, and Cortex to Skymerald
    low_rank = {1238, 1241, 1244, 1247, 1250, 1252, 1255}
    g_rank = {1240, 1243, 1246, 1249, 1251, 1254, 1257}
    path = CONTENT / "monster_reward" / "howling_zinogre.json"
    rewards = json.loads(path.read_text(encoding="utf-8"))["rewards"]
    assert [row["rank"] for row in rewards] == [1, 2, G4]
    for row in rewards:
        for group in row["groups"]:
            assert sum(entry["weight"] for entry in group["entries"]) == FULL
            paid = {entry["item"] for entry in group["entries"]}
            assert bool(paid & g_rank) == (row["rank"] == G4)
            assert (paid <= low_rank) == (row["rank"] == 1)


def test_every_new_monster_has_its_page_in_every_language() -> None:
    file = json.loads((CONTENT / "style" / "text.json").read_text(encoding="utf-8"))
    assert [(n["em"], n.get("variant", 0)) for n in file["notes"]] == [
        *((111, 0), (57, 11), (110, 9), (129, 0), (150, 0), (160, 0), (210, 0)),
        *((180, 15), (181, 15), (190, 15), (166, 0), (107, 0)),
        *((19, 2), (19, 3)),
        (122, 0),
    ]
    for note in file["notes"]:
        assert note["family"] in range(15) and note["danger"] in range(1, 9)
        assert set(note.get("name", LANGUAGES)) == LANGUAGES
        for text in (note["description"], note["tips"]):
            assert set(text) == LANGUAGES
            for language, value in text.items():
                lines = value.split("\r\n")
                assert len(lines) <= MAX_NOTE_LINES, value
                widest = MAX_NOTE_LINE // (2 if language.startswith("ch") else 1)
                assert all(0 < len(x) <= widest for x in lines), value
