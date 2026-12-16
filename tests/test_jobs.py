import pytest

from mtl.jobs import ashby_items, classify, default_view, greenhouse_items, merge, regions, simplify_items


@pytest.mark.parametrize("title,want", [
    ("Software Engineer II", ("software", "entry-mid")),
    ("Member of Technical Staff, Search", ("software", "entry-mid")),
    ("Senior Member of Technical Staff", ("software", "senior")),
    ("Staff Software Engineer", ("software", "senior")),
    ("Java Developer – Intermediate & Senior - Junior", ("software", "entry-mid")),
    ("Développeur logiciel", ("software", "entry-mid")),
    ("Site Reliability Engineer", ("infra", "entry-mid")),
    ("Cloud Platform Engineer", ("infra", "entry-mid")),
    ("Machine Learning Engineer", ("data", "entry-mid")),
    ("Data Science New Grad", ("data", "entry-mid")),
    ("Software Engineer Intern", ("software", "intern")),
    ("Internal Tools Software Engineer", ("software", "entry-mid")),
    ("Cloud Account Executive", ("other", "entry-mid")),
    ("Sales Engineer, AI Platform", ("other", "entry-mid")),
    ("Data Annotation Specialist", ("other", "entry-mid")),
    ("Electrical Design Engineer", ("other", "entry-mid")),
])
def test_classify(title, want):
    assert classify(title) == want


@pytest.mark.parametrize("locs,remote,want", [
    (["Montreal, QC, Canada"], False, ["montreal"]),
    (["Remote - Montréal"], False, ["montreal", "remote"]),
    (["Québec City, QC, Canada"], False, ["elsewhere"]),
    (["Remote in USA"], False, ["elsewhere"]),
    (["Remote in USA", "NYC"], False, ["elsewhere"]),
    (["Remote in Canada"], False, ["remote"]),
    (["Remote"], False, ["remote"]),
    (["Remote (United States | Canada)"], False, ["remote"]),
    (["Remote, Americas"], False, ["remote"]),
    (["Canada"], True, ["remote"]),
    (["United States"], True, ["elsewhere"]),
    (["Toronto", "Montreal"], False, ["montreal", "elsewhere"]),
    ([], False, ["elsewhere"]),
    ([], True, ["remote"]),
])
def test_regions(locs, remote, want):
    assert regions(locs, remote) == want


def simp(**k):
    return {"active": True, "is_visible": True, "company_name": "Acme", "title": "Software Engineer",
            "locations": ["Montreal, QC, Canada"], "date_posted": 1797000000, "url": "https://x.example/jobs/1234567", **k}


def test_simplify_keeps_only_open_and_safe():
    got = simplify_items([simp(), simp(active=False), simp(is_visible=False), simp(url="javascript:x"),
                          simp(date_posted=None), simp(title=None), "junk"])
    assert len(got) == 1 and got[0]["regions"] == ["montreal"] and got[0]["posted"] == "2026-12-11"
    with pytest.raises(ValueError):
        simplify_items({"error": "x"})


def test_boards_keep_only_jobs_open_to_canada():
    def gh(loc):
        return {"title": "Software Engineer", "location": {"name": loc}, "absolute_url": "https://g.example/j?gh_jid=1234567",
                "first_published": "2026-12-15T23:30:00-05:00", "updated_at": "2026-12-16T00:00:00-05:00"}
    got = greenhouse_items({"jobs": [gh("Remote - Canada; Remote - Montreal"), gh("Toronto"), gh("New York"), gh("Remote, Poland")]}, "G")
    assert [j["locations"] for j in got] == [["Remote - Canada", "Remote - Montreal"], ["Toronto"]]
    assert got[0]["posted"] == "2026-12-15"
    def ab(**k):
        return {"title": "SRE", "location": "Canada", "secondaryLocations": [], "publishedAt": "2026-12-15T12:00:00+00:00",
                "jobUrl": "https://a.example/1", "workplaceType": "Remote", "isListed": True, **k}
    got = ashby_items({"jobs": [ab(), ab(isListed=False), ab(location="United States"),
                                ab(location="London", secondaryLocations=[{"location": "Montreal"}], workplaceType="Hybrid")]}, "A")
    assert [j["regions"] for j in got] == [["remote"], ["montreal", "elsewhere"]]


def test_merge_one_job_from_two_sources_newest_first():
    board = greenhouse_items({"jobs": [{"title": "Software Engineer I", "location": {"name": "Montreal"},
                                        "first_published": "2026-12-01T12:00:00-05:00",
                                        "absolute_url": "https://acme.example/careers?gh_jid=7654321"}]}, "Acme")
    copy = simplify_items([simp(title="Software Engineer 1", url="https://boards.greenhouse.io/acme/jobs/7654321?utm=simplify")])
    other_city = simplify_items([simp(url="https://x.example/a"), simp(url="https://x.example/b", locations=["Toronto, ON, Canada"]),
                                 simp(url="https://x.example/c")])
    out = merge(board + copy + other_city)
    assert [(j["posted"], j["source"], j["locations"][0]) for j in out] == [
        ("2026-12-11", "Simplify", "Montreal, QC, Canada"), ("2026-12-11", "Simplify", "Toronto, ON, Canada"),
        ("2026-12-01", "Acme board", "Montreal")]


def test_default_view_passes_unavailable_through():
    assert default_view({"available": False}) == {"available": False}
