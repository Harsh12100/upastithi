"""Upastithi - evaluation harness (ProjectIQ har analysis pe isko KHUD chalata hai)."""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).parent


def _reexec_if_needed():
    """resemblyzer ka env dhoondo (repo .venv > PROJECTIQ_EVAL_PYTHON > Desktop venv313)."""
    try:
        import resemblyzer  # noqa: F401
        return
    except Exception:
        pass
    if os.environ.get("_PQ_EVAL_REEXEC") == "1":
        print("evaluate.py: resemblyzer nahi mila — venv activate karke chalao.")
        sys.exit(2)
    cands = [
        REPO / ".venv" / "bin" / "python",
        Path(os.environ["PROJECTIQ_EVAL_PYTHON"]) if os.environ.get("PROJECTIQ_EVAL_PYTHON") else None,
        Path.home() / "Desktop" / "Upasthiti" / ".venv313" / "bin" / "python",
    ]
    for c in cands:
        if c and c.exists():
            os.environ["_PQ_EVAL_REEXEC"] = "1"
            os.execv(str(c), [str(c), str(Path(__file__).resolve())])
    print("evaluate.py: koi python with resemblyzer nahi mila.")
    sys.exit(2)


_reexec_if_needed()
sys.path.insert(0, str(REPO))

from src.pipelines.voice_pipeline import get_voice_embedding, identify_speaker
from src.database.db import get_all_students

MEDIA = {".wav", ".m4a", ".mp3"}


def _as_wav_bytes(path: Path) -> bytes:
    if path.suffix.lower() == ".wav":
        return path.read_bytes()
    out = Path(tempfile.mkstemp(suffix=".wav")[1])
    for cmd in (
        ["afconvert", "-f", "WAVE", "-d", "LEI16", str(path), str(out)],
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), str(out)],
    ):
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=60)
            if r.returncode == 0 and out.exists():
                data = out.read_bytes()
                out.unlink(missing_ok=True)
                return data
        except FileNotFoundError:
            continue
    return path.read_bytes()


def collect():
    genuine, strangers = [], []
    gd = REPO / "test_data" / "genuine"
    if gd.is_dir():
        for person in sorted(gd.iterdir()):
            if person.is_dir():
                for f in sorted(person.iterdir()):
                    if f.suffix.lower() in MEDIA:
                        genuine.append((person.name, f))
    sd = REPO / "test_data" / "strangers"
    if sd.is_dir():
        for f in sorted(sd.iterdir()):
            if f.suffix.lower() in MEDIA:
                strangers.append(f)
    return genuine, strangers


def main():
    genuine, strangers = collect()
    if not genuine:
        print("evaluate.py: test_data/genuine/<person>/ folders nahi mile.")
        return

    students = get_all_students() or []
    candidates, sid2name = {}, {}
    for s in students:
        emb = s.get("voice_embedding")
        if emb:
            if isinstance(emb, str):
                emb = json.loads(emb)
            candidates[s["id"]] = emb
            sid2name[s["id"]] = (s.get("name") or "").strip().lower()
    for sid, nm in sid2name.items():
        print(f"enrolled candidate: {nm} (id {sid[:8]})")
    if not candidates:
        print("evaluate.py: DB mein voice_embedding wale students nahi mile.")
        return

    correct = rejects = 0
    total_t = 0.0
    n = 0
    for expected_name, f in genuine:
        t0 = time.perf_counter()
        emb = get_voice_embedding(_as_wav_bytes(f))
        if emb is None:
            total_t += time.perf_counter() - t0
            rejects += 1
            n += 1
            print(f"  [{f.name}] embedding FAIL -> counted as reject")
            continue
        sid, score = identify_speaker(emb, candidates)
        total_t += time.perf_counter() - t0
        n += 1
        pred_name = sid2name.get(sid) if sid else None
        ok = pred_name == expected_name.strip().lower()
        if ok:
            correct += 1
        else:
            rejects += 1
        print(f"  [{f.name}] similarity {score:.3f} (cutoff 0.65) -> "
              f"{'accept ' + str(pred_name) if sid else 'reject'} | expected {expected_name} | {'OK' if ok else 'MISS'}")

    print(f"accuracy: {correct / max(len(genuine), 1):.4f}")
    print(f"frr: {rejects / max(len(genuine), 1):.4f}")
    print(f"latency: {total_t / max(n, 1):.4f}")

    if strangers:
        fa = sum(1 for f in strangers
                 if identify_speaker(get_voice_embedding(_as_wav_bytes(f)), candidates)[0] is not None)
        print(f"far: {fa / len(strangers):.4f}")


if __name__ == "__main__":
    main()
