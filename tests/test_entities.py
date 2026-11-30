import unittest

from fog_of_war_removal import EntityRegistry


class EntityRegistryTests(unittest.TestCase):
    def test_live_entity_supports_visibility_updates_and_removal(self):
        registry = EntityRegistry()
        ref = registry.create("sensor-a", visible=False)

        self.assertFalse(registry.get("sensor-a").visible)
        self.assertTrue(registry.set_visible(ref, True))
        self.assertTrue(registry.get("sensor-a").visible)
        self.assertTrue(registry.remove(ref))
        self.assertIsNone(registry.get("sensor-a"))

    def test_late_update_and_removal_do_not_affect_reused_id(self):
        registry = EntityRegistry()
        old_ref = registry.create("sensor-a")
        registry.remove(old_ref)
        new_ref = registry.create("sensor-a")

        self.assertNotEqual(old_ref.generation, new_ref.generation)
        self.assertFalse(registry.set_visible(old_ref, False))
        self.assertFalse(registry.remove(old_ref))
        self.assertEqual(registry.get("sensor-a").ref, new_ref)
        self.assertTrue(registry.get("sensor-a").visible)

    def test_second_entity_is_independent_and_active_id_cannot_be_overwritten(self):
        registry = EntityRegistry()
        first = registry.create("sensor-a")
        second = registry.create("sensor-b", visible=False)

        with self.assertRaises(ValueError):
            registry.create("sensor-b")
        self.assertTrue(registry.remove(first))
        self.assertEqual(registry.get("sensor-b").ref, second)
        self.assertFalse(registry.get("sensor-b").visible)
