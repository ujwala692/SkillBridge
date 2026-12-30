from services.gap_analyzer import analyze


def test_groups_partial_and_missing():
    gaps = analyze("Full Stack Developer", {"HTML": "Advanced", "Python": "Beginner"})
    assert [g["name"] for g in gaps["mastered"]] == ["HTML"]
    assert [g["name"] for g in gaps["partial"]] == ["Python"]
    assert "SQL" in [g["name"] for g in gaps["missing"]]
