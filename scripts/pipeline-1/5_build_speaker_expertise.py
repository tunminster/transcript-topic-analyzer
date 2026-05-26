import json
from pathlib import Path
from collections import defaultdict

INPUT_FILE = Path("scripts/pipeline-1/topic_speaker_map.json")
OUTPUT_FILE = Path("scripts/pipeline-1/speaker_expertise.json")


def load_json(path: Path):
    with open(path, "r") as f:
        return json.load(f)


def calculate_expertise_score(meeting_count: int, total_speaking_hours: float) -> float:
    return round((meeting_count * 10) + (total_speaking_hours * 20), 2)


def categorize_expertise(score: float) -> str:
    if score >= 80:
        return "High"
    if score >= 50:
        return "Strong"
    if score >= 20:
        return "Moderate"
    return "Emerging"


def main():
    topic_speaker_data = load_json(INPUT_FILE)

    speaker_map = defaultdict(list)

    for topic_item in topic_speaker_data:
        topic = topic_item["topic"]

        for speaker in topic_item.get("speakers", []):
            speaker_name = speaker["speaker_name"]
            meeting_count = speaker["meeting_count"]
            total_speaking_hours = speaker["total_speaking_hours"]

            expertise_score = calculate_expertise_score(
                meeting_count,
                total_speaking_hours
            )

            speaker_map[speaker_name].append({
                "topic": topic,
                "meeting_count": meeting_count,
                "total_speaking_hours": total_speaking_hours,
                "expertise_score": expertise_score,
                "expertise_level": categorize_expertise(expertise_score),
            })

    results = []

    for speaker_name, expertise_items in speaker_map.items():
        expertise_items.sort(
            key=lambda x: x["expertise_score"],
            reverse=True
        )

        results.append({
            "speaker_name": speaker_name,
            "top_expertise": expertise_items[:5],
            "all_expertise": expertise_items,
        })

    results.sort(
        key=lambda x: max(
            item["expertise_score"]
            for item in x["all_expertise"]
        ),
        reverse=True
    )

    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(f"Saved speaker expertise to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()