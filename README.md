# Abyssal Labyrinth
> *Seek the key and escape the depths in this grid-based roguelike adventure.*

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54) ![Pygame](https://img.shields.io/badge/Pygame-%23000000.svg?style=for-the-badge&logo=pygame&logoColor=white)

## What is Abyssal Labyrinth?
*Abyssal Labyrinth* is a tense, grid-based dungeon crawler emphasizing careful movement, strategic evasion, and quick reflexes. Trapped within mysterious walls, the player navigates dynamically rendered floors inhabited by patrolling slimes. The primary objective is to search scattered chests for the single hidden key and escape through the heavy locked doors.

## Game Logic & Mechanics Breakdown (Deep Dive)

### Game Loop & State Management
The application leverages an overarching `Game` class instance driven by Pygame Zero's standard `update()` and `draw()` pipeline. The core state machine shifts between `"menu"`, `"playing"`, `"won"`, and `"dead"`:
- **Menu State**: Renders a dynamic, pulsing particle system backdrop alongside interactable UI elements (audio settings and start game logic) processed natively through pointer collision detection (`on_mouse_down`, `on_mouse_move`).
- **Active Game**: Halts UI ticking in favor of rigid entity logic processing. Synchronous updates trigger grid coordinate tracking and collision calculations per tick frame.

### Entity Architecture & Movement
Every moving sprite inherits from the base `Entity` class, which separates conceptual grid coordinates (`grid_x`, `grid_y`) from physical screen positioning (`x`, `y`):
- **Grid March Pattern**: All interactions are rigorously tied to a 20x20 tile layout (`TILE_SIZE = 32`). Entities propose a move vector `(dx, dy)`, verified against a comprehensive 2D array representation (`GAME_MAP`).
- **Smooth Interpolation**: Movement requests toggle an `is_moving` flag, triggering a linear interpolation step (`Entity.update_position()`) that glides the `Actor` strictly across axes before settling onto the new grid point.
- **Slime AI Engine**: Enemy instances randomly patrol valid `GAME_MAP` nodes. Every `delay` interval (randomized between 60 and 120 ticks), the AI computes a viable orthogonal adjacent tile and steps. 

### Collision Detection & Interactions
- **AABB Hitboxes & Grid Locks**: Collision between the player and environment (Chests, Doors) or Enemies operates on a mix of rectangular hitboxes utilizing `collidepoint` and strict distance-based grid checks mapping exact $(x, y)$ coordinate pairs. 
- **Invulnerability Frames**: If player coordinates overlap an enemy node, a damage event fires, stripping one life and invoking an I-Frame cooldown (`self.invuln_timer = 60`) visualized by a blink animation.

### Objectives & Progression
- Progression involves touching a Chest entity to trigger a randomized boolean check (`has_key`). Once the key is obtained, colliding with the Door entity validates the escape condition and flags the `won` state.

## Tech Stack & Libraries
- **Language**: Python 3.7+
- **Game Engine**: Pygame Zero (`pgzrun`), designed for low-boilerplate 2D engine deployment.
- **Rendering**: Hardware-accelerated SDL2 bindings (via `pygame`).
- **Audio & Assets**: Pygame mixer (OGG/MP3 formats) and standard 2D `.png` sprite handling. 

## Getting Started & Execution

### Prerequisites
- Python 3.7 or newer.
- Ensure system dependencies for SDL2 are met (often handled via `pip`, but Linux users may require native system libraries like `sdl2_mixer`).

### Installation
1. **Clone the repository**:
```bash
git clone https://github.com/Empty7k/abyssal-labyrinth-v1.git
cd abyssal-labyrinth-v1
```
2. **Install dependencies**:
```bash
pip install pgzero pygame-ce
```

### Running the Game
Launch the engine runner by executing:
```bash
pgzrun game.py
```
*(Alternatively, execute `python3 game.py` directly if `pgzrun` binary is unavailable in path).*

### Controls
| Input | Action |
| --- | --- |
| `W` / `Up Arrow` | Move North |
| `S` / `Down Arrow` | Move South |
| `A` / `Left Arrow` | Move West |
| `D` / `Right Arrow` | Move East |
| `Space` | Return to Menu (End screens) |
| `Mouse Click` | Menu Interaction |

## Project Architecture

```text
abyssal-labyrinth-v1/
├── game.py             # Core application entrypoint & logic
├── images/             # 2D Spritesheets and static elements
│   ├── chest_closed.png
│   ├── door_closed.png
│   ├── key.png
│   ├── wall1.png
│   ├── idle_*          # Player idle animation frames
│   ├── run_*           # Player running animation frames
│   └── slime_*         # Enemy sprites
├── music/              # BGM Loops
│   └── background.mp3
├── sounds/             # One-shot SFX
│   ├── doorclose.ogg
│   ├── dooropen_1.ogg
│   ├── find_key.ogg
│   ├── game_over.ogg
│   ├── hit.ogg
│   └── open_chest.ogg
└── README.md           # Project Documentation
```
