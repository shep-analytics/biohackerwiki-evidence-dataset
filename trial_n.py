"""Total participant count of a single trial, read from its abstract (v2).

trial_n(ab) replaces the non-review branch of getn() in bw-studies/b.py. When it is unsure it
returns None: a missing n costs a trial one point ('-n?'), a wrong n can add one ('+n200').

1. Clean the text (prep):
   - nbsp, thin and narrow spaces become plain spaces;
   - spelled numbers become digits, including hyphens, hundreds and thousands
     ("Forty-eight" -> 48, "Two-hundred and fourteen" -> 214, "2-hundred-41" -> 241,
     "One thousand 717" -> 1717); a bare "one" is left alone;
   - thousands groups "1 002" / "1,002" become "1002";
   - a count glued after a full stop gets its space back ("design.240 students");
   - "type 2", "phase 3", "grade 1" ... become one token, and age phrases
     ("18-60 years old", "<6 months old") become the word years_old.
2. Candidates.
   a. "n = X" values. Dropped when the value is one arm of several (another "n =" in the
      same sentence, "per group" / "each" after it, or a group or arm
      named just before it), a source population or parent cohort ("Kuopio Osteoporosis Study
      (n = 13100)", "a random sample (n=4200)", "population-based group ... (n = 13100)"),
      or a sample-size calculation ("n = 8000, alpha = 0.05").
   b. A count before a participant noun (W) with at most three words in between. Rejected when:
      - it is glued to a letter, digit, hyphen, slash or decimal point, or starts with 0
        ("CL18100F4-500", "COVID-19 patients", "LOCK 0918");
      - a unit follows it, or a unit, dose word, event word or other number sits between it
        and the noun ("500 mg", "300 or 500 mg", "224 new cases", "500000 deaths in children");
      - it is one end of a range or list ("25-60", "50 to 70");
      - a word before it makes it an age, dose, time point, label, rate denominator, subset or
        pool ("aged", "dose of", "at", "day", "Group 2", "per 1000", "every 1000",
        "1 of 17", "out of 235", "groups of 150", "subsample of 200", "excluded");
      - it is a year (1900 to 2039) right after a time word ("In 2019 patients");
      - it is a screening pool ("We screened 300", "900 patients were evaluated");
      - it is an event count ("796 women experienced a CVD event"), a case-control count
        ("300 cases and matched controls"), or background burden ("an estimated 370000 children
        die", "approximately 64000 men and women are HIV positive", "... each year");
      - it is one of several parallel groups ("124 were randomised to TRE and 123 to IDG",
        "350 women with GDM and 1416 women without") (counts are never summed);
      - it sits in planned wording ("will recruit 150", "a planned 250", "sample size of 200
        patients was calculated").
   c. Totals: a noun candidate tied to "a total of", randomized, enrolled, recruited, included,
      entered, randomly assigned/allocated, and bare counts with no noun ("120 were randomized",
      "of whom 401 were randomly assigned", "enrolled 60", "(466) were randomized",
      "Of the 200 recruited", "147 evaluable of a planned 250"). A count after "of" is a pool,
      not a total, except "a total of" and "Of the N recruited/randomized/enrolled".
      Completer, analysed and screening counts are never totals.
3. Protocol abstracts (future or planned wording anywhere: "will recruit", "will be enrolled",
   "aims to recruit", "expected to enrol", "target is", "intended to enroll", "are being
   recruited", "to be randomized", "planned enrollment", "there will be") return the first
   actual total from 2c, else None ("166 randomized ... planned 300 not met" -> 166).
4. Otherwise: the first surviving "n =" value, else the first noun candidate, is the default;
   the first total wins when it is at least as large ("120 were randomized (n = 60 per
   group)" -> 120). Counts are never summed. Nothing left -> None.
"""
import re

# ---------------------------------------------------------------- spelled numbers
_V = dict(zip('one two three four five six seven eight nine ten eleven twelve thirteen fourteen '
              'fifteen sixteen seventeen eighteen nineteen'.split(), range(1, 20)))
_V.update(zip('twenty thirty forty fifty sixty seventy eighty ninety'.split(), range(20, 100, 10)))
_UN = 'one|two|three|four|five|six|seven|eight|nine'
_TENS = 'twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety'
_TEENS = 'ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen'
# a value below 100 as words ("forty-one", "fourteen", "one") or as 1 to 3 digits
_LOW = rf'(?:(?:{_TENS})(?:[- ](?:{_UN}))?|{_TEENS}|{_UN}|\d{{1,3}}(?!\d))'
_SEP = r'(?:[- ](?:and[- ])?)'
_HUND = rf'{_LOW}[- ]hundred(?:{_SEP}{_LOW})?'
# "One thousand 717", "2-hundred-41", "Two-hundred and fourteen", "one hundred and twenty",
# or a plain small word ("Forty-eight"; a bare "one" is left alone)
_SPELL = re.compile(
    rf'(?<![\w.,])(?:{_LOW}[- ]thousand(?:{_SEP}(?:{_HUND}|{_LOW}))?|{_HUND}'
    rf'|(?:{_TENS})(?:[- ](?:{_UN}))?|{_TEENS}|two|three|four|five|six|seven|eight|nine)(?![\w-])', re.I)


def _spelled(m):
    s = m.group(0)
    if s.isdigit():
        return s
    total = cur = 0
    for w in re.split(r'[- ]+', s.lower()):
        if w.isdigit():
            cur += int(w)
        elif w in _V:
            cur += _V[w]
        elif w == 'hundred':
            cur = (cur or 1) * 100
        elif w == 'thousand':
            total += (cur or 1) * 1000
            cur = 0
    return str(total + cur)


def digits(t):
    """'Forty-eight' -> '48', 'One thousand 717' -> '1717', '2-hundred-41' -> '241'; a bare 'one' stays."""
    return _SPELL.sub(_spelled, t)


def join(t):
    """'1 002' -> '1002' and '1,002' -> '1002' (thousands groups only)."""
    t = re.sub(r'(?<![\d,.])(\d{1,3})(?: (\d{3}))+(?![\d,]|\.\d)', lambda m: m.group(0).replace(' ', ''), t)
    return re.sub(r'(?<![\d,.])\d{1,3}(?:,\d{3})+(?![\d,]|\.\d)', lambda m: m.group(0).replace(',', ''), t)


def prep(ab):
    t = re.sub('[\u00a0\u2009\u202f\u2002\u2003\u200a]', ' ', ab)
    # "design.240 high school students", "registry.42 women": a sentence end glued to a count
    t = re.sub(r'(?<=[A-Za-z)\]])\.(?=\d+ [A-Za-z])', '. ', t)
    t = join(digits(t))
    t = re.sub(r'\b(\d+) \((\1)\)', r'\1', t)  # "Two-hundred and fourteen (214)" -> "214"
    # "Seventy 18-60 years old patients", "67 <6 months old infants": an age phrase, one word
    t = re.sub(r'(?:[<>≤≥]\s*)?\b\d+(?:\s*(?:-|–|to)\s*\d+)?[- ](?:years?|yrs?|yr|y|months?|mo|weeks?|wk|days?)'
               r'[- ]old\b', 'years_old', t, flags=re.I)
    # "type 2 diabetic patients", "phase 3", "grade 1": the digit is a label, never a count
    return re.sub(r'\b(type|phase|grade|stage|class|step|level|tier|wave|part|cycle)\s+(\d+|[IV]+)\b',
                  r'\1_\2', t, flags=re.I)


# ---------------------------------------------------------------- patterns
W = (r'(?:participants|patients|subjects|adults|men|women|volunteers|individuals|children|athletes|'
     r'people|persons|infants|adolescents|elderly|residents|students|pregnant women|mothers|cases|'
     r'older adults|healthy|youths?|newborns|neonates|girls|boys|outpatients|inpatients|males|females|'
     r'pairs|dyads)')
UNIT = (r'(?:mg|g|kg|mcg|ug|µg|μg|ng|pg|iu|ui|ml|l|dl|mmol|µmol|μmol|nmol|mol|meq|kcal|cal|kj|lux|hz|'
        r'bpm|mmhg|mm|cm|m|km|min|mins|minutes?|s|sec|seconds?|h|hr|hrs|hours?|d|days?|wk|wks|weeks?|'
        r'mo|months?|y|yr|yrs|years?|grams?|milligrams?|micrograms?|kilograms?|units?|percent|'
        r'steps|times|daily|per|twice|once|capsules?|tablets?|caps|tabs|pills?|softgels?|sachets?|'
        r'doses?|servings?|drops?|puffs?|cups?|glasses|portions?|meals?|sessions?|bouts?|reps?|sets?|'
        r'cigarettes?|drinks?|beats?|kilocalories|calories|ppm|ppb)')
# event words between a count and the noun: "224 new cases", "500000 deaths in children"
EVENT = r'(?:new|incident|deaths?|events?|episodes?|births?|lives|groups?|arms?)'
NUM = r'(?<![\w.,/\-–])([1-9]\d*)(?![\d]|[.,]\d)'
_NOUN = re.compile(NUM + r'\s+(?:\([^()]{0,20}[A-Za-z][^()]{0,20}\)\s+)?((?:[\w\'’/]+,?[- ]){0,3}?)' + W + r'\b', re.I)
_NEQ = re.compile(r'\b[nN]\s?=\s?(\d+)')
_TIME = r'(?:in|since|from|during|between|until|by|after|before|of|and|to|year|years|,)'
_PRE_BAD = re.compile(
    r'(?:\baged?|\bage of|\bages|\bdoses? of|\bdoses?|\bat|\bday|\bdays|\bweek|\bweeks|\bmonth|\bmonths|'
    r'\byear|\bvisit|\bfigure|\bfig\.?|\btable|\bsection|\bscore|\bbmi|\bversion|\bno\.?|\bnumber|#|'
    r'\btotal of \d+ (?:mg|g|iu)\b.*?|\bexclu\w+(?: of)?|\bwithdr\w+(?: of)?|\blost|\bloss of|\bdeaths? of|'
    r'\bper|\bevery|\d\s*(?:of|/)|\bout of|\bgroups of|\bgroup (?:included|comprised|consisted of|contained|had)|'
    r'\beach \w+,?(?: approximately| about| around)?|\b(?:usd|eur|gbp|us\$|cad|aud)|[$€£]|'
    r'(?-i:\b(?:Group|Arm|Study|Trial|Cohort|Experiment)))\s*[:(]?\s*$', re.I)
_SUBSET_POST = re.compile(r'^\s+of (?:these|those|the|them|whom|which|all)\b', re.I)
_SHARE_POST = re.compile(r'^\s*\(\s*\d[\d.]*\s*%')
_RANGE_AFTER = re.compile(r'\s*(?:-|–|to|or|and)\s*\d', re.I)
_RANGE_BEFORE = re.compile(r'\d\s*(?:-|–|to|or|,?\s*and)\s*$', re.I)
# one- and two-letter units only count in lower case (plus L), so "2521 HR-positive" stays a count
_SHORT = r'(?:s|h|hr|d|y|m|l|mo|wk|g|u)'
_UNIT_AFTER = re.compile(r'\s?-?\s?(?:(?!(?i:' + _SHORT + r')\b)' + UNIT + r'(?:/\w+)?\b|(?-i:' + _SHORT
                         + r'|L)(?:/\w+)?\b|%)', re.I)
# words that may not sit between the count and the noun; one- and two-letter units are left out
# because they collide with abbreviations ("2521 HR-positive patients")
_BAD_WORD = re.compile(r'^(?:\d[\d.,]*|(?!' + _SHORT + r'$)' + UNIT + r'|' + EVENT + r')$', re.I)

# ---- totals
_TOTAL_VERB = (r'(?:randomi[sz]ed|enrolled|recruited|entered|randomly (?:assigned|allocated)|'
               r'included(?! in (?:the |this |our )?(?:\w+ )?analys))')
_TOTAL_PRE = re.compile(r'(?:\btotal of|\bin total,?|\baltogether,?|\brandomi[sz](?:ed|ing)|\benroll(?:ed|ing)|'
                        r'\brecruit(?:ed|ing))\s+(?:(?:a|an|the|of)\s+)?$', re.I)
_TOTAL_POST = re.compile(r'^[^.;,\d]{0,40}?\b(?:(?:were|was|had been|have been)\s+(?:\w+\s+){0,2}?)?'
                         + _TOTAL_VERB + r'\b', re.I)
_IN_ARM = re.compile(r'^\s*(?:in|of) (?:the|each|one|either) (?:[\w-]+ ){0,2}?(?:group|arm)\b|^\s*in (?:[\w-]+ ){1,2}(?:group|arm)\b', re.I)
# counts with no participant noun, only used as totals
_BARE_TOTAL = [re.compile(p, re.I) for p in (
    # "120 were randomized", "of whom 401 were randomly assigned", "(466) were randomized", "200 were included and randomised"
    r'(?:^|[.;:(,]\s*|\btotal of\s+|\bof (?:whom|which)\s+)' + NUM + r'\)?\s+(?:[a-z]+\s+)?(?:of (?:whom|which)\s+)?(?:were|was)\s+'
    r'(?:\w+\s+(?:and\s+)?)?' + _TOTAL_VERB + r'\b',
    # "enrolled 60.", "randomized 48 and ..."
    r'\b(?:randomi[sz]ed|enrolled|recruited)\s+' + NUM + r'(?=\s*(?:[.,;)]|and\b|in\b|into\b|to\b))',
    # "We recruited 147 evaluable of a planned 250"
    r'\b(?:randomi[sz]ed|enrolled|recruited|included)\s+' + NUM + r'\s+(?:\w+\s+)?of (?:a|the) (?:planned|target(?:ed)?|intended|anticipated)\b',
    # "Of the 200 recruited, 185 participants ..."
    r'\bof (?:the |all )?' + NUM + r'\s+(?:\w+\s+)?(?:recruited|randomi[sz]ed|enrolled|consented|randomly (?:divided|assigned|allocated))\b')]
_OF_TOTAL = 3  # index of the "Of the N recruited" pattern, which is exempt from the "of" rule

# a count after "of" ("Of 1361 assessed") is a pool, not the total ("a total of" excepted)
_NOT_TOTAL_PRE = re.compile(r'(?<!total )\bof\s*$', re.I)
# completer, analysed and screening counts are never the randomized total
_NOT_TOTAL_POST = re.compile(r'^[^.;]{0,40}?\b(?:complet|analy[sz]|finish|remain|drop|withdr|lost|excluded|'
                             r'screen|assessed|evaluated|eligib|approached|contacted|invited|declin)', re.I)
# screening pools are never the sample: "We screened 300 patients", "900 patients were evaluated"
_SCREEN_PRE = re.compile(r'\bscreen(?:ed|ing)\s+(?:a total of\s+)?$', re.I)
_SCREEN_POST = re.compile(r'^[^.;]{0,30}?\b(?:(?:were|was)\s+)?(?:screened|assessed for eligibility|'
                          r'approached|contacted|invited|declined)\b|^\s*(?:were|was) evaluated\b', re.I)

# ---- counts that are not the sample
# "796 women experienced a confirmed CVD event", "300 lung cancer cases and matched controls"
_EVENT_POST = re.compile(r'^\s*(?:experienced|developed|died|suffered|sustained|(?:were|was) diagnosed)\b'
                         r'|^\s*and (?:\w+ )?controls\b', re.I)
# background burden: "an estimated 370000 children die", "approximately 64000 men and women are HIV positive"
_HEDGE_PRE = re.compile(r'(?:\bapproximately|\ban estimated|\bestimated|\bnearly|\baround|\broughly|\bsome|[~∼])\s*$', re.I)
_PRESENT_POST = re.compile(r'^\s*(?:[\w-]+\s+){0,3}?(?:are|die|dies|live|suffer)\b', re.I)
_BURDEN = re.compile(r'\b(?:each|every|per) year\b|\bannually\b|\bper annum\b', re.I)
_ATTRITION = re.compile(r'^[^.;]{0,60}?\b(?:withdrew|dropped out|discontinued|(?:were|was) lost)\b', re.I)
# one of several parallel groups: "... to TRE and 123 to IDG", "350 women with GDM and 1416 women ..."
_PARALLEL = re.compile(r'^(?:[^.;:(),]|(?<=\d)\.(?=\d)|\([^()]{0,40}\)){0,150}?\b(?:and|vs\.?|versus) (?:the )?(\d+)\s+(?:(?:[\w\'’/-]+\s+){0,3}?' + W
                       + r'\b|(?:in|to|with|received|were|was)\b)', re.I)
# planned wording around a candidate, and anywhere in a protocol abstract
_PLAN_PRE = re.compile(r'\b(?:will|aims? to|aimed to|intends? to|intended to|plans? to|planned|target(?:ed)?|'
                       r'expected to|anticipated|projected|sample size of)\b[^.;]{0,60}$', re.I)
_PLAN_POST = re.compile(r'^[^.;]{0,60}?\b(?:will|are being|is being|to be|(?:are|is) expected|(?:was|were|is|are) '
                        r'(?:planned|calculated|estimated|required|needed)(?! to (?:receive|undergo|have|start)))\b', re.I)
_PROTOCOL = re.compile(
    r'\bwill (?:be )?(?:\w+ )?(?:recruit|enrol|randomi|allocat|assign|includ)|\bthere will be\b'
    r'|\b(?:aims?|aimed|plans?|planned|intends?|intended|expects?|expected) to (?:recruit|enrol|randomi|includ)'
    r'|\bplanned (?:sample|enrol|recruit|number|total|size|\d)|\bof (?:a|the) planned\b'
    r'|\b(?:enrol(?:l)?ment|recruitment|sample size) target\b|\btarget (?:is|was|sample)\b'
    r'|\bexpected to (?:complete|be (?:enrolled|recruited|randomi))'
    r'|\b(?:are|is) being (?:randomly )?(?:recruited|enrolled|randomi|assigned|allocated)|\bto be randomi[sz]ed', re.I)
# "n =" that is a source population or parent cohort: "Kuopio Osteoporosis Study (n = 13100)"
_SOURCE_PRE = re.compile(r'(?:(?-i:\b(?:Study|Survey|Cohort|Register|Registry))(?:\s*\([A-Z]+\))?|\b(?:population|'
                         r'random sample|source|parent|registry|register|subgroup of|subsample of|drawn from)\b)'
                         r'[^.;]{0,80}?[(,]\s*$', re.I)
_SAMPLE_CALC_POST = re.compile(r'^\s*(?:\w+\s*)?,\s*(?:α|alpha|β|beta|power)\b', re.I)
_ARM_POST = re.compile(r'^\s*(?:\w+\s+)?(?:per|in each|each|for each|in both)\b', re.I)
# "n = 100 enrolled": the n = value names the total itself
_NEQ_TOTAL_POST = re.compile(r'^\s*\)?\s*(?:(?:were|was)\s+)?(?:enrolled|randomi[sz]ed|recruited)\b', re.I)
_ARM_PRE = re.compile(r'\b(?:groups?|arms?)\b[^.;]{0,100}$', re.I)


def _year(v):
    return 1900 <= v <= 2039


def _ok(t, m):
    """Rejection rules for a number match m whose digits are group 1."""
    s, e = m.span(1)
    v = int(m.group(1))
    pre, post = t[max(0, s - 40):s], t[e:e + 40]
    if v < 1 or (_year(v) and re.search(r'\b' + _TIME + r'\s*$', pre, re.I)):
        return False
    if _UNIT_AFTER.match(post) or _RANGE_AFTER.match(post) or _RANGE_BEFORE.search(pre) or _PRE_BAD.search(pre):
        return False
    if _SUBSET_POST.match(post) or _SHARE_POST.match(post):  # "6 of these children", "124 (52.8%) were boys"
        return False
    if _HEDGE_PRE.search(pre) and (_PRESENT_POST.match(post) or _BURDEN.search(_sentence(t, s))):
        return False
    if _BURDEN.search(_sentence(t, s)) or _planned(t, s, m.end()):
        return False
    return True


def _sentence(t, i, semicolon=True):
    """The sentence (or ';' clause) around position i; semicolon=False keeps ';' clauses together."""
    a = max(t.rfind('. ', 0, i), t.rfind('; ', 0, i) if semicolon else -1)
    b = t.find('. ', i)
    return t[a + 1:b if b >= 0 else len(t)]


def _planned(t, s, e):
    return bool(_PLAN_PRE.search(t[max(0, s - 80):s]) or _PLAN_POST.match(t[e:e + 80]))


def _noun_cands(t):
    raw = []
    for m in _iter_overlapping(_NOUN, t):
        if not _ok(t, m):
            continue
        between = re.split(r'[- ,]+', m.group(2).strip())
        if any(_BAD_WORD.match(w) for w in between if w):
            continue
        if _SCREEN_PRE.search(t[max(0, m.start(1) - 30):m.start(1)]) or _SCREEN_POST.match(t[m.end():m.end() + 40]):
            continue
        if _EVENT_POST.match(t[m.end():m.end() + 40]) or _attrition(t, m) or _in_arm(t, m) or _in_breakdown(t, m):
            continue
        raw.append(m)
    # parallel groups: both the first count and the one after "and" go ("350 women ... and 1416 women")
    second = {p for p in (_parallel(t, m) for m in raw) if p is not None}
    return [m for m in raw if _parallel(t, m) is None and m.start(1) not in second]


def _attrition(t, m):
    """'6 patients in the oat groups and 5 in the control group withdrew': a dropout count, unless a total
    verb comes first ('120 patients were randomized and 6 withdrew'). Completer counts stay as a fallback."""
    post = t[m.end():m.end() + 80]
    a = _ATTRITION.match(post)
    tp = _TOTAL_POST.match(post)
    return bool(a and (not tp or a.end() <= tp.end()))


def _in_arm(t, m):
    """'271 infants were included in DHA group', '10 patients in the metformin arm': the count of one arm."""
    post = t[m.end():m.end() + 80]
    tp = _TOTAL_POST.match(post)
    return bool(_IN_ARM.match(post[tp.end():] if tp else post))


def _in_breakdown(t, m):
    """'(6 males, 5 females, 0.2 g/kg)', '(44 males; 46 females)': a part of a breakdown in parentheses."""
    s = m.start(1)
    depth, o = 0, -1
    for i in range(s - 1, max(-1, s - 80), -1):  # the innermost "(" still open at s
        if t[i] == ')':
            depth += 1
        elif t[i] == '(':
            if depth == 0:
                o = i
                break
            depth -= 1
    if o < 0:
        return False
    c = t.find(')', s)
    inner = t[o + 1:c if 0 <= c < s + 120 else s + 120]
    return len(re.findall(r'(?<![\d.])\d+(?![\d.])', inner)) >= 2


def _parallel(t, m):
    """Start of another group count that follows in the same clause ("... and 123 to IDG"), else None."""
    p = _PARALLEL.match(t[m.end():m.end() + 200])
    if not p or re.search(r'\btotal of\s*$', t[max(0, m.start(1) - 12):m.start(1)], re.I):
        return None
    if re.search(r'\bamong (?:which|whom)|\bof (?:whom|which)|\bincluding\b', p.group(0), re.I):
        return None  # "200 patients ... among which 106 received X and 94 received Y": a breakdown
    tail = t[m.end() + p.end(1):m.end() + p.end(1) + 60]
    if _NOT_TOTAL_POST.match(tail) or re.match(r'\s+of\b', tail):
        return None
    return m.end() + p.start(1)


def _iter_overlapping(rx, t):
    """Every match of rx starting at each number, so a rejected candidate does not hide a later one."""
    pos = 0
    while True:
        m = rx.search(t, pos)
        if not m:
            return
        yield m
        pos = m.start(1) + 1


def _is_total(t, m):
    s = m.start(1)
    if _NOT_TOTAL_PRE.search(t[max(0, s - 10):s]):
        return False
    post = t[m.end():m.end() + 60]
    tp = _TOTAL_POST.match(post)
    nt = _NOT_TOTAL_POST.match(post)
    if nt and (not tp or nt.end() <= tp.end()):
        return False  # a completer / screening word comes before (or without) the total verb
    return bool(tp or _TOTAL_PRE.search(t[max(0, s - 30):s]))


def _neq_cands(t):
    """'n =' values that are the whole sample: not an arm, a source population or a sample-size calculation."""
    ms = list(_NEQ.finditer(t))
    per_group = {i for i, m in enumerate(ms) if _ARM_POST.match(t[m.end():m.end() + 30])}
    out = []
    for i, m in enumerate(ms):
        s, e = m.start(), m.end()
        pre = t[max(0, s - 110):s]
        if _SOURCE_PRE.search(pre) or _SAMPLE_CALC_POST.match(t[e:e + 30]) or _planned(t, s, e):
            continue
        if _NEQ_TOTAL_POST.match(t[e:e + 30]):  # "n = 100 enrolled, n = 69 completers"
            out.append(m)
            continue
        # another "n =" close by (a "per group" one does not count) means these are arms
        near = [o for j, o in enumerate(ms) if j != i and j not in per_group
                and _sentence(t, o.start(), False) == _sentence(t, s, False)]
        if near or i in per_group or _ARM_PRE.search(pre):
            continue
        out.append(m)
    return out


def _totals(t, nouns):
    out = [m for m in nouns if _is_total(t, m)]
    for i, rx in enumerate(_BARE_TOTAL):
        for m in _iter_overlapping(rx, t):
            s = m.start(1)
            if i == _OF_TOTAL:  # "16 out of 40 recruited": the "of" and "out of" rules do not apply
                if _planned(t, s, m.end()):
                    continue
            elif not _ok(t, m):
                continue
            if i != _OF_TOTAL and _NOT_TOTAL_PRE.search(t[max(0, s - 10):s]):
                continue
            if _parallel(t, m) is not None or _in_arm(t, m):
                continue
            out.append(m)
    return sorted(out, key=lambda m: m.start(1))


def trial_n(ab: str) -> int | None:
    """Total participants stated in a trial abstract, or None when none is stated."""
    if not ab:
        return None
    t = prep(ab)
    nouns = _noun_cands(t)
    totals = _totals(t, nouns)
    if _PROTOCOL.search(t):
        return int(totals[0].group(1)) if totals else None
    neq = _neq_cands(t)
    default = int(neq[0].group(1)) if neq else (int(nouns[0].group(1)) if nouns else None)
    if totals:
        v = int(totals[0].group(1))
        if default is None or v >= default:
            return v
    return default
