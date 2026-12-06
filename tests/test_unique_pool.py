import unittest

import name_generator
import poke_name_gen
from unique_pool import (
    PoolExhausted,
    SessionRegistry,
    UniquePool,
    UnknownSession,
    animal_pool,
    pokemon_pool,
    registry,
)


def _contains(name: str, left: list[str], right: list[str]) -> bool:
    return any(name == f"{a}-{b}" for a in left for b in right)


class UniquePoolTest(unittest.TestCase):
    def test_register_returns_a_new_id_and_draw_succeeds(self):
        session_registry = SessionRegistry()
        pool = UniquePool(session_registry, ["clever"], ["fox"])

        first = session_registry.register()
        second = session_registry.register()

        self.assertNotEqual(first, second)
        self.assertEqual(pool.draw(first), "clever-fox")

    def test_unregistered_id_raises_unknown_session(self):
        session_registry = SessionRegistry()
        pool = UniquePool(session_registry, ["clever"], ["fox"])

        with self.assertRaises(UnknownSession):
            pool.draw("missing")
        with self.assertRaises(UnknownSession):
            pool.reset("missing")

    def test_draws_are_unique_and_stay_inside_the_word_lists(self):
        session_registry = SessionRegistry()
        left = ["clever", "calm"]
        right = ["fox", "cat"]
        pool = UniquePool(session_registry, left, right)
        session_id = session_registry.register()

        drawn = [pool.draw(session_id) for _ in range(4)]

        self.assertEqual(len(drawn), len(set(drawn)))
        self.assertTrue(all(_contains(name, left, right) for name in drawn))

    def test_two_sessions_can_receive_the_same_name(self):
        session_registry = SessionRegistry()
        pool = UniquePool(session_registry, ["clever"], ["fox"])
        first = session_registry.register()
        second = session_registry.register()

        self.assertEqual(pool.draw(first), pool.draw(second))

    def test_drawing_past_the_full_product_raises_pool_exhausted(self):
        session_registry = SessionRegistry()
        pool = UniquePool(session_registry, ["clever", "calm"], ["fox"])
        session_id = session_registry.register()

        pool.draw(session_id)
        pool.draw(session_id)

        with self.assertRaises(PoolExhausted):
            pool.draw(session_id)

    def test_reset_keeps_the_session_and_allows_names_again(self):
        session_registry = SessionRegistry()
        pool = UniquePool(session_registry, ["clever"], ["fox"])
        session_id = session_registry.register()

        self.assertEqual(pool.draw(session_id), "clever-fox")
        with self.assertRaises(PoolExhausted):
            pool.draw(session_id)

        pool.reset(session_id)

        self.assertEqual(pool.draw(session_id), "clever-fox")

    def test_animal_and_pokemon_pools_do_not_interfere(self):
        session_registry = SessionRegistry()
        animals = UniquePool(session_registry, ["calm"], ["cat"])
        pokemon = UniquePool(session_registry, ["Bold"], ["Turtwig"])
        session_id = session_registry.register()

        self.assertEqual(animals.draw(session_id), "calm-cat")
        with self.assertRaises(PoolExhausted):
            animals.draw(session_id)

        self.assertEqual(pokemon.draw(session_id), "Bold-Turtwig")
        animals.reset(session_id)
        self.assertEqual(animals.draw(session_id), "calm-cat")
        with self.assertRaises(PoolExhausted):
            pokemon.draw(session_id)

    def test_module_pools_use_the_existing_word_lists(self):
        session_id = registry.register()
        try:
            animal = animal_pool.draw(session_id)
            pokemon = pokemon_pool.draw(session_id)
            self.assertTrue(
                _contains(animal, name_generator.adjectives, name_generator.animals)
            )
            self.assertTrue(
                _contains(pokemon, poke_name_gen.natures, poke_name_gen.pokemon)
            )
        finally:
            animal_pool.reset(session_id)
            pokemon_pool.reset(session_id)


if __name__ == "__main__":
    unittest.main()
