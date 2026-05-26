import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime

BASE_DIR = Path("data/dataset")
OUTPUT_FILE = Path("scripts/pipeline-1/topic_meeting_map.json")


def load_json(path: Path) -> dict:
    with open(path, "r") as f:
        return json.load(f)


def normalize_topic(topic: str) -> str:
    return topic.strip().lower()


def parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )



def calculate_duration_hours(
    start_time: str,
    end_time: str
) -> float:

    start = parse_datetime(start_time)
    end = parse_datetime(end_time)

    return round(
        (end - start).total_seconds() / 3600,
        2
    )


def main():

    topic_map = defaultdict(list)

    for folder in BASE_DIR.iterdir():

        if not folder.is_dir():
            continue

        meeting_info_path = folder / "meeting-info.json"
        summary_path = folder / "summary.json"

        if (
            not meeting_info_path.exists()
            or not summary_path.exists()
        ):
            continue

        meeting_info = load_json(meeting_info_path)
        summary = load_json(summary_path)

        meeting_id = (
            meeting_info.get("meetingId")
            or summary.get("meetingId")
        )

        start_time = meeting_info.get("startTime")
        end_time = meeting_info.get("endTime")

        if (
            not meeting_id
            or not start_time
            or not end_time
        ):
            continue

        duration_hours = calculate_duration_hours(
            start_time,
            end_time
        )

        topics = summary.get("topics", [])

        for topic in topics:

            normalized_topic = normalize_topic(topic)

            topic_map[normalized_topic].append({
                "meeting_id": meeting_id,
                "duration_hours": duration_hours,
                "title": meeting_info.get("title")
            })

    results = []

    for topic, meetings in topic_map.items():

        total_duration = round(
            sum(
                m["duration_hours"]
                for m in meetings
            ),
            2
        )

        results.append({
            "topic": topic,
            "meeting_count": len(meetings),
            "total_duration_hours": total_duration,
            "average_duration_hours": round(
                total_duration / len(meetings),
                2
            ),
            "meetings": meetings
        })

    results.sort(
        key=lambda x: x["meeting_count"],
        reverse=True
    )

    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(
        f"Saved {len(results)} topics to {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()