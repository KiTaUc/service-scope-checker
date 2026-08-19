import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from service_scope_checker import analyze

class ServiceScopeCheckerTests(unittest.TestCase):
    def test_finds_missing_commercial_parts(self):
        report = analyze({"title": "Аудит", "outcome": "Отчёт", "scope": "10 страниц", "timeline": "5 дней"})
        self.assertEqual(report["missing"], ["exclusions", "price", "acceptance", "approval"])
        self.assertEqual(len(report["risks"]), 2)

    def test_accepts_complete_scope(self):
        report = analyze({key: "заполнено" for key in ("title", "outcome", "scope", "exclusions", "timeline", "price", "acceptance", "approval")})
        self.assertTrue(report["complete"])
        self.assertEqual(report["risks"], [])

    def test_flags_missing_scope_boundaries(self):
        report = analyze({
            "title": "Настройка CRM",
            "outcome": "Рабочая система",
            "timeline": "14 дней",
            "price": "70 000 ₽",
            "acceptance": "Сценарий импорта проходит без ошибок",
            "approval": "Изменения согласуются письменно",
        })
        self.assertIn("scope", report["missing"])
        self.assertIn("exclusions", report["missing"])
        self.assertTrue(any("объём услуги" in risk for risk in report["risks"]))

    def test_keeps_risk_list_empty_when_only_title_missing(self):
        payload = {key: "заполнено" for key in ("outcome", "scope", "exclusions", "timeline", "price", "acceptance", "approval")}
        report = analyze(payload)
        self.assertEqual(report["missing"], ["title"])
        self.assertEqual(report["risks"], [])

if __name__ == "__main__":
    unittest.main()
