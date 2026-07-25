"""
systems/inventory.py
Resolves what happens when a Pickup is collected or a shop item is
bought: equips weapons/spells, adds currency/health, or (for the shop)
checks and spends currency. Kept separate from Player and from
entities/pickup.py so "what a pickup does" and "how the player moves"
don't have to know about each other.
"""

from pickup import PickupKind


def collect_pickup(player, pickup):
    """Applies a world Pickup's effect to the player. Marks it collected."""
    if pickup.collected:
        return
    pickup.collected = True

    if pickup.kind == PickupKind.WEAPON:
        player.equip_weapon(pickup.payload)
    elif pickup.kind == PickupKind.SPELL:
        player.equip_spell(pickup.payload)
    elif pickup.kind == PickupKind.CURRENCY:
        player.stats.add_currency(pickup.amount)
    elif pickup.kind == PickupKind.HEALTH:
        player.stats.heal(pickup.amount)


def check_and_collect_pickups(player, pickups):
    """Call once per frame; collects any pickup the player is touching."""
    collected_this_frame = []
    for pickup in pickups:
        if not pickup.collected and player.rect.colliderect(pickup.rect):
            collect_pickup(player, pickup)
            collected_this_frame.append(pickup)
    return collected_this_frame


class ShopItem:
    def __init__(self, name, cost, kind, payload, amount=0):
        self.name = name
        self.cost = cost
        self.kind = kind
        self.payload = payload
        self.amount = amount

    def description(self):
        if self.kind == PickupKind.WEAPON:
            return f"{self.payload.name} — dmg {self.payload.damage}, reach {self.payload.reach}"
        if self.kind == PickupKind.SPELL:
            return f"{self.payload.name} — {self.amount} mana cost" if self.amount else f"{self.payload.name} spell"
        if self.kind == PickupKind.HEALTH:
            return f"Restore {self.amount} health"
        return self.name


def try_purchase(player, shop_item):
    """Returns True if the purchase succeeded (enough currency), False otherwise."""
    if player.stats.currency < shop_item.cost:
        return False

    player.stats.currency -= shop_item.cost

    if shop_item.kind == PickupKind.WEAPON:
        player.equip_weapon(shop_item.payload)
    elif shop_item.kind == PickupKind.SPELL:
        player.equip_spell(shop_item.payload)
    elif shop_item.kind == PickupKind.HEALTH:
        player.stats.heal(shop_item.amount)

    return True


def build_default_shop():
    """A starter shop roster. Levels can override this per-vendor if needed later."""
    from weapons import QUICK_RAPIER, HEAVY_HAMMER, DUAL_FANGS
    from magic import FIREBALL, PIERCING_LANCE, VITAL_BLOOM

    return [
        ShopItem("Quick Rapier", 40, PickupKind.WEAPON, QUICK_RAPIER),
        ShopItem("Heavy Hammer", 70, PickupKind.WEAPON, HEAVY_HAMMER),
        ShopItem("Dual Fangs", 55, PickupKind.WEAPON, DUAL_FANGS),
        ShopItem("Fireball", 60, PickupKind.SPELL, FIREBALL, amount=FIREBALL.mana_cost),
        ShopItem("Piercing Lance", 90, PickupKind.SPELL, PIERCING_LANCE, amount=PIERCING_LANCE.mana_cost),
        ShopItem("Vital Bloom", 75, PickupKind.SPELL, VITAL_BLOOM, amount=VITAL_BLOOM.mana_cost),
        ShopItem("Health Draught", 25, PickupKind.HEALTH, None, amount=2),
    ]
