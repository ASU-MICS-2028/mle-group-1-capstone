"""Summarize a completed copy of the W04 audit without exporting evidence rows."""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import date, datetime
from math import sqrt
from pathlib import Path

import numpy as np
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
PENDING = {"", None}
VERDICTS = {"yes", "no", "unclear"}


def verdict(value):
    result = str(value).strip().lower() if value is not None else ""
    if result and result not in VERDICTS:
        raise ValueError("Use Yes, No, or Unclear for each audit verdict.")
    return result


def day(value):
    if value in PENDING:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value).strip())


def interval(values):
    return tuple(round(float(value), 6) for value in np.quantile(values, [0.025, 0.975]))


def wilson(rate, n):
    if not n:
        return None, None
    z = 1.959963984540054
    denominator = 1 + z**2 / n
    center = (rate + z**2 / (2 * n)) / denominator
    radius = z * sqrt(rate * (1 - rate) / n + z**2 / (4 * n**2)) / denominator
    return round(max(0, center - radius), 6), round(min(1, center + radius), 6)


def add_intervals(numbers, rate, n, draws):
    low, high = interval(draws)
    score_low, score_high = wilson(rate, n)
    date_n = numbers["date_assessed"]
    date_rate = numbers["exact_start_date"] / date_n if date_n else None
    location_n = numbers["region_assessed"]
    location_rate = numbers["correct_region"] / location_n if location_n else None
    date_low, date_high = wilson(date_rate, date_n)
    location_low, location_high = wilson(location_rate, location_n)
    numbers.update(
        confirmed_share=rate, bootstrap_low=low, bootstrap_high=high,
        score_low=score_low, score_high=score_high,
        exact_date_share_of_assessed=date_rate,
        exact_date_score_low=date_low, exact_date_score_high=date_high,
        correct_region_share_of_assessed=location_rate,
        correct_region_score_low=location_low, correct_region_score_high=location_high,
    )


def collect(path, sample):
    expected = {row[7]: (row[1], date.fromisoformat(row[2])) for row in sample["rows"]}
    found = set()
    groups = defaultdict(list)
    with path.open("rb") as handle:
        workbook = load_workbook(handle, read_only=True, data_only=True)
        try:
            rows = workbook["Audit"].iter_rows(values_only=True)
            columns = {label: index for index, label in enumerate(next(rows))}
            for row in rows:
                get = lambda label: row[columns[label]]
                record = get("Groundsource ID")
                if record in PENDING:
                    continue
                region, source_day = get("Region code"), day(get("Groundsource start"))
                if record in found or expected.get(record) != (region, source_day):
                    raise ValueError("Audit IDs, dates, or regions differ from the frozen sample.")
                found.add(record)
                flood = verdict(get("Flood occurred?"))
                location = verdict(get("Region correct?"))
                evidence_day = day(get("Evidence start date"))
                if flood in {"yes", "no"} and not str(get("Evidence URL") or "").strip():
                    raise ValueError("A confirmed or contradicted flood verdict needs an evidence URL.")
                lag = (source_day - evidence_day).days if flood == "yes" and evidence_day else None
                groups[region].append((flood, location, lag))
        finally:
            workbook.close()
    if found != set(expected):
        raise ValueError("The workbook is missing one or more frozen sample records.")
    return groups


def stats(region, eligible, reports):
    counts = Counter(flood for flood, _, _ in reports)
    dates = [lag for _, _, lag in reports if lag is not None]
    regions = [loc for flood, loc, _ in reports if flood == "yes" and loc in {"yes", "no"}]
    return {
        "region": region, "eligible_records": eligible, "sampled": len(reports),
        "confirmed": counts["yes"], "contradicted": counts["no"],
        "unclear": counts["unclear"], "pending": counts[""],
        "date_assessed": len(dates), "exact_start_date": dates.count(0),
        "median_signed_lag_days": float(np.median(dates)) if dates else None,
        "region_assessed": len(regions), "correct_region": regions.count("yes"),
    }


def spot_check(path, audited_workbook, sample):
    sorted_sample = sorted(sample["rows"], key=lambda row: hashlib.sha256(
        f"553:human-spot-check:{row[7]}".encode()
    ).hexdigest())
    expected = {row[0]: tuple(row[1:4]) for row in sorted_sample[:20]}
    workbook = load_workbook(audited_workbook, read_only=True, data_only=True)
    try:
        verdicts = {
            row[0]: verdict(row[4])
            for row in workbook["Audit"].iter_rows(min_row=2, values_only=True)
            if row[0] is not None
        }
    finally:
        workbook.close()
    review = load_workbook(path, read_only=True, data_only=True)
    try:
        checked = {}
        for number, region, start, end, _, _, judgment, url, _ in review["Review"].iter_rows(
            min_row=2, max_col=9, values_only=True
        ):
            if number is None:
                continue
            if number in checked or expected.get(number) != (region, str(start), str(end)):
                raise ValueError("Human review does not match the frozen blind sample.")
            outcome = verdict(judgment)
            if not outcome or (outcome != "unclear" and not str(url or "").strip()):
                raise ValueError("Each human review needs a verdict and evidence for Yes or No.")
            checked[number] = outcome
    finally:
        review.close()
    if checked.keys() != expected.keys() or any(not verdicts[number] for number in expected):
        raise ValueError("The 20 blind reviews and corresponding Codex verdicts must be complete.")
    pairs = Counter((verdicts[number], value) for number, value in checked.items())
    agreed = sum(count for (codex, human), count in pairs.items() if codex == human)
    print(json.dumps({
        "independent_human_reviews": len(checked), "exact_agreements": agreed,
        "agreement": agreed / len(checked), "wilson_95": wilson(agreed / len(checked), len(checked)),
        "verdict_pairs": [[codex, human, n] for (codex, human), n in sorted(pairs.items())],
    }))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--sample", type=Path, default=ROOT / "data/w04/sample.json")
    parser.add_argument("--output", type=Path, help="Aggregate CSV destination.")
    parser.add_argument("--human-review", type=Path, help="Completed independent 20-record workbook.")
    args = parser.parse_args()
    sample = json.loads(args.sample.read_text(encoding="utf-8"))
    groups = collect(args.workbook, sample)
    total = sum(frame for _, frame, _ in sample["counts"])
    overall = stats("All", total, [row for rows in groups.values() for row in rows])
    complete = overall["pending"] == 0

    rng = np.random.default_rng(553)
    overall_rate = 0.0
    inverse_effective_n = 0.0
    overall_draws = np.zeros(10_000)
    output = []
    for region, frame, n in sample["counts"]:
        records = groups[region]
        numbers = stats(region, frame, records)
        if not complete:
            output.append(numbers)
            continue
        confirmed = numbers["confirmed"] / n
        draws = rng.binomial(n, confirmed, size=10_000) / n
        add_intervals(numbers, confirmed, n, draws)
        output.append(numbers)
        weight = frame / total
        overall_rate += weight * confirmed
        overall_draws += weight * draws
        inverse_effective_n += weight**2 / n
    if complete:
        add_intervals(overall, overall_rate, 1 / inverse_effective_n, overall_draws)
    filename = "w04_hand_check_summary.csv" if complete else "w04_hand_check_progress.csv"
    if not complete and args.output and args.output.name == "w04_hand_check_summary.csv":
        raise ValueError("The audit must be complete to overwrite the final aggregate summary.")
    result = args.output or ROOT / "learnings/tables" / filename
    with result.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(overall))
        writer.writeheader()
        writer.writerows([overall, *output])
    if complete:
        print(f"Saved {len(output)} regional summaries and one weighted overall estimate.")
    else:
        print(f'{overall["sampled"] - overall["pending"]} of {overall["sampled"]} verdicts filled. '
              f"Saved preliminary counts by region in {filename}.")
    if args.human_review:
        spot_check(args.human_review, args.workbook, sample)


if __name__ == "__main__":
    main()
