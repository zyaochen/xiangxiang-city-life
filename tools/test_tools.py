import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestLifeData(unittest.TestCase):
    def test_buildings_schema(self) -> None:
        life = json.loads((ROOT / "data" / "life.json").read_text(encoding="utf-8"))
        buildings = life["buildings"]
        self.assertEqual(len(buildings), 12)
        for b in buildings:
            for k in (
                "id",
                "code",
                "name",
                "category",
                "age3",
                "age4",
                "age5",
                "fun_fact",
                "interaction",
                "neighborhood_cue",
                "wiki_query",
            ):
                self.assertTrue(b.get(k), f"Missing {k} in {b.get('id')}")
            self.assertTrue(b["code"].startswith("B"), f"Bad code {b['code']}")

    def test_occupations_schema(self) -> None:
        life = json.loads((ROOT / "data" / "life.json").read_text(encoding="utf-8"))
        occupations = life["occupations"]
        self.assertEqual(len(occupations), 36)
        for o in occupations:
            for k in (
                "id",
                "code",
                "name",
                "category",
                "building_id",
                "age3",
                "age4",
                "age5",
                "fun_fact",
                "interaction",
                "emoji",
            ):
                self.assertTrue(o.get(k), f"Missing {k} in {o.get('id')}")

    def test_recipes_schema(self) -> None:
        life = json.loads((ROOT / "data" / "life.json").read_text(encoding="utf-8"))
        recipes = life["recipes"]
        self.assertEqual(len(recipes), 24)
        for r in recipes:
            for k in (
                "id",
                "code",
                "name",
                "ingredients",
                "steps",
                "season",
                "age_label",
            ):
                self.assertTrue(r.get(k), f"Missing {k} in {r.get('id')}")
            self.assertEqual(len(r["steps"]), 3)


if __name__ == "__main__":
    unittest.main()
