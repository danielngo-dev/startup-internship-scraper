import boards

GREENHOUSE = {"jobs": [{
    "id": 12, "title": " Software Intern ", "absolute_url": "https://example.com/12",
    "location": {"name": "Austin, TX"}, "content": "&lt;p&gt;Build &amp;amp; ship&lt;/p&gt;",
}]}


def test_html_bullets_become_separate_lines():
    assert boards.html_to_text("<ul><li>a</li><li>b</li></ul>").split("\n") == ["a", "b"]


def test_html_formatting_inside_a_sentence_does_not_split_it():
    assert boards.html_to_text("<p>Summer <strong>2027</strong>&nbsp;intern</p>") == "Summer 2027 intern"


def test_greenhouse_job_is_put_in_the_shared_shape():
    assert boards.parse("greenhouse", "acme", GREENHOUSE) == [{
        "id": "greenhouse:acme:12", "title": "Software Intern", "locations": ["Austin, TX"],
        "url": "https://example.com/12", "description": "Build & ship",
        "employment_type": "", "source": "greenhouse",
    }]


LEVER = [{
    "id": "ab-1", "text": "Data Science Intern", "hostedUrl": "https://example.com/ab-1", "country": "US",
    "categories": {"location": "Austin", "allLocations": ["Austin", "Denver"], "commitment": "Internship"},
    "descriptionPlain": "About us", "additionalPlain": "Pay details",
    "lists": [{"text": "Requirements", "content": "<li>Pursuing a BS</li><li>Python</li>"}],
}]
ASHBY = {"jobs": [
    {"id": "cd-2", "title": "AI Intern", "jobUrl": "https://example.com/cd-2", "location": "HQ", "isListed": True,
     "secondaryLocations": [{"location": "Remote", "address": {"postalAddress": {"addressCountry": "Canada"}}}],
     "address": {"postalAddress": {"addressRegion": "California", "addressCountry": "United States"}},
     "employmentType": "Intern", "descriptionHtml": "<p>Build things</p>"},
    {"id": "hidden", "title": "Secret Intern", "jobUrl": "https://example.com/x", "isListed": False},
]}


def test_lever_job_is_put_in_the_shared_shape_with_its_requirements():
    assert boards.parse("lever", "acme", LEVER) == [{
        "id": "lever:acme:ab-1", "title": "Data Science Intern", "locations": ["Austin", "Denver"],
        "url": "https://example.com/ab-1",
        "description": "About us\nRequirements\nPursuing a BS\nPython\nPay details",
        "employment_type": "Internship", "source": "lever",
    }]


def test_ashby_job_is_put_in_the_shared_shape_and_unlisted_jobs_are_ignored():
    assert boards.parse("ashby", "acme", ASHBY) == [{
        "id": "ashby:acme:cd-2", "title": "AI Intern", "locations": ["HQ, United States", "Remote, Canada"],
        "url": "https://example.com/cd-2", "description": "Build things",
        "employment_type": "Intern", "source": "ashby",
    }]


def test_lever_country_is_added_when_there_is_only_one_location():
    reply = [{"id": "1", "text": "Intern", "hostedUrl": "u", "country": "DE", "categories": {"location": "Paderborn"}}]
    assert boards.parse("lever", "acme", reply)[0]["locations"] == ["Paderborn, Germany"]


def test_a_country_already_in_the_location_is_not_repeated():
    reply = {"jobs": [{"id": "1", "title": "Intern", "jobUrl": "u", "location": "Remote (Canada)",
                       "address": {"postalAddress": {"addressCountry": "Canada"}}}]}
    assert boards.parse("ashby", "acme", reply)[0]["locations"] == ["Remote (Canada)"]


def test_missing_optional_details_do_not_crash():
    lever = [{"id": "1", "text": "Intern", "hostedUrl": "u"}]
    ashby = {"jobs": [{"id": "1", "title": "Intern", "jobUrl": "u"}]}
    greenhouse = {"jobs": [{"id": 1, "title": "Intern", "absolute_url": "u", "location": None, "content": None}]}
    for kind, reply in (("lever", lever), ("ashby", ashby), ("greenhouse", greenhouse)):
        [job] = boards.parse(kind, "acme", reply)
        assert (job["locations"], job["description"], job["employment_type"]) == ([], "", "")
