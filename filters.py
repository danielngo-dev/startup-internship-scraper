"""Decide whether a job is an internship to keep.

One rule runs through this file: when a posting is unclear, keep it.
Every check returns a reason to drop the job, or None.
"""

import re

YEAR = 2027                                  # the summer we want
GRADUATION = (2028 * 12 + 5, 2028 * 12 + 6)  # May to June 2028, as month numbers


def words(pattern, flags=re.I):
    """Match any of these words or phrases, but only as whole words."""
    return re.compile(rf"\b(?:{pattern})\b", flags)


# ---------- Internship and role type ----------

INTERNSHIP = words(r"interns?|internships?|co-?ops?")
OTHER_JOBS = words(
    r"managers?|product management|product design(er)?|recruit(ing|er|ment)|talent|marketing"
    r"|(software )?sales|data cent(er|re)s?|technicians?|legal|counsel|policy"
)
# "Software Engineer Intern, Marketing" is a software job. "Software Engineering Recruiter Intern" is not.
CLEAR_ROLE = words(
    r"(?:(?:software|machine learning|ml|ai|data) engineer(?:ing)?|software developer|data (?:scien\w+|analy\w+))"
    r"(?=\s+(?:interns?|internships?|co-?ops?)\b|\s*[,(\[|:–-]|\s*$)"
)
ROLE_TYPES = [  # checked in this order; the first match wins
    ("quant", words(r"quant\w*|traders?|trading intern\w*|algorithmic trading")),
    ("ai", words(
        r"ai|ml|llms?|nlp|artificial intelligence|machine learning|deep learning|computer vision"
        r"|reinforcement learning|applied scientist|research (scientist|engineer|science)"
    )),
    ("data", words(r"data (scien\w+|engineer\w*|analy\w+)|analytics|business intelligence")),
    ("software", words(
        r"software|swe|sde|developers?|programmer|(full|front|back)[- ]?(stack|end)|web|mobile|ios|android"
        r"|computer science|member of technical staff|test automation|(security|infrastructure|robotics) intern\w*"
        r"|devops|site reliability|sre|middleware|(forward deployed|product|platform|compiler|runtime|infrastructure|security|cloud"
        r"|embedded|firmware) engineer\w*"
        r"|systems engineer"  # but not "systems engineering", which is usually hardware
    )),
]


def find_role_type(title):
    other, clear = OTHER_JOBS.search(title), CLEAR_ROLE.search(title)
    if other and not (clear and clear.start() < other.start()):
        return None
    for role_type, pattern in ROLE_TYPES:
        if pattern.search(title):
            return role_type
    # AI labs often use just "Research Intern". "UX Research Intern" does not start that way.
    return "ai" if re.match(r"research intern", title, re.I) else None


# ---------- Sentences ----------

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH = (r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?"
         r"|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)")
SEASON = r"(?:spring|summer|fall|autumn|winter)"
JOINED = r"\s*(?:(?:[/,&–—-]|or\b|and\b|to\b|through\b)\s*){1,2}"  # what links a list: "May, June, or July"
GRADUATING = words(r"graduat\w+|class of|degree (is )?expected|(degree )?completion date|complet\w+ (your|their|a) degree")


def sentences(text):
    """Split text into sentences, first removing dots that do not end one."""
    text = text.replace("’", "'")
    text = re.sub(r"\bPh\.? ?D\b\.?", "PhD", text, flags=re.I)
    text = re.sub(r"\b([BM])\.\s?([SA])\b\.?", r"\1\2", text)          # B.S. -> BS
    text = re.sub(rf"\b({MONTH})\.", r"\1", text, flags=re.I)           # Dec. -> Dec
    text = re.sub(r"\b(20[2-3]\d)\s?[-–/]\s?(2\d)\b", r"\1-20\2", text)  # 2027-28 -> 2027-2028
    text = re.sub(r"\b(20[2-3]\d)/(?=20[2-3]\d\b)", r"\1-", text)      # 2027/2028 -> 2027-2028
    return [part for part in re.split(r"\n|(?<=[.!?;])\s+", text) if part.strip()]


# ---------- Year and season ----------

# "Class of 2027/2028", "Graduating Fall 2027 - Spring 2028", "2028 Grads" or "Spring 2028 Grad" in a title.
# A second date counts only if it is after our summer. In "Class of 2028 - Summer 2027", the 2027 is the internship.
NAMES = rf"(?:(?:{MONTH}|{SEASON}){JOINED})*(?:{MONTH}|{SEASON})\s+"
LATER = rf"(?:{YEAR + 1}|{YEAR + 2}|{YEAR + 3})"
TITLE_GRADUATION = words(
    r"(?:class of|graduating(?: in)?|graduation(?: year| date)?|grad (?:year|date))\W*"
    rf"(?:{NAMES}20[2-3]\d(?:{JOINED}(?:{NAMES})?{LATER})?|20[2-3]\d(?:{JOINED}{LATER})?)"
    rf"|(?:{NAMES})?20[2-3]\d(?:(?:[/&–—-]| or | & ){LATER})? (?:grads|graduates)|{NAMES}{LATER} grad"
)
# What can follow a graduation date in a title: "Class of 2027 or later", "Class of 2027+".
# The plus in "Class of 2027 + Summer 2027" only links two dates.
OPEN_ENDED = re.compile(
    r"\+|\s+\+(?!\s*\w)|,?\s+(?:(?:or|and) (?:later|after|beyond|earlier|sooner|before|onwards?)|onwards?)\b", re.I
)
# "Applications open in Fall 2026" or "returning to school in Fall 2027"
OTHER_EVENT = re.compile(
    rf"\b(?:(?:appl|interview|review|recruit|open|clos)(?:(?!start|begin).)*?\b(?:in|by|until|through|during)"
    rf"|(?:return|enrol)(?:(?!start|begin).)*?\b(?:in|for|by|through|during))"
    rf"\s+(?:the\s+|early\s+|late\s+)?{SEASON}\s+(?:of\s+)?20[2-3]\d\b", re.I
)


def find_year(title, lines):
    """Return ("2027" or "year not stated", reason to drop or None)."""
    wanted = str(YEAR)
    title = TITLE_GRADUATION.sub("", " ".join(sentences(title)))
    title_years = re.findall(r"\b20[2-3]\d\b", title)
    title_seasons = {season.lower() for season in words(SEASON).findall(title)}
    if title_years and wanted not in title_years:
        return None, "the title says another year"
    if title_seasons and "summer" not in title_seasons:
        return None, "the title says another season"
    if words(r"year at|(year|12-month)[- ]long|12[- ]months?").search(title):
        return None, "it lasts a year, not a summer"

    stated = wanted in title_years
    summer = "summer" in title_seasons
    other_dates = False
    for line in lines:
        if GRADUATING.search(line):  # a graduation date is not an internship date
            continue
        # Pair every season with every year: "Summer/Fall 2027" and "Summer 2026 or 2027" both include summer 2027.
        lists = re.findall(rf"\b((?:{SEASON}{JOINED})*{SEASON})\s+(?:of\s+)?(20[2-3]\d(?:{JOINED}20[2-3]\d)*)\b", line, re.I)
        dates = [(season.lower(), year) for seasons, years in lists
                 for season in re.findall(SEASON, seasons, re.I) for year in re.findall(r"20\d\d", years)]
        if ("summer", wanted) in dates:
            stated = summer = True
        elif re.search(rf"\b(?:may|june) (?:\d{{1,2}},? )?{wanted}\b", line, re.I):  # a summer start date
            stated = summer = True
        elif wanted in line and re.search(r"\b(?:summer|intern|co-?op)", line, re.I):
            stated = True
        # "This internship is in summer 2026" counts. "Our 2026 interns loved it" does not.
        about_this_job = words(r"internship|intern|co-?op").search(line)
        about_the_past = words(r"interns|last|previous|past|alumni").search(line)
        job_dates = re.search(rf"\b{SEASON}\s+(?:of\s+)?20[2-3]\d\b", OTHER_EVENT.sub("", line), re.I)
        if job_dates and about_this_job and not about_the_past:
            other_dates = other_dates or ("summer", wanted) not in dates
        starts = re.search(rf"\b(?:start|begin)\w* (?:in |on )?{MONTH} (?:\d{{1,2}},? )?20[2-3]\d\b", line, re.I)
        about_applying = re.search(r"\b(?:appl|review|recruit|interview)", line, re.I)
        if starts and words(r"internship|available|months?|weeks?|\d+-weeks?").search(line) and not about_applying:
            other_dates = True  # ignored below if a summer 2027 date is also given

    if other_dates and not summer:
        return None, "the description says another year or season"
    return (wanted if stated else "year not stated"), None


# ---------- Degree ----------

BACHELORS = re.compile(r"\b(?:[Bb]achelor|[Uu]ndergrad|BS|BA|BSc|BEng|BSE|[Ss]ophomore|[Jj]unior"
                       r"|[Cc]ollege (?:students?|or grad)|(?:4|[Ff]our)[- ][Yy]ear (?:degree|program))")
HIGHER = re.compile(
    r"\b(?:PhDs?|PHD|[Dd]octora\w+|[Mm]aster'?s|MS(?! (?:Office|Excel|Word|PowerPoint|SQL|Access|Teams|Project|Azure|Windows)\b)|MSc|MEng|MBA"
    r"|(?:[Gg]raduate|[Aa]dvanced) (?:degree|student|school))\b"
)
STUDYING = words(r"pursuing|enrolled|candidates?|working towards?|graduat(e|ing)|current(ly)? (a |an )?(student|bachelor'?s|undergraduate)")
REQUIRED = words(
    r"pursuing|enrolled|candidates?|must (have|be)|requires?|required|working towards?"
    r"|current (phd|master'?s|ms|graduate)|graduat(e|ing)\b.*\bwith"
)
OPTIONAL = words(
    r"prefer\w*|plus|bonus|nice to have|ideal(ly)?|welcome|encouraged|mentor\w*|not (be )?requir\w*"
    # "No PhD required" and "you do not need a PhD". The degree must be named: "no experience required" is not enough.
    rf"|no (?:[\w'/-]+ ){{0,4}}{HIGHER.pattern}(?: [\w'/-]+){{0,4}} requir\w*"
    rf"|do(?:es)?(?: not|n't) (?:need|have to) (?:(?!but\b)[\w'/-]+ ){{0,6}}{HIGHER.pattern}"
)
# In "you will work with PhD candidates", the PhD belongs to a colleague.
# A longer gap, as in "learn from senior engineers and PhD researchers", must not describe the applicant.
GAP = r"(?:(?!(?:pursuing|enrolled|while|must|have|be|is|are|as|to|for)\b)[\w-]+,? )"
PEOPLE = r"(?:candidates?|students?|researchers?)"
COLLEAGUES = words(
    rf"(?:(?:work|collaborat|partner|learn|pair)\w* (?:closely |directly )?(?:with|alongside|from)"
    rf"|(?:communicat|present|explain)\w* {GAP}{{0,4}}(?:to|with)) "
    rf"(?:(?:\w+ ){{0,2}}(?:PhDs?|doctoral|master'?s)(?: {PEOPLE})?|{GAP}{{3,5}}(?:PhDs?|doctoral|master'?s) {PEOPLE})"
)


def wrong_degree(title, lines):
    if re.search(r"\bhigh school\b", title, re.I):
        return "it is for high school students"
    title = " ".join(sentences(title))
    if HIGHER.search(title) and not BACHELORS.search(title):
        return "the title asks for a master's or PhD"
    if BACHELORS.search(title) or any(BACHELORS.search(line) and STUDYING.search(line) for line in lines):
        return None
    for line in lines:
        line = COLLEAGUES.sub("", line)
        if HIGHER.search(line) and REQUIRED.search(line) and not OPTIONAL.search(line):
            return "the description requires a master's or PhD"
    return None


# ---------- Graduation date ----------

FOREVER = 9999 * 12


def month_range(name, year):
    """Turn "spring", "dec" or "" plus a year into a first and last month number."""
    start = year * 12
    name = name.lower()
    if name[:3] in MONTHS:
        month = MONTHS.index(name[:3]) + 1
        return start + month, start + month
    first, last = {
        "spring": (1, 6), "summer": (5, 9), "fall": (8, 12), "autumn": (8, 12),
        "winter": (0, 15),  # people use "winter 2028" for either end of the year
    }.get(name, (1, 12))
    return start + first, start + last


def graduation_window(line):
    """Return the first and last graduation month a sentence allows, or None if it gives no date."""
    cue = GRADUATING.search(line)
    if not cue or re.search(r"\bhigh school\b|\bif you\b.*\bfull[- ]time (?:role|position|job)", line, re.I):
        return None  # no date, or one about finishing high school or applying for a different job
    # Only read what follows "graduating", and stop before any internship or job dates.
    text = re.split(r"\b(?:intern|available|availability|full[- ]time|start)", line[cue.start():], flags=re.I)[0]

    # "05/2028" or "05/15/2028". A number after "05/" is the day, not the month. One after "2027/" starts a new date.
    ranges = [month_range(MONTHS[int(month) - 1], int(year)) for month, year in
              re.findall(r"(?<!\b\d/)(?<!\b\d\d/)\b(0?[1-9]|1[0-2])/(?:(?:0?[1-9]|[12]\d|3[01])/)?(20[2-3]\d)\b", text)]
    name = rf"\b(?:{MONTH}|{SEASON})"
    dates = rf"((?:{name}{JOINED})*(?:{name}\s+(?:\d{{1,2}},?\s+|of\s+)?)?)(?<!/)\b(20[2-3]\d)\b"
    for names, year in re.findall(dates, text, re.I):  # "May, June, or July 2028" gives all three names
        ranges += [month_range(part, int(year)) for part in re.findall(rf"{name}\b", names, re.I) or [""]]
    if not ranges:
        return None

    start, end = min(first for first, _ in ranges), max(last for _, last in ranges)
    not_before = re.search(r"\bnot\b.*\bbefore\b|\bno (?:earlier|sooner)\b", line, re.I)
    if not_before or words(r"(?:or|and) later|after|beyond|onwards?|at the earliest").search(text) or "+" in text:
        end = FOREVER
    elif words(r"before|by|no later than|(?:or|and) (?:earlier|sooner)|prior to|until").search(text):
        start = 0
    return start, end


def wrong_graduation(title, lines):
    title = " ".join(sentences(title))  # writes "2027/28" as "2027-2028"
    for date in TITLE_GRADUATION.finditer(title):
        open_ended = OPEN_ENDED.match(title, date.end())
        lines = [f"graduating {date[0]}{open_ended[0] if open_ended else ''}"] + lines
    windows = [window for window in map(graduation_window, lines) if window]
    first, last = GRADUATION
    if windows and not any(start <= last and end >= first for start, end in windows):
        return "the graduation dates leave out May 2028"
    return None


# ---------- Location ----------

US_NAMES = re.compile(
    r"\b(?:US|USA|SF|U\.S\.(?:A\.)?|(?i:united states|alabama|alaska|arizona|arkansas|california|colorado"
    r"|connecticut|delaware|florida|georgia|hawaii|idaho|illinois|indiana|iowa|kansas|kentucky|louisiana"
    r"|maine|maryland|massachusetts|michigan|minnesota|mississippi|missouri|montana|nebraska|nevada"
    r"|new hampshire|new jersey|new mexico|new york|north carolina|north dakota|ohio|oklahoma|oregon"
    r"|pennsylvania|rhode island|south carolina|south dakota|tennessee|texas|utah|vermont|virginia"
    r"|washington|west virginia|wisconsin|wyoming"
    r"|san francisco|bay area|palo alto|mountain view|menlo park|sunnyvale|los angeles|san diego|seattle"
    r"|boston|chicago|austin|dallas|houston|denver|boulder|atlanta|miami|philadelphia|pittsburgh|nyc"
    r"|brooklyn|salt lake city|phoenix|detroit|nashville|raleigh|portland))(?!\w)"
)
US_STATE_CODE = re.compile(
    r"(?:,\s*|\s|^)(AL|AK|AZ|AR|CA|CO|CT|DE|DC|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV"
    r"|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY)\b"
)
# Codes that are both a US state and a country. "Toronto, CA" is in Canada; "Dublin, CA" is in California.
NOT_THAT_STATE = {
    "CA": words(r"toronto|vancouver|montr[eé]al|ottawa|waterloo|calgary|ontario|quebec"),
    "IN": words(r"bangalore|bengaluru|hyderabad|mumbai|pune|new delhi|delhi|chennai|gurgaon|gurugram|noida"),
    "DE": words(r"berlin|munich|m[uü]nchen|hamburg|frankfurt|cologne"),
    "CO": words(r"bogot[aá]|medell[ií]n"),
    "IL": words(r"tel aviv|haifa|jerusalem"),
}
ABROAD = words(
    r"canada|toronto|vancouver|montr[eé]al|ottawa|waterloo|calgary|ontario|quebec|british columbia"
    r"|mexico|brazil|brasil|s[aã]o paulo|argentina|buenos aires|colombia|bogot[aá]|chile|peru|costa rica|uruguay"
    r"|uk|united kingdom|england|scotland|wales|london|manchester|edinburgh|ireland|dublin|france|paris"
    r"|germany|berlin|munich|hamburg|frankfurt|spain|madrid|barcelona|portugal|lisbon|italy|milan|rome"
    r"|netherlands|amsterdam|belgium|brussels|luxembourg|switzerland|zurich|zürich|geneva|austria|vienna"
    r"|sweden|stockholm|norway|oslo|denmark|copenhagen|finland|helsinki|iceland|reykjav[ií]k|estonia|tallinn|latvia|lithuania|vilnius"
    r"|poland|warsaw|krak[oó]w|czech\w*|prague|hungary|budapest|romania|bucharest|bulgaria|sofia|greece|athens"
    r"|serbia|belgrade|croatia|slovenia|slovakia|ukraine|kyiv|turkey|istanbul|israel|tel aviv|haifa"
    r"|uae|united arab emirates|dubai|abu dhabi|qatar|doha|saudi arabia|riyadh|egypt|cairo|nigeria|lagos"
    r"|kenya|nairobi|south africa|cape town|india|bangalore|bengaluru|hyderabad|mumbai|pune|delhi|chennai"
    r"|gurgaon|gurugram|noida|pakistan|bangladesh|sri lanka|china|beijing|shanghai|shenzhen|hong kong"
    r"|taiwan|taipei|japan|tokyo|korea|seoul|singapore|malaysia|kuala lumpur|indonesia|jakarta|thailand"
    r"|bangkok|vietnam|hanoi|ho chi minh|philippines|manila|australia|sydney|melbourne|new zealand|auckland"
    r"|emea|apac|latam|europe|european union"
)


def is_us(place):
    """True if this one place is clearly in the US."""
    if US_NAMES.search(place):
        return True
    for part in place.split("/"):  # "Toronto, Canada / Irvine, CA" names two places
        for number, code in enumerate(US_STATE_CODE.finditer(part)):
            if number and not code[0].startswith(","):
                continue  # the "OR" in "Toronto, CA OR Ottawa, CA" is a word, not Oregon
            # A code belongs to the city and region just before it, or to what follows in "CA - Toronto".
            before = ",".join(part[:code.start()].split(",")[-2:])
            nearby = before if before.strip() else part
            if code[1] not in NOT_THAT_STATE or not NOT_THAT_STATE[code[1]].search(nearby):
                return True
    return False


def is_abroad(place):
    """True only if this one place is clearly outside the US."""
    return not is_us(place) and bool(ABROAD.search(place))


# "London OR Dublin" joins two places. After a comma, as in "Bend, OR", it is Oregon.
OR_WORD = re.compile(r"(?<![,\s])\s+OR\s+(?=[A-Za-z])")


def wrong_location(title, locations):
    title, *locations = [OR_WORD.sub(" or ", text) for text in [title, *locations]]
    places = [place for text in locations for place in re.split(r"[;|•]|\bor\b", text) if place.strip()]
    if any(is_us(place) for place in places):
        return None
    # The title helps when the location is vague, like "In-Office".
    if is_abroad(title) or (places and all(is_abroad(place) for place in places)):
        return "no location is in the US"
    return None


# ---------- All checks together ----------

def check(job):
    """Return (details, "") if the job matches, or (None, reason) if it does not."""
    title = job["title"]
    if not INTERNSHIP.search(title) and not INTERNSHIP.search(job["employment_type"]):
        return None, "not an internship"
    role_type = find_role_type(title)
    if not role_type:
        return None, "not a software, AI, data or quant role"
    lines = sentences(job["description"])
    year_stated, reason = find_year(title, lines)
    reason = reason or wrong_location(title, job["locations"]) or wrong_degree(title, lines) or wrong_graduation(title, lines)
    if reason:
        return None, reason
    return {"role_type": role_type, "year_stated": year_stated}, ""
