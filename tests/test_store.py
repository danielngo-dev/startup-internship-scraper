import pytest

import store

EARLY = "2026-12-01T00:00:00Z"
NOW = "2026-12-24T12:00:00Z"
BOARD = "greenhouse:acme"


def job(number=1, **changes):
    return {"id": f"{BOARD}:{number}", "title": "Software Intern", **changes}


def saved(number=1, **changes):
    return job(number, first_seen=EARLY, open=True, **changes)


def test_a_new_job_gets_todays_first_seen_and_is_open():
    jobs, new = store.merge([], [job()], {BOARD: {f"{BOARD}:1"}}, NOW)
    assert jobs == new == [job(first_seen=NOW, open=True)]


def test_a_known_job_keeps_first_seen_but_gets_its_new_title():
    jobs, new = store.merge([saved()], [job(title="Renamed")], {BOARD: {f"{BOARD}:1"}}, NOW)
    assert new == []
    assert jobs == [saved(title="Renamed")]


def test_a_job_gone_from_a_board_that_loaded_is_closed_not_deleted():
    jobs, new = store.merge([saved()], [], {BOARD: set()}, NOW)
    assert new == []
    assert jobs == [{**saved(), "open": False}]


def test_a_job_is_left_alone_when_its_board_failed():
    closed = {**saved(2), "open": False}
    jobs, _ = store.merge([saved(1), closed], [], {}, NOW)
    assert sorted(jobs, key=lambda j: j["id"]) == [saved(1), closed]


def test_a_board_does_not_close_jobs_of_a_board_with_a_similar_name():
    other = {**saved(), "id": "greenhouse:acmelabs:1"}
    jobs, _ = store.merge([other], [], {BOARD: set()}, NOW)
    assert jobs == [other]


def test_a_job_that_comes_back_is_open_again_with_its_old_first_seen():
    jobs, new = store.merge([{**saved(), "open": False}], [job()], {BOARD: {f"{BOARD}:1"}}, NOW)
    assert new == []
    assert jobs == [saved()]


def test_a_saved_job_still_on_the_board_stays_open_even_if_it_no_longer_matches():
    jobs, _ = store.merge([saved()], [], {BOARD: {f"{BOARD}:1"}}, NOW)
    assert jobs == [saved()]


def test_newest_jobs_come_first():
    jobs, _ = store.merge([saved(1)], [job(2)], {BOARD: {f"{BOARD}:1", f"{BOARD}:2"}}, NOW)
    assert [j["id"] for j in jobs] == [f"{BOARD}:2", f"{BOARD}:1"]


def test_save_says_whether_the_file_changed(tmp_path):
    path = tmp_path / "data" / "jobs.json"
    assert store.save(path, [saved()]) is True
    assert store.save(path, [saved()]) is False
    assert store.load(path) == [saved()]


def test_loading_a_missing_file_gives_an_empty_list(tmp_path):
    assert store.load(tmp_path / "jobs.json") == []


@pytest.mark.parametrize("damaged", ["", '[{"id": ', "{}"])
def test_a_damaged_file_raises_an_error(tmp_path, damaged):
    path = tmp_path / "jobs.json"
    path.write_text(damaged)
    with pytest.raises(ValueError):
        store.load(path)
