"""The committed corpus reproduces from the model, and replays from the rules alone."""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent


def _run(*args):
    return subprocess.run([sys.executable, *args], cwd=HERE, capture_output=True, text=True)


def test_committed_corpus_matches_regeneration():
    r = _run("export_vectors.py", "--check")
    assert r.returncode == 0, r.stdout + r.stderr


def test_corpus_replays_from_first_principles_without_the_model():
    r = _run("verify_vectors.py", "--no-model")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "0 failures" in r.stdout


def test_corpus_replays_through_the_model():
    r = _run("verify_vectors.py")
    assert r.returncode == 0, r.stdout + r.stderr


def test_manifest_covers_every_json_file():
    names = {ln.split("  ", 1)[1] for ln in (HERE / "MANIFEST.sha256").read_text().splitlines()}
    assert names == {p.name for p in HERE.glob("*.json")}


def test_oracle_value_sums_wrap_as_int64():
    """The from-spec oracle sums values as v0.1 does (int64, main.h:492, main.cpp:844-853), so the
    Aug 2010 overflow transaction (block 74638: two outputs of 92,233,720,368.54275808) wraps to a
    small negative total rather than an unbounded one. Checked here, not as a corpus vector, so the
    pinned corpus and its replay record against the release client are unchanged."""
    sys.path.insert(0, str(HERE))
    import verify_vectors as vv
    each = 0x7FFFFFFFFFF85EE0   # 9223372036854275808 (corrected 29 Oct 2026 from a float rendering)
    assert vv.value_out({"vout": [{"value": each}, {"value": each}]}) == -1000000
    assert vv.i64(2**63) == -(2**63) and vv.i64(2**63 - 1) == 2**63 - 1


def _window_chain(times, nbits, pow_limit=0x1d00ffff):
    """A Chain2009 index holding only a 2016-block window: heights 0..2015 with the given times and nBits."""
    sys.path.insert(0, str(HERE))
    import verify_vectors as vv
    c = vv.Chain2009(pow_limit, b"\x00" * 32)
    prev = None
    for h, t in enumerate(times):
        key = h.to_bytes(32, "little")
        c.index[key] = {"height": h, "prev": prev, "time": t, "bits": nbits, "main": True}
        prev = key
    return c, prev


def test_chain_retarget_matches_every_retarget_vector():
    """The chain validator's retarget (used by replay.py past height 2015) agrees with retarget.json."""
    import json
    d = json.loads((HERE / "retarget.json").read_text(encoding="utf-8"))
    for v in d["vectors"]:
        w = v["window"]
        times = [w["t0"] + i * w["spacing"] for i in range(w["count"])]
        if w["last_override"] is not None:
            times[-1] = w["last_override"]
        times = times[-2016:]
        c, last = _window_chain(times, int(v["old_nbits"], 16), int(d["constants"]["bnProofOfWorkLimit_nbits"], 16))
        assert f"0x{c.next_work_required(last):08x}" == v["new_nbits"], v["label"]


def test_chain_keeps_nbits_off_the_boundary():
    c, last = _window_chain([1_000_000 + 600 * i for i in range(2015)], 0x1c0ffff0)
    assert c.next_work_required(last) == 0x1c0ffff0                   # the next block, height 2015, is not on a boundary
