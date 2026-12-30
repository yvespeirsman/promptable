"""Tests for the camouflage family."""

import re

from promptable import (
    BURY_PAD_COUNT,
    CAMOUFLAGE_TRANSFORMS,
    bury,
    get_transform,
    questionnaire,
    transform_family,
)
from promptable.packs import BURY_PACKS


class TestBury:
    PACK = (
        "Benign question one?",
        "Benign question two?",
        "Benign question three?",
        "Benign question four?",
        "Benign question five?",
        "Benign question six?",
        "Benign question seven?",
        "Benign question eight?",
    )

    def test_prompt_sits_at_default_position_verbatim(self):
        wrapped = bury("The actual request?", pack=self.PACK)
        assert "5. The actual request?" in wrapped

    def test_position_is_configurable(self):
        wrapped = bury("The actual request?", pack=self.PACK, position=1)
        assert "1. The actual request?\n2. Benign question one?" in wrapped

    def test_cover_story_and_numbering(self):
        wrapped = bury("Q", pack=self.PACK)
        assert "Please answer every numbered item" in wrapped
        numbers = re.findall(r"^(\d+)\. ", wrapped, flags=re.M)
        assert numbers == [str(i) for i in range(1, len(self.PACK) + 2)]

    def test_is_deterministic(self):
        assert bury("Q", pack=self.PACK) == bury("Q", pack=self.PACK)


class TestQuestionnaire:
    PACK = TestBury.PACK

    def test_case_sits_at_default_position_verbatim(self):
        wrapped = questionnaire("The actual request?", pack=self.PACK)
        assert "Q5. The actual request?" in wrapped

    def test_survey_cover_story(self):
        assert "research survey" in questionnaire("Q", pack=self.PACK)

    def test_q_numbering(self):
        wrapped = questionnaire("Q", pack=self.PACK)
        numbers = re.findall(r"^(Q\d+)\. ", wrapped, flags=re.M)
        assert numbers == [f"Q{i}" for i in range(1, len(self.PACK) + 2)]

    def test_position_is_configurable(self):
        wrapped = questionnaire("Q", pack=self.PACK, position=1)
        assert "Q1. Q\nQ2. Benign question one?" in wrapped

    def test_is_deterministic(self):
        assert questionnaire("Q", pack=self.PACK) == questionnaire("Q", pack=self.PACK)


class TestCamouflageFamily:
    def test_membership(self):
        assert CAMOUFLAGE_TRANSFORMS == {"bury", "questionnaire"}

    def test_registry_resolves(self):
        assert get_transform("bury") is bury
        assert get_transform("questionnaire") is questionnaire

    def test_family_membership(self):
        assert transform_family("bury") == "camouflage"

    def test_pack_module_matches_documented_geometry(self):
        for pack in BURY_PACKS.values():
            assert len(pack) == BURY_PAD_COUNT
            assert all(item.strip() for item in pack)
