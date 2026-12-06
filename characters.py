from dataclasses import dataclass, field
from typing import List


@dataclass
class Character:
    name: str
    starting_hp: int
    starting_gold: int
    starting_deck: List[str]
    card_library: List[str]
    personal_relics: List[str]


silent = Character(
    name="silent",
    starting_hp=70,
    starting_gold=99,
    starting_deck=["Strike", "Strike", "Strike", "Strike", "Strike", "Defend", "Defend", "Defend", "Defend", "Defend", "Neutralize", "Survivor"],
    card_library=["Strike", "Defend", "Neutralize", "Survivor", "Ascender's Bane",
    "Slice","Dagger Spray", "Dagger Throw", "Flick-Flack", "Leading Strike", "Poisoned Stab", "Sucker Punch", "Predator", "Ricochet", "Anticipate", "Deflect", "Prepared", "Backflip", "Blade Dance",
    "Cloak and Dagger", "Deadly Poison", "Dodge and Rolling", "Piercing Wail", "Snakebite", "Untouchable", "Backstab", "Precise Cut", "Skewer", "Echoing Slash", "Finisher", "Flechettes", "Strangle",
    "Dash", "Pounce", "Memento Mori", "Pinpoint", "Calculated Gamble", "Escape Plan", "Expose", "Hidden Daggers", "Sidestep", "Acrobatics", "Blur", "Bubble Bubble", "Expertise", "Hand Trick", "Mirage",
    "Bouncing Flask", "Haze", "Leg Sweep", "Up My Sleeve", "Reflex", "Tactician", "Accelerant", "Accuracy", "Footwork", "Infinite Blades", "Noxious Fumes", "Phantom Blades", "Speedster", "Assassinate",
    "Grand Finale", "The Hunt", "Murder", "Adrenaline", "Malaise", "Blade of Ink", "Burst", "Corrosive Wave", "Shadow Step", "Shadowmeld", "Storm of Steel", "Knife Trap", "Bullet Time", "Nightmare",
    "Outbreak", "Afterimage", "Tools of the Trade", "Envenom", "Fan of Knives", "Master Planner", "Tracking", "Well-Laid Plans", "Abrasive", "Serpent Form", "Suppress", "Wraith Form"],
    personal_relics=["Ring of the Snake", "Ring of the Drake", "Snecko Skull", "Tingsha", "Twisted Funnel", "Helical Dart", "Paper Krane", "Tough Bandages", "Ninja Scroll"]
)
