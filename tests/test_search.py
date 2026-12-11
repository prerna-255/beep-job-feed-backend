from copy import deepcopy

from jobfeed.feed import dedupe, fresher_feed, min_years, search


def job(id, title, city, experience, posted_on, company="Example"):
    return dict(id=id, title=title, city=city, experience=experience,
                posted_on=posted_on, company=company, url=f"https://example.com/{id}")


def sample():
    return [
        job("1", "Data Analyst", "PUNE", "0-2 yrs", "2026-11-01"),
        job("2", "Business Analyst", "Pune", "1-3 years", "2026-11-20"),
        job("3", "Senior Analyst", "Pune", "3-5 years", "2026-11-30"),
        job("4", "Data Analyst", "Bangalore", "Fresher", "2026-11-25"),
        job("5", "DATA ANALYST", " pune ", "0-2 yrs", "2026-11-01", "EXAMPLE"),
        job("6", "Developer", "Pune", "Internship", "2026-11-29"),
    ]


def ids(jobs):
    return [j["id"] for j in jobs]


def test_search_combines_filters_and_sorts():
    assert ids(search(sample(), city=" PUNE ", role_contains=" ANALYST ")) == ["2", "1"]


def test_search_can_include_experienced_roles():
    assert ids(search(sample(), city="Pune", role_contains="analyst", fresher_only=False)) == ["3", "2", "1"]


def test_search_normalizes_city_aliases():
    result = search(sample(), city="bENGALURU")
    assert ids(result) == ["4"]
    assert result[0]["city"] == "Bengaluru"


def test_search_default_matches_fresher_feed_sorted():
    jobs = sample()
    assert search(jobs) == sorted(fresher_feed(jobs), key=lambda j: j["posted_on"], reverse=True)


def test_search_does_not_mutate_input():
    jobs = sample()
    before = deepcopy(jobs)
    result = search(jobs)
    result[0]["city"] = "Changed"
    assert jobs == before


def test_search_empty_and_no_match():
    assert search([]) == []
    assert search(sample(), city="Chennai") == []
    assert search(sample(), role_contains="astronaut") == []
    assert search(sample(), city=" ", role_contains=" ") == search(sample())


def test_dedupe_aliases_and_first_record():
    first = job("1", "Developer", "Gurgaon", "Fresher", "2026-11-01")
    duplicate = job("2", "developer", "GURUGRAM", "Fresher", "2026-11-02", "EXAMPLE")
    assert dedupe([first, duplicate]) == [first]


def test_min_years_unknown_and_lowest():
    assert min_years("Not specified") is None
    assert min_years("3 to 1 years") == 1
    assert min_years("Internship") == 0


def test_search_equal_dates_and_missing_dates():
    jobs = sample()[:2]
    jobs[0]["posted_on"] = jobs[1]["posted_on"]
    assert ids(search(jobs)) == ["1", "2"]
    del jobs[0]["posted_on"]
    assert ids(search(jobs)) == ["2", "1"]
