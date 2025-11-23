# Abyssal Labyrinth

A small roguelike made in Python using **PgZero**, `math`, and `random`. The goal is to find the key inside one of the chests and escape the labyrinth through the door, avoiding the enemy slimes.

## How to Run

### Requirements

- Python **3.7+**
- **PgZero** installed  
  Install with:
  ```
  pip install pgzero
  ```
  
### Project Structure

```
.
├── game.py
├── images/
│   ├── character_beige_idle.png
│   ├── character_beige_walk_a.png
│   ├── character_beige_walk_b.png
│   ├── character_beige_front.png
│   ├── slime_normal_rest.png
│   ├── slime_normal_flat.png
│   ├── slime_normal_walk_a.png
│   ├── slime_normal_walk_b.png
│   ├── floor1.png
│   ├── wall1.png
│   ├── chest_closed.png
│   ├── chest_open.png
│   ├── door_closed.png
│   ├── door_open.png
│   └── key.png
├── music/
│   └── background.mp3
├── sounds/
│   ├── doorclose.ogg
│   ├── dooropen_1.ogg
│   ├── find_key.ogg
│   ├── footstep_concrete_001.ogg
│   ├── footstep_concrete_002.ogg
│   ├── footstep_concrete_004.ogg
│   ├── game_over.ogg
│   ├── hit.ogg
│   └── open_chest.ogg
```

### How to Play

1. Run:
   ```
   pgzrun game.py
   ```
2. Use **WASD** or **Arrow keys** to move the character.
3. Open chests to find the key, avoid the enemies, and try to reach the door to escape and win!
