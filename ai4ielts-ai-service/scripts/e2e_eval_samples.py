import json
import sys
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

import httpx


@dataclass(frozen=True)
class Sample:
    id: str
    expected_band_range: Tuple[float, float]
    topic: str
    essay: str


def load_samples(path: str) -> List[Sample]:
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    samples: List[Sample] = []
    for item in raw:
        lo, hi = item["expected_band_range"]
        samples.append(
            Sample(
                id=item["id"],
                expected_band_range=(float(lo), float(hi)),
                topic=item["topic"],
                essay=item["essay"],
            )
        )
    return samples


def score_one(client: httpx.Client, base_url: str, sample: Sample) -> Dict[str, Any]:
    payload = {"essay_text": sample.essay, "topic_text": sample.topic, "topic_id": 1}
    r = client.post(f"{base_url}/api/v1/score", json=payload, timeout=60)
    r.raise_for_status()
    return r.json()


def in_range(x: float, lo: float, hi: float) -> bool:
    return lo <= x <= hi


def main() -> int:
    # Use IPv4 loopback to avoid IPv6 localhost issues inside containers.
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8001"
    samples_path = (
        sys.argv[2]
        if len(sys.argv) > 2
        else "data/samples/ielts_task2_samples.json"
    )

    samples = load_samples(samples_path)

    print(f"Base URL: {base_url}")
    print(f"Samples: {len(samples)} ({samples_path})")
    print("-" * 72)

    failures = 0

    with httpx.Client() as client:
        for s in samples:
            res = score_one(client, base_url, s)
            overall = float(res["overall_band"])
            lo, hi = s.expected_band_range
            ok = in_range(overall, lo, hi)
            status = "OK " if ok else "BAD"
            if not ok:
                failures += 1

            scores = res.get("scores", {})
            tr = scores.get("task_response")
            cc = scores.get("coherence_cohesion")
            lr = scores.get("lexical_resource")
            gra = scores.get("grammatical_range_accuracy")

            print(
                f"[{status}] {s.id:18} expected {lo:.1f}-{hi:.1f}  got {overall:.1f}  "
                f"(TR {tr}, CC {cc}, LR {lr}, GRA {gra})"
            )

    print("-" * 72)
    print(f"Failures: {failures}/{len(samples)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

