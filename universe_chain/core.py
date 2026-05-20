"""
universe-chain — Author world building with canonical anchoring

Each story world is a room chain. Canonical facts are snaps.
Characters, locations, events in undiscovered areas can be inferred
from established patterns — or locked down as hard canon.

Usage:
    from universe_chain import Universe, World, CANON_HARD
    
    universe = Universe("my-series")
    world = universe.world("planet-x")
    world.add_canon({"fact": "humans arrived 2247"}, confidence=1.0)
"""

from signal_chain import Dial, Room, SignalChain


class Character(Room):
    """
    A character in a world. Has a history of canon facts and inferences.
    Inferences can be promoted to canon as the series progresses.
    
    Attributes:
        full_name: str
        first_appearance: str (book/chapter)
        traits: list of established character traits
    """
    
    def __init__(self, name: str, first_appearance: str = None, dialect: Dial = None):
        super().__init__(name=name, dialect=dialect)
        self.full_name = name
        self.first_appearance = first_appearance
        self.traits = []
    
    def add_trait(self, trait: str, confidence: float = 1.0):
        """Add a character trait as canon or inference."""
        if confidence >= 1.0:
            self.add_snap({"type": "trait", "value": trait}, confidence=1.0)
            self.traits.append(trait)
        else:
            self.add_inference({"type": "trait", "value": trait}, confidence=confidence)
    
    def promote_to_canon(self, inference_index: int):
        """Promote an inference to canonical fact."""
        if 0 <= inference_index < len(self.inferences):
            inf = self.inferences[inference_index]
            self.add_snap(inf.hypothesis, confidence=inf.confidence)
            self.inferences.pop(inference_index)
    
    def get_history(self) -> dict:
        """Get character's complete history."""
        return {
            "name": self.full_name,
            "first_appearance": self.first_appearance,
            "canon_facts": [s.fact for s in self.snaps],
            "inferences": [i.hypothesis for i in self.inferences],
            "traits": self.traits,
        }


class Location(Room):
    """
    A location in a world. Has canon facts and inferences about what's there.
    
    Attributes:
        location_type: str (city, planet, ship, etc.)
        coordinates: dict if spatial
    """
    
    def __init__(self, name: str, location_type: str = None, dialect: Dial = None):
        super().__init__(name=name, dialect=dialect)
        self.location_type = location_type
        self.coordinates = {}
    
    def set_coordinates(self, x: float = None, y: float = None, z: float = None, **kwargs):
        """Set spatial coordinates."""
        if x is not None:
            self.coordinates["x"] = x
        if y is not None:
            self.coordinates["y"] = y
        if z is not None:
            self.coordinates["z"] = z
        self.coordinates.update(kwargs)
    
    def add_canon(self, fact: dict, confidence: float = 1.0):
        """Add a canonical fact about this location."""
        self.add_snap(fact, confidence=confidence)


class World(Room):
    """
    A world in a universe. Contains characters, locations, events.
    Can have chapters (books) that add layers of canon.
    
    Attributes:
        genre: str
        timeline: list of (time, event) tuples
        characters: dict[str, Character]
        locations: dict[str, Location]
    """
    
    def __init__(self, name: str, genre: str = None, dialect: Dial = None):
        super().__init__(name=name, dialect=dialect)
        self.genre = genre
        self.timeline = []  # (timestamp, event) ordered events
        self.characters = {}
        self.locations = {}
        self.chapters = {}  # sub-rooms for books/episodes
    
    def add_canon(self, fact: dict, confidence: float = 1.0):
        """Add a canonical fact to this world."""
        self.add_snap(fact, confidence=confidence)
    
    def add_to_timeline(self, timestamp: str, event: dict):
        """Add an event to the world timeline."""
        self.timeline.append((timestamp, event))
        self.add_snap({"type": "timeline_event", "timestamp": timestamp, "event": event}, confidence=1.0)
    
    def character(self, name: str, first_appearance: str = None) -> Character:
        """Get or create a character in this world."""
        if name not in self.characters:
            self.characters[name] = Character(name=name, first_appearance=first_appearance, dialect=self.dialect)
        return self.characters[name]
    
    def location(self, name: str, location_type: str = None) -> Location:
        """Get or create a location in this world."""
        if name not in self.locations:
            self.locations[name] = Location(name=name, location_type=location_type, dialect=self.dialect)
        return self.locations[name]
    
    def chapter(self, name: str, dial: Dial = None) -> Room:
        """Get or create a chapter (book/episode) sub-room."""
        if name not in self.chapters:
            d = dial or self.dialect
            self.chapters[name] = Room(name=name, dialect=d)
        return self.chapters[name]
    
    def get_timeline(self) -> list:
        """Get ordered timeline of events."""
        return sorted(self.timeline, key=lambda x: x[0])


class Universe(SignalChain):
    """
    A universe containing multiple worlds (series, franchises).
    
    Each world has its own canon, characters, locations.
    Worlds can share characters (crossovers) via cross-references.
    
    Attributes:
        author: str
        worlds: dict[str, World]
    """
    
    def __init__(self, name: str, author: str = None, global_dial: Dial = None):
        super().__init__(name=name, global_dial=global_dial)
        self.author = author
        self.worlds = {}
    
    def world(self, name: str, genre: str = None, dial: Dial = None) -> World:
        """Get or create a world in this universe."""
        if name not in self.worlds:
            d = dial or self.global_dial
            self.worlds[name] = World(name=name, genre=genre, dialect=d)
            self.rooms[name] = self.worlds[name]
        return self.worlds[name]
    
    def cross_reference(self, world_a: str, world_b: str, character_name: str):
        """
        Create a cross-world reference (e.g., character appears in both worlds).
        This links two worlds through shared elements.
        """
        if world_a in self.worlds and world_b in self.worlds:
            # Store cross-reference in both worlds
            self.worlds[world_a].add_snap(
                {"type": "crossover", "character": character_name, "other_world": world_b},
                confidence=1.0
            )
            self.worlds[world_b].add_snap(
                {"type": "crossover", "character": character_name, "other_world": world_a},
                confidence=1.0
            )
    
    def get_all_characters(self) -> dict:
        """Get all characters across all worlds."""
        result = {}
        for world_name, world in self.worlds.items():
            result[world_name] = list(world.characters.keys())
        return result
    
    def get_universe_summary(self) -> dict:
        """Get a summary of the entire universe."""
        return {
            "name": self.name,
            "author": self.author,
            "worlds": {
                name: {
                    "genre": world.genre,
                    "characters": len(world.characters),
                    "locations": len(world.locations),
                    "canon_facts": len(world.snaps),
                    "inferences": len(world.inferences),
                }
                for name, world in self.worlds.items()
            }
        }


# Dial presets for canon levels

CANON_LOCKED = Dial(0.0)         # Only what's explicitly written
CANON_HARD = Dial(0.2)          # Established facts, no extrapolation
CANON_STABLE = Dial(0.4)        # Facts + character-level inference
CANON_SOFT = Dial(0.6)          # Significant extrapolation, needs verification
CANON_EXPLORATORY = Dial(0.9)    # Creative fill, may contradict future books
CANON_WILDCARD = Dial(1.0)       # Pure inference, anything goes


__all__ = [
    "Character",
    "Location", 
    "World",
    "Universe",
    "CANON_LOCKED",
    "CANON_HARD",
    "CANON_STABLE",
    "CANON_SOFT",
    "CANON_EXPLORATORY",
    "CANON_WILDCARD",
]