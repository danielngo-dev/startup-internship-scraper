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
