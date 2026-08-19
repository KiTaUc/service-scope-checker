"""Проверка обязательных составляющих локального описания коммерческой услуги."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

REQUIRED = {
    "title": "название услуги",
    "outcome": "ожидаемый результат",
    "scope": "границы работ",
    "exclusions": "исключения",
    "timeline": "срок",
    "price": "стоимость",
    "acceptance": "критерий приёмки",
    "approval": "порядок согласования",
}


def analyze(payload: dict) -> dict:
    missing = [key for key in REQUIRED if not isinstance(payload.get(key), str) or not payload[key].strip()]
    risks = []
    if "scope" in missing and "exclusions" in missing:
        risks.append("Не определены ни границы работ, ни исключения: объём услуги может трактоваться по-разному.")
    if "price" in missing or "acceptance" in missing:
        risks.append("Не закрыта связь между стоимостью и результатом, который считается принятым.")
    if "timeline" in missing or "approval" in missing:
        risks.append("Не описан управляемый порядок сроков и согласования изменений.")
    return {"title": payload.get("title", ""), "complete": not missing, "missing": missing, "missing_labels": [REQUIRED[key] for key in missing], "risks": risks}


def main() -> int:
    parser = argparse.ArgumentParser(description="Проверяет состав локального описания коммерческой услуги.")
    parser.add_argument("proposal")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    args = parser.parse_args()
    try:
        payload = json.loads(Path(args.proposal).read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("корневой элемент должен быть объектом")
    except (OSError, json.JSONDecodeError, ValueError) as error:
        parser.error(f"Не удалось прочитать описание услуги: {error}")
    report = analyze(payload)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("# Service Scope Checker\n")
        print("Описание готово к ручной проверке." if report["complete"] else "## Не хватает\n" + "\n".join(f"- {label}" for label in report["missing_labels"]))
        if report["risks"]:
            print("\n## Риски\n" + "\n".join(f"- {risk}" for risk in report["risks"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
