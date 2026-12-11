# BubbleBuster

BubbleBuster is a puzzle game I made in Python using Pygame for my university Python course. The goal is to pop groups of at least three matching bubbles, collect points and complete all six levels.

I built the game in six phases, starting with the board and group detection and gradually adding the interface, animations, levels and other features.

## What the game includes

- An 8x10 board with colored bubbles
- Groups of matching bubbles that can be removed with a click
- Gravity and shifting columns after bubbles disappear
- Six levels with different score targets
- Bombs, blockers and a Color Clear power-up
- Level complete, game over and victory screens
- Save and load, undo and redo, statistics and a few display settings

## How to play

Click on a group of at least three matching bubbles to remove it. You earn points for the bubbles you clear and need to reach the target score to move on to the next level.

Some levels also have bombs and blockers. You can use Color Clear once per level by pressing C and then clicking a bubble of the color you want to remove.

The main keyboard controls are:

- N to go to the next level
- R to restart the current level
- G to start a new game after finishing all six levels
- S to save and L to load
- Z to undo and Y to redo
- M to open the settings
- A, H and T to change animations, hover highlighting and theme while the settings are open
- Esc to cancel Color Clear selection

## Running the project

The game needs Python 3 and Pygame. After downloading the project, install the packages listed in requirements.txt and run main.py.

I also included tests for the board, levels, special bubbles, saving and loading, and game messages. I used pytest for testing and Ruff to check the code style and docstrings.

## Files

The main game logic is in board.py, the levels are in levels.py and the Pygame interface is in gui.py. Saving and loading are handled in storage.py, while main.py starts the game. The test files cover the main features.
