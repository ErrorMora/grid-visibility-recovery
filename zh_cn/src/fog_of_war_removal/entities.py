"""Store active entities with identity scoped to each creation."""

from dataclasses import dataclass, replace
from itertools import count
from threading import Lock


@dataclass(frozen=True, slots=True)
class EntityRef:
    entity_id: str
    generation: int


@dataclass(frozen=True, slots=True)
class EntityState:
    ref: EntityRef
    visible: bool


class EntityRegistry:
    """Apply entity updates only while the referenced lifetime is active."""

    def __init__(self) -> None:
        self._active: dict[str, EntityState] = {}
        self._generations = count(1)
        self._lock = Lock()

    def create(self, entity_id: str, *, visible: bool = True) -> EntityRef:
        if not entity_id:
            raise ValueError("entity ID must not be empty")
        with self._lock:
            if entity_id in self._active:
                raise ValueError(f"entity ID is already active: {entity_id}")
            ref = EntityRef(entity_id, next(self._generations))
            self._active[entity_id] = EntityState(ref, visible)
            return ref

    def get(self, entity_id: str) -> EntityState | None:
        with self._lock:
            return self._active.get(entity_id)

    def set_visible(self, ref: EntityRef, visible: bool) -> bool:
        """Return whether the reference still identifies an active entity."""
        with self._lock:
            state = self._active.get(ref.entity_id)
            if state is None or state.ref != ref:
                return False
            self._active[ref.entity_id] = replace(state, visible=visible)
            return True

    def remove(self, ref: EntityRef) -> bool:
        with self._lock:
            state = self._active.get(ref.entity_id)
            if state is None or state.ref != ref:
                return False
            del self._active[ref.entity_id]
            return True
