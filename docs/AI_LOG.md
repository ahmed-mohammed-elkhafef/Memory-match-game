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

## enums.py

**My implementation.** I wrote CardState, GameStatus, and SelectionResult. I used MATCHED and NOT_MATCHED for the two possible outcomes of a pair comparison.

**ChatGPT review.** ChatGPT confirmed that the three card states cover the game mechanics, flagged the spelling of PLAYYING and the unused IntEnum import, and asked what WAITING represents. It also asked how the interface would distinguish a first valid pick, a rejected pick, and a mismatch if every selection returns a SelectionResult.

**My clarification and changes.** I clarified that WAITING covers the delay before two mismatched cards are hidden. I removed the unused IntEnum import and expanded SelectionResult to cover the first pick and rejected selections.

**Follow-up review.** ChatGPT flagged PLAYYING and SELCET_IN_WAITING and asked which selection would return NOT_MATCHED_CARD instead of FIRST_CARD, MATCHED, or NOT_MATCHED.

**My clarification.** I explained that NOT_MATCHED_CARD meant the second card did not match the first. I asked how MATCHED_CARD differed from MATCHED.

**Review finding.** ChatGPT identified two names for the same mismatch and explained the difference between selecting an already matched card and forming a new pair.

**My implementation request (translated from Arabic)**

```text
Now that we've clarified the card selection logic, please clean up the enum names,
fix the spelling mistakes, add docstrings, and send me the revised code.
```

**AI-generated code.** ChatGPT revised my enums.py, corrected spelling, renamed members, and added module and class docstrings. It consolidated both mismatch names into PAIR_MISMATCHED and distinguished CARD_ALREADY_MATCHED from PAIR_MATCHED.

## config.py

**My design.** The player selects a difficulty. The difficulty dictionary stores rows and columns for each level. Card and pair totals follow from those dimensions.

**AI assistance.** ChatGPT checked the three board sizes against FR03 and clarified which values are derived. The scoring thresholds were initially open and are now provisional for playtesting.

**My decision.** After ChatGPT compared string, integer, and enum keys, I chose strings because players select a predefined difficulty without typing its name.

**My design decisions.** I chose nested dictionaries for readability. Each DIFFICULTY_SETTINGS entry holds rows, columns, and initial_score. I confirmed starting scores of 1000, 1500, and 2000 for Easy, Medium, and Hard. I wanted smaller deductions on Easy, more room for extra attempts, and larger deductions after that allowance.

**AI assistance and my choices.** When I raised the issue of three nested dictionaries, ChatGPT suggested separate tables of whole percentages. I adopted these provisional bands for playtesting. TIME_PENALTIES uses 5%, 10%, and 15% at 60, 120, and 180 seconds. ATTEMPT_PENALTIES uses 10%, 20%, and 30% at 5, 10, and 15 attempts beyond the pair count. For each table, scoring.py applies only the highest applicable band to the initial score.

**Configuration scope.** I chose a 1500 ms mismatch delay and a maximum name length of 15. I agreed to centralize constants and paths, including data/results.json, in config.py. Functions, classes, validation, and game logic stay outside this module.

**My implementation.** I wrote the configuration dictionaries and constants, using cols for the column count, name limits of 3 and 15, and './data/results.json' for the results path.

**Review findings.** ChatGPT checked the dimensions and penalty tables against the design. It flagged that a reader expecting columns would raise KeyError and that resolving the relative path from different working directories could lead to different results files. No code changes were made during review.

**My implementation request (translated from Arabic)**

```text
Please get my approval before updating the AI usage log.

Improve the variable names and add comments or docstrings where helpful.
Use pathlib.Path or os.path so the results file always points to data/results.json
under the project root, regardless of where the program starts.
```

**AI-generated changes.** At my request, ChatGPT renamed `cols` to `columns`, added a module docstring and explanatory comments, and used `pathlib.Path` to resolve `data/results.json` from the project root using the location of `config.py`.

**Verification.** ChatGPT imported the revised module from two working directories and confirmed that both resolved to the same results path. It also checked the board dimensions, starting scores, penalty tables, mismatch delay, and name limits against my original values.

## player.py and tests/test_player.py

**My design.** I chose a read-only name, a private method that returns the validated name, and a shared counter for anonymous players. I chose to normalize names before checking the 3–15 character limit, collect all applicable validation errors in one exception, and let the GUI handle retries. I assigned counter persistence to the leaderboard for later implementation.

**AI assistance.** ChatGPT explained the design options and drafted the prompt from my decisions. I submitted the following prompt for implementation.

**My implementation prompt (verbatim)**

```text
Implement the following two files:

1. memory_match/core/player.py
2. tests/test_player.py

Keep the implementation simple, readable and beginner-friendly.
Use English names, type hints and simple docstrings.
Do not add any features beyond the following requirements.

Player Class:

- Create a Player class with a private __name attribute.
- Make the name parameter optional.
- Use a read-only @property to access the name.
- Do not allow changing the name after initialization.
- Create a private __set_name() method that validates,
  normalizes and returns the name.
- Assign the returned name inside __init__().
- Create a private __generate_name() method for automatic names.
- Implement __str__() to return the player's name.

Name Validation:

- Import MIN_NAME_LENGTH and MAX_NAME_LENGTH from
  memory_match.config.
- Accept English letters and spaces only.
- Remove leading and trailing spaces.
- Replace multiple internal spaces with one space.
- Convert the name to title case.
- Validate the length after normalization.
- Raise TypeError for non-string inputs except None.
- Raise ValueError for invalid length or characters.
- Use specific error messages.
- Collect all applicable validation errors and raise
  them together in a single ValueError.

Automatic Naming:

- Generate an automatic name when the name is missing,
  None, empty or contains only whitespace.
- Use the format "Anonymous 1", "Anonymous 2", and so on.
- Use a class attribute as a shared counter.
- Increment the counter only when generating automatic names.
- Exclude automatic names from user-name validation.
- Counter persistence will be handled later by the Leaderboard.
- Do not implement JSON or file handling in this class.

Testing:

- Use pytest.
- Use pytest.mark.parametrize with descriptive ids
  for similar test cases.
- Use pytest.raises with match to verify exception
  types and messages.
- Test private methods indirectly through the public interface.

Cover the following cases:

- Valid player creation.
- Read-only name property.
- String representation.
- Automatic name generation.
- Counter increment behavior.
- Minimum length boundaries: 2, 3 and 4 characters.
- Maximum length boundaries: 14, 15 and 16 characters.
- Leading and trailing spaces.
- Multiple internal spaces.
- Title case normalization.
- Arabic letters, numbers, special characters,
  underscores and hyphens.
- Invalid input types including integers, booleans and lists.
- Multiple validation errors together.

Do not implement persistence tests yet.

Do not implement GUI, Game, GameResult or Leaderboard.
Do not modify any other files.
Return both files separately.
```

**AI implementation and review.** ChatGPT generated both files and ran the initial 24 tests. All passed. During review, ChatGPT found that splitting on literal spaces left tabs and newlines in nonblank names. It also pointed out that the counter test used `monkeypatch` to reset an internal attribute.

**My review decisions.** I chose to normalize all whitespace and check relative numbering through the public `name` property. This lets the test run from any counter value. It does not verify the initial number.

**AI revisions and verification.** After I approved the changes, ChatGPT updated normalization, removed `monkeypatch`, and added four whitespace cases. All 28 tests passed in both runs, first with a fresh counter and then after creating 12 anonymous players.

## card.py and tests/test_card.py

### Phase 1 — Design

**My design.** I chose separate card objects for each pair. The board assigns position IDs after shuffling. Each card controls its own state and compares values. The game handles repeated selections and decides when to reveal, hide or mark cards as matched.

**AI contribution.** ChatGPT explained how a write-once property protects the ID and recommended using TypeError for incorrect types, ValueError for invalid values and RuntimeError for operations the current state disallows. I adopted these choices.

### Phase 2 — Implementation

**Implementation prompt (revised to include my review decision)**

```text
Implement the Card class in memory_match/core/card.py
and write its tests in tests/test_card.py using pytest.

Import CardState from memory_match.enums.

Use private attributes:
- __card_id: int | None
- __card_value: str
- __card_state: CardState

Constructor:
- Accept card_value only.
- Initialize card_id to None.
- Initialize card_state to CardState.HIDDEN.

Properties and validation:
- card_id must be a positive integer.
- Allow card_id assignment only once through a property setter.
- Require card_value to be a string.
- Strip leading and trailing whitespace and store the stripped value.
- Reject the value if it is empty after stripping.
- Do not check for file paths or file extensions.
- Make card_value and card_state read-only.

Methods:
- reveal() -> CardState: HIDDEN to REVEALED.
- hide() -> CardState: REVEALED to HIDDEN.
- mark_matched() -> CardState: REVEALED to MATCHED.
- matches(other_card: Card) -> bool: Compare card values.

Exception handling:
- Raise TypeError for incorrect data types.
- Raise ValueError for invalid values.
- Raise RuntimeError when reassigning card_id.
- Raise RuntimeError for invalid state transitions.
- Raise TypeError if matches receives a non-Card object.
- Preserve the current state when an operation fails.

Use type hints and docstrings.

Write pytest tests covering initialization, validation,
properties, valid and invalid state transitions, matching,
exceptions and object independence. Verify that trimming
preserves file extensions and path separators.

Keep the implementation simple and do not add extra features.
```

**AI implementation.** ChatGPT generated both files. The original prompt required rejecting paths and extensions, so the first version used `PureWindowsPath`. ChatGPT also excluded booleans from valid IDs. All 35 initial tests passed.

### Phase 3 — Code review

**Review findings.** ChatGPT verified all three valid transitions and all six invalid transitions. On Python 3.12, the extension check rejected `apple.png` but accepted `apple.png.` because the trailing dot left the suffix empty.

**My decision.** The board supplies the image names, so I chose to keep only the string type check, whitespace trimming and the non-empty requirement.

**AI revisions and verification.** ChatGPT removed `PureWindowsPath` and replaced eight rejection cases with three tests confirming that extensions and path separators survive trimming. All 30 revised tests passed.

## shuffle.py and tests/test_shuffle.py

### Phase 1 — Design

**My design.** I chose a standalone function that returns a shuffled shallow copy of a list with at least two elements. The board supplies a flat list of distinct card objects and assigns position IDs after shuffling.

**AI assistance and my choice.** ChatGPT compared fixed seeds with checking for different orders across repeated random runs. I chose fixed seeds because each expected order is reproducible in the test environment. Repeated random runs can produce the same order by chance. Neither approach proves statistical uniformity.

### Phase 2 — Implementation

**My final implementation prompt, including the approved revision**

```text
Implement memory_match/utils/shuffle.py and tests/test_shuffle.py.

Create get_shuffled_list(items) with type hints and a clear docstring.
Raise TypeError for non-list inputs and ValueError for lists with fewer
than two elements. Provide descriptive exception messages.
Use random.shuffle() on a shallow copy and return it. Preserve the
original list, element frequencies and object references. Keep the
function independent of Card, Board and game logic. Never seed it.

Use pytest, assertions and pytest.mark.parametrize where appropriate.
Verify that the result is a new list, the input stays unchanged, and
length, frequencies, duplicates and object references are preserved.
Cover exactly two elements, empty lists, singletons and invalid types.

Use random.seed() only in tests. Parameterize the fixed-seed test with
42, 10 and 7. Check the known expected order for each seed and verify
that resetting that seed reproduces the result. Do not assume every
shuffle changes the order.

Follow PEP 8, use descriptive names and docstrings, and keep the code
simple. Add no other features, validation or game components. Do not
modify other files or update AI_LOG.md as part of implementation.
```

**AI implementation.** ChatGPT wrote the function and tests. The initial suite used seed 42 and passed all 13 cases.

### Phase 3 — Code review

**Review findings.** ChatGPT identified a weakness in the single-seed test.

**My decision.** I decided to address this weakness by testing multiple fixed seeds using pytest parametrization and requested ChatGPT to implement the change.

**AI contribution.** ChatGPT implemented and verified my requested modification.
