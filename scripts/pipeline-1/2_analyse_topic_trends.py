import json
from pathlib import Path

INPUT_FILE = Path("scripts/pipeline-1/topic_meeting_map.json")
OUTPUT_FILE = Path("scripts/pipeline-1/topic_trends.json")


MEETING_WEIGHT = 0.7
DURATION_WEIGHT = 0.3


def load_json(path: Path):
    with open(path, "r") as f:
        return json.load(f)


def calculate_trend_score(
    meeting_count: int,
    total_duration_hours: float
) -> float:

    return round(
        (meeting_count * MEETING_WEIGHT)
        +
        (total_duration_hours * DURATION_WEIGHT),
        2
    )


def determine_trend_level(score: float) -> str:

    if score >= 15:
        return "Critical Trend"

    if score >= 8:
        return "Strong Trend"

    if score >= 4:
        return "Moderate Trend"

    return "Emerging Trend"


def build_insight(topic_data: dict) -> str:

    topic = topic_data["topic"]

    meeting_count = topic_data["meeting_count"]

    total_hours = topic_data["total_duration_hours"]

    return (
        f"The topic '{topic}' appeared in "
        f"{meeting_count} meetings with "
        f"{total_hours} total discussion hours, "
        f"suggesting recurring organizational focus "
        f"and sustained discussion effort."
    )


def main():

    topics = load_json(INPUT_FILE)

    results = []

    for topic_data in topics:

        trend_score = calculate_trend_score(
            topic_data["meeting_count"],
            topic_data["total_duration_hours"]
        )

        trend_level = determine_trend_level(
            trend_score
        )

        results.append({
            "topic": topic_data["topic"],
            "meeting_count": topic_data["meeting_count"],
            "total_duration_hours": topic_data["total_duration_hours"],
            "average_duration_hours": topic_data["average_duration_hours"],
            "trend_score": trend_score,
            "trend_level": trend_level,
            "insight": build_insight(topic_data)
        })

    results.sort(
        key=lambda x: x["trend_score"],
        reverse=True
    )

    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(
        f"Saved trend analysis to {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()