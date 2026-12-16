"""Monsters chasing someone who runs into a bubble all walk up to it and attack it, instead of stopping just short.

Run it in the real game with DevHarness (https://github.com/javidahmed64592/Valheim-DevHarness), in its runner/ folder:
    uv run devharness --profile Dev check ../../Valheim-HomeBubble/game-checks/siege.py
"""

import math
import time

MODS = ["HomeBubble"]
# Bones are only used up by hits, so any drop is a monster hitting the bubble.
SETTINGS = {
    "javidahmed64592.homebubble": {
        "Bubble": {"MinutesPerBone": 0, "BaseRadius": 12},
        "Monsters": {"SiegeSeconds": 60},
    },
}

BUBBLE = "HB_HomeBubble"
STATIONS = ("piece_workbench", "forge", "piece_stonecutter", "piece_artisanstation")
BONES = 100.0
RADIUS = 12.0

# Flat, open ground in the test world.
SITE = (-283, 283)
TREES = ("Beech", "Birch", "Oak", "FirTree", "Pinetree", "Bush", "Rock", "rock", "stub", "Pickable")

# How far out each can attack from: 60% of its shortest attack's range, less 0.2 m, plus 0.5 m.
REACH = {"Charred_Melee": 1.26, "Greydwarf": 1.02, "Wolf": 1.5, "Greydwarf_Elite": 1.38, "Troll": 2.7}


def before_each(game):
    """Start at noon, unhurt, in the middle of a bubble, with no monsters around."""
    game.console("tod 0.5")
    game.console("env Clear")
    game.cheat("god", True)
    game.cheat("ghost", False)
    clear(game)
    bubble = the_bubble(game)
    game.save_on(bubble, "fuel", "float", BONES)
    game.move(bubble["position"])


def clear(game):
    """Take every monster away."""
    for prefab in REACH:
        for monster in game.find(prefab, radius=100):
            game.remove(monster)


def the_bubble(game):
    """Return the bubble, building it and its stations on open ground the first time."""
    found = game.find(BUBBLE, radius=100)
    if found:
        return found[0]

    x, z = SITE
    game.console(f"goto {x} {z}")
    game.wait_until(lambda: arrived(game), "the character to arrive where the bubble goes", timeout=60)
    for thing in game.find(radius=40):
        if thing["prefab"].startswith(TREES):
            game.remove(thing)

    height = game.state()["position"][1]
    for index, station in enumerate(STATIONS):
        angle = (index + 0.5) * math.pi / 2  # out of the way, and of the view, of the monsters
        game.move([x + 5 * math.cos(angle), height, z + 5 * math.sin(angle)])
        game.spawn(station, distance=0.5)
    game.move([x, height, z])
    bubble = game.spawn(BUBBLE, distance=0.5)
    game.save_on(bubble, "fuel", "float", BONES)
    time.sleep(6)  # it counts its stations once a second, and the dome grows
    return bubble


def arrived(game):
    """Whether the character is standing still at the site, after the teleport."""
    before = game.state()["position"]
    time.sleep(0.5)
    after = game.state()["position"]
    return math.dist(after[::2], SITE) < 5 and math.dist(before, after) < 0.01 and after[1] > 31


def beyond_wall(bubble, monster):
    """Return how many metres outside the bubble's wall a monster is."""
    return math.dist(monster["position"][::2], bubble["position"][::2]) - RADIUS


def lure(game, prefab, count, outside, near):
    """Have monsters chase the character from outside the bubble, then put it back in the middle."""
    bubble = the_bubble(game)
    x, y, z = bubble["position"]
    wait_at = [x + RADIUS + 6, y, z]  # far enough out not to be knocked into the bubble early
    game.move(wait_at)
    game.look_at([wait_at[0] + outside, y + 1, z])  # what it spawns faces it, and so notices it
    time.sleep(0.5)
    places = [[wait_at[0] + outside, y + 1, z + 3 * (index - (count - 1) / 2)] for index in range(count)]
    for _ in range(4):
        monsters = [game.spawn(prefab, position=place) for place in places]
        if all_near(game, monsters, near):
            break
        clear(game)  # they didn't notice the character
    else:
        raise AssertionError(f"{count} {prefab} never chased the character")
    begins = len(sieges(game))
    game.move([x, y, z])
    game.wait_until(lambda: len(sieges(game)) >= begins + count, f"{count} {prefab} to go for the bubble")
    return bubble, monsters


def all_near(game, monsters, near, timeout=12):
    """Wait for every monster to come up to the character, and return whether they did."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if all(game.thing(monster)["distance"] < near for monster in monsters):
            return True
        time.sleep(0.05)
    return False


def sieges(game):
    """Return the log's lines about a monster starting on the bubble."""
    return [entry for entry in game.log("Info") if "attacks the bubble" in entry["text"]]


def expect_all_attack(game, prefab, count, outside, near=5):
    """Expect every monster to end up where it can hit the wall, and the bubble to be hit."""
    bubble, monsters = lure(game, prefab, count, outside, near)
    time.sleep(6)
    # Their lunges carry them through the wall and they step back out, so look for a while.
    seen = [[beyond_wall(bubble, game.thing(monster)) for monster in monsters] for _ in range(60) if not time.sleep(0.1)]
    used = BONES - game.saved(bubble, fuel="float")["fuel"]
    where = [f"{min(out):.2f} to {max(out):.2f} m" for out in zip(*seen, strict=True)]
    print(f"    {count} {prefab} from {outside} m: {', '.join(where)} out, {used:.2f} bones used")
    for out, described in zip(zip(*seen, strict=True), where, strict=True):
        game.expect(
            any(0 <= distance <= REACH[prefab] for distance in out),
            f"every {prefab} to get within {REACH[prefab]} m outside the wall, but one stayed {described} out",
        )
    game.expect(used > 0, f"{prefab} to use up bones by hitting the wall")


def check_charred_warriors(game):
    """Three Charred Warriors, as in the player's report."""
    expect_all_attack(game, "Charred_Melee", 3, 10)


def check_charred_warrior_close(game):
    """One right behind the character when it runs in."""
    expect_all_attack(game, "Charred_Melee", 1, 6)


def check_greydwarfs(game):
    """The shortest reach of all."""
    expect_all_attack(game, "Greydwarf", 3, 10)


def check_wolves(game):
    """Fast, and slow to stop."""
    expect_all_attack(game, "Wolf", 3, 10)


def check_greydwarf_brutes(game):
    """Heavier ones."""
    expect_all_attack(game, "Greydwarf_Elite", 2, 10)


def check_troll(game):
    """Big, with a long reach, so it doesn't come as near to the character."""
    expect_all_attack(game, "Troll", 1, 12, near=9)
