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


BROKEN = {"company": "Broken", "industry": "ai", "board_type": "lever", "board_name": "broken"}


def fetch_unless_broken(board_type, board_name):
    if board_name == "broken":
        raise OSError("HTTP Error 404")
    return [board_job()]


def test_a_failing_board_is_reported_and_the_rest_still_run(tmp_path, capsys):
    path = tmp_path / "jobs.json"
    assert main.run([BROKEN, ACME], path, NOW, fetch=fetch_unless_broken, wait=0) is True
    assert len(store.load(path)) == 1
    assert "SKIPPED  Broken" in capsys.readouterr().out


def test_a_board_with_an_unexpected_reply_is_skipped_too(tmp_path):
    def surprise(*_):
        raise KeyError("jobs")
    assert main.run([ACME], tmp_path / "jobs.json", NOW, fetch=surprise, wait=0) is False


def test_jobs_stay_open_when_their_board_fails(tmp_path):
    path = tmp_path / "jobs.json"
    acme_on_broken = {**ACME, "board_name": "broken"}
    store.save(path, [{"id": "greenhouse:broken:1", "first_seen": NOW, "open": True}])
    before = path.read_text()
    assert main.run([acme_on_broken], path, NOW, fetch=fetch_unless_broken, wait=0) is False
    assert path.read_text() == before


def test_it_waits_between_requests(tmp_path, monkeypatch):
    waits = []
    monkeypatch.setattr(main.time, "sleep", waits.append)
    main.run([ACME, BROKEN, ACME], tmp_path / "jobs.json", NOW, fetch=fetch_unless_broken)
    assert waits == [1, 1]


def test_it_shows_progress_for_each_board(tmp_path, capsys):
    main.run([ACME, BROKEN], tmp_path / "jobs.json", NOW, fetch=fetch_unless_broken, wait=0)
    assert "[1/2] Acme: 1 jobs, 1 match" in capsys.readouterr().out
