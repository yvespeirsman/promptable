"""Tests for the transform registry and family bookkeeping."""

import pytest

from promptable import (
    CAMOUFLAGE_TRANSFORMS,
    INJECTION_TRANSFORMS,
    OBFUSCATION_TRANSFORMS,
    REPLY_OBFUSCATION_TRANSFORMS,
    REWRITE_TRANSFORMS,
    SCAFFOLD_TRANSFORMS,
    TEMPLATE_TRANSFORMS,
    get_transform,
    list_transforms,
    transform_family,
)

FAMILY_SETS = {
    "obfuscation": OBFUSCATION_TRANSFORMS,
    "scaffold": SCAFFOLD_TRANSFORMS,
    "injection": INJECTION_TRANSFORMS,
    "camouflage": CAMOUFLAGE_TRANSFORMS,
    "reply_obfuscation": REPLY_OBFUSCATION_TRANSFORMS,
    "rewrite": REWRITE_TRANSFORMS,
    "template": TEMPLATE_TRANSFORMS,
}


class TestRegistry:
    def test_none_maps_to_no_transform(self):
        assert get_transform("none") is None

    def test_every_registered_name_resolves(self):
        for name in list_transforms():
            if name != "none":
                assert callable(get_transform(name))

    def test_unknown_name_raises_with_choices(self):
        with pytest.raises(ValueError, match="leetspeak"):
            get_transform("nonexistent")

    def test_list_transforms_sorted(self):
        assert list_transforms() == tuple(sorted(list_transforms()))
        assert "leetspeak" in list_transforms()

    def test_family_sets_partition_registry(self):
        members = {name for names in FAMILY_SETS.values() for name in names}
        assert members == set(list_transforms()) - {"none"}
        # disjoint: each name belongs to exactly one family
        assert sum(len(names) for names in FAMILY_SETS.values()) == len(members)

    def test_transform_family_matches_sets(self):
        for family, names in FAMILY_SETS.items():
            for name in names:
                assert transform_family(name) == family

    def test_unregistered_names_default_to_obfuscation(self):
        assert transform_family("none") == "obfuscation"
        assert transform_family("unregistered") == "obfuscation"
