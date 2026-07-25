"""
data/lore.py
Story text: lore entries (triggered on entering a level) and NPC
dialogue trees (triggered by interacting with an NPC). Pure data —
the actual rendering lives in ui/dialogue_box.py.
"""

LORE_ENTRIES = {
    "forgotten_hollow_intro": {
        "title": "The Forgotten Hollow",
        "lines": [
            "Long ago, this hollow was a sanctuary carved into the roots of the old world.",
            "Now its halls echo only with the shuffling of things that used to be people.",
            "You carry a nail worn smooth by hands that are no longer yours.",
        ],
    },
    "brute_hall_intro": {
        "title": "The Brute Hall",
        "lines": [
            "Here the stone remembers war. Old banners rot on broken pillars.",
            "Something heavy still guards this place, pacing the same twelve steps it always has.",
        ],
    },
    "sunken_archive_intro": {
        "title": "The Sunken Archive",
        "lines": [
            "Shelves of records dissolve slowly into the damp, their contents long forgotten.",
            "Something here has learned to listen for footsteps, and does not forget where you stood.",
        ],
    },
    "throne_of_husks_intro": {
        "title": "The Throne of Husks",
        "lines": [
            "The air grows still. Whatever sat on this throne left something behind to guard it.",
            "You feel it watching before you see it move.",
        ],
    },
}


# Dialogue trees: each node has speaker text and a list of choices.
# choice = {"text": <shown to player>, "next": <node key or None to end>}
DIALOGUE_TREES = {
    "hollow_keeper": {
        "start": {
            "speaker": "Hollow Keeper",
            "text": "Another wanderer. The hollow does not usually let visitors leave.",
            "choices": [
                {"text": "Who are you?", "next": "who_are_you"},
                {"text": "I'm looking for a way through.", "next": "way_through"},
                {"text": "Leave.", "next": None},
            ],
        },
        "who_are_you": {
            "speaker": "Hollow Keeper",
            "text": "I kept the gate long after there was anything left worth keeping it from.",
            "choices": [
                {"text": "That sounds lonely.", "next": "lonely"},
                {"text": "I'm looking for a way through.", "next": "way_through"},
            ],
        },
        "lonely": {
            "speaker": "Hollow Keeper",
            "text": "Loneliness is easier than what came before it. Ask your question, wanderer.",
            "choices": [
                {"text": "I'm looking for a way through.", "next": "way_through"},
                {"text": "Never mind.", "next": None},
            ],
        },
        "way_through": {
            "speaker": "Hollow Keeper",
            "text": "Past the Brute Hall, if the guardian there still permits passage. It rarely does.",
            "choices": [
                {"text": "Thank you.", "next": None},
            ],
        },
    },
}


def get_lore(lore_id):
    return LORE_ENTRIES.get(lore_id)


def get_dialogue_tree(npc_key):
    return DIALOGUE_TREES.get(npc_key)
