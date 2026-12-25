import pytest

import filters


def check(title="Software Engineering Intern", description="", locations=("New York, NY",), employment_type=""):
    return filters.check({"title": title, "description": description,
                          "locations": list(locations), "employment_type": employment_type})


def kept(**job):
    return check(**job)[0] is not None


# --- Is it an internship, and what type? ---

@pytest.mark.parametrize("title, role_type", [
    ("Software Engineering Intern, iOS", "software"),
    ("Software Engineer Co-op", "software"),
    ("Backend Developer Internship", "software"),
    ("Full-Stack Intern", "software"),
    ("SWE Intern", "software"),
    ("Machine Learning Engineer Intern", "ai"),
    ("AI Research Intern", "ai"),
    ("Data Science Intern", "data"),
    ("Data Engineer, Intern", "data"),
    ("Data Analytics Intern", "data"),
    ("Quantitative Research Intern", "quant"),
    ("Quant Trader Intern", "quant"),
    ("Trading Intern", "quant"),
])
def test_role_type(title, role_type):
    assert check(title=title)[0]["role_type"] == role_type


@pytest.mark.parametrize("title", [
    "Product Design Intern", "Civil Engineering Internship", "Legal Intern",
    "Hardware Engineer Intern", "Mechanical Engineering Intern",
    "Data Center Technician Intern", "Recruiting Intern, Software Engineering",
    "Product Manager Intern, AI", "Software Sales Intern",
])
def test_other_kinds_of_internship_are_dropped(title):
    assert not kept(title=title)


@pytest.mark.parametrize("title", [
    "Software Engineer", "Software Engineer, Internal Tools", "Software Engineer, Cooperative AI",
    "Software Engineer, International", "Engineering Manager, Internship Program",
])
def test_jobs_that_are_not_internships_are_dropped(title):
    assert not kept(title=title)


def test_the_boards_own_job_type_can_say_it_is_an_internship():
    assert kept(title="Software Engineer, Summer 2027", employment_type="Intern")


# --- Which year and season? ---

@pytest.mark.parametrize("title, description", [
    ("Software Engineer Intern (Summer 2027)", ""),
    ("2027 Software Engineer Intern", ""),
    ("Software Engineer Intern", "This is a 12-week internship during summer 2027."),
    ("Software Engineer Intern", "The internship runs from June 2027 to August 2027."),
    ("Software Engineer Intern", "Join us for the summer of 2027."),
    ("Software Engineer Intern (Winter/Summer 2027)", ""),
])
def test_2027_is_marked(title, description):
    assert check(title=title, description=description)[0]["year_stated"] == "2027"


@pytest.mark.parametrize("description", [
    "",
    "Must be graduating in spring 2028.",
    "Expected graduation: Fall 2027 or Spring 2028",
    "Pursuing a Bachelor's degree with a completion date of June 2028.",
    "Acme was founded in 2027.",
])
def test_no_internship_year_is_kept_and_marked(description):
    assert check(description=description)[0]["year_stated"] == "year not stated"


@pytest.mark.parametrize("title, description", [
    ("Software Engineer Intern (Summer 2026)", ""),
    ("Software Engineer Intern - 2028", ""),
    ("Spring 2027 Software Engineering Internship", ""),
    ("Software Engineer Intern, Fall 2027", ""),
    ("Winter Software Engineer Intern", ""),
    ("Software Engineer Intern", "This internship takes place in summer 2026."),
    ("Software Engineer Intern", "This is a Spring 2027 internship."),
])
def test_another_year_or_season_is_dropped(title, description):
    assert not kept(title=title, description=description)


@pytest.mark.parametrize("title, description", [
    ("Software Engineer Intern (Summer or Winter)", ""),
    ("Software Engineer Intern", "Last year our summer 2026 interns shipped code. Join us in summer 2027."),
    ("Software Engineer Intern", "Our summer 2026 interns loved it here."),
    ("Software Engineer Intern", "Internships are offered in Spring 2027 and Summer 2027."),
])
def test_a_mention_of_another_season_is_not_enough_to_drop(title, description):
    assert kept(title=title, description=description)


# --- Which degree? ---

@pytest.mark.parametrize("title, description", [
    ("PhD Machine Learning Engineer Intern", ""),
    ("Master's Machine Learning Engineer, Intern", ""),
    ("Software Engineer Intern, MS/PhD", ""),
    ("Machine Learning Engineer Intern", "Currently pursuing a Ph.D. in machine learning."),
    ("Data Science Intern", "You will graduate in spring 2028 with a Master's or PhD degree."),
    ("Data Science Intern", "Must be enrolled in a graduate degree program."),
    ("Data Science Intern", "Currently pursuing an MS in Computer Science.\nBachelor's degree in a technical field completed."),
    ("High School Internship, Software Engineering", ""),
])
def test_roles_that_need_a_higher_degree_or_high_school_are_dropped(title, description):
    assert not kept(title=title, description=description)


@pytest.mark.parametrize("title, description", [
    ("Quantitative Research Intern (BS/MS)", ""),
    ("Machine Learning Intern", "Currently enrolled in a BS, MS or PhD program."),
    ("Machine Learning Intern", "Pursuing a bachelor’s or master’s degree in Computer Science."),
    ("Machine Learning Intern", "Pursuing an undergraduate or graduate degree."),
    ("Machine Learning Intern", "Master's degree preferred."),
    ("Machine Learning Intern", "Pursuing a degree in Computer Science.\nPhD students are also welcome."),
    ("Machine Learning Intern", "You will be mentored by a PhD researcher."),
    ("Machine Learning Intern", "You must have mastered Python."),
    ("Machine Learning Intern", "Pursuing a BA/BS.\nPursuing a Master's is a plus."),
])
def test_roles_open_to_bachelors_students_are_kept(title, description):
    assert kept(title=title, description=description)


# --- Does graduating in May 2028 fit? ---

@pytest.mark.parametrize("line", [
    "Graduation date of December 2027 through June 2028",
    "Graduating December 2027 or later",
    "Must graduate before Summer 2028",
    "You will graduate in fall 2027 or spring 2028",
    "Expected graduation date between Dec 2027 - 2029",
    "Graduating between September 2027 – July 2028",
    "Graduation expected by August 2028",
    "Graduating in 2028",
    "Expected graduation: 05/2028",
    "Class of 2028",
    "Must return to school after the internship before graduating",
    "Bachelor's degree expected between Fall 2027 and Spring 2028",
])
def test_graduation_dates_that_fit_are_kept(line):
    assert kept(description=line)


@pytest.mark.parametrize("line", [
    "Graduating in 2027",
    "Must graduate by December 2027",
    "Graduation date between December 2028 and June 2029",
    "Expected graduation in Spring 2029 or later",
    "Expected to graduate in Fall 2027",
    "Class of 2027",
    "Bachelor's degree expected between Fall 2026 and Fall 2027",
])
def test_graduation_dates_that_do_not_fit_are_dropped(line):
    assert not kept(description=line)


# --- Is it in the US? ---

@pytest.mark.parametrize("locations", [
    [], ["Remote"], ["Hybrid"], ["San Francisco"], ["New York, NY (HQ)"], ["Austin, Texas, United States"],
    ["San Francisco, California; Vancouver, Canada"], ["London", "New York"], ["Dublin, CA"],
    ["Remote - US"], ["Cambridge, MA"], ["Foster City, CA"], ["Vancouver, WA"], ["Toronto, CA; Chicago, IL"],
    ["US-Remote"], ["Indianapolis, IN"], ["Albuquerque, New Mexico"], ["USA"],
])
def test_us_or_unclear_locations_are_kept(locations):
    assert kept(locations=locations)


@pytest.mark.parametrize("locations", [
    ["London, England"], ["Toronto, CA"], ["Bangalore, IN"], ["Berlin, DE"], ["Remote - Canada"],
    ["Belgrade, Serbia"], ["Dublin"], ["Doha, Qatar"], ["Hong Kong, Singapore, Japan"], ["São Paulo, Brazil"],
    ["Toronto", "London"], ["Mexico City, Mexico"], ["Remote - EMEA"],
])
def test_places_clearly_outside_the_us_are_dropped(locations):
    assert not kept(locations=locations)


def test_a_dropped_job_comes_with_a_reason():
    match, reason = check(locations=["Berlin, Germany"])
    assert match is None
    assert "US" in reason
