# Home Bubble: Design

## Aim

A safe home, earned late in the game and kept going with bones. You can build, restock and get ready inside in your own time. It's a place to come back to, not a way to win a fight: enemies that chased you home stay and attack it.

## How It Works

The piece is a copy of the shield generator with the look of the trader's force field. `Bubble/HomeBubbleZone.cs` is its behaviour.

- **Stations.** A bubble claims a Workbench, Forge, Stonecutter and Artisan Table in build range, and no other bubble can use those. It always takes the most upgraded one of each. If one is destroyed it takes the next best, and goes down if there is none.
- **Size.** It grows with the upgrades on those stations. A Black Forge and Galdr Table count too, but are never needed.
- **Bones** burn down over time and with every hit.
- **Overlapping bubbles** show one surface. Two spheres always meet in a flat circle, so `FieldClipper` only has to cut along planes.

### Monsters

Monsters see a bubble as a safe zone, like a trader's camp. The game's rules alone let a monster follow a target in, so one that gets inside is put back out.

A monster that was fighting someone who then ran inside starts a siege (`BubbleSiege`), and allies close by join in. Its own AI is skipped during that time, because it would flee, choose weapons for the wrong distance, or attack buildings. It gives up after `SiegeSeconds`, and being hit from inside starts that time again.

### Raids

The server chooses raids, and a dedicated server has no objects loaded. So `BubbleRegistry` reads the bubbles from the saved world data, a little at a time. Players inside a bubble are left out when the game chooses where to start a raid. A raid that was held off starts later, once someone has been away from all bubbles for a few minutes.

## Saved Data

On the piece, all starting with `HB_`: radius, upgrades, its four stations, whether it's broken or switched off, and when bones were last used. The owner makes the changes. `HB_Toggle` and `HB_Hit` are the RPCs to it.

The held-off raid isn't saved. It's forgotten when the world closes.

The mod adds a piece, so everyone needs it, and gameplay settings follow the server.

## Decisions

- **The best station counts, not the first.** A bubble doesn't wait for the one it started with to be rebuilt.
- **Stations that BenchLink brings into range count**, also the two optional ones.
- **Switching it on or off needs access to the ward** it stands in, like opening a chest.
- **A siege only starts when the target runs in during a fight.** Monsters that find a base with players already inside keep away.
- **Tamed creatures and Dvergr may come in**, so pets and DvergrWorkers' workers aren't affected.
- **Food and Rested don't run down inside.** Food still heals as usual. `PauseTimers` turns this off.
- **Raids are put off, not cancelled.** Only the latest is remembered.

## Testing

`startsiege <1-5>` (needs `devcommands`) spawns monsters that are already hunting you. `game-checks/siege.py` plays a siege in the real game.
