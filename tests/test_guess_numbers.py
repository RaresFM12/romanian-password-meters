from ropw import guess_numbers as gn


def test_parse_found_keeps_first(tmp_path):
    p = tmp_path / "x.found"
    p.write_text("5:abc\n9:xyz\n7:abc\n", encoding="utf-8")
    found = gn.parse_found(p)
    assert found["abc"] == 5
    assert found["xyz"] == 9


def test_assemble_marks_censored(tmp_path, monkeypatch):
    targets = tmp_path / "targets.txt"
    targets.write_text("abc\nxyz\nqqq\n", encoding="utf-8")
    monkeypatch.setattr(gn, "TARGETS", targets)
    found = tmp_path / "a.found"
    found.write_text("3:abc\n50:xyz\n", encoding="utf-8")
    out = tmp_path / "gn.csv"
    n = gn.assemble([{"attacker": "A-RO", "run": "full", "budget": 1000, "found": str(found)}],
                    out_path=out)
    import csv
    rows = {r["password"]: r for r in csv.DictReader(open(out))}
    assert n == 3
    assert rows["abc"]["guess_number"] == "3" and rows["abc"]["censored"] == "False"
    assert rows["qqq"]["guess_number"] == "" and rows["qqq"]["censored"] == "True"


def write_run(folder, name, statuses, count):
    (folder / (name + ".status")).write_text(statuses)
    (folder / (name + ".count")).write_text(str(count) + "\n")


def test_check_run_accepts_a_stream_that_ended(tmp_path, monkeypatch):
    monkeypatch.setattr(gn, "FOUND", tmp_path)
    # prince was cut by its own cap (141), onerule finished: the attacker had no more guesses
    write_run(tmp_path, "A-RO-NOVAR.full", "best66 0\nprince 141\nonerule 0\n", 800)
    gn.check_run("A-RO-NOVAR", "full", 1000)


def test_check_run_refuses_a_short_stream_that_was_cut(tmp_path, monkeypatch):
    import pytest
    monkeypatch.setattr(gn, "FOUND", tmp_path)
    write_run(tmp_path, "A-EN.full", "best66 0\nonerule 141\n", 800)
    with pytest.raises(ValueError):
        gn.check_run("A-EN", "full", 1000)
    write_run(tmp_path, "A-EN.full", "best66 0\nonerule 1\n", 1000)
    with pytest.raises(ValueError):
        gn.check_run("A-EN", "full", 1000)
