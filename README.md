# universe-chain

**Author world building** — canonical anchoring for story universes with inference dial for unexplored areas.

## Concept

An author writes a series. Each book/world is a room chain. Canonical facts are snaps. New ideas are inferences that can be elevated to snaps as the series progresses.

The dial controls how much the model extrapolates vs. sticks to what's written. Characters, locations, and events in undiscovered areas can be inferred from established patterns — or locked down as hard canon.

## Usage

```python
from universe_chain import Universe, World, Character, Location, CANON_HARD, CANON_SOFT

# Create a universe
universe = Universe("my-sci-fi-series", author="Jane Doe")

# Create a world with canonical rules
world = universe.world("Alpha-Centauri", genre="sci-fi", dialect=CANON_HARD)
world.add_canon({"fact": "humans arrived 2247", "source": "book-1"}, confidence=1.0)
world.add_canon({"fact": "first colony: Kepler-442b", "source": "book-1"}, confidence=1.0)

# Explore with inference dial
explored = world.query(CANON_SOFT)  # includes extrapolations

# Add a character
char = world.character("Dr. Chen", first_appearance="book-1")
char.add_trait("brilliant xenobiologist", confidence=1.0)
char.add_trait("secretly from Earth origin", confidence=0.6)  # inference

# Add a location
loc = world.location("Kepler-442b Outpost", location_type="colony")
loc.add_canon({"rooms": 150, "population_cap": 5000}, confidence=1.0)
loc.set_coordinates(x=100, y=200, z=0)

# Add timeline events
world.add_to_timeline("2247-03-15", {"event": "First Landing", "survivors": 12})
world.add_to_timeline("2248-01-01", {"event": "Colony Established", "population": 500})

# Chapter/book layers
book2 = world.chapter("book-2-return")
book2.add_canon({"population": 50000}, confidence=1.0)

# Characters evolve — older inferences become canon
char2 = book2.character("Dr. Chen")
char2.add_inference({"role": "colony_leader"}, confidence=0.6)
char2.promote_to_canon(0)  # elevate inference to snap

# Get character history
history = char2.get_history()
print(history["canon_facts"])
print(history["inferences"])
```

## Canonical Hierarchy

```
Universe
└── World (genre, timeline, characters, locations)
    ├── Chapter/Book (sub-room with additional facts)
    │   └── Character
    │       └── traits, snaps, inferences
    └── Location
        └── coordinates, canon facts
```

## Dial Presets

```python
CANON_LOCKED = Dial(0.0)      # Only what's explicitly written
CANON_HARD = Dial(0.2)        # Established facts, no extrapolation
CANON_STABLE = Dial(0.4)      # Facts + character-level inference
CANON_SOFT = Dial(0.6)        # Significant extrapolation, needs verification
CANON_EXPLORATORY = Dial(0.9) # Creative fill, may contradict future books
CANON_WILDCARD = Dial(1.0)    # Pure inference, anything goes
```

## Cross-World References

```python
from universe_chain import Universe

universe = Universe("shared-universe")
world_a = universe.world("Earth-Campaign")
world_b = universe.world("Mars-Campaign")

# Character appears in both
char = world_a.character("General Smith")
world_b.character("General Smith")  # same name, different world

# Create official crossover reference
universe.cross_reference("Earth-Campaign", "Mars-Campaign", "General Smith")
```

## Universe Summary

```python
universe = Universe("my-series")
# ... add worlds, characters, locations ...

summary = universe.get_universe_summary()
# {
#   "name": "my-series",
#   "author": "...",
#   "worlds": {
#     "world-name": {
#       "genre": "sci-fi",
#       "characters": 15,
#       "locations": 8,
#       "canon_facts": 42,
#       "inferences": 12,
#     }
#   }
# }
```

## See Also

- [signal-chain-core](../signal-chain-core) — core dial primitives

## License

MIT