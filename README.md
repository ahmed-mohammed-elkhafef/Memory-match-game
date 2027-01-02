<div align="center">
  <img src="assets/images/logo.png" alt="Memory Match" width="390">
  <h2>You saw that face two turns ago. Where was it?</h2>
  <p>A single-player memory game featuring 16 characters from <em>Monsters, Inc.</em><br>
  Can you clear all 24 cards on Hard before the clock hits 01:00?</p>
  <p><a href="#features">Features</a> · <a href="#how-to-play">How to play</a> · <a href="#beat-your-best">Scoring</a> · <a href="#play-on-windows">Play on Windows</a></p>
</div>

![A Medium round in progress with four matched pairs outlined in gold and eight cards still hidden](docs/screenshots/gameplay.png)

## Features

- **A fresh board every round.** The game picks characters from a pool of 16, creates their pairs and shuffles the deck. Even on Hard, four characters sit out each round.
- **Animated card flips.** Matched pairs stay face up with a gold outline so you can focus on the cards still in play.
- **Live stats.** Track your time, attempts, matched pairs, remaining pairs and score above the board.
- **Sound cues for streaks.** Match two pairs in a row to hear a different sound. A miss breaks the streak without an extra score penalty.
- **Local leaderboards.** Each difficulty has its own rankings. Compare runs on the same computer without creating an account.
- **Quick rematches.** Choose **Play Again** to keep your name and difficulty and get a new shuffle.

## How to play

Choose **New Game**, enter a name or leave it blank to play anonymously, then pick a board and select **Start**.

| Difficulty | Board | Pairs | Starting score |
| :--- | :---: | :---: | ---: |
| Easy | 3 × 4 | 6 | 1,000 |
| Medium | 4 × 4 | 8 | 1,500 |
| Hard | 4 × 6 | 12 | 2,000 |

| Main menu | Choose a challenge |
| :---: | :---: |
| ![Memory Match main menu](docs/screenshots/menu.png) | ![New Game with Medium selected](docs/screenshots/setup.png) |

1. **Flip your first card.** The clock starts on that click.
2. **Pick a second card.** Two valid selections count as one attempt. A match stays visible. A miss gives you 1.5 seconds to remember both faces before the cards flip back.
3. **Find every pair.** The clock stops on the final match. Select **Next** to save the round and see your result.

> **First challenge**<br>
> Keep all 1,000 points on Easy. Finish in under a minute with 10 attempts or fewer. That gives you room for four misses.

## Beat your best

Your score drops at specific time and attempt thresholds. An extra attempt is any attempt beyond the number of pairs on the board.

| Penalty | First threshold | Second threshold | Final threshold |
| :--- | :--- | :--- | :--- |
| Elapsed time | 60 seconds → 5% | 120 seconds → 10% | 180 seconds → 15% |
| Extra attempts | 5 extra → 10% | 10 extra → 20% | 15 extra → 30% |

Only the highest threshold reached in each row counts. Both percentages come off your starting score.

**Example round** · You clear Easy in 65 seconds and 11 attempts. With six pairs on the board, that’s five extra attempts. You lose 50 points for time and 100 for attempts, finishing with **850 out of 1,000**.

<p align="center">
  <img src="docs/screenshots/results.png" alt="A cleared Medium board earns 1,500 points, with options to play again or check the leaderboard" width="680">
</p>

### What breaks a tie?

The highest score wins. If two scores match, the faster round wins. If the times match too, fewer attempts win. Players tied on all three share a rank, so two first-place finishes are followed by third place.

## Play on Windows

With [Python 3.12](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads) installed, open PowerShell and run

```powershell
git clone https://github.com/ahmed-mohammed-elkhafef/Memory-match-game.git
cd Memory-match-game
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Next time, run `.\.venv\Scripts\python.exe main.py` from the project folder. Your scores stay on this computer in `data/results.json`.

### Controls and settings

| Control | Action |
| :--- | :--- |
| Left click | Flip a card or choose a menu option |
| **F11** | Switch between fullscreen and windowed mode |
| **Esc** | Leave fullscreen |
| **Restart** | Shuffle a new board and reset the timer, attempts and score |
| **Settings** | Adjust music and sound effects independently |

## Behind the game

Built in Python with **Tkinter** for the interface, **Pillow** for the card artwork and **pygame** for music and sound effects.

| Explore the code | What’s inside |
| :--- | :--- |
| [Game logic](memory_match/core/) | Card states, board generation, timing and scoring |
| [Interface](memory_match/interfaces/) | Seven screens, animations, audio and shared controls |
| [Storage and rankings](memory_match/persistence/) | Local JSON saves and leaderboard rules |
| [Configuration](memory_match/config.py) | Board sizes, scoring thresholds and card filenames |
| [Game assets](assets/) | Character cards, backgrounds, fonts and audio |

<p align="center"><a href="#play-on-windows">Ready for another round?</a></p>
