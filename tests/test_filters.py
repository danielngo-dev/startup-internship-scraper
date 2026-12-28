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


# --- Mistakes found by reading real postings ---

@pytest.mark.parametrize("title, role_type", [
    ("Compiler Engineer Intern", "software"), ("Runtime Engineer Intern", "software"),
    ("Middleware Intern [Summer 2027]", "software"),
    ("Research Intern", "ai"), ("Research Internship — RL", "ai"), ("Research Science Intern", "ai"),
])
def test_less_common_role_names(title, role_type):
    assert check(title=title)[0]["role_type"] == role_type


def test_ux_research_is_not_an_ai_role():
    assert not kept(title="UX Research Intern (Summer 2027)")


def test_bachelors_candidates_are_accepted_next_to_masters_and_phd():
    assert kept(description="Bachelor's, Master's or PhD candidate in computer science")


def test_summer_dates_without_the_word_summer_count_as_2027():
    match, _ = check(description="Dates:\nMay 17, 2027 - August 6, 2027")
    assert match["year_stated"] == "2027"


@pytest.mark.parametrize("line", [
    "Available to relocate to New York City for 6-12 months starting October 2026",
    "This 12-week internship begins in January 2027",
])
def test_a_start_date_outside_summer_2027_is_dropped(line):
    assert not kept(description=line)


@pytest.mark.parametrize("line", [
    "We begin reviewing internship applications in September 2026",
    "This 12-week internship begins in June 2027",
])
def test_other_start_dates_are_not_a_reason_to_drop(line):
    assert kept(description=line)


def test_a_year_long_program_is_not_a_summer_internship():
    assert not kept(title="Year at Palantir - Software Engineer, Internship")


def test_the_title_gives_the_place_when_the_location_does_not():
    assert not kept(title="Software Engineer Intern (2027) - London, UK", locations=["In-Office"])
    assert kept(title="Software Engineer Intern (2027) - Austin, TX", locations=["In-Office"])
    assert kept(title="Software Engineer Intern, London Team", locations=["New York, NY"])


def test_iceland_is_abroad():
    assert not kept(locations=["Reykjavík"])


def test_systems_engineering_is_a_hardware_field_but_systems_engineer_can_be_software():
    assert not kept(title="Ground Systems Engineering Intern Summer 2027")
    assert kept(title="Systems Engineer Intern Summer 2027")


def test_any_internship_sentence_that_mentions_2027_states_the_year():
    match, _ = check(description="This internship has a flexible start date in 2027.")
    assert match["year_stated"] == "2027"


# --- Mistakes found by the final review ---

@pytest.mark.parametrize("title", [
    "Undergrad Software Engineering Intern (Grad Year: Spring 2028)",
    "Software Engineer Intern (Class of 2028)", "Software Engineer Intern - 2028 Grads",
])
def test_a_graduation_year_in_the_title_is_not_the_internship_year(title):
    assert check(title=title)[0]["year_stated"] == "year not stated"


@pytest.mark.parametrize("title", [
    "Software Engineer Intern (Class of 2026)", "Software Engineer Intern (Class of 2028), Summer 2026",
    "2026 Graduate Software Engineer Intern",
])
def test_a_wrong_year_in_the_title_is_still_dropped(title):
    assert not kept(title=title)


@pytest.mark.parametrize("line", [
    "Must have proficiency in MS Excel.", "MS SQL Server experience required.",
    "No PhD required.", "No Master's or PhD degree required.",
    "You will work with PhD candidates and engineers.",
    "Currently enrolled in a college or graduate school program.",
    "Pursuing a 4-year degree or Master's in CS.",
])
def test_these_lines_do_not_require_a_higher_degree(line):
    assert kept(description=line)


@pytest.mark.parametrize("line", [
    "Must have an MS in Computer Science.", "Pursuing a Master's degree at an accredited college or university.",
    "Experience working with ML while pursuing a PhD is required.",
    "You will work with PhD researchers and must be pursuing a PhD.",
])
def test_these_lines_still_require_a_higher_degree(line):
    assert not kept(description=line)


@pytest.mark.parametrize("line", [
    "Applications for this internship open in Fall 2026.",
    "We will be interviewing for this internship in Fall 2026.",
    "Students must be returning to school in Fall 2027 after the internship.",
    "You must be enrolled for the Fall 2027 semester after your internship.",
])
def test_application_and_school_dates_are_not_internship_dates(line):
    assert kept(description=line)


@pytest.mark.parametrize("line", [
    "Apply now for our Fall 2026 internship.", "We are recruiting for an internship starting in Fall 2026.",
])
def test_an_internship_in_another_season_is_still_dropped(line):
    assert not kept(description=line)


@pytest.mark.parametrize("title, role_type", [
    ("Test Automation Intern [Summer 2027]", "software"), ("Member of Technical Staff, Intern", "software"),
    ("Software Engineer Intern, Marketing Platform", "software"), ("Data Science Intern, Marketing", "data"),
    ("Machine Learning Engineer Intern, Sales AI", "ai"), ("Security Intern", "software"),
    ("Infrastructure Intern", "software"), ("Robotics Intern", "software"), ("Computer Science Intern", "software"),
])
def test_clear_technical_titles_are_kept(title, role_type):
    assert check(title=title)[0]["role_type"] == role_type


@pytest.mark.parametrize("title", [
    "Marketing Intern, Data Science", "Software Engineering Recruiter Intern", "Security Policy Intern",
])
def test_other_jobs_that_mention_a_technical_field_are_still_dropped(title):
    assert not kept(title=title)


@pytest.mark.parametrize("line", [
    "Graduating in 2027/2028.", "Must have graduated high school by June 2027 and be enrolled at a university.",
    "If you are graduating before December 2027, please apply to our full-time roles.",
])
def test_these_graduation_lines_do_not_rule_out_may_2028(line):
    assert kept(description=line)


@pytest.mark.parametrize("location", ["SF, London", "SF / Toronto"])
def test_sf_is_san_francisco(location):
    assert kept(locations=[location])


# --- Mistakes found by the Gemini review ---

@pytest.mark.parametrize("line", [
    "Graduating in May, June, or July 2028.", "Graduating in May, or August 2028.",
    "Expected graduation: Spring, Summer, or Fall 2028.", "Graduating in May / July / August 2028.",
])
def test_every_month_or_season_in_a_graduation_list_counts(line):
    assert kept(description=line)


def test_a_graduation_list_without_may_2028_is_still_dropped():
    assert not kept(description="Graduating in July, August, or September 2028.")


@pytest.mark.parametrize("line", [
    "This internship is offered in Summer/Fall 2027.", "This internship is available for Summer or Fall 2027.",
    "This internship runs in Spring, Summer, or Fall 2027.", "This internship runs in Summer 2026/2027.",
    "This internship is offered in Summer 2026 or 2027.", "This internship is offered in Summer 2026-27.",
])
def test_a_list_of_seasons_or_years_that_includes_summer_2027_is_marked_2027(line):
    match, _ = check(description=line)
    assert match is not None
    assert match["year_stated"] == "2027"


@pytest.mark.parametrize("line", [
    "This internship is offered in Summer/Fall 2026.", "This internship is offered in Spring or Fall 2027.",
])
def test_a_list_without_summer_2027_is_still_dropped(line):
    assert not kept(description=line)


@pytest.mark.parametrize("note", [
    "Class of 2027/2028", "Class of 2027/28", "Class of 2027 or 2028", "Graduating Fall 2027 - Spring 2028",
    "Graduating May/June 2028", "2028/2029 Grads", "Spring 2028 Grad", "Spring 2028 Grads",
])
def test_a_graduation_range_in_the_title_is_not_the_internship_year(note):
    match, _ = check(title=f"Software Engineer Intern ({note})")
    assert match is not None
    assert match["year_stated"] == "year not stated"


@pytest.mark.parametrize("title", [
    "Software Engineer Intern, Class of 2028 - Summer 2027", "Software Engineer Intern, Class of 2028 - 2027 Summer",
    "Software Engineer Intern 2027 - 2028 Grads", "Summer 2027 Grad Software Engineer Intern",
])
def test_the_internship_year_next_to_a_graduation_year_still_counts(title):
    assert check(title=title)[0]["year_stated"] == "2027"


@pytest.mark.parametrize("title", [
    "Software Engineer Intern (Class of 2029/2030)", "Software Engineer Intern, Class of 2028, Summer 2026",
    "Software Engineer Intern, Class of 2029 - Summer 2027", "Software Engineer Intern 2027 - 2029 Grads",
])
def test_title_dates_that_do_not_fit_are_still_dropped(title):
    assert not kept(title=title)


@pytest.mark.parametrize("location", [
    "Toronto, Canada / Irvine, CA", "Waterloo, ON / San Jose, CA", "Montreal, QC, Costa Mesa, CA",
    "Toronto, CA / Dublin, CA", "Berlin, Germany / Wilmington, DE", "Tel Aviv, Israel / Evanston, IL",
    "Mumbai, India / Bloomington, IN", "Bangalore, IN, San Jose, CA",
])
def test_a_city_abroad_does_not_hide_a_us_city_in_the_same_text(location):
    assert kept(locations=[location])


@pytest.mark.parametrize("location", [
    "Toronto, ON, CA", "Bangalore, Karnataka, IN", "CA - Toronto", "Toronto, CA / Ottawa, CA",
    "Toronto, CA OR Ottawa, CA", "London, UK / Hybrid",
])
def test_locations_with_only_cities_abroad_are_still_dropped(location):
    assert not kept(locations=[location])


@pytest.mark.parametrize("line", [
    "Candidates do not need a PhD.", "You don't have to be pursuing a PhD.",
    "You must be able to communicate technical concepts clearly to PhD researchers.",
    "You must be willing to learn from senior engineers and PhD researchers.",
    "No PhD or work experience required.",
])
def test_these_lines_mention_a_phd_without_requiring_one(line):
    assert kept(description=line)


@pytest.mark.parametrize("line", [
    "Must be pursuing a PhD (no prior industry experience required).",
    "You do not need work experience but must be pursuing a PhD.",
    "Must have worked with Python and be a current PhD student.",
    "Must present research to senior engineers while enrolled as a PhD student.",
])
def test_these_lines_require_a_phd_despite_other_wording(line):
    assert not kept(description=line)


# --- Mistakes found by the second Gemini review ---

@pytest.mark.parametrize("line", [
    "Graduating on 05/01/2028.", "Graduating by 5/1/2028.", "Graduating on 05/12/2028.",
    "Graduating between 12/01/2027 and 05/15/2028.", "Graduating between 01/12/2028 and 12/12/2028.",
])
def test_a_full_graduation_date_is_read_as_month_day_year(line):
    assert kept(description=line)


@pytest.mark.parametrize("line", [
    "Graduating on 12/05/2027.", "Graduating by 12/15/2027.", "Graduating between 12/15/2028 and 06/15/2029.",
])
def test_a_full_graduation_date_that_does_not_fit_is_dropped(line):
    assert not kept(description=line)


@pytest.mark.parametrize("note", [
    "Graduating December 2027 or later", "Class of 2027 or later", "Class of 2027+", "Graduating Fall 2027 or beyond",
    "Class of 2027 and beyond", "Class of 2027 onwards", "Class of 2029 or earlier", "Class of 2027 and later",
    "Class of 2029 and earlier", "Class of 2029 or before", "Class of 2027, or later", "Class of 2027 +",
    "Class of 2027 and onwards",
])
def test_an_open_ended_graduation_date_in_the_title_is_kept(note):
    assert check(title=f"Software Engineer Intern ({note})")[0]["year_stated"] == "year not stated"
    assert check(title=f"Software Engineer Intern ({note}) - Summer 2027")[0]["year_stated"] == "2027"


@pytest.mark.parametrize("note", ["Class of 2029 or later", "Class of 2029+", "Class of 2027 or earlier", "Class of 2027"])
def test_an_open_ended_graduation_date_that_does_not_fit_is_dropped(note):
    assert not kept(title=f"Software Engineer Intern ({note})")


def test_a_plus_before_the_internship_date_does_not_make_the_graduation_date_open_ended():
    assert not kept(title="Software Engineer Intern, Class of 2027 + Summer 2027")


def test_and_later_is_open_ended_in_the_description_too():
    assert kept(description="Graduating in December 2027 and later.")


@pytest.mark.parametrize("line", ["Graduating 12/2027/05/2028.", "Graduating 12/15/2027/05/15/2028."])
def test_a_slash_between_two_graduation_dates_does_not_hide_the_second(line):
    assert kept(description=line)


@pytest.mark.parametrize("line", [
    "This internship is offered in Summer & Fall 2027.", "This internship is offered in Summer 2026 & 2027.",
    "This internship is offered in Summer — Fall 2027.",
])
def test_an_ampersand_or_long_dash_joins_internship_dates(line):
    assert check(description=line)[0]["year_stated"] == "2027"


@pytest.mark.parametrize("line", ["Graduating in May & August 2028.", "Graduating in May — August 2028."])
def test_an_ampersand_or_long_dash_joins_graduation_dates(line):
    assert kept(description=line)


@pytest.mark.parametrize("note", [
    "Class of 2027 & 2028", "Class of 2027 — 2028", "2028 & 2029 Grads", "2027&2028 Grads", "2027—2028 Grads",
])
def test_an_ampersand_or_long_dash_joins_graduation_years_in_the_title(note):
    assert check(title=f"Software Engineer Intern ({note})")[0]["year_stated"] == "year not stated"


@pytest.mark.parametrize("title", [
    "Software Engineer Intern, Class of 2028 — Summer 2027", "Software Engineer Intern, Class of 2028 & Summer 2027",
])
def test_an_internship_year_after_a_long_dash_or_ampersand_still_counts(title):
    assert check(title=title)[0]["year_stated"] == "2027"


# --- "OR" between two places is a word, not Oregon ---

@pytest.mark.parametrize("location", ["London OR Dublin", "Poland OR Romania OR Dublin"])
def test_or_between_places_abroad_is_not_oregon(location):
    assert not kept(locations=[location])


def test_or_between_places_abroad_in_the_title_is_not_oregon():
    assert not kept(title="Software Engineer Intern - London OR Dublin", locations=["In-Office"])


@pytest.mark.parametrize("location", [
    "Bend, OR", "Bend OR", "New York OR London", "London OR Portland, OR", "London OR Bend, OR", "Bend, OR OR London",
    "Berkeley OR London", "Toronto, CA OR Irvine, CA",
])
def test_oregon_and_places_that_may_be_in_the_us_are_kept_next_to_or(location):
    assert kept(locations=[location])


@pytest.mark.parametrize("place", [
    "Berkeley OR London", "Bend OR London", "London OR Remote", "Toronto, CA OR Bend", "Austin OR London", "Bend, OR",
])
def test_a_title_with_one_place_that_may_be_in_the_us_is_kept(place):
    assert kept(title=f"Software Engineer Intern - {place}", locations=["In-Office"])
