"""Define board settings, scoring thresholds, player limits, and the results path."""

from pathlib import Path


DIFFICULTY_SETTINGS = {
    'easy': {
        'rows': 3,
        'columns': 4,
        'initial_score': 1000,
    },
    'medium': {
        'rows': 4,
        'columns': 4,
        'initial_score': 1500,
    },
    'hard': {
        'rows': 4,
        'columns': 6,
        'initial_score': 2000,
    },
}

# Each table maps inclusive thresholds to percentages of the initial score.
# Only the highest threshold reached in each table applies.
# Time thresholds are measured in seconds.
TIME_PENALTIES = {
    60: 5,
    120: 10,
    180: 15,
}

# Extra attempts are attempts beyond the number of pairs on the board.
ATTEMPT_PENALTIES = {
    5: 10,
    10: 20,
    15: 30,
}

MISMATCH_DELAY_MS = 1500
MIN_NAME_LENGTH = 3
MAX_NAME_LENGTH = 15

# The data directory is next to the memory_match package at the project root.
RESULTS_FILE_PATH = Path(__file__).resolve().parent.parent / 'data' / 'results.json'

CARD_IMAGES_DIRECTORY = Path(__file__).resolve().parent.parent / 'assets' / 'images' / 'cards'
CARD_VALUES = (
    '01-sulley.png',
    '02-mike.png',
    '03-boo.png',
    '04-randall.png',
    '05-waternoose.png',
    '06-celia.png',
    '07-roz.png',
    '08-george.png',
    '09-fungus.png',
    '10-yeti.png',
    '11-needleman.png',
    '12-smitty.png',
    '13-msflint.png',
    '14-bile.png',
    '15-charlie.png',
    '16-jerry.png',
)