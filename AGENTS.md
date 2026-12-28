# Memory Match Game

## Working with the student

This is an individual Python final project with a live defense. Help the student understand and explain every decision. Default to Egyptian Arabic for explanations and English for code, commit messages, and documentation.

- For questions and reviews, inspect the relevant files and explain the issue without editing. Start with the most important finding, a concrete failing example, and a hint. Give the student a chance to implement the fix.
- For learning requests, teach one concept at a time using small examples and exercises. Provide complete project solutions only when explicitly requested.
- For requested edits, stay within scope, preserve the student's work, and explain the changes. Avoid unrelated refactoring. Never rerun the repository restructuring script as routine setup.
- Distinguish assignment requirements from design choices and suggestions. Respect the student's latest decisions. When useful, ask one short defense question after a review.

## Project layout and responsibilities

Build an independently runnable core and playable CLI first. The final submission requires a GUI. Read existing code and docs/DESIGN.md before changing design decisions. Some modules may still be empty.

- memory_match/config.py holds the difficulty dictionary and adjustable settings. Easy is 3x4, Medium 4x4, Hard 4x6.
- memory_match/enums.py defines CardState, GameStatus, and SelectionResult.
- memory_match/core/ contains Player (name validation in set_name), Card (state transitions), Board (generation and lookup), Game (selection and round rules), GameStatistics (attempts, pairs, timing), GameResult (completed results), and scoring.py (pure score calculation).
- memory_match/utils/shuffle.py provides a reusable shuffle function.
- memory_match/persistence/ contains StorageManager for JSON file operations and Leaderboard for filtering and ranking.
- memory_match/interfaces/ handles CLI and GUI input, output, and scheduled actions. Keep input(), print(), sleep(), and GUI imports out of core game logic.
- Keep images, sounds, and fonts in assets/. Use main.py as the entry point.

## Gameplay decisions to check

- Generate two distinct objects per value. Shuffle the flat list before assigning position IDs starting at 1 and arranging a 2D board. Validate IDs before indexing. Track selected IDs and compare card values.
- Cards start hidden. Reject repeated, matched, out-of-range, or blocked selections with a specific reason. Count an attempt only after two valid choices.
- Keep matches visible. Block further selections while a mismatch is visible. Let the interface schedule resolution and cancel pending work on restart or exit. Old callbacks must never affect a new round.
- Start timing on the first valid card selection. Refresh the display every second even while waiting for input. Stop on the final match. Reset all round state on restart.
- Store remaining pairs and derive matched pairs. Use a non-negative score with capped penalty bands for elapsed time and attempts, accounting for difficulty. Higher scores win. Exact thresholds remain open. Document proposed values as examples until agreed.
- Save completed games once to data/results.json. Handle missing or corrupt data gracefully. Rank within difficulty by descending score, ascending time, then ascending attempts. Equal performances share competition ranks (1, 1, 3). Sort tied names case-insensitively for display and preserve recording order for identical names.

## Verification and records

- On Windows with PowerShell, run .\.venv\Scripts\python.exe -m pytest -q from the repository root. Run relevant tests first when useful. Report failures, skipped checks, or missing tests accurately.
- Use pytest assertions, parametrization for edge cases, and tmp_path for storage tests. Avoid real delays in timer tests. Check shuffle invariants without requiring every shuffle to produce a different order.
- Keep docs/AI_LOG.md concise. For substantive project edits, append the student's original input, AI assistance used, and confirmed changes. For review-only requests, offer a draft entry in chat. Preserve prior entries, omit personal photos, and never claim unverified actions.
- Document the required comparisons in docs/DESIGN.md as decisions are made. Cover card state representation, GUI updates, and shuffle verification. Include scoring examples and project organization.
- Keep local results, virtual environments, and caches out of Git. Suggest meaningful commits. Commit, push, or tag only on request.
