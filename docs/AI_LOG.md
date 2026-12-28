# Memory Match Game — AI Usage Log

**28 December 2026 · ChatGPT · Requirements, design, and project setup**

This log records my initial ideas, the feedback I used, and my design and setup decisions. Code examples discussed during the review served as learning material.

## 1. Requirements review

I read the project brief and asked ChatGPT to check for requirements I might have missed. The review highlighted the first-click timer, saving only completed games, handling a restart during a pending mismatch, and the tagged core release. I chose to build a playable CLI first and add the required GUI using the same game logic.

## 2. My original class design

I proposed seven classes and asked for feedback on their responsibilities.

| Class | My original design |
| --- | --- |
| Player | Store the name and validate it in `set_name()`. |
| Card | Store an ID, value, and state. Reveal, hide, or mark the card as matched. |
| Board | Generate pairs, arrange cards, retrieve a card, and reset the board. |
| Game | Manage selections, matches, attempts, timing, score, and completion. |
| StorageManager | Save and load results. |
| Leaderboard | Sort results and retrieve rankings. |
| GameResult | Hold the player's name, difficulty, attempts, time, and final score. |

I also proposed standalone functions for the main menu, scoring, and shuffling. ChatGPT pointed out that storing both pair counts could let them disagree. I chose to add an eighth class, `GameStatistics`, store remaining pairs, and calculate matched pairs from the total. Restarting a game will reset both the board and statistics.

## 3. Board and card selection

I chose a 2D list, separate objects for matching cards, and IDs for selections. ChatGPT explained that shuffling a nested list directly only rearranges rows. I decided to shuffle a flat list, assign IDs by position, then build the rows. I kept my standalone shuffle function for reuse.

I wanted invalid choices to explain why the player should try again. I accepted the suggestion to use enums for card states, game status, and selection results. The interface will display the reason returned by the game. I also requested separate Python Enum exercises to learn the basics.

## 4. Live timer

I asked for a timer that updates every second, even while the player is typing. ChatGPT explained how to measure elapsed time with `time.monotonic()`. I chose to let statistics track time from the first valid selection through the last match. The interface will refresh the display. The CLI refresh method is still open.

## 5. Scoring

I originally proposed deducting points from a fixed score and ranking the lowest score first. ChatGPT showed that this would reward slower play. I switched to highest score first and proposed capped penalty bands for time and attempts. I want players in the same band to receive the same penalty. Exact thresholds and difficulty adjustments still need testing.

## 6. Storage and testing

I suggested JSON and pytest assertions so I could rerun checks after changes. ChatGPT explained regression testing and suggested temporary files for storage tests. I chose JSON for completed results and pytest for repeatable checks, including missing or corrupted files.

## 7. Leaderboard ties

I asked whether names should decide the order when score, time, and attempts all match within a difficulty. I adopted ChatGPT's suggestion to share ranks and use case-insensitive alphabetical order for display. Two players tied for first place are followed by third place. Identical names keep their recording order.

## 8. Documentation

I asked ChatGPT to draft this log from the first review and revised the requested format to include my original ideas alongside the suggestions I accepted or changed.

## 9. Repository structure and GUI assets

I already had a Git repository with a different layout. I asked ChatGPT for a PowerShell script to reorganize it and requested folders for GUI images and sounds. I used the generated script to back up the old files outside the repository and create separate packages for game logic, persistence, interfaces, and utilities. I located the backup and shared the directory tree for review.

## 10. Python environment and Git checks

I asked for setup guidance for Windows and VS Code. I activated a virtual environment and confirmed Python 3.12.9 and pytest 9.2.0 were available. I shared my Git status for review. When `data/.gitkeep` did not appear among the new files, I used the suggested Git commands to confirm it was already tracked. No change to the ignore rules was needed for that file.
