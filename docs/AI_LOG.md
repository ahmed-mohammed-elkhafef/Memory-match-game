# Memory Match Game — AI Usage Log

**ChatGPT**

## Requirements and design

| What I asked | What I used | What I decided or changed |
| --- | --- | --- |
| After reading the brief, I asked what I might have missed. | The review highlighted the first valid click, pending mismatches during restart, and saving completed games only. | I added these cases to my test plan. After clarifying the requirement, I chose to demonstrate the core with pytest and dropped the playable CLI from my plan. |
| I asked for a review of my seven classes, including Game, Board, and Card. | ChatGPT pointed out that two stored pair counters could disagree. | I added GameStatistics to my design. It will store remaining pairs and calculate matched pairs from the total. |
| I proposed a 2D board and selecting cards by ID. How should shuffling work? | Shuffling a nested list directly moves whole rows. | I kept my standalone shuffle function and chose to shuffle a flat list of distinct card objects before assigning position IDs and building the rows. |
| How can the timer update every second until the last match? | I learned how to measure elapsed time with `time.monotonic()`. | I assigned time tracking to GameStatistics and the once-per-second display refresh to the GUI. |
| Would my scoring rule work if deductions lowered the score and the lowest score won? | A worked example showed that slow play would win. | I switched to highest score first and proposed capped penalty bands for time and attempts. The thresholds are still undecided. |
| Should names determine the order when score, time, and attempts are equal? | I used the explanation of competition ranking. | I chose shared ranks with alphabetical display within each tie. Two players tied for first are followed by third place. |

## Learning and testing

I asked for Python Enum exercises outside the game and practiced state transitions with a download example using `Enum`, `auto()`, and `@unique`. I chose separate enums for card state, game status, and selection results.

I proposed JSON storage and pytest assertions to avoid repeating manual checks. I used the explanation of regression testing to plan repeatable checks for missing and corrupted result files.

## Repository and environment

I asked for a PowerShell script to reorganize my existing repository and add image and sound folders. I ran the generated script, located the backup outside the repository, and checked the new structure. The layout separates game logic, persistence, interfaces, and utilities.

I used setup instructions for Windows and VS Code to activate a virtual environment and verify Python 3.12.9 and pytest 9.2.0. When `data/.gitkeep` was missing from the untracked files list, I ran the suggested Git checks and confirmed Git already tracked it. I left the ignore rules for that file unchanged.
