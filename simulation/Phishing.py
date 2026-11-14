"""
Functions for loading and retrieving phishing-awareness training scenarios.

The JSON file is kept separate from this code so the scenario content can
be updated without changing the Python functions.
"""

import json
from pathlib import Path


# Find scenarios.json in the same folder as this Python file.
DATA_FILE = Path(__file__).with_name("scenarios.json")


def load_scenarios(file_path=DATA_FILE):
    """Load all scenarios from a JSON file and return them as a list."""
    with open(file_path, "r", encoding="utf-8") as file:
        scenarios = json.load(file)

    if not isinstance(scenarios, list):
        raise ValueError("The JSON file must contain a list of scenarios.")

    return scenarios


def get_scenario(scenarios, scenario_id):
    """Return one scenario by its ID, or None if the ID is not found."""
    for scenario in scenarios:
        if scenario.get("id") == scenario_id:
            return scenario
    return None


def get_by_difficulty(scenarios, difficulty):
    """Return all scenarios matching easy, medium or hard."""
    difficulty = difficulty.strip().lower()
    return [
        scenario for scenario in scenarios
        if scenario.get("difficulty", "").lower() == difficulty
    ]


def get_by_category(scenarios, category):
    """Return scenarios containing the requested category tag."""
    category = category.strip().lower()
    return [
        scenario for scenario in scenarios
        if category in [tag.lower() for tag in scenario.get("categories", [])]
    ]


def get_by_type(scenarios, scenario_type):
    """Return phishing or legitimate scenarios."""
    scenario_type = scenario_type.strip().lower()
    return [
        scenario for scenario in scenarios
        if scenario.get("type", "").lower() == scenario_type
    ]


def validate_scenarios(scenarios):
    """
    Check basic data requirements.
    Returns a list of validation problems; an empty list means no problems.
    """
    problems = []
    required_fields = {
        "id", "type", "difficulty", "categories", "sender_name",
        "sender_email", "subject", "email_body", "question", "options",
        "correct_answer", "suspicious_elements", "explanation", "points"
    }
    seen_ids = set()

    for position, scenario in enumerate(scenarios, start=1):
        missing = required_fields - set(scenario.keys())
        if missing:
            problems.append(
                f"Scenario at position {position} is missing: {', '.join(sorted(missing))}"
            )
            continue

        scenario_id = scenario["id"]
        if scenario_id in seen_ids:
            problems.append(f"Duplicate scenario ID: {scenario_id}")
        seen_ids.add(scenario_id)

        if scenario["type"] not in {"phishing", "legitimate"}:
            problems.append(f"Scenario {scenario_id}: invalid type.")
        if scenario["difficulty"] not in {"easy", "medium", "hard"}:
            problems.append(f"Scenario {scenario_id}: invalid difficulty.")
        if scenario["correct_answer"] not in scenario["options"]:
            problems.append(f"Scenario {scenario_id}: correct answer is not in options.")
        if not isinstance(scenario["points"], int) or scenario["points"] <= 0:
            problems.append(f"Scenario {scenario_id}: points must be a positive integer.")

    return problems
