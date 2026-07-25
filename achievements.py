"""
systems/achievements.py
Defines achievements and checks them against a Stats object each frame
(or on relevant events). Kept separate from Stats so the list of
achievements can grow without touching progression math.
"""


class Achievement:
    def __init__(self, key, name, description, condition_fn):
        self.key = key
        self.name = name
        self.description = description
        self.condition_fn = condition_fn  # takes Stats -> bool
        self.unlocked = False

    def check(self, stats):
        if not self.unlocked and self.condition_fn(stats):
            self.unlocked = True
            return True
        return False


def _build_achievement_list():
    return [
        Achievement(
            "first_blood", "First Blood",
            "Defeat your first enemy.",
            lambda s: s.kills_total >= 1
        ),
        Achievement(
            "exterminator", "Exterminator",
            "Defeat 50 enemies in total.",
            lambda s: s.kills_total >= 50
        ),
        Achievement(
            "hoarder", "Hoarder",
            "Accumulate 500 currency.",
            lambda s: s.currency >= 500
        ),
        Achievement(
            "leveled_up", "Growing Stronger",
            "Reach level 5.",
            lambda s: s.level >= 5
        ),
        Achievement(
            "iron_will", "Iron Will",
            "Take 200 total damage and survive.",
            lambda s: s.damage_taken_total >= 200
        ),
        Achievement(
            "no_mercy", "No Mercy",
            "Deal 300 total damage.",
            lambda s: s.damage_dealt_total >= 300
        ),
        Achievement(
            "boss_slayer", "Boss Slayer",
            "Defeat your first boss.",
            lambda s: len(s.bosses_defeated) >= 1
        ),
        Achievement(
            "persistent", "Persistent",
            "Die 3 times and keep going.",
            lambda s: s.deaths >= 3
        ),
    ]


class AchievementTracker:
    def __init__(self):
        self.achievements = _build_achievement_list()
        self.newly_unlocked_queue = []  # for popup notifications

    def update(self, stats):
        for a in self.achievements:
            if a.check(stats):
                self.newly_unlocked_queue.append(a)

    def pop_notification(self):
        if self.newly_unlocked_queue:
            return self.newly_unlocked_queue.pop(0)
        return None

    def unlocked_list(self):
        return [a for a in self.achievements if a.unlocked]

    def locked_list(self):
        return [a for a in self.achievements if not a.unlocked]

    def to_dict(self):
        return {a.key: a.unlocked for a in self.achievements}

    def load_dict(self, d):
        for a in self.achievements:
            if d.get(a.key):
                a.unlocked = True
