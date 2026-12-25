import main
import store

NOW = "2026-12-24T12:00:00Z"
ACME = {"company": "Acme", "industry": "ai", "board_type": "greenhouse", "board_name": "acme"}


def board_job(**changes):
    return {"id": "greenhouse:acme:1", "title": "Software Engineer Intern, Summer 2027",
            "locations": ["Austin, TX", "New York, NY"], "url": "https://example.com/1",
            "description": "", "employment_type": "", "source": "greenhouse", **changes}


def test_a_match_is_saved_with_exactly_the_agreed_fields(tmp_path):
    path = tmp_path / "jobs.json"
    main.run([ACME], path, NOW, fetch=lambda *_: [board_job()], wait=0)
    [job] = store.load(path)
    assert set(job) == {"id", "company", "industry", "title", "role_type", "location", "url",
                        "first_seen", "year_stated", "open", "source"}
    assert (job["company"], job["industry"], job["location"]) == ("Acme", "ai", "Austin, TX; New York, NY")


def test_the_filter_decides_what_is_saved(tmp_path):
    path = tmp_path / "jobs.json"
    jobs = [board_job(), board_job(id="greenhouse:acme:2", locations=["Berlin, Germany"])]
    main.run([ACME], path, NOW, fetch=lambda *_: jobs, wait=0)
    [job] = store.load(path)
    assert (job["id"], job["role_type"], job["year_stated"]) == ("greenhouse:acme:1", "software", "2027")
