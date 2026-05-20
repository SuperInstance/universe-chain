# universe-chain

**Author world building** — canonical anchoring for story universes with inference dial for unexplored areas.

## Concept

An author writes a series. Each book/world is a room chain. Canonical facts are snaps. New ideas are inferences that can be elevated to snaps as the series progresses.

The dial controls how much the model extrapolates vs. sticks to what's written. Characters, locations, and events in undiscovered areas can be inferred from established patterns — or locked down as hard canon.

## Usage

```python
from universe_chain import Universe, World, CANON_HARD, CANON_SOFT

# Create a universe
universe = Universe("my-sci-fi-series")

# Create a world with canonical rules
world = universe.world("Alpha-Centauri", dialect=CANON_HARD)
world.add_canon("humans arrived 2247", confidence=1.0)
world.add_canon("first colony: Kepler-442b", confidence=1.0)

# Explore with inference dial
explored = world.query(CANON_SOFT)  # includes extrapolations

# Add a new book layer
book2 = world.chapter("book-2-return")
book2.add_canon("colony population: 50,000", confidence=1.0)

# Characters evolve — older inferences become canon
char = book2.character("Dr. Chen")
char.add_inference({"role": "colony_leader", "confidence": 0.6})
char.promote_to_canon()  # elevate inference to snap
```

## Dial Presets

```python
CANON_LOCKED = Dial(0.0)    # Only what's explicitly written
CANON_HARD = Dial(0.2)      # Established facts, no extrapolation
CANON_STABLE = Dial(0.4)    # Facts + character-level inference
CANON_SOFT = Dial(0.6)      # Significant extrapolation, needs verification
CANON_EXPLORATORY = Dial(0.9)  # Creative fill, may contradict future books
```

## See Also

- [signal-chain-core](../signal-chain-core) — core dial primitives

## License

MIT