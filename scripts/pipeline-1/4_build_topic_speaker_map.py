import json
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path("data/dataset")
OUTPUT_FILE = Path("scripts/pipeline-1/topic_speaker_map.json")


def load_json(path: Path):
    with open(path, "r") as f:
        return json.load(f)


def normalize_topic(topic: str) -> str:
    return topic.strip().lower()


def calculate_speaking_hours(speaker_segments: list[dict]) -> dict[str, float]:
    speaker_seconds = defaultdict(float)

    for segment in speaker_segments:
        speaker = segment.get("speakerName")
        start = segment.get("timestamp")
        end = segment.get("endTimeTs")

        if not speaker or start is None or end is None:
            continue

        duration_seconds = float(end) - float(start)

        if duration_seconds > 0:
            speaker_seconds[speaker] += duration_seconds

    return {
        speaker: round(seconds / 3600, 4)
        for speaker, seconds in speaker_seconds.items()
    }


def main():
    topic_speaker_map = defaultdict(lambda: defaultdict(list))

    for folder in BASE_DIR.iterdir():
        if not folder.is_dir():
            continue

        summary_path = folder / "summary.json"
        meeting_info_path = folder / "meeting-info.json"
        speakers_path = folder / "speakers.json"

        if not summary_path.exists() or not speakers_path.exists():
            continue

        summary = load_json(summary_path)
        speakers = load_json(speakers_path)

        meeting_info = {}
        if meeting_info_path.exists():
            meeting_info = load_json(meeting_info_path)

        meeting_id = (
            meeting_info.get("meetingId")
            or summary.get("meetingId")
            or folder.name
        )

        topics = summary.get("topics", [])
        speaker_hours = calculate_speaking_hours(speakers)

        for topic in topics:
            normalized_topic = normalize_topic(topic)

            for speaker_name, speaking_hours in speaker_hours.items():
                topic_speaker_map[normalized_topic][speaker_name].append({
                    "meeting_id": meeting_id,
                    "title": meeting_info.get("title"),
                    "speaking_hours": speaking_hours,
                })

    results = []

    for topic, speakers_data in topic_speaker_map.items():
        speaker_results = []

        for speaker_name, meetings in speakers_data.items():
            total_speaking_hours = round(
                sum(m["speaking_hours"] for m in meetings),
                4
            )

            unique_meeting_ids = {
                m["meeting_id"]
                for m in meetings
            }

            speaker_results.append({
                "speaker_name": speaker_name,
                "meeting_count": len(unique_meeting_ids),
                "total_speaking_hours": total_speaking_hours,
                "meetings": meetings,
            })

        speaker_results.sort(
            key=lambda x: x["total_speaking_hours"],
            reverse=True
        )

        results.append({
            "topic": topic,
            "speaker_count": len(speaker_results),
            "total_speaking_hours": round(
                sum(s["total_speaking_hours"] for s in speaker_results),
                4
            ),
            "speakers": speaker_results,
        })

    results.sort(
        key=lambda x: x["total_speaking_hours"],
        reverse=True
    )

    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(f"Saved topic-speaker map to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()