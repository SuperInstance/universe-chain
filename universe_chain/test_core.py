"""
Tests for universe-chain — author world building with canonical anchoring
"""

import pytest
from universe_chain import (
    Universe, World, Character, Location,
    CANON_LOCKED, CANON_HARD, CANON_STABLE, CANON_SOFT,
    CANON_EXPLORATORY, CANON_WILDCARD
)
from signal_chain import Dial


def test_character_creation():
    char = Character("Dr. Chen", first_appearance="book-1")
    assert char.full_name == "Dr. Chen"
    assert char.first_appearance == "book-1"
    assert len(char.traits) == 0


def test_character_add_trait_canon():
    char = Character("Test Char")
    char.add_trait("brave", confidence=1.0)
    
    assert len(char.snaps) == 1
    assert len(char.traits) == 1
    assert "brave" in char.traits


def test_character_add_trait_inference():
    char = Character("Test Char")
    char.add_trait("secretly afraid of water", confidence=0.6)
    
    assert len(char.inferences) == 1
    assert len(char.traits) == 0  # traits only from canon


def test_character_promote_to_canon():
    char = Character("Test Char")
    char.add_inference({"hypothesis": "hidden_trait"}, confidence=0.7)
    
    assert len(char.inferences) == 1
    char.promote_to_canon(0)
    assert len(char.inferences) == 0
    assert len(char.snaps) == 1


def test_character_get_history():
    char = Character("Dr. Chen", first_appearance="book-1")
    char.add_trait("brilliant", confidence=1.0)
    char.add_inference({"theory": "hidden past"}, confidence=0.5)
    
    history = char.get_history()
    assert history["name"] == "Dr. Chen"
    assert history["first_appearance"] == "book-1"
    assert len(history["canon_facts"]) == 1
    assert len(history["inferences"]) == 1


def test_location_creation():
    loc = Location("Mars Base", location_type="colony")
    assert loc.name == "Mars Base"
    assert loc.location_type == "colony"


def test_location_set_coordinates():
    loc = Location("Test Loc")
    loc.set_coordinates(x=100, y=200, z=-50)
    
    assert loc.coordinates["x"] == 100
    assert loc.coordinates["y"] == 200
    assert loc.coordinates["z"] == -50


def test_location_add_canon():
    loc = Location("Test Loc")
    loc.add_canon({"fact": "underground"}, confidence=1.0)
    
    assert len(loc.snaps) == 1


def test_world_creation():
    world = World("Alpha-Centauri", genre="sci-fi")
    assert world.name == "Alpha-Centauri"
    assert world.genre == "sci-fi"
    assert len(world.timeline) == 0


def test_world_add_canon():
    world = World("test-world")
    world.add_canon({"fact": "test"}, confidence=1.0)
    
    assert len(world.snaps) == 1


def test_world_add_to_timeline():
    world = World("test-world")
    world.add_to_timeline("2247-03-15", {"event": "Landing"})
    world.add_to_timeline("2246-01-01", {"event": "Launch"})  # earlier
    
    timeline = world.get_timeline()
    assert len(timeline) == 2
    assert timeline[0][0] == "2246-01-01"  # sorted by time


def test_world_character():
    world = World("test-world")
    char = world.character("Dr. Chen")
    
    assert isinstance(char, Character)
    assert "Dr. Chen" in world.characters


def test_world_location():
    world = World("test-world")
    loc = world.location("Mars Base", location_type="colony")
    
    assert isinstance(loc, Location)
    assert "Mars Base" in world.locations


def test_world_chapter():
    world = World("test-world")
    chapter = world.chapter("book-2")
    
    assert chapter.name == "book-2"
    assert "book-2" in world.chapters


def test_universe_creation():
    universe = Universe("my-series", author="Jane Doe")
    assert universe.name == "my-series"
    assert universe.author == "Jane Doe"


def test_universe_world():
    universe = Universe("test-universe")
    world = universe.world("Alpha-Centauri", genre="sci-fi")
    
    assert isinstance(world, World)
    assert "Alpha-Centauri" in universe.worlds
    assert "Alpha-Centauri" in universe.rooms  # also registered as room


def test_universe_cross_reference():
    universe = Universe("test-universe")
    universe.world("world-a")
    universe.world("world-b")
    
    universe.cross_reference("world-a", "world-b", "Shared Character")
    
    # Both worlds should have cross-reference snaps
    assert len(universe.worlds["world-a"].snaps) == 1
    assert len(universe.worlds["world-b"].snaps) == 1


def test_universe_get_all_characters():
    universe = Universe("test-universe")
    world1 = universe.world("world-1")
    world2 = universe.world("world-2")
    
    world1.character("Char A")
    world1.character("Char B")
    world2.character("Char C")
    
    all_chars = universe.get_all_characters()
    assert all_chars["world-1"] == ["Char A", "Char B"]
    assert all_chars["world-2"] == ["Char C"]


def test_universe_get_universe_summary():
    universe = Universe("test-universe")
    world = universe.world("Alpha-Centauri", genre="sci-fi")
    world.add_canon({"fact": "test"}, confidence=1.0)
    world.character("Dr. Chen")
    world.location("Colony Base")
    
    summary = universe.get_universe_summary()
    assert summary["name"] == "test-universe"
    assert "Alpha-Centauri" in summary["worlds"]
    assert summary["worlds"]["Alpha-Centauri"]["characters"] == 1
    assert summary["worlds"]["Alpha-Centauri"]["locations"] == 1


def test_dial_presets():
    assert CANON_LOCKED.position == 0.0
    assert CANON_HARD.position == 0.2
    assert CANON_STABLE.position == 0.4
    assert CANON_SOFT.position == 0.6
    assert CANON_EXPLORATORY.position == 0.9
    assert CANON_WILDCARD.position == 1.0


def test_world_with_dial():
    world = World("test-world", dialect=CANON_SOFT)
    assert world.dialect.position == 0.6


if __name__ == "__main__":
    pytest.main([__file__, "-v"])