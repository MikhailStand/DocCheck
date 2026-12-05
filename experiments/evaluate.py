"""Fit the threshold on calibration pages and measure CLI decisions on held-out images."""

import argparse
import csv
import subprocess
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent
VERDICTS = {"лучше переснять": "blurred", "снимок достаточно резкий": "sharp"}


def read_samples(manifest):
    with manifest.open(encoding="utf-8", newline="") as file:
        return [
            {**row, "path": manifest.parent / row["file"]}
            for row in csv.DictReader(file)
        ]


def run_doccheck(executable, path, threshold):
    stdout = subprocess.run(
        [str(executable), str(path), "--threshold", repr(threshold)],
        check=True, stdout=subprocess.PIPE, encoding="utf-8",
    ).stdout
    fields = dict(line.split(": ", 1) for line in stdout.splitlines())
    return float(fields["Оценка резкости"]), VERDICTS[fields["Результат"]]


def fit_threshold(calibration):
    scores = sorted({item["score"] for item in calibration})
    candidates = [0.0]
    candidates.extend((left + right) / 2 for left, right in zip(scores, scores[1:]))
    candidates.append(scores[-1] + 1.0)

    def errors(threshold):
        missed = sum(item["expected"] == "blurred" and item["score"] >= threshold
                     for item in calibration)
        retakes = sum(item["expected"] == "sharp" and item["score"] < threshold
                      for item in calibration)
        return missed + retakes, missed, threshold

    return min(candidates, key=errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("doccheck", type=Path)
    parser.add_argument("--labels", type=Path, default=ROOT / "samples" / "labels.csv")
    parser.add_argument("--camera-labels", type=Path)
    parser.add_argument("--output", type=Path, help="Defaults to results.csv next to the executable")
    args = parser.parse_args()
    executable = args.doccheck.resolve(strict=True)
    output = args.output or executable.with_name("results.csv")

    samples = read_samples(args.labels)
    if args.camera_labels:
        samples += read_samples(args.camera_labels)
    pages = {}
    classes = {}
    for item in samples:
        page, split, label = item["page"], item["split"], item["expected"]
        if label not in ("sharp", "blurred") or split not in ("calibration", "test", "camera"):
            parser.error(f"Метка или группа не распознана: {item['file']}")
        if pages.setdefault(page, split) != split:
            parser.error(f"Страница {page} входит в несколько групп.")
        classes.setdefault(split, set()).add(label)
    for split in ("calibration", "test"):
        if classes.get(split) != {"sharp", "blurred"}:
            parser.error(f"В группе {split} нужны резкие и размытые примеры.")

    calibration = [item for item in samples if item["split"] == "calibration"]
    for item in calibration:
        item["score"], _ = run_doccheck(executable, item["path"], 0.0)
    threshold = fit_threshold(calibration)

    fields = ["file", "page", "split", "expected", "variant", "score", "threshold", "predicted"]
    decisions = Counter()
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for item in samples:
            score, predicted = run_doccheck(executable, item["path"], threshold)
            writer.writerow({**item, "score": score, "threshold": threshold, "predicted": predicted})
            decisions[item["split"], item["expected"], predicted] += 1

    print(f"Порог: {threshold:.10g}")
    for split in ("calibration", "test", "camera"):
        if split in classes:
            correct_sharp = decisions[split, "sharp", "sharp"]
            correct_blurred = decisions[split, "blurred", "blurred"]
            missed = decisions[split, "blurred", "sharp"]
            retakes = decisions[split, "sharp", "blurred"]
            total = correct_sharp + correct_blurred + missed + retakes
            print(f"{split}: верно {correct_sharp + correct_blurred}/{total}, "
                  f"пропусков размытия {missed}, лишних пересъёмок {retakes}")
    print(f"CSV: {output}")


if __name__ == "__main__":
    main()
