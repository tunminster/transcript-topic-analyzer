import json
from pathlib import Path
from collections import defaultdict, Counter
from datetime import datetime

BASE_DIR = Path("data/dataset")
OUTPUT_FILE = Path("scripts/pipeline-1/topic_sentiment_map.json")


def load_json(path: Path):
    with open(path, "r") as f:
        return json.load(f)


def parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def calculate_duration_hours(start_time: str, end_time: str) -> float:
    start = parse_datetime(start_time)
    end = parse_datetime(end_time)
    return round((end - start).total_seconds() / 3600, 2)


def categorize_sentiment(score: float) -> str:
    if score < 2:
        return "Very Negative"
    if score < 3:
        return "Negative"
    if score < 3.5:
        return "Mixed / Neutral"
    if score < 4.5:
        return "Positive"
    return "Very Positive"


def normalize_topic(topic: str) -> str:
    return topic.strip().lower()


def main():
    topic_map = defaultdict(list)

    for folder in BASE_DIR.iterdir():
        if not folder.is_dir():
            continue

        meeting_info_path = folder / "meeting-info.json"
        summary_path = folder / "summary.json"

        if not meeting_info_path.exists() or not summary_path.exists():
            continue

        meeting_info = load_json(meeting_info_path)
        summary = load_json(summary_path)

        meeting_id = meeting_info.get("meetingId") or summary.get("meetingId")
        start_time = meeting_info.get("startTime")
        end_time = meeting_info.get("endTime")
        sentiment_score = summary.get("sentimentScore")
        topics = summary.get("topics", [])

        if not meeting_id or not start_time or not end_time or sentiment_score is None:
            continue

        duration_hours = calculate_duration_hours(start_time, end_time)
        sentiment_score = float(sentiment_score)
        sentiment_category = categorize_sentiment(sentiment_score)

        for topic in topics:
            normalized_topic = normalize_topic(topic)

            topic_map[normalized_topic].append({
                "meeting_id": meeting_id,
                "title": meeting_info.get("title"),
                "duration_hours": duration_hours,
                "sentiment_score": sentiment_score,
                "sentiment_category": sentiment_category,
                "overall_sentiment": summary.get("overallSentiment"),
            })

    results = []

    for topic, meetings in topic_map.items():
        total_duration_hours = round(
            sum(m["duration_hours"] for m in meetings),
            2
        )

        average_duration_hours = round(
            total_duration_hours / len(meetings),
            2
        )

        average_sentiment_score = round(
            sum(m["sentiment_score"] for m in meetings) / len(meetings),
            2
        )

        sentiment_breakdown = Counter(
            m["sentiment_category"] for m in meetings
        )

        results.append({
            "topic": topic,
            "meeting_count": len(meetings),
            "total_duration_hours": total_duration_hours,
            "average_duration_hours": average_duration_hours,
            "average_sentiment_score": average_sentiment_score,
            "sentiment_breakdown": dict(sentiment_breakdown),
            "meetings": meetings,
        })

    results.sort(
        key=lambda x: (
            x["meeting_count"],
            x["total_duration_hours"]
        ),
        reverse=True
    )

    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(f"Saved topic sentiment analysis to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()