# Flappy Fruit Bird - 3 Level Challenge

## 1. Important note for tutor

This project uses **Pygame** to open a separate game window. Because the Ed online environment may not support opening a Pygame graphical window, the program may not run correctly inside Ed.

Please download the full project folder and run the program locally in **VS Code**, **PyCharm**, or another Python IDE that supports Pygame windows.

## 2. Project files

Please keep the files in this folder structure:

```text
flappy_bird/
│
├── game_improved.py
├── high_score.txt
├── README.md
│
└── assets/
    ├── audio/
    │   ├── wing.wav
    │   ├── hit.wav
    │   └── point.wav
    │
    └── sprites/
        ├── background-day.png
        ├── background-night.png
        ├── base.png
        ├── bluebird-upflap.png
        ├── bluebird-midflap.png
        ├── bluebird-downflap.png
        ├── redbird-upflap.png
        ├── redbird-midflap.png
        ├── redbird-downflap.png
        ├── yellowbird-upflap.png
        ├── yellowbird-midflap.png
        ├── yellowbird-downflap.png
        ├── pipe-green.png
        ├── pipe-red.png
        ├── gameover.png
        └── number images 0-9
```

The `assets` folder must stay in the same folder as `game_improved.py`. Otherwise, the game cannot load the images and sounds correctly.

## 3. Software requirements

The program requires:

- Python 3
- Pygame

Install Pygame by running:

```bash
pip install pygame
```

If the computer uses `python3` and `pip3`, run:

```bash
pip3 install pygame
```

## 4. How to run in VS Code

1. Download and unzip the full project folder.
2. Open **VS Code**.
3. Click **File > Open Folder**.
4. Select the `flappy_bird` folder.
5. Open the terminal in VS Code.
6. Make sure the terminal is inside the project folder.
7. Run:

```bash
python game_improved.py
```

If this does not work, try:

```bash
python3 game_improved.py
```

A Pygame window should open with the game menu.

## 5. How to run in PyCharm

1. Download and unzip the full project folder.
2. Open **PyCharm**.
3. Click **Open** and select the `flappy_bird` folder.
4. Make sure the Python interpreter is set correctly.
5. Install Pygame in the PyCharm terminal:

```bash
pip install pygame
```

6. Open `game_improved.py`.
7. Right-click the file and choose **Run 'game_improved'**.

A Pygame window should open with the game menu.

## 6. Game controls

### Menu

- Click **Start Game** to begin.
- Click the setting buttons to change:
  - Background
  - Pipe colour
  - Bird colour
  - Difficulty

### During the game

- Click the mouse to make the bird fly.
- Press `SPACE` or `UP` to make the bird fly.
- Avoid pipes and the ground.
- Collect fruit to gain bonus points.

### Other controls

- Press `ESC` to quit the game.
- After completing a level, click **Next Level**.
- After game over or game won, click **Back to Menu**.

## 7. Game features

This game includes:

- Three finite levels instead of endless play
- Increasing difficulty across levels
- More pipe pairs in later levels
- Smaller spacing between pipe pairs in later levels
- Fruit collection for bonus points
- Customisable background, pipe colour, bird colour, and difficulty
- Best record saved in `high_score.txt`
- Game states including menu, playing, level complete, game over, and game won

## 8. Troubleshooting

### Problem: `ModuleNotFoundError: No module named 'pygame'`

Pygame is not installed. Run:

```bash
pip install pygame
```

### Problem: images or sounds cannot be found

Make sure the `assets` folder is in the same folder as `game_improved.py`.

Correct structure:

```text
game_improved.py
assets/
```

Incorrect structure:

```text
game_improved.py
some_other_folder/assets/
```

### Problem: the program runs in Ed but no game window appears

This is expected because Ed may not support Pygame graphical windows. Please run the project locally using VS Code or PyCharm.

## 9. Main script to run

Please run this file:

```bash
game_improved.py
```

## 10. Notes

The sound files are optional. If the audio system is not available, the game can still run because the program loads sounds safely.

The best score is stored in `high_score.txt`. If this file is missing, the game will create or reset the record when needed.
