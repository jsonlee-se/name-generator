import random
import threading
import uuid

import name_generator
import poke_name_gen


class UnknownSession(Exception):
    pass


class PoolExhausted(Exception):
    pass


class SessionRegistry:
    def __init__(self):
        self._lock = threading.Lock()
        self._ids: set[str] = set()

    def register(self) -> str:
        with self._lock:
            session_id = str(uuid.uuid4())
            while session_id in self._ids:
                session_id = str(uuid.uuid4())
            self._ids.add(session_id)
            return session_id

    def require(self, session_id: str) -> None:
        with self._lock:
            if session_id not in self._ids:
                raise UnknownSession(session_id)


class UniquePool:
    def __init__(self, registry: SessionRegistry, left: list[str], right: list[str]):
        self._registry = registry
        self._names = [f"{a}-{b}" for a in left for b in right]
        self._remaining: dict[str, list[str]] = {}
        self._lock = threading.Lock()

    def draw(self, session_id: str) -> str:
        with self._lock:
            self._registry.require(session_id)
            remaining = self._remaining.get(session_id)
            if remaining is None:
                remaining = self._names.copy()
                random.shuffle(remaining)
                self._remaining[session_id] = remaining
            if not remaining:
                raise PoolExhausted(session_id)
            return remaining.pop()

    def reset(self, session_id: str) -> None:
        with self._lock:
            self._registry.require(session_id)
            self._remaining.pop(session_id, None)


registry = SessionRegistry()
animal_pool = UniquePool(registry, name_generator.adjectives, name_generator.animals)
pokemon_pool = UniquePool(registry, poke_name_gen.natures, poke_name_gen.pokemon)
