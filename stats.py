"""
systems/stats.py
Player-facing numeric progression: health, mana/soul, currency, kill counts,
and level-up rules. This is intentionally separate from Player (in
entities/player.py) so combat/movement code doesn't have to know how
stats are stored — it just calls methods on a Stats object.
"""


class Stats:
    def __init__(self):
        # Core resources
        self.max_health = 5
        self.health = self.max_health

        self.max_mana = 100
        self.mana = self.max_mana
        self.mana_regen_per_frame = 0.08

        self.currency = 0        # "geo"-style currency
        self.currency_this_run = 0

        # Progression
        self.level = 1
        self.exp = 0
        self.exp_to_next = 50

        # Tracking (feeds achievements)
        self.kills_total = 0
        self.kills_by_type = {}
        self.deaths = 0
        self.damage_taken_total = 0
        self.damage_dealt_total = 0
        self.bosses_defeated = set()

    # ---------------- HEALTH ----------------
    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount)

    def damage(self, amount):
        self.health = max(0, self.health - amount)
        self.damage_taken_total += amount
        return self.health <= 0  # True if this hit killed the player

    def is_alive(self):
        return self.health > 0

    def upgrade_max_health(self, amount=1):
        self.max_health += amount
        self.health = self.max_health

    # ---------------- MANA ----------------
    def spend_mana(self, amount):
        if self.mana >= amount:
            self.mana -= amount
            return True
        return False

    def regen_mana(self):
        self.mana = min(self.max_mana, self.mana + self.mana_regen_per_frame)

    def upgrade_max_mana(self, amount=25):
        self.max_mana += amount

    # ---------------- CURRENCY / EXP ----------------
    def add_currency(self, amount):
        self.currency += amount
        self.currency_this_run += amount

    def lose_currency_on_death(self, fraction=0.5):
        """Classic soulslike/HK penalty: drop a portion of currency on death."""
        lost = int(self.currency_this_run * fraction)
        self.currency -= lost
        return lost

    def add_exp(self, amount):
        self.exp += amount
        leveled_up = False
        while self.exp >= self.exp_to_next:
            self.exp -= self.exp_to_next
            self.level += 1
            self.exp_to_next = int(self.exp_to_next * 1.4)
            leveled_up = True
            self._on_level_up()
        return leveled_up

    def _on_level_up(self):
        self.upgrade_max_health(1)
        self.upgrade_max_mana(10)

    # ---------------- KILL TRACKING ----------------
    def register_kill(self, enemy_type_name):
        self.kills_total += 1
        self.kills_by_type[enemy_type_name] = self.kills_by_type.get(enemy_type_name, 0) + 1

    def register_boss_kill(self, boss_name):
        self.bosses_defeated.add(boss_name)

    def register_death(self):
        self.deaths += 1

    def register_damage_dealt(self, amount):
        self.damage_dealt_total += amount

    # ---------------- SERIALIZATION ----------------
    def to_dict(self):
        return {
            "max_health": self.max_health,
            "health": self.health,
            "max_mana": self.max_mana,
            "mana": self.mana,
            "currency": self.currency,
            "level": self.level,
            "exp": self.exp,
            "exp_to_next": self.exp_to_next,
            "kills_total": self.kills_total,
            "kills_by_type": self.kills_by_type,
            "deaths": self.deaths,
            "damage_taken_total": self.damage_taken_total,
            "damage_dealt_total": self.damage_dealt_total,
            "bosses_defeated": list(self.bosses_defeated),
        }

    @classmethod
    def from_dict(cls, d):
        s = cls()
        s.max_health = d.get("max_health", s.max_health)
        s.health = d.get("health", s.health)
        s.max_mana = d.get("max_mana", s.max_mana)
        s.mana = d.get("mana", s.mana)
        s.currency = d.get("currency", 0)
        s.level = d.get("level", 1)
        s.exp = d.get("exp", 0)
        s.exp_to_next = d.get("exp_to_next", 50)
        s.kills_total = d.get("kills_total", 0)
        s.kills_by_type = d.get("kills_by_type", {})
        s.deaths = d.get("deaths", 0)
        s.damage_taken_total = d.get("damage_taken_total", 0)
        s.damage_dealt_total = d.get("damage_dealt_total", 0)
        s.bosses_defeated = set(d.get("bosses_defeated", []))
        return s
