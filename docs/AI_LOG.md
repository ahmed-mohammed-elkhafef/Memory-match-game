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

## board.py, tests/test_board.py and config.py

### Phase 1 — Design

**My original design.** I chose a 2D list of cards, two independent objects per image name, a flat shuffle with `get_shuffled_list()` and one-time position IDs starting at 1 after shuffling.

**AI assistance and my decisions.** ChatGPT explained how direct lookup works across different board sizes, how copying each row protects the layout, and how to split responsibilities between Game and Board. I chose direct lookup, read-only properties and shared card objects. Game retains the difficulty and creates a new Board on restart. Board reads the dimensions from the configuration and builds the grid during initialization. I chose random sampling without replacement from a tuple of filenames and a separate image directory path.

### Phase 2 — Implementation

**My implementation prompt.** ChatGPT helped me turn the agreed decisions into the prompt I submitted below.

```text
Implement the Board class and its unit tests for the Memory Match Game.

Files:
- memory_match/config.py
- memory_match/core/board.py
- tests/test_board.py

Follow the existing project structure, naming conventions,
type hints, docstrings and coding style.

1. Config Updates

Update memory_match/config.py:

- Add CARD_IMAGES_DIRECTORY using pathlib.Path, following
  the same approach used for RESULTS_FILE_PATH.
- The directory must point to assets/images/cards/.
- Add CARD_VALUES as a tuple containing exactly the
  following 16 image filenames:

  - sulley.png
  - mike_wazowski.png
  - boo.png
  - randall_boggs.png
  - henry_waternoose.png
  - celia_mae.png
  - roz.png
  - george_sanderson.png
  - fungus.png
  - yeti.png
  - needleman.png
  - smitty.png
  - ms_flint.png
  - thaddeus_bile.png
  - charlie_proctor.png
  - jerry.png

- Store filenames only, without full paths.
- Treat filenames as string identifiers.
- Do not create, download or load image files.
- Do not validate the existence of image files.
- Do not modify existing configuration values.

2. Board Class

Implement a Board class in memory_match/core/board.py.

The constructor must:
- Accept difficulty as its only argument.
- Validate that difficulty is a string.
- Raise TypeError for invalid data types.
- Normalize difficulty using strip() and lower().
- Raise ValueError if difficulty does not exist in
  DIFFICULTY_SETTINGS.
- Read rows and columns from DIFFICULTY_SETTINGS.
- Calculate the total number of pairs once.
- Automatically create the board during initialization.
- Do not store difficulty as an instance attribute.

3. Private Attributes

Use exactly the following private instance attributes:

- __rows: int
- __columns: int
- __total_pairs: int
- __board: list[list[Card]]

4. Read-only Properties

Provide the following read-only properties:

- rows
- columns
- total_pairs
- board

The board property must return a shallow copy of the
outer list and a shallow copy of each individual row.

Preserve the original Card objects so that changes to
their states remain visible.

External structural modifications to the returned lists
must not affect the original board structure.

5. Private Method: __generate_cards()

- Use CARD_VALUES from memory_match.config.
- Check for duplicate image filenames before selection.
- Raise ValueError if duplicate filenames exist.
- Use random.sample() to randomly select the required
  number of distinct image filenames.
- Select 6 distinct values for Easy.
- Select 8 distinct values for Medium.
- Select 12 distinct values for Hard.
- Determine the required number of values using
  __total_pairs without hardcoding difficulty sizes.
- Rely on random.sample() to raise ValueError when
  there are insufficient available values.
- Do not add separate validation for insufficient values.
- Create exactly two independent Card objects for
  each selected filename.
- Do not duplicate references to the same Card object.
- Use image filenames as card values.
- Do not assign card IDs inside this method.
- Do not shuffle cards inside this method.
- Return a flat list of Card objects.

6. Private Method: __create_board()

- Call __generate_cards().
- Shuffle the generated flat list using the existing
  get_shuffled_list() function.
- Assign sequential card IDs starting from 1 after
  shuffling.
- Assign each card ID exactly once.
- Assign IDs in row-major order.
- Arrange the shuffled cards into a two-dimensional
  list using the configured rows and columns.
- Return the completed two-dimensional list.

7. Public Method: get_card_by_id()

- Accept an integer or a string representing an integer.
- Convert valid integer strings to integers.
- Reject floats, booleans, None and unsupported data
  types with TypeError.
- Raise ValueError for strings that cannot be converted
  to integers.
- Raise ValueError for zero, negative IDs and IDs
  exceeding the total number of cards.
- Validate the ID before accessing the board.
- Use direct access with O(1) time complexity.
- Calculate the row using integer division of
  (card_id - 1) by the number of columns.
- Calculate the column using the remainder of
  (card_id - 1) divided by the number of columns.
- Return the original Card object.
- Do not use loops to search for cards.

8. Design Constraints

- Store cards in a two-dimensional list.
- Use the existing Card class.
- Use the existing get_shuffled_list() function.
- Use the existing configuration constants.
- All cards must initially be hidden.
- Do not manually modify card states during generation.
- Do not implement card selection or matching logic.
- Do not implement scoring, timing or statistics.
- Do not implement GUI or CLI functionality.
- Do not load image files.
- Do not implement a reset method.
- Restart will be handled by creating a new Board
  object through the Game class.
- Do not add additional attributes, properties,
  methods or validation rules.

9. Unit Testing

Create tests/test_board.py using pytest.

Use pytest.mark.parametrize where appropriate and
provide descriptive test names.

Test the following:

Board initialization:
- Correct dimensions for all difficulty levels.
- Correct total number of cards.
- Correct total number of pairs.
- Automatic board creation.
- Difficulty normalization.
- Invalid difficulty types.
- Unknown difficulty values.

Board structure:
- The board is a two-dimensional list.
- Every row has the correct number of columns.
- Every element is a Card object.
- All cards are initially hidden.
- Every card value belongs to CARD_VALUES.
- The correct number of distinct values is selected
  for each difficulty.
- Each selected value appears exactly twice.
- All Card objects are independent.
- Revealing one card does not change its matching
  card's state.

Card generation:
- Random selection without replacement.
- Duplicate configured filenames raise ValueError.
- Insufficient configured filenames raise ValueError.
- The existing shuffle function is used.
- Card IDs are assigned after shuffling.

Card IDs:
- IDs start from 1.
- IDs are unique and sequential.
- IDs follow row-major order.

Card lookup:
- Valid integer IDs.
- Valid integer string IDs.
- First and last valid IDs.
- IDs across different rows and difficulty levels.
- Correct Card object identity.
- Zero and negative IDs.
- Out-of-range IDs.
- Invalid numeric strings.
- Non-numeric strings.
- Floats, booleans, None and unsupported types.
- Correct exception types.

Encapsulation:
- All properties are read-only.
- Modifying the returned outer list does not affect
  the original board.
- Modifying a returned row does not affect the
  original board structure.
- The returned board preserves the original
  Card object references.
- Card state changes remain visible.

Testing Constraints:
- Do not assume that two random boards must have
  different arrangements.
- Do not assume that two random selections must
  contain different values.
- Do not rely on actual image files or GUI components.
- Test private behavior through the public interface
  where possible.
- Do not modify existing tests.

10. General Requirements

- Write all code, comments and docstrings in English.
- Use clear and consistent naming.
- Include appropriate type hints and docstrings.
- Follow the existing project conventions.
- Do not modify unrelated files.
- Do not introduce additional features, optimizations
  or corrections.
- Ask before implementing ambiguous or missing details.
- Run the existing and newly created tests and report
  their results.
- Do not perform a code review until explicitly requested.
- Do not update AI_LOG.md without my explicit confirmation.
```

**AI implementation.** ChatGPT added the two configuration constants, implemented Board and wrote 50 board test cases. All 123 tests passed, including the 73 existing cases.

### Phase 3 — Code review

**Review findings.** ChatGPT reproduced a violation of FR04. Board treated `"a.png"` and `" a.png "` as distinct, but Card stripped the spaces. The resulting Easy board contained four cards with the same value. ChatGPT also identified that the duplicate test covered only identical strings.

**My proposed solution and decision.** I brought up applying both `strip()` and `lower()` to card values. ChatGPT clarified that Board previously applied both operations only to difficulty and that Card stripped outer whitespace. I approved normalizing filenames in Board before duplicate detection and random selection. I accepted ChatGPT's recommendation to keep the existing Card test because it checks Card independently.

**AI implementation and verification.** ChatGPT added four regression cases covering whitespace, case differences, both together and the values passed to sampling. All four failed before the fix. ChatGPT updated `Board.__generate_cards()` and left Card and its tests unchanged. All 54 board cases and all 127 tests in the full suite passed after the fix.

## game_statistics.py and tests/test_game_statistics.py

### Phase 1 — Design

**My original design.** I chose a separate GameStatistics class to track attempts, pairs and elapsed time. I decided to store remaining pairs and calculate matched pairs from the total so the two counts stay consistent. GameStatistics measures time with `time.monotonic()`, the GUI refreshes the display and scoring stays separate.

**AI assistance and my decisions.** ChatGPT compared passing a Board object with passing its pair count and explained the trade-offs between separate and combined counter methods. I chose to pass `Board.total_pairs` without repeating validation, expose read-only properties, use separate counter methods and return elapsed time in whole seconds. Game controls the timer and prevents counter updates before play starts. I chose to block further attempts as soon as the last pair is matched because there could be a delay before Game stops the timer. I also chose to require Game to stop a running timer before resetting the same statistics object.

### Phase 2 — Implementation

**My implementation prompt.** ChatGPT helped me turn the agreed decisions into the prompt I submitted below.

```text
Implement the GameStatistics class in
memory_match/core/game_statistics.py
and its unit tests in tests/test_game_statistics.py.

Requirements:

1. General Design

- Create a separate GameStatistics class.
- Use private attributes with double underscores.
- Use read-only properties without setters.
- Use type hints and English docstrings.
- Import and use time.monotonic() for timing.
- Do not implement scoring, game logic, GUI logic,
  card selection or board management.

2. Constructor

- Accept total_pairs: int as the only parameter
  besides self.
- Do not validate total_pairs.
- Store total_pairs in __total_pairs.
- Initialize the statistics using reset().
- Ensure reset() works correctly during initialization.

3. Private Attributes

- __total_pairs: int
- __remaining_pairs: int
- __attempts: int
- __start_time: float | None
- __end_time: float | None

4. Read-only Properties

- total_pairs -> int
  Return the total number of pairs.

- remaining_pairs -> int
  Return the remaining number of pairs.

- attempts -> int
  Return the number of attempts.

- matched_pairs -> int
  Calculate dynamically by subtracting
  remaining_pairs from total_pairs.
  Do not store matched_pairs separately.

- elapsed_time -> int
  Return 0 before the timer starts.
  While running, calculate the difference between
  time.monotonic() and the start time.
  After stopping, calculate the difference between
  the end time and the start time.
  Return whole seconds by truncating the fractional
  part without rounding.
  Do not store elapsed_time separately.

5. Public Methods

start_timer() -> None

- Record the current monotonic time as the start time.
- Raise RuntimeError if the timer is already running.
- Raise RuntimeError if the timer has already stopped
  and reset() has not been called.

stop_timer() -> None

- Record the current monotonic time as the end time.
- Raise RuntimeError if the timer has not started.
- Raise RuntimeError if the timer has already stopped.

increment_attempts() -> None

- Increase attempts by one.
- Raise RuntimeError if remaining_pairs is zero.
- Do not validate whether the timer has started.

decrement_remaining_pairs() -> None

- Decrease remaining_pairs by one.
- Raise RuntimeError if remaining_pairs is already zero.
- Do not validate whether the timer has started.
- Do not automatically stop the timer.

reset() -> None

- Raise RuntimeError if the timer is currently running.
- Keep total_pairs unchanged.
- Set remaining_pairs to total_pairs.
- Set attempts to zero.
- Set start_time to None.
- Set end_time to None.
- Allow the timer to start again after resetting.

6. Unit Testing

Use pytest to test the following cases:

Initialization:
- Verify all initial property values.
- Test total_pairs values of 6, 8 and 12.

Encapsulation:
- Verify that all public properties are read-only.

Attempts and Pairs:
- Verify incrementing attempts.
- Verify decrementing remaining pairs.
- Verify that matched_pairs is calculated dynamically.
- Verify that remaining_pairs cannot become negative.
- Verify that attempts cannot increase when
  remaining_pairs reaches zero, even if the timer
  is still running.

Timer:
- Verify elapsed_time is zero before starting.
- Verify elapsed_time while the timer is running.
- Verify fractional seconds are truncated.
- Verify elapsed_time remains unchanged after stopping.
- Verify starting the timer twice raises RuntimeError.
- Verify stopping before starting raises RuntimeError.
- Verify stopping twice raises RuntimeError.
- Verify starting after stopping without reset
  raises RuntimeError.

Reset:
- Verify all statistics return to their initial values.
- Verify total_pairs remains unchanged.
- Verify resetting while the timer is running
  raises RuntimeError.
- Verify the timer can start again after resetting.

Testing Requirements:
- Use pytest.mark.parametrize for similar test cases.
- Use pytest.raises for exception testing.
- Mock time.monotonic() to control time during tests.
- Do not use time.sleep() or real delays.
- Test through the public interface.

7. Restrictions

- Do not add any additional attributes, properties,
  methods, validation or functionality.
- Do not introduce dependencies on other project classes.
- Do not modify any existing project files.
- Do not update AI_LOG.md.
- Do not perform a code review.
- Ask for clarification before implementing anything
  ambiguous.
```

**AI implementation.** ChatGPT implemented GameStatistics and wrote 18 pytest cases using a mocked clock. All 18 passed.

### Phase 3 — Code review

**Review finding.** ChatGPT identified a gap in the elapsed time test. It temporarily made the property return equivalent float values in memory and confirmed that all 18 cases still passed because Python considers values such as `3` and `3.0` equal.

**My proposed solution and decision.** I proposed checking the return type alongside the value. ChatGPT explained the difference between `isinstance()` and an exact type check. I chose `type(stats.elapsed_time) is int` to require an integer and exclude booleans.

**AI implementation and verification.** ChatGPT added three assertions to the existing `test_elapsed_time()` case, covering the timer before starting, while running and after stopping. It verified that each assertion caught a simulated float return in its respective state. All 18 cases passed with the original class unchanged.

## scoring.py and tests/test_scoring.py

### Phase 1 — Design

**My original design.** I chose a standalone pure function to calculate the current score independently of GameStatistics. Higher scores win. The highest time and extra-attempt thresholds reached determine two capped deductions from the initial score.

**AI assistance and my decisions.** ChatGPT compared ways to supply the pair count and explained truncation and input validation. I chose to derive the pair count from the configured dimensions, truncate the final score with `int()` and assume valid inputs. I approved 14 testing scenarios.

### Phase 2 — Implementation

**My implementation prompt.** ChatGPT drafted the prompt from my decisions. I submitted it as follows.

```text
Implement memory_match/core/scoring.py
and tests/test_scoring.py according to the following requirements.

1. General Requirements

- Implement a standalone pure function named calculate_score.
- Use Python type hints.
- Add appropriate docstrings.
- Follow PEP 8.
- Keep the implementation simple and readable.
- Do not create a class.
- Do not create helper functions.
- Do not modify any existing files.
- Do not implement game logic, GUI logic, statistics
  or persistence.

2. Configuration

Import the following existing constants from memory_match.config:

- DIFFICULTY_SETTINGS
- TIME_PENALTIES
- ATTEMPT_PENALTIES

Use the existing configuration values without hardcoding
difficulty settings, penalty thresholds or percentages.

3. Function Parameters

The function must receive the following parameters in order:

- difficulty: str
- attempts: int
- elapsed_time: int

Return type:

- int

4. Scoring Logic

- Retrieve the initial score from DIFFICULTY_SETTINGS
  based on the selected difficulty.
- Retrieve rows and columns from the difficulty settings.
- Calculate total pairs by dividing the total number
  of cards by two using integer division.
- Calculate extra attempts by subtracting total pairs
  from attempts.
- Extra attempts must never be negative.

5. Time Penalty

- Use elapsed_time in seconds.
- Retrieve the applicable percentage from TIME_PENALTIES.
- Thresholds are inclusive.
- Apply only the highest reached threshold.
- Apply zero penalty if no threshold is reached.
- Do not accumulate percentages within the table.
- Cap the penalty at the highest configured threshold.

6. Attempt Penalty

- Use extra attempts instead of total attempts.
- Retrieve the applicable percentage from ATTEMPT_PENALTIES.
- Thresholds are inclusive.
- Apply only the highest reached threshold.
- Apply zero penalty if no threshold is reached.
- Do not accumulate percentages within the table.
- Cap the penalty at the highest configured threshold.

7. Final Score Calculation

- Calculate both deductions independently from
  the initial score.
- Treat configured penalty values as percentages.
- Subtract both deductions from the initial score.
- Ensure the final score is non-negative.
- Convert the final score to an integer using int()
  to truncate any fractional part.
- Return the calculated score.

8. Function Behavior

- Do not store the current score.
- Calculate the score dynamically on every call.
- Do not modify the input values or configuration.
- Do not depend on GameStatistics, Board or Game.
- Identical inputs with unchanged configuration must
  produce identical results.
- Do not perform input validation.
- Do not add explicit exception handling.
- Assume all inputs are valid.

9. Unit Testing

Create tests/test_scoring.py.

Testing Requirements:

- Use pytest.
- Use assertions.
- Use pytest.mark.parametrize for multiple test cases
  where appropriate.
- Use descriptive test function names.
- Use descriptive parameter IDs.
- Add type hints and appropriate docstrings.
- Test the function independently of other game classes.
- Do not use real time delays.
- Do not test invalid inputs.

Cover the following scenarios:

1. Initial score for each difficulty.
2. Perfect performance without penalties.
3. All time penalty thresholds.
4. All extra attempt penalty thresholds.
5. Values immediately before, at and after each threshold.
6. Attempts less than or equal to total pairs.
7. Combined time and attempt penalties.
8. Applying only the highest reached threshold
   without accumulating penalties.
9. Calculating both deductions independently
   from the initial score.
10. Maximum capped penalties.
11. Extremely large elapsed time and attempts.
12. Non-negative score results.
13. Integer return type.
14. Consistent results for identical inputs.

10. Restrictions

- Follow only the requirements specified in this prompt.
- Do not introduce additional features, validations,
  helper functions or optimizations.
- Do not independently complete missing requirements
  using previous design discussions.
- Ask before implementing ambiguous requirements.
- Do not perform a code review until explicitly requested.
- Do not update AI_LOG.md.
```

**AI implementation.** ChatGPT implemented `calculate_score()` and wrote 38 passing pytest cases.

### Phase 3 — Code review

**Review findings.** ChatGPT tested two temporary changes separately. All 38 cases still passed when it removed the zero floor or replaced truncation with rounding. The configured deductions could never exceed 45%, and all calculated scores were whole numbers.

**My input and approved changes.** I suggested changing the formula. ChatGPT explained how to keep the formula intact and proposed using `monkeypatch` to vary the test inputs. I approved a combined penalty of 110% to test the zero floor and an initial score of 1001 with a 5% deduction to verify that 950.95 becomes 950. I kept the separate return type check.

**AI verification.** ChatGPT updated only the tests. All 39 cases passed. Removing the zero floor now failed three cases, and rounding instead of truncating failed one.

## game_result.py and tests/test_game_result.py

### Phase 1 — Design

**My original design.** I defined GameResult as a container for one completed game. Game creates the result, StorageManager saves it and Leaderboard ranks it.

**AI assistance and my decisions.** ChatGPT compared implementation options. I chose a frozen dataclass with five public fields, no validation and no additional methods. I chose to test reassignment of every field using parametrization.

### Phase 2 — Implementation

**My implementation prompt.** ChatGPT drafted the prompt from my decisions. I submitted it as follows.

```text
Implement memory_match/core/game_result.py
and tests/test_game_result.py.

GameResult requirements:

- Use @dataclass(frozen=True).
- Use public attributes with type hints.
- Include exactly the following attributes:
  - player_name: str
  - difficulty: str
  - attempts: int
  - elapsed_time: int
  - score: int

- GameResult represents a completed game.
- GameResult acts only as a data container.
- Do not implement validation.
- Do not implement additional methods.
- Do not implement scoring, storage or ranking logic.
- Include appropriate module and class docstrings.

Testing requirements:

- Use pytest.
- Test successful creation and correct storage
  of all five attribute values.
- Test the types of all five attributes.
- Use pytest.mark.parametrize to test the
  immutability of all five attributes.
- Verify that attempting to modify each attribute
  raises FrozenInstanceError.
- Include descriptive test names and docstrings.
- Implement exactly 7 test cases after parametrization.

Do not add any requirements, features or tests
beyond those explicitly requested.

Do not modify any other files.
Do not update AI_LOG.md.
Do not perform a code review yet.
```

**AI implementation.** ChatGPT implemented GameResult and wrote seven pytest cases. All seven passed.

### Phase 3 — Code review

**Review findings.** ChatGPT identified a limitation in the type test. It checks the types of the supplied values, so changing the score annotation from `int` to `float` alone would go undetected. All seven cases passed again. No code or tests changed during review.

## game.py and tests/test_game.py

### Phase 1 — Design

**My original design.** I assigned Game responsibility for coordinating the round, storing selected card IDs, starting the timer on the first valid selection and counting each pair of valid selections as one attempt. The GUI schedules the delay, Game hides mismatches, and persistence stays outside Game.

**AI assistance and my decisions.** ChatGPT checked the existing components and explained why the final attempt must be counted before reducing the remaining pairs to zero. I chose to pass an existing Player so invalid names can be handled before creating Game. I chose ID validation before status checks, a stored result at completion and a fresh Board with the same statistics object on restart. ChatGPT suggested three private methods for clearing selections, handling matches and ending the round. I approved them.

### Phase 2 — Implementation

**My implementation prompt.** ChatGPT drafted the prompt from my decisions. I submitted it as follows.

```text
Implement memory_match/core/game.py
and tests/test_game.py.

Use the existing implementations of:
- memory_match.enums
- memory_match.config
- memory_match.core.player
- memory_match.core.card
- memory_match.core.board
- memory_match.core.game_statistics
- memory_match.core.scoring
- memory_match.core.game_result

Do not modify any existing modules.

Game Class Requirements:

1. Constructor:
- Accept an existing Player object and a required
  difficulty string.
- Do not provide a default difficulty.
- Normalize string difficulty using strip() and lower().
- Delegate difficulty validation to Board.
- Create a new Board using the difficulty.
- Create GameStatistics using board.total_pairs.
- Initialize the game in GameStatus.READY.

2. Private Attributes:
- __player: Player
- __difficulty: str
- __board: Board
- __statistics: GameStatistics
- __status: GameStatus
- __first_card_id: int | None
- __second_card_id: int | None
- __result: GameResult | None

Initialize both selected card IDs and the result to None.

3. Read-only Properties:
- player -> Player
- difficulty -> str
- board -> Board
- statistics -> GameStatistics
- status -> GameStatus
- first_card_id -> int | None
- second_card_id -> int | None
- score -> int

Access game statistics through the statistics property.
Do not duplicate statistics properties inside Game.

Calculate score dynamically using the existing
calculate_score() function with difficulty, attempts
and elapsed_time.

Do not store the score as an attribute.

4. Public Methods:
- __init__(player: Player, difficulty: str) -> None
- select_card(card_id: int | str) -> SelectionResult
- resolve_mismatch() -> None
- restart() -> None
- get_result() -> GameResult

5. Private Methods:
- __clear_selection()
- __handle_match()
- __end_game()

__clear_selection():
- Reset both selected card IDs to None.

__handle_match():
- Mark both selected cards as matched.
- Decrement remaining pairs.
- Clear the selected card IDs.
- Check whether all pairs have been matched.
- End the game if no remaining pairs exist.

__end_game():
- Stop the timer.
- Change the game status to GameStatus.ENDED.
- Create and store a GameResult using the final
  player name, difficulty, attempts, elapsed time
  and score.

6. Card Selection:

Use Board.get_card_by_id() to retrieve cards.

Accept integer IDs and integer strings.
Store selected card IDs internally as integers
using the actual card IDs returned by Board.

Follow this exact validation priority:

1. CARD_ID_NOT_FOUND
2. SELECTION_AFTER_GAME_END
3. SELECTION_DURING_WAIT
4. SAME_CARD_SELECTED
5. CARD_ALREADY_MATCHED

Catch TypeError and ValueError raised by
Board.get_card_by_id() and return
SelectionResult.CARD_ID_NOT_FOUND.

Invalid selections must not modify card states,
selected IDs, game status or statistics, or start
or stop the timer.

First valid selection:
- Start the timer only if the game is READY.
- Change the game status to PLAYING.
- Reveal the selected card.
- Store its ID as the first selected card ID.
- Return FIRST_CARD_SELECTED.

Second valid selection:
- Reveal the selected card.
- Store its ID as the second selected card ID.
- Increment attempts exactly once before updating
  the remaining pairs.
- Compare both cards using Card.matches().

If the cards match:
- Call __handle_match().
- Return PAIR_MATCHED, including the final match.

If the cards do not match:
- Keep both cards revealed.
- Keep both selected card IDs.
- Change the game status to WAITING_TO_HIDE_CARDS.
- Return PAIR_MISMATCHED.

7. Mismatch Resolution:

resolve_mismatch():
- Raise RuntimeError if the game status is not
  WAITING_TO_HIDE_CARDS.
- Hide both selected cards.
- Clear both selected card IDs.
- Change the game status to PLAYING.
- Do not stop or restart the timer.
- Do not modify attempts or remaining pairs.

The GUI is responsible for scheduling the mismatch delay.
Game is responsible only for resolving the mismatch.

8. Game Completion:

- End the game when remaining_pairs reaches zero.
- Count the final attempt before decrementing
  the final remaining pair.
- Stop the timer exactly once.
- Prevent further card selections.
- Keep the final score and elapsed time stable.
- Create the GameResult automatically upon completion.

9. Game Result:

get_result():
- Raise RuntimeError if the game has not ended.
- Return the stored GameResult object.
- Repeated calls must return the same object.
- Do not create a new GameResult on each request.
- Do not create results for incomplete games.
- Do not save results to files.

10. Restart:

restart():
- Keep the same Player object and difficulty.
- Create a new shuffled Board.
- Reuse the existing GameStatistics object.
- Stop the timer before resetting statistics
  if the timer is running.
- Call GameStatistics.reset().
- Clear both selected card IDs.
- Reset __result to None.
- Restore GameStatus.READY.
- Restore the initial score through dynamic calculation.

Restart must work from:
- READY
- PLAYING
- WAITING_TO_HIDE_CARDS
- ENDED

11. Unit Testing:

Use pytest to implement tests/test_game.py.

Test the following:

Initialization:
- All three difficulty levels.
- Difficulty normalization.
- Invalid difficulty handling through Board.
- Initial game status.
- Initial statistics.
- Initial score.
- Initial selected card IDs.
- All cards initially hidden.
- Read-only properties.

Card Selection:
- First valid selection.
- Second valid selection.
- Integer and integer-string IDs.
- Equivalent IDs such as 1, "1" and "01".
- Invalid IDs and invalid ID types.
- Selecting the same card twice.
- Selecting an already matched card.
- Selection during mismatch waiting.
- Selection after game completion.
- Exact selection validation priority.
- Invalid selections preserving the current state.

Matching:
- Correct matched card states.
- Incrementing attempts exactly once.
- Updating remaining and matched pairs.
- Clearing selected card IDs.
- Continuing the game when pairs remain.

Mismatching:
- Both cards remaining revealed.
- Both selected IDs remaining stored.
- Entering WAITING_TO_HIDE_CARDS.
- Blocking additional selections.
- Resolving the mismatch.
- Hiding both cards.
- Clearing selected card IDs.
- Returning to PLAYING.
- Raising RuntimeError when resolving a mismatch
  outside the waiting state.

Timer:
- No timer start before the first valid selection.
- Starting the timer exactly once.
- Invalid selections not starting the timer.
- Timer continuing during mismatch waiting.
- Timer stopping upon completion.
- Elapsed time remaining stable after completion.

Scoring:
- Initial score for each difficulty.
- Dynamic score changes based on elapsed time.
- Dynamic score changes based on extra attempts.
- Correct final score.
- Initial score restored after restart.

Game Completion:
- Successfully matching all pairs.
- Counting the final attempt.
- Remaining pairs reaching zero.
- Transitioning to ENDED.
- Preventing further selections.

GameResult:
- Raising RuntimeError before completion.
- Creating the result upon completion.
- Verifying all five result fields.
- Returning the same GameResult object on
  repeated requests.
- Previously returned results remaining unchanged
  after restart.

Restart:
- Restart from every game status.
- Restart with one selected card.
- Restart during a pending mismatch.
- Restart after game completion.
- Preserving the same Player object.
- Preserving difficulty.
- Creating a new Board object.
- Reusing the same GameStatistics object.
- Resetting all round statistics and selections.
- Removing access to the previous round's result.

Testing constraints:
- Use pytest fixtures and parametrization where appropriate.
- Use time mocking instead of real waiting.
- Do not depend on random card positions.
- Find matching and mismatching cards using their
  actual values.
- Do not assume that a shuffled board must have
  a different order after restart.

General Requirements:
- Use Python 3.12-compatible syntax.
- Use type hints and clear English docstrings.
- Follow the existing project's naming and coding style.
- Use the existing enums without modifying them.
- Keep core logic independent of the GUI.
- Do not use input(), print(), sleep() or GUI imports.
- Do not implement CLI, persistence or leaderboard logic.
- Do not duplicate existing component responsibilities.
- Do not add extra features, methods or validation.
- Ask before implementing any ambiguous requirement.
- Run the new tests and the existing test suite
  if available.
- Report the test results.
- Do not perform a code review yet.
- Do not update AI_LOG.md.
```

**AI implementation.** ChatGPT implemented Game and 35 pytest cases using a mocked clock and pairs identified by card value.

### Phase 3 — Code review

**Review findings and my decision.** ChatGPT demonstrated that callers can still modify statistics and cards through read-only properties. I accepted this limitation and kept the existing interface.

**Approved test changes.** ChatGPT found two gaps by introducing temporary faults in memory. I approved both proposed changes. ChatGPT passed the second ID as a string during a mismatch and checked it against the original integer. It also changed the completion test to use five mismatches and 70 seconds, checking both penalties at all three difficulty levels.

**AI verification.** The revised tests caught both simulated faults. All 226 tests passed with the original Game implementation.

## storage.py and tests/test_storage.py

### Phase 1 — Design

**My original design.** I chose JSON storage for completed rounds and kept game logic, ranking and filtering outside StorageManager. I assigned the caller responsibility for saving each round once so identical results from separate rounds can coexist.

**AI assistance and my decisions.** ChatGPT compared return types and warning mechanisms. I chose a list of frozen GameResult objects, manual conversion, warnings.warn() and numbered backups. I changed my initial decision about invalid records. I chose to skip them with a warning when loading and preserve them and extra fields when saving. I kept validation and backup handling inside the three requested methods.

### Phase 2 — Implementation

**My implementation prompt.** ChatGPT drafted the prompt from my decisions. I submitted it as follows.

```text
Implement memory_match/persistence/storage.py
and tests/test_storage.py.

StorageManager requirements:

Class Design:
- Create a StorageManager class.
- Use a private __file_path attribute of type Path.
- Import RESULTS_FILE_PATH and DIFFICULTY_SETTINGS
  from memory_match.config.
- Import GameResult from memory_match.core.game_result.
- Initialize __file_path using RESULTS_FILE_PATH internally.
- The constructor must not accept additional parameters.
- Do not create getters or setters.
- Use pathlib for file operations.
- Use JSON for persistent storage.
- Use type hints and descriptive docstrings.
- Do not create private helper methods.
- Keep all logic inside the following three methods:
  - __init__(self) -> None
  - save_result(self, result: GameResult) -> bool
  - load_results(self) -> list[GameResult]

JSON Structure:
- Store results as a list of dictionaries.
- Each dictionary represents one completed game.
- Use exactly the following fields for new results:
  - player_name
  - difficulty
  - attempts
  - elapsed_time
  - score

Serialization and Deserialization:
- Convert GameResult objects to dictionaries manually.
- Convert dictionaries to GameResult objects manually
  by passing each field explicitly.
- Do not use dataclasses.asdict().
- Do not use dictionary unpacking.

Validation Rules:
- player_name must be a string.
- Do not repeat Player name validation.
- difficulty must be a string and exist in
  DIFFICULTY_SETTINGS.
- attempts must be a non-negative integer.
- elapsed_time must be a non-negative integer.
- score must be a non-negative integer.
- All five required fields must exist.
- Ignore additional fields when loading results.
- Do not repeat game-specific validation.
- Do not compare attempts against the number of pairs.
- Do not recalculate or verify the score formula.
- Apply the same field validation rules during
  loading and saving.

load_results() Requirements:
- Return a list of GameResult objects.
- Return an empty list if the file does not exist.
- Do not create a missing file during reading.
- Return an empty list if the file is empty.
- Do not modify an empty file during reading.
- If the JSON is corrupted, preserve the original
  file as a backup, create a new file containing
  an empty JSON list, and return an empty list.
- Apply the same corrupted-file behavior if the
  outer JSON structure is not a list.
- Skip individual invalid records and issue a warning
  using warnings.warn().
- Continue loading all remaining valid records.
- Do not modify the original file when skipping
  individual invalid records.
- Ignore extra fields in otherwise valid records.
- Handle PermissionError by issuing a warning
  and returning an empty list.

save_result() Requirements:
- Accept a GameResult object.
- Raise TypeError if the argument is not a GameResult.
- Validate all result fields before modifying the file.
- If any field is invalid, issue a warning and
  return False without modifying the file.
- Create the parent directory automatically if missing.
- Create the results file when saving the first result.
- Preserve all previously stored records.
- Preserve existing invalid records and extra fields
  without removing or modifying them.
- Append the new result to the existing JSON list.
- Handle corrupted JSON and invalid outer structures
  using the agreed backup behavior before saving.
- Do not perform duplicate detection.
- Allow identical results from different rounds.
- The caller is responsible for saving each completed
  round exactly once.
- Return True when saving succeeds.
- Handle PermissionError by issuing a warning
  and returning False.
- Never overwrite existing results if reading them
  fails because of a permission error.

Backup Requirements:
- Preserve corrupted files in the same directory.
- Use incremental backup filenames:
  results_backup_1.json
  results_backup_2.json
  results_backup_3.json
- Never overwrite an existing backup.

Separation of Responsibilities:
- Keep StorageManager independent of game logic.
- Do not implement ranking, sorting or filtering.
- Do not implement GUI logic.
- Do not modify Game, GameResult, Player, Leaderboard
  or config.py.

Unit Testing Requirements:
- Use pytest and assertions.
- Use tmp_path for isolated file operations.
- Use monkeypatch to replace RESULTS_FILE_PATH
  before creating StorageManager instances.
- Never access or modify the real results file.
- Use pytest.warns() to test warnings.
- Use pytest.raises() to test exceptions.
- Use parametrization for similar test cases.
- Use descriptive test names and parameter IDs.

Test the following scenarios:
- Loading a missing file.
- Loading an empty file.
- Saving the first result.
- Creating a missing parent directory.
- Saving and loading multiple results.
- Preserving previously saved results.
- Loading results using a new StorageManager instance.
- Correct JSON structure and field values.
- Returning GameResult objects.
- Handling corrupted JSON.
- Handling invalid outer JSON structures.
- Creating incremental backups.
- Preserving existing backups.
- Skipping records with missing fields.
- Skipping records with invalid field types.
- Skipping records with invalid field values.
- Loading valid records alongside invalid records.
- Ignoring extra fields during loading.
- Preserving invalid records and extra fields
  during saving.
- Accepting zero for numeric fields.
- Rejecting negative numeric fields.
- Rejecting unknown difficulty values.
- Rejecting non-GameResult arguments.
- Rejecting invalid GameResult data.
- Handling read permission errors.
- Handling write permission errors.
- Preventing data loss when reading fails during saving.
- Allowing identical results to be stored separately.

Follow only these requirements.
Do not introduce additional features, methods,
validation rules or optimizations.
Ask before implementing ambiguous requirements.

Do not perform a code review.
Do not update AI_LOG.md.
```

**AI implementation.** ChatGPT implemented StorageManager and wrote 44 passing pytest cases using temporary files. Saving reads the original JSON list directly to preserve entries that loading would filter out.

### Phase 3 — Code review

**Review findings.** ChatGPT reproduced data loss during a partial write, acceptance of nonstandard numeric constants and an uncaught ValueError when an integer exceeded Python's digit limit.

**Approved changes and verification.** I asked ChatGPT to fix all three findings. ChatGPT wrote to a temporary file before replacing the original and applied the backup policy to both numeric decoding failures. It added 10 regression cases that failed before the fixes. All 54 storage cases passed afterward.

## leaderboard.py and tests/test_leaderboard.py

### Phase 1 — Design

**My original design.** I ranked completed games separately by difficulty, using higher scores, faster times and fewer attempts. Equal performances share competition ranks. I used case-insensitive names for display and kept recording order for identical ties.

**AI assistance and my decisions.** ChatGPT compared implementation options. I chose to inject StorageManager, reload results on each request and return all rank-result pairs through one public method. I chose three private static methods and mocked storage for testing. I proposed pagination and sortable GUI columns. I agreed with ChatGPT’s suggestion to sort in the GUI before pagination while preserving ranks.

### Phase 2 — Implementation

**My implementation prompt.** ChatGPT drafted the prompt from my decisions. I submitted it as follows.

```text
Implement memory_match/persistence/leaderboard.py
and tests/test_leaderboard.py.

Leaderboard requirements:

- Import StorageManager and GameResult from their existing modules.
- Use dependency injection by receiving a StorageManager
  object through the constructor.
- Store it in a private __storage_manager attribute.
- Do not store results as an instance attribute.
- Use type hints and clear docstrings.

Public Method:

get_rankings(difficulty: str) -> list[tuple[int, GameResult]]

- Call load_results() on every request.
- Filter results by the requested difficulty.
- Sort the filtered results.
- Assign competition ranks.
- Return a list of tuples containing the rank and
  the original GameResult object.
- Return an empty list if no results are available
  for the requested difficulty.
- Do not validate the difficulty.

Private Static Methods:

__filter_results(
    results: list[GameResult],
    difficulty: str
) -> list[GameResult]

- Return only results matching the requested difficulty.

__sort_results(
    results: list[GameResult]
) -> list[GameResult]

Sort results using the following priorities:

1. Score descending.
2. Elapsed time ascending.
3. Attempts ascending.
4. Player name alphabetically, case-insensitive.

Preserve the original recording order when all sorting
fields are identical.

__assign_ranks(
    results: list[GameResult]
) -> list[tuple[int, GameResult]]

- Determine ranks using score, elapsed time and attempts only.
- Equal performances must share the same rank.
- Use standard competition ranking, such as 1, 1, 3, 4.
- Player names must not affect rank assignment.
- Do not modify the original GameResult objects.

Additional requirements:

- Return all ranked results without limiting their number.
- Keep JSON file operations outside Leaderboard.
- Keep GUI sorting and pagination outside Leaderboard.
- Do not recalculate scores.
- Do not add additional methods, attributes or validation.
- Do not modify existing modules.

Unit Testing requirements:

- Use pytest and unittest.mock.
- Mock StorageManager and its load_results() method.
- Use actual GameResult objects as test data.
- Do not interact with real JSON files.

Test the following scenarios:

- Empty results.
- No results for the requested difficulty.
- A single result.
- Filtering results by difficulty.
- Independent rankings for different difficulties.
- Score descending.
- Elapsed time ascending when scores are equal.
- Attempts ascending when scores and elapsed times are equal.
- Correct sorting priority between ranking fields.
- Equal performances sharing the same rank.
- Multiple players sharing the same rank.
- Multiple groups of tied results.
- Correct competition ranking after ties.
- Case-insensitive alphabetical ordering for equal performances.
- Player names do not affect rank assignment.
- Preserving recording order when all sorting fields are identical.
- Returning all results without a limit.
- Preserving the original GameResult objects.
- Calling load_results() on every get_rankings() request.
- Reflecting newly loaded results on subsequent requests.

Do not implement GUI functionality.
Do not review the implementation yet.
Do not update AI_LOG.md.
```

**AI implementation.** ChatGPT implemented Leaderboard and wrote 20 pytest cases using real GameResult objects and mocked storage. All 20 passed.

### Phase 3 — Code review

**Review findings.** ChatGPT found no ranking defects and suggested a dedicated test for tied names differing only in letter case. ChatGPT verified separately that `ali`, `Ali` and `ALI` kept their recording order and shared first place. No code or test changes followed the review.

## tests/test_integration.py

### Phase 1 — Design

**My requirements and decisions.** I proposed testing complete rounds through JSON storage and ranking. ChatGPT identified where existing tests used prepared results or mocked storage. I approved testing incomplete rounds through `get_result()` and leaving duplicate-save prevention to the caller that handles round completion. Separate rounds may have identical results.

### Phase 2 — Implementation

**My implementation prompt.** ChatGPT drafted the prompt from my decisions. I submitted it as follows.

```text
Implement tests/test_integration.py.

Use the existing project components:
- Player
- Card
- Board
- Game
- GameStatistics
- GameResult
- calculate_score
- StorageManager
- Leaderboard

General requirements:

- Use pytest.
- Use real project components without mocking their behavior.
- Use pytest fixtures where appropriate.
- Use tmp_path and monkeypatch to redirect
  storage.RESULTS_FILE_PATH before creating any
  StorageManager object.
- Never modify the real results file.
- Control time by mocking time.monotonic
  in the game_statistics module.
- Do not use real delays or sleep().
- Do not depend on fixed card positions or random seeds.
- Identify matching and mismatching cards dynamically
  using their actual card values and IDs.
- Use the public interfaces of the existing classes.
- Use actual GameResult objects returned by game.get_result()
  when saving completed games.
- Use independently determined expected scores.
- Use type hints, clear test names and concise docstrings.
- Create reusable helper functions for identifying pairs,
  selecting mismatching cards and completing games
  where appropriate.
- Do not require GUI or CLI.
- Do not modify production code or existing test files.

Implement the following integration scenarios:

1. Complete Game and Persist Result

- Parametrize the test for easy, medium and hard.
- Complete each game without mismatches in 45 seconds.
- Verify the following expected values:

  easy:   6 attempts, 1000 score.
  medium: 8 attempts, 1500 score.
  hard:   12 attempts, 2000 score.

- Verify that the game has ended and all pairs are matched.
- Save the actual game result.
- Create a new StorageManager instance.
- Reload the saved result and verify all five fields.
- Verify that the result appears at rank 1
  in its corresponding difficulty.

2. Mixed Gameplay and Final Score

- Play an easy game with 6 matches and 5 mismatches.
- Resolve every mismatch explicitly.
- Complete the game in 120 seconds.
- Verify 11 attempts, 6 matched pairs,
  0 remaining pairs and a final score of 800.
- Save the actual result and verify its values
  after reloading and ranking.

3. Restart During Gameplay

- Parametrize the test for PLAYING and
  WAITING_TO_HIDE_CARDS.
- Perform a restart during each state.
- Verify that the player and difficulty are preserved.
- Verify that the timer, attempts and matched pairs reset.
- Complete the new round.
- Save its actual result.
- Verify that only the completed round is stored
  and that its statistics belong to the new round.

4. Multiple Players and Multiple Rounds

- Play and save the following actual games:

  Gamal: easy, 6 attempts, 40 seconds, 1000 score.
  Ahmed: easy, 7 attempts, 50 seconds, 1000 score.
  Gamal: easy, 11 attempts, 70 seconds, 850 score.
  Mona: medium, 8 attempts, 45 seconds, 1500 score.

- Use the same temporary results file.
- Verify that all four results are preserved
  in recording order.
- Verify that the same player can have multiple results.
- Verify that an existing Leaderboard instance
  reflects newly saved results on subsequent requests.

5. Independent Difficulty Rankings

- Play and save actual games for all three difficulties.
- Use the same temporary results file.
- Verify that each difficulty returns only
  its corresponding results.
- Verify that rankings start at 1 independently
  for each difficulty.

6. Ranking Priorities and Complete Ties

- Play and save actual easy games producing
  the following results:

  Ahmed: 1000 score, 40 seconds, 6 attempts.
  Gamal: 1000 score, 40 seconds, 6 attempts.
  Mona: 1000 score, 40 seconds, 7 attempts.
  Omar: 1000 score, 50 seconds, 6 attempts.
  Ali: 900 score, 30 seconds, 11 attempts.

- Save the results in a different order
  from their expected ranking.
- Verify the ranking order:
  Ahmed, Gamal, Mona, Omar, Ali.
- Verify competition ranks of 1, 1, 3, 4, 5.
- Verify that alphabetical ordering does not
  change the rank of tied players.

7. Incomplete Game Result Protection

- Parametrize the test for READY, PLAYING
  and WAITING_TO_HIDE_CARDS.
- Start with a previously saved completed game.
- Verify that game.get_result() raises RuntimeError
  for each incomplete state.
- Verify that the previously stored results remain
  unchanged.

Do not implement duplicate-saving prevention.
Do not add any other test scenarios.
Do not add new production features or validation.
Do not update AI_LOG.md.
Do not perform a code review.
```

**AI implementation.** ChatGPT implemented seven scenarios covering 12 pytest cases using real game components, temporary JSON files and a controlled clock. All 12 passed.

### Phase 3 — Code review

**Review findings.** ChatGPT identified that `complete_game()` could attempt a mismatch with only one pair left and proposed separating the number of mistakes from the number of pairs.

**Approved change.** I approved the proposal. ChatGPT updated the helper to resolve all outstanding mistakes while two pairs remain. Separate checks with 6 and 100 mistakes on Easy produced 12 and 106 attempts. All 312 tests passed after the change.

## 14 - GUI Implementation

### 14.1 - theme.py

```text
Implement memory_match/interfaces/theme.py.

Centralize the Monsters, Inc. color palette and shared Tkinter ttk styles.
Use Fredoka for headings and Nunito Sans for body text when installed, with suitable fallback fonts.
Configure frames, labels, title labels, buttons, hover and pressed states, and leaderboard table styles.
```

### 14.2 - asset_manager.py

```text
Implement memory_match/interfaces/asset_manager.py.

Implement an AssetManager using pathlib and Pillow.
Resolve assets relative to the project root and validate configured card images, logo, card back and backgrounds.
Cache original images and resized PhotoImage objects; bound the resized image cache.
Support aspect-ratio-preserving containment, background cropping and horizontal compression for flip animation.
Provide labeled fallback images for missing or unreadable assets.
```

### 14.3 - audio_manager.py

```text
Implement memory_match/interfaces/audio_manager.py.

Implement an AudioManager using optional pygame.mixer initialization.
Load menu_theme.mp3 and numbered MP3 sound effects from the existing assets.
Maintain independent music and effects toggles and volume settings during the session.
Loop music outside gameplay, stop it during gameplay and avoid unnecessary restarts.
Play numbered effects on request and release mixer resources on shutdown.
Allow the application to run when audio initialization fails.
```

### 14.4 - screens/__init__.py

```text
Implement memory_match/interfaces/screens/__init__.py.

Implement a reusable Screen base class derived from ttk.Frame.
Provide a shared title, button creation helper, main-menu navigation helper and close lifecycle hook.
```

### 14.5 - screens/main_menu.py

```text
Implement memory_match/interfaces/screens/main_menu.py.

Implement the MainMenu screen using the shared Screen class.
Display the existing logo and buttons for New Game, Leaderboard, Settings, How to Play and Exit.
Delegate navigation and exit handling to the application controller.
```

### 14.6 - screens/game_setup.py

```text
Implement memory_match/interfaces/screens/game_setup.py.

Implement the GameSetup screen with an optional player-name entry and difficulty radio buttons generated from DIFFICULTY_SETTINGS.
Default to easy and display configured board dimensions.
Create Player and Game objects through their existing public interfaces.
Display validation errors without crashing and navigate to gameplay on success.
Provide navigation back to the main menu.
```

### 14.7 - screens/gameplay.py

```text
Implement memory_match/interfaces/screens/gameplay.py.

Implement the Gameplay screen using the existing Game public API.
Build the card grid dynamically from the board and size cards according to the available window dimensions.
Render hidden, revealed and matched cards using existing images and distinguish matched cards visually.
Display player name, difficulty, elapsed time, attempts, matched pairs, remaining pairs and current score.
Refresh statistics approximately once per second using Tkinter after().
Route all selections through Game.select_card() and respond to SelectionResult values without directly mutating cards.
Animate valid selections with non-blocking horizontal image compression and expansion.
Schedule mismatch resolution using MISMATCH_DELAY_MS and the existing game method.
Track callback identifiers and use a generation token to prevent stale callbacks after restart or navigation.
Play effect 1 for the first match, effect 2 for mismatches, effect 3 for consecutive matches and effect 4 for victory.
Reset the streak on mismatch or restart.
Save completed results once through StorageManager, report save failures and navigate to the results screen.
Confirm restart or abandonment of unfinished games; cancel pending callbacks before rebuilding or leaving the screen.
```

### 14.8 - screens/results.py

```text
Implement memory_match/interfaces/screens/results.py.

Implement the Results screen using the completed GameResult supplied by the application.
Display final score, player name, difficulty, attempts, elapsed time in MM:SS format and save status.
Provide Play Again, Leaderboard and Main Menu navigation.
Do not recalculate or save the result again.
```

### 14.9 - screens/leaderboard.py

```text
Implement memory_match/interfaces/screens/leaderboard.py.

Implement the LeaderboardScreen using the existing Leaderboard API.
Provide difficulty radio buttons using canonical configuration keys.
Display rank, player, attempts, elapsed time and score in a scrollable ttk.Treeview.
Refresh rankings when opened or when the difficulty changes.
Display an empty-state message or a file-read error message as appropriate.
Do not duplicate sorting or ranking logic.
```

### 14.10 - screens/settings.py

```text
Implement memory_match/interfaces/screens/settings.py.

Implement the Settings screen with independent music and sound-effect toggles and volume sliders.
Provide a fullscreen toggle and apply changes immediately through the application and AudioManager.
Retain settings during the current application session and display an audio-unavailable message when necessary.
Provide navigation back to the main menu.
```

### 14.11 - screens/how_to_play.py

```text
Implement memory_match/interfaces/screens/how_to_play.py.

Implement the HowToPlay screen explaining card selection, matching, mismatch delay, attempt counting and timer behavior.
Display difficulty dimensions, starting scores and penalty thresholds using existing configuration constants.
Explain the highest applicable penalty bands, extra attempts and leaderboard tie-breaking rules.
Provide navigation back to the main menu.
```

### 14.12 - gui.py

```text
Implement memory_match/interfaces/gui.py.

Implement the Application controller using a single Tkinter root window.
Initialize shared theme, assets, audio, storage and leaderboard resources.
Manage navigation between all seven screens and destroy previous screens after calling their close hooks.
Use the existing menu and gameplay backgrounds and debounce background resizing.
Enable fullscreen by default, support Escape and F11, and provide a minimum window size.
Warn about missing required image assets.
Synchronize background music with screen transitions.
Support replay using the existing player and difficulty.
Confirm application exit, preserve completed results, cancel pending callbacks and release audio resources before destroying the root.
```

### 14.13 - GUI integration prompt (consolidated from the final interface)

```text
Work inside memory_match/interfaces/ and preserve the existing game and storage APIs.
Use a single Tk root and switch between the seven screens. Share the theme, image cache and audio manager across screens.
Keep resizing and card flips responsive. Cancel pending work when restarting or leaving a screen.
Confirm the player and difficulty before starting. Stop menu music for gameplay and distinguish first matches, streaks, misses and victory with separate effects.
Freeze the board after the final match. Keep the result pending until the player selects Next, save it once, then show the result and save status.
Refresh the scrollable leaderboard when the player changes difficulty. Keep ranking rules in the existing Leaderboard class.
```

### 14.14 - screens/base.py (consolidated)

```text
Implement memory_match/interfaces/screens/base.py.

Create a shared BaseScreen using a Tkinter frame and canvas. Manage show and hide events, debounce resize events, track scheduled callbacks and invalidate stale work. Provide shared drawing helpers for backgrounds, panels, text, icons and buttons.
```

### 14.15 - screens/widgets.py (consolidated)

```text
Implement memory_match/interfaces/screens/widgets.py.

Build reusable canvas buttons, toggles, sliders and a scrollable list. Handle hover, press, release, drag and mouse-wheel events where applicable. Clean up bindings and canvas items when controls are destroyed.
```

### 14.16 - formatting.py (consolidated)

```text
Implement memory_match/interfaces/formatting.py.

Share a format_duration helper across gameplay, results and leaderboard screens. Display elapsed seconds as zero-padded MM:SS, handle invalid or negative values as zero, and keep the helper independent of Tkinter.
```
