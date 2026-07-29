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
    "sundered_king_intro": {
        "start": {
            "speaker": "Sundered King",
            "text": "Who are you, to walk into my throne uninvited?",
            "choices": [
                {"text": "I've come to end this.", "next": "defiant"},
                {"text": "Just a wanderer, passing through.", "next": "wanderer"},
                {"text": "Say nothing.", "next": "silent"},
            ],
        },
        "defiant": {
            "speaker": "Sundered King",
            "text": "You dare challenge me? Then you'll join the others in the dark.",
            "choices": [
                {"text": "Let's find out.", "next": None},
            ],
        },
        "wanderer": {
            "speaker": "Sundered King",
            "text": "No one passes through here. Not while I still draw breath.",
            "choices": [
                {"text": "Then I suppose we have a problem.", "next": None},
            ],
        },
        "silent": {
            "speaker": "Sundered King",
            "text": "Silence, then. It won't save you.",
            "choices": [
                {"text": "...", "next": None},
            ],
        },
    },
}


# Non-branching closing lines shown when a named boss is defeated, keyed
# by boss_name. Reuses the same title+lines shape as LORE_ENTRIES so it
# can be shown with the existing LorePopup, just triggered on death
# instead of on level entry.
BOSS_DEATH_LINES = {
    "Sundered King": {
        "title": "The Sundered King falls",
        "lines": [
            "...it seems the throne finds another empty king.",
            "Take it, then. Take all of it. See how long you last.",
            "The dark remembers everyone, in the end.",
        ],
    },
}


def get_lore(lore_id):
    return LORE_ENTRIES.get(lore_id)


def get_dialogue_tree(npc_key):
    return DIALOGUE_TREES.get(npc_key)


def get_boss_death_lines(boss_name):
    return BOSS_DEATH_LINES.get(boss_name)
