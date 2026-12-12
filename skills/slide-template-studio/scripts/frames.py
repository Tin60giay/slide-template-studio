"""Sample a local recording into timestamped contact sheets and a change log."""
import argparse
import csv
import math
from pathlib import Path

import cv2
import numpy as np


def sample(source, folder, start=0, end=None, rate=4, limit=240):
    if not source.is_file() or not 0 < rate <= 120 or not 0 <= start < (end if end is not None else math.inf) or limit < 1:
        raise ValueError("Check local file, time range, sampling rate and frame limit")
    cap = cv2.VideoCapture(str(source.resolve()))
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not cap.isOpened() or not math.isfinite(fps) or fps <= 0:
            raise ValueError("Cannot read this recording or its frame rate")
        folder.mkdir(parents=True, exist_ok=False)
        index = int(start * fps)
        if index and not cap.set(cv2.CAP_PROP_POS_FRAMES, index):
            raise ValueError("Cannot seek to requested start")
        previous, sheet, count = None, None, 0
        with (folder / "frames.csv").open("w", newline="", encoding="utf-8") as f:
            rows = csv.writer(f)
            rows.writerow(["sheet", "cell", "frame", "seconds_est", "mean_abs_change"])
            while count < limit and (end is None or index / fps < end):
                if index + 1e-6 < (start + count / min(rate, fps)) * fps:
                    if not cap.grab():
                        break
                    index += 1
                    continue
                ok, frame = cap.read()
                if not ok:
                    break
                h, w = frame.shape[:2]
                scale = min(400 / w, 225 / h)
                thumb = cv2.resize(frame, (max(1, round(w * scale)), max(1, round(h * scale))),
                                   interpolation=cv2.INTER_AREA)
                cell = np.zeros((255, 400, 3), np.uint8)
                y, x = (225 - thumb.shape[0]) // 2, (400 - thumb.shape[1]) // 2
                cell[y:y+thumb.shape[0], x:x+thumb.shape[1]] = thumb
                curr = cell[:225]
                delta = "" if previous is None else round(float(cv2.absdiff(curr, previous).mean()), 4)
                previous = curr
                cv2.putText(cell, f"{index/fps:.3f} s", (8, 247), cv2.FONT_HERSHEY_SIMPLEX,
                            .6, (255, 255, 255), 1, cv2.LINE_AA)
                if count % 12 == 0:
                    sheet = np.zeros((1020, 1200, 3), np.uint8)
                row, col = divmod(count % 12, 3)
                sheet[row*255:(row+1)*255, col*400:(col+1)*400] = cell
                page = folder / f"sheet-{1 + count//12:03d}.png"
                rows.writerow([page.name, count % 12 + 1, index, round(index / fps, 4), delta])
                count += 1
                index += 1
                if count % 12 == 0:
                    cv2.imencode(".png", sheet)[1].tofile(str(page))
        if not count:
            raise ValueError("No frames decoded in this interval")
        if count % 12:
            cv2.imencode(".png", sheet)[1].tofile(str(page))
        print(f"{count} samples, last frame near {(index-1)/fps:.3f}s",
              "(limit reached)" if count == limit else "")
    finally:
        cap.release()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--end", type=float)
    p.add_argument("--rate", type=float, default=4)
    p.add_argument("--limit", type=int, default=240)
    sample(**vars(p.parse_args()))
