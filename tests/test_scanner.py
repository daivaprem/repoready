from scanner import scan


def problems(folder):
    return [f"{file} {problem}" for _, file, problem in scan(folder)]


def test_finds_secret_without_showing_it(tmp_path):
    value = "AKIA" + "A" * 16
    (tmp_path / "config.py").write_text(f"key = '{value}'")
    results = problems(tmp_path)
    assert any("config.py:1 Possible AWS" in r for r in results)
    assert not any(value in r for r in results)


def test_env_file_is_flagged(tmp_path):
    (tmp_path / ".env").write_text("A=1")
    assert any(".env Risky" in r for r in problems(tmp_path))


def test_ignored_file_is_skipped(tmp_path):
    (tmp_path / ".env").write_text("A=1")
    (tmp_path / ".gitignore").write_text(".env")
    assert not any("Risky" in r for r in problems(tmp_path))


def test_empty_file(tmp_path):
    (tmp_path / "main.py").write_text("")
    assert "main.py Empty file" in problems(tmp_path)


def test_good_project_has_no_problems(tmp_path):
    (tmp_path / ".gitignore").write_text(".env")
    (tmp_path / "README.md").write_text("# Demo\n## How to run\n" + "word " * 50)
    assert scan(tmp_path) == []