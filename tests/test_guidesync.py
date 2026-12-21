import os, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import guidesync as g  # noqa: E402


def make(root, name, files):
    d = root / name
    (d / "docs").mkdir(parents=True, exist_ok=True)
    for rel, text in files.items():
        (d / rel).write_text(text, encoding="utf-8")
        time.sleep(0.01)
    return d


def run(root, *extra):
    assert g.main([str(root), *extra]) == 0


def test_generates_both_files_with_sections_and_descriptions():
    root = Path(tempfile.mkdtemp())
    d = make(root, "01_app", {"README.md": "# My App\nhello", "SPEC_v1.md": "# Spec one",
                              "SPEC_v2.md": "# Spec two", "docs/HANDOVER_2026.md": "# Handover",
                              "notes.md.bak": "x", "RUNBOOK.md": "# How to deploy"})
    run(root)
    for name in ("CLAUDE.md", "AGENTS.md"):
        t = (d / name).read_text(encoding="utf-8")
        assert g.AUTO in t and g.MANUAL in t
        assert "`README.md` — My App" in t and "`RUNBOOK.md` — How to deploy" in t
        assert "`docs/HANDOVER_2026.md`" in t and ".bak" not in t
        assert t.index("SPEC_v2.md") < t.index("SPEC_v1.md"), "newest spec first"


def test_manual_section_kept_and_handwritten_untouched():
    root = Path(tempfile.mkdtemp())
    d = make(root, "a", {"README.md": "# A"})
    (d / "AGENTS.md").write_text("my own rules", encoding="utf-8")
    run(root)
    assert (d / "AGENTS.md").read_text(encoding="utf-8") == "my own rules"
    c = d / "CLAUDE.md"
    c.write_text(c.read_text(encoding="utf-8") + "Never touch prod.\n", encoding="utf-8")
    (d / "SPEC.md").write_text("# New spec", encoding="utf-8")
    run(root)
    t = c.read_text(encoding="utf-8")
    assert "SPEC.md" in t and t.rstrip().endswith("Never touch prod.")


def test_idempotent_no_rewrite():
    root = Path(tempfile.mkdtemp())
    d = make(root, "a", {"README.md": "# A"})
    run(root)
    m = (d / "CLAUDE.md").stat().st_mtime_ns
    time.sleep(0.05)
    run(root)
    assert (d / "CLAUDE.md").stat().st_mtime_ns == m


def test_dry_writes_nothing_and_empty_hint():
    root = Path(tempfile.mkdtemp())
    d = make(root, "empty", {})
    run(root, "--dry")
    assert not (d / "CLAUDE.md").exists()
    run(root)
    assert "No docs yet" in (d / "CLAUDE.md").read_text(encoding="utf-8")


def test_config_pattern_and_regex_extra(tmp=None):
    root = Path(tempfile.mkdtemp())
    make(root, "31_cards", {"README.md": "# Cards"})
    make(root, "misc", {"README.md": "# skip me"})
    cfg = root / "c.json"
    cfg.write_text('{"project_pattern": "^\\\\d{2}_", "outputs": ["AGENTS.md"],'
                   ' "extra": {"3\\\\d_.*": ["shared skill X"]}, "footer": ["be nice"]}', encoding="utf-8")
    run(root, "--config", str(cfg))
    t = (root / "31_cards" / "AGENTS.md").read_text(encoding="utf-8")
    assert "shared skill X" in t and "be nice" in t
    assert not (root / "misc" / "AGENTS.md").exists() and not (root / "31_cards" / "CLAUDE.md").exists()


def test_old_name_left_as_link_is_not_a_second_project():
    root = Path(tempfile.mkdtemp())
    real = make(root, "07_new_name", {"README.md": "# Renamed"})
    link = root / "06_old_name"
    try:
        os.symlink(real, link, target_is_directory=True)
    except (OSError, NotImplementedError):          # Windows without the symlink privilege: use a junction
        import subprocess
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(real)], capture_output=True)
        if r.returncode != 0:
            print("  (skip: cannot create a link here)")
            return
    cfg = g.load_config(None)
    names = [d.name for d in g.projects(root, cfg)]
    assert names == ["07_new_name"], names
    assert g.is_link(link) and not g.is_link(real)


if __name__ == "__main__":
    n = 0
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v(); n += 1; print("OK", k)
    print("%d passed" % n)
