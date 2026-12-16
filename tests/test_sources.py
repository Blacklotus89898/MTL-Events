import pytest

from mtl.sources import Collector, norm, safe_https


def test_safe_https():
    assert safe_https(" https://a.example/x?y=1 ") == "https://a.example/x?y=1"
    for bad in ["http://a.example", "javascript:alert(1)", "https://u:p@a.example", "https://a b", "https://", None, 3]:
        assert safe_https(bad) is None


def test_norm_ignores_emoji_accents_case():
    assert norm("🎊 JS-MONTRÉAL 🎊") == norm("js montreal")


def test_failed_source_keeps_last_good_items():
    broken = {"on": False}

    def a():
        if broken["on"]:
            raise OSError("down")
        return [{"id": 1}]

    c = Collector({"a": a, "b": lambda: [{"id": 2}]})
    assert c.collect()[0] == [{"id": 1}, {"id": 2}]
    broken["on"] = True
    items, status = c.collect()
    assert items == [{"id": 1}, {"id": 2}]
    assert status == [{"name": "a", "ok": False, "count": 1}, {"name": "b", "ok": True, "count": 1}]


def test_all_sources_failing_raises():
    def bad():
        raise OSError
    with pytest.raises(RuntimeError):
        Collector({"a": bad}).collect()
