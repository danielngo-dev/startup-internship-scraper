import pytest

import add_company
import boards
import main

HEADER = "company,industry,board_type,board_name\n"


@pytest.fixture
def csv_file(tmp_path):
    path = tmp_path / "companies.csv"
    path.write_text(HEADER + "Stripe,fintech,greenhouse,stripe\n")
    return path


def test_a_working_board_is_added(csv_file):
    add_company.add("Acme, Inc.", "robotics", "ashby", "acme", csv_file, fetch=lambda *_: [{}, {}])
    assert main.read_companies(csv_file)[-1] == {
        "company": "Acme, Inc.", "industry": "robotics", "board_type": "ashby", "board_name": "acme"}


@pytest.mark.parametrize("board_type, board_name, jobs, message", [
    ("workday", "acme", [{}], "board type"),
    ("greenhouse", "Stripe", [{}], "already"),
    ("lever", "acme", [], "no jobs"),
])
def test_a_bad_company_is_refused_and_the_file_is_unchanged(csv_file, board_type, board_name, jobs, message):
    before = csv_file.read_text()
    with pytest.raises(ValueError, match=message):
        add_company.add("Acme", "ai", board_type, board_name, csv_file, fetch=lambda *_: jobs)
    assert csv_file.read_text() == before


def test_the_real_list_has_60_companies_without_duplicates():
    companies = main.read_companies()
    assert len(companies) >= 60
    assert all(all(value and value.strip() for value in company.values()) for company in companies)
    assert {company["board_type"] for company in companies} <= set(boards.URLS)
    assert len({company["company"].lower() for company in companies}) == len(companies)
    assert len({(company["board_type"], company["board_name"].lower()) for company in companies}) == len(companies)
