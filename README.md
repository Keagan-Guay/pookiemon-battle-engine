# Pookiemon Battle Engine

A fully playable turn-based battle simulator in Python, built to demonstrate core OOP design patterns: class hierarchies, encapsulation, live state management, and data-driven logic.

## What it does

Two Pokémon are selected randomly from the database and battle turn by turn. The player picks one of four moves each turn; the opponent's AI selects randomly. Battle continues until one Pokémon faints.

The game implements the core damage formula, type-effectiveness system, status conditions, and stat stage modifiers from the main series games.

## Architecture

```
CSV Data Layer
  pookiemonPokemon.csv    → Pokémon base stats, move pools
  pookiemonMoves.csv      → Move data: power, accuracy, type, effects
  pookiemonTypeChart.csv  → 18×18 type effectiveness matrix

OOP Game Logic (main.py)
  Pokemon class    → live battle state: HP, stat stages, status effects, turn counter
  Move class       → damage calculation, type effectiveness, status application
  PokemonBattleApp → Tkinter GUI, turn management, game loop

GUI Layer (Tkinter)
  HP display, battle log, 4-move button panel, threaded sound engine
```

## OOP design

**Pokemon class** encapsulates everything about a Pokémon's in-battle state. Stat stages (−6 to +6) are stored as a dictionary and applied via a multiplier table each turn — matching how the actual games calculate modified stats:

```python
stats_result = {-6:0.25, -5:0.285, -4:0.333, -3:0.4, -2:0.5,
                -1:0.666, 0:1, 1:1.5, 2:2, 3:2.5, 4:3, 5:4, 6:4.5}
```

**Move class** handles damage calculation, type-effectiveness lookup from the CSV at runtime, STAB (Same-Type Attack Bonus), and status effect application with probability checks.

**Type effectiveness** is computed as a multiplicative product across dual types:

```python
effectiveness = float(type_dict[move_type][target.type_1]) * \
                float(type_dict[move_type][target.type_2])
```

This correctly handles dual-type matchups (e.g. Water vs Fire/Rock = 2× supereffective).

## Status conditions implemented

| Condition | Code | Effect |
|-----------|------|--------|
| Paralysis | `PAR` | Speed × 0.5; 25% chance to skip turn |
| Burn | `BRN` | Attack × 0.5; 1/16 max HP per turn |
| Poison | `PSN` | Stacking 1/16 max HP per turn |
| Sleep | `SLP` | Probabilistic wake-up over turns |
| Freeze | `FRZ` | Probabilistic thaw over turns |
| Confusion | `🐤🐤🐤` | 50% chance to hurt itself |

## How to run

Requires Windows (uses `winsound` for audio). Place `Pokemon_Images/` and `Pokemon_music/` folders in the same directory.

```bash
pip install pillow
python main.py
```

## Files

| File | Description |
|------|-------------|
| `main.py` | Full game — Pokemon class, Move class, Tkinter GUI |
| `pookiemonPokemon.csv` | Pokémon database: base stats, move pools, types |
| `pookiemonMoves.csv` | Move database: power, accuracy, category, effects |
| `pookiemonTypeChart.csv` | 18×18 type effectiveness matrix |
