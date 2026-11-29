"""Total participant count of a single trial, read from its abstract (v4, 2026-11-29).

Truth (dataset convention): the total randomized/enrolled in THIS trial or report if stated, else the
stated overall participant count of this trial/report; None when only per-arm or subgroup counts are
given (never summed), only a planned/target size, two separate trials with no combined total, or no
count. For an ancillary study of a larger parent trial, the study's own count wins.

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

v3 changes (2026-11-29), all general rules (none keyed to a PMID):
 - prep: every Unicode space (U+2000-U+200A, U+202F, U+205F) is a space, so "21 315" joins; a
   heading glued to a count before a participant noun gets a space ("Methods40 individuals").
 - Participant nouns: sports players, veterans, recipients, survivors, (non-)smokers, workers, donors,
   families, caregivers, nationality nouns, "in-patients" ...; up to four words (hyphenated words and a
   lettered parenthetical allowed) between count and noun; "healthy" counts only as a noun on its own.
   Words between may not be numbers, units, event, cluster/site, place or study words, prepositions
   or auxiliaries ("2 trials on patients", "3 centres were", "patients will be").
 - Abbreviation nouns ("in 20 PMW (", "included 27 PwMS who", "125 BCS (n = ...)") after in/of/
   included/enrolled... or a sentence start, when followed by "(", punctuation or a verb.
 - Totals: any noun (up to 8 words) followed by were + randomized/enrolled/recruited/included/
   allocated/assigned/studied, or by consented/volunteered/participated/took part/entered/gave consent/
   underwent randomization ("80 active RMS were prospectively enrolled", "49 consented");
   active verbs ("We enrolled 15", "trial enrolling 2157 Europeans", "included 106 ... adults");
   "Total enrolment was 40"; "randomised 82.3% (144/175)"; "(120; Rome II) were recruited";
   "... and 15 were randomized"; "Of the N recruited" (not after cohort/sample/pool of);
   "Eight of 45 patients were excluded" -> 45; a share before the verb is skipped
   ("87 patients (81%) randomized", "Fifty-six (78%) participants were randomized").
 - Pools lose to a smaller total: a default count that was screened, assessed, approached, examined,
   invited, contacted, identified, eligible or met criteria (within the next 150 chars) or follows
   screened/assessed/from, gives way to the first randomized/enrolled/consented total.
 - Own sample: a count right after "this/the present study (was conducted) with/in/included" wins over
   everything ("VITAL ... 25871 ... This study was conducted with 1054 participants" -> 1054);
   "a subsample of participants (n = 104)" is kept (only "subgroup of" n = values are dropped).
 - "n =": the first n = of a sentence whose later n = values add up to 85-100% of it is the total
   ("(n=30) ... curcumin (n=15) ... placebo (n=15)" -> 30; "(n = 45) or placebo (n = 45)" stays None);
   an n = followed by "and 43" or named after control/placebo/intervention is an arm.
 - Not n: a label before the count ("CECT 7347", "TRILOGY 2", "group 1, 60", "day (D) 1"); a count
   followed by "(x%)" in a result unless a total verb follows; counts followed by withdrawn/excluded/
   did not complete; arms named after the count ("54 infants (LGG group", "from zinc group",
   "to each group"); "control cohort of 30"; "a subset of 10"; the second of "N adj and M adj noun";
   a count in parentheses restating a group ("232 mothers (273 infants)"); breakdown brackets are
   matched properly (nested "(" and "[").
 - Parallel groups: "and M" pairs with the nearest preceding count, not with an earlier total ("66
   patients with 43 ... and 23 ...", doses/durations ignored); "N patients and 7 received" is a subset.
 - Planned wording: "to be" only before randomized/enrolled/recruited...; "power" marks a sample-size
   sentence; protocol wording adds "projected to enrol", "the plan is to (randomly) select", "this
   trial will compare/test/..."; past-tense targets ("target was", "intended/aimed to enrol") are no
   longer protocol markers, so the actual count is used. Burden phrases ("each year") only reject when
   the sentence has no total verb.
 - Two studies: totals inside sentences labelled "In Protocol/Study/Trial/Experiment/Part 1 ... 2" with
   different values -> None.

v4 changes (2026-11-29), all general rules (none keyed to a PMID), driven by the blind holdout dev2_truth.json:
 - prep: a thousands group followed by a comma joins ("n = 3,614, aged" -> 3614); "2 × 2" becomes "2x2"
   (a design, never a count); "vs.", "e.g.", "i.e.", "al.", single initials do not end a sentence.
 - Not n: a count followed by million/billion/thousands (a multiplier) or "points"; "remaining N",
   "except in N"; "subpopulation/subsample of N" (incl. "in a subpopulation of N randomized");
   results counts ("93 participants receiving CEE were diagnosed", "43 infants who were zinc deficient",
   "Three women reported", "263 participants had a DXA", "were classified as"); arm counts named after the
   noun or before the total verb ("76 persons (control group)", "36 patients in the X group and 35 ... were
   enrolled", "8 infants ... served as control", "(HM reference)", "were assigned to the yogurt arm" unless
   the clause names an alternative with "or"); "control"/"placebo" between count and noun; cluster nouns
   (homes, units, classes ...) are not participants.
 - Parallel groups: "and in 5 healthy subject", "and 19 without", ", and 17 a formula" (elliptical arm);
   a funnel is not parallel ("168 patients enrolled and 156 were randomly assigned").
 - n =: a "Study participants (n = 68)" is not a named cohort (a named Study needs a capitalised word before
   it); "3-parallel-arm study (N = 184)" is not an arm label; ITT n = is the total; n = values inside the
   breakdown bracket of a count are parts ("Forty-seven women (...; Cr, n = 23; Pl, n = 24)"); n = in an
   extension-phase sentence, after "main/original trial", or after a sub-cohort / subgroup analysis /
   per-protocol / completers phrase is a subset (a sub-cohort n = is kept when it is the only count).
 - Recall: more participant nouns (undergraduates, climbers incl. "rock-climbers", gravidae, hypertensives,
   alcoholics, diabetics, cows ...); "birth weight" and "cigarette smokers" between count and noun; a single
   initial ("H. pylori-infected"); "each of N"; "were evaluated" is a sample unless eligibility/criteria
   follow; "and controls" only marks case-control after "N cases"; "(randomly) divided" is a total verb;
   active verbs reach over "from the community" and place lists ("recruited ... 1729 U.K., Singapore, and
   New Zealand women"); "The study group was/consisted of N"; "N of M completed/finished/died" -> M;
   "Of N included" -> N; "randomly assigned 63 TCS to".
 - Own sample (wins over everything): a sentence-start "A (adj) subset/subgroup/subsample of N";
   "N (total cohort)"; "samples/data were available for N" (not outcome/follow-up data).
 - Randomized beats enrolled/recruited: the first total tied to randomization ("were randomized",
   "Of 93 randomized participants") wins over an earlier non-randomized total or a larger default, unless the
   clause names only one arm ("were randomized to receive zinc").
 - Several trials pooled ("N participants in the STEP 1, 2, and 3 trials", "(N = 2339) ... (N = 584) trials")
   -> None. Two labelled studies where only one sentence says randomized -> that study's count.
 - From spot checks of v4 != v3 outside the labelled sets: a count inside a breakdown bracket right after
   another count ("31 GHD (8.7 years, 18 boys) children") is never a total; "randomized order/sequence" is not
   randomization; protocols/occasions/conditions/treatments are not participants; "score of N", "groups, each
   of N"; an n = followed by a bare list ("n = 2169, 3548, and 192") is an arm list, but "n = 80, 81% female"
   is not; an n = after "participants who / patients taking ..." is a subgroup; "recruited 142 (22%)
   participants" is a total; "(4 patients, 11.43%)" is a result share; "randomized to the X arm ... and the Y
   arm" names all arms; follow-up data or "available for N of M" is not the report sample.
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
    t = re.sub(r'(?<![\d,.])(\d{1,3})(?: (\d{3}))+(?!\d|,\d|\.\d)', lambda m: m.group(0).replace(' ', ''), t)
    return re.sub(r'(?<![\d,.])\d{1,3}(?:,\d{3})+(?!\d|,\d|\.\d)', lambda m: m.group(0).replace(',', ''), t)


def prep(ab):
    t = re.sub('[\u00a0\u2000-\u200a\u202f\u205f\u3000]', ' ', ab)
    # "design.240 high school students", "registry.42 women": a sentence end glued to a count
    t = re.sub(r'(?<=[A-Za-z)\]])\.(?=\d+ [A-Za-z])', '. ', t)
    t = join(digits(t))
    # "Methods40 individuals with PD": a heading glued to a count that is followed by a participant noun
    t = _GLUED.sub(' ', t)
    t = re.sub(r'\b(\d+) \((\1)\)', r'\1', t)  # "Two-hundred and fourteen (214)" -> "214"
    # "Seventy 18-60 years old patients", "67 <6 months old infants": an age phrase, one word
    t = re.sub(r'(?:[<>≤≥]\s*)?\b\d+(?:\s*(?:-|–|to)\s*\d+)?[- ](?:years?|yrs?|yr|y|months?|mo|weeks?|wk|days?)'
               r'[- ]old\b', 'years_old', t, flags=re.I)
    t = re.sub(r'(?<=\d) ?[×x] ?(?=\d)', 'x', t)  # "2 × 2 factorial": a design, not a count
    # "type 2 diabetic patients", "phase 3", "grade 1": the digit is a label, never a count
    return re.sub(r'\b(type|phase|grade|stage|class|step|level|tier|wave|part|cycle)\s+(\d+|[IV]+)\b',
                  r'\1_\2', t, flags=re.I)


# ---------------------------------------------------------------- patterns
W = (r'(?:participants|patients|subjects|adults|men|women|volunteers|individuals|children|athletes|'
     r'people|persons|infants|adolescents|elderly|residents|students|pregnant women|mothers|cases|'
     r'older adults|healthy(?![\s-]+[a-z])|youths?|newborns|neonates|girls|boys|outpatients|inpatients|males|females|'
     r'pairs|dyads|players|footballers|runners|cyclists|swimmers|rowers|triathletes|sprinters|wrestlers|'
     r'veterans|recipients|survivors|smokers|workers|employees|nurses|soldiers|cadets|donors|'
     r'couples|families|caregivers|twins|teenagers|seniors|elders|respondents|users|drinkers|schoolchildren|'
     r'pupils|toddlers|preschoolers|kids|babies|humans|caucasians|europeans|americans|africans|asians|'
     r'hispanics|latinos|chinese|japanese|koreans|indians|australians|canadians|'
     r'undergraduates|graduates|trainees|recruits|climbers|gravidae|primigravidae|parturients|hypertensives|'
     r'alcoholics|diabetics|insomniacs|asthmatics|epileptics|cows|heifers|calves|ewes|sows|piglets|horses|dogs|'
     r'trainees|controls(?=\s*\())')
UNIT = (r'(?:mg|g|kg|mcg|ug|µg|μg|ng|pg|iu|ui|ml|l|dl|mmol|µmol|μmol|nmol|mol|micromol|mumol|nanomol|millimol|pmol|meq|kcal|cal|kj|lux|hz|'
        r'bpm|mmhg|mm|cm|m|km|min|mins|minutes?|s|sec|seconds?|h|hr|hrs|hours?|d|days?|wk|wks|weeks?|'
        r'mo|months?|y|yr|yrs|years?|grams?|milligrams?|micrograms?|kilograms?|units?|percent|'
        r'steps|points?|times|daily|per|twice|once|capsules?|tablets?|caps|tabs|pills?|softgels?|sachets?|'
        r'doses?|servings?|drops?|puffs?|cups?|glasses|portions?|meals?|sessions?|bouts?|reps?|sets?|'
        r'cigarettes?|drinks?|beats?|kilocalories|calories|ppm|ppb|millions?|billions?|thousands|lakhs?|crores?)')
# event words between a count and the noun: "224 new cases", "500000 deaths in children"
EVENT = (r'(?:deaths?|events?|episodes?|births?|lives|groups?|arms?|trials|studies|centres|centers|sites|'
         r'clusters?|hospitals|clinics|schools|villages|practices|wards|communities|households|countries|'
         r'cities|regions|states|provinces|districts|homes|units|teams|classes|classrooms|facilities|towns|protocols|occasions|conditions|treatments|'
         r'on|in|into|with|of|for|to|from|at|by|among|were|was|who|which|that|than|after|before|during|'
         r'will|would|be|being|been|is|are|not|did|does|do|rcts?|including|comprising|such|like|taxa|species|genera)')
NUM = r'(?<![\w.,/\-–])([1-9]\d*)(?![\d]|[.,]\d)'
_NOUN = re.compile(NUM + r'(?:,(?= years_old))?\s+(?:\([^()]{0,20}[A-Za-z][^()]{0,20}\)\s+)?((?:(?:[\w\'’/]+-)*(?:[\w\'’/]+|(?-i:[A-Z])\.),?\s+'
                   r'(?:\([^()]{0,30}[A-Za-z][^()]{0,30}\)\s+)?){0,4}?)(?:non-?|in-|out-|[a-z]+-)?' + W + r'\b', re.I)
# "in 20 PMW (mean age", "125 BCS (n = 60 I; n = 65 C) completed": an abbreviation names the participants
_NOUN_ACR = re.compile(r'(?:\b(?:in|of|on|among|included|enrolled|recruited|randomi[sz]ed|studied|evaluated|treated|'
                       r'recruiting|enrolling|including|involving)\s+|^|[.;:]\s+)' + NUM + r'\s+((?:[a-z][a-z-]*(?<!ed)\s+){0,2}?)' + r'(?-i:(?!RCTs?\b|SNPs?\b|IU\b|CFU\b|MET\b)[A-Z][A-Za-z]{0,3}[A-Z]s?)'
                       r'(?![\w-])(?=\s*[(,.;]|\s+(?:who|with|were|was|and|in|from|at|aged|participated|completed|'
                       r'received|underwent|had)\b)')
_GLUED = re.compile(r'(?<=[a-z]{2})(?=\d+ (?:[\w-]+ ){0,3}?' + W + r'\b)')
_NEQ = re.compile(r'\b[nN]\s?=\s?(\d+)')
_TIME = r'(?:in|since|from|during|between|until|by|after|before|of|and|to|year|years|,)'
_PRE_BAD = re.compile(
    r'(?:\baged?|\bage of|\bages|\bdoses? of|\bdoses?|\bat|\bday|\bdays|\bweek|\bweeks|\bmonth|\bmonths|'
    r'\byear|\bvisit|\bfigure|\bfig\.?|\btable|\bsection|\bscores?(?: of)?|\bbmi|\bversion|\bno\.?|\bnumber|#|'
    r'\btotal of \d+ (?:mg|g|iu)\b.*?|\bremaining|\bexcept(?: in| for)?|\bexclu\w+(?: of)?|\bwithdr\w+(?: of)?|\blost|\bloss of|\bdeaths? of|'
    r'\bper|\bevery|\d\s*(?:of|/)|\bout of|\bgroups of|(?<!study )\bgroup (?:included|comprised|consisted of|contained|had)|'
    r'\bgroups?,? each of|\beach (?!of\b)\w+,?(?: approximately| about| around)?|\b(?:usd|eur|gbp|us\$|cad|aud)|[$€£]|'
    r'(?-i:\b(?:Group|Arm|Study|Trial|Cohort|Experiment))|\b(?:group|arm)\s*(?:\d{1,2}|[a-h]|[ivx]{1,3})\s*[,:)]|'
    r'\b(?:control|comparison|reference|historical) (?:cohort|group|sample) of|\bsub(?:set|group|population|sample) of)\s*[:(]?\s*$', re.I)
# "14 female and 18 male", "14 metformin-treated (500 mg bid) and 15": another count, then "and" (never summed)
_AND_BEFORE = re.compile(r'(?<![\w.,/-])\d+\s+(?:\([^()]{0,30}\)\s+|(?!(?:were|was|had|have)\b)[A-Za-z][\w-]*\s+){1,2}(?:and|or)\s+$')
# a count right after an upper-case label is part of the label: "CECT 7347", "DSM 17938", "TRILOGY 2"
_LABEL_PRE = re.compile(r'(?-i:\b(?!RCTs?\b)[A-Z][A-Z0-9]{2,})\s$')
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
_TOTAL_VERB = (r'(?:randomi[sz]ed|enrolled|recruited|entered|(?:randomly )?(?:assigned|allocated|divided)|studied|'
               r'included(?! in (?:the |this |our )?(?:\w+ )?analys)|consented|gave (?:\w+ ){0,2}?consent|'
               r'volunteered|participated|took part|underwent randomi[sz]ation)')
# total verbs that need no "were": "49 consented to take part", "11 women participated"
_INTRANS = r'(?:consented|gave (?:\w+ ){0,2}?consent|volunteered|participated|took part|entered|underwent randomi[sz]ation)'
# the same verbs in the active voice before the count: "We enrolled 15", "trial enrolling 2157"
# an abbreviation that names the participants: "20 PMW", "27 PwMS", "80 active RMS"
_ACRONYM = r'(?-i:\b(?!RCTs?\b|SNPs?\b)[A-Z][A-Za-z]{0,3}[A-Z]s?)\b'
_ACTIVE_VERB = (r'(?:randomi[sz](?:ed|ing)|enroll?(?:ed|ing)|recruit(?:ed|ing)|includ(?:ed|ing)|studied|'
                r'randomly (?:assigned|allocated))')
_TOTAL_PRE = re.compile(r'(?:\btotal of|\bin total,?|\baltogether,?|\b' + _ACTIVE_VERB + r'(?: and \w+(?: \w+)?)?)'
                        r'\s+(?:(?:a|an|the|of)\s+)?$', re.I)
_TOTAL_POST = re.compile(r'^[^.;,\d]{0,40}?\b(?:(?:were|was|had been|have been)\s+(?:\w+\s+){0,2}?)?'
                         + _TOTAL_VERB + r'\b', re.I)
_TOTAL_POST_LONG = re.compile(r'^(?:[^.;]|\.(?=\d)){0,110}?\b(?:were|was)\s+(?:\w+\s+){0,2}?' + _TOTAL_VERB + r'\b', re.I)
_IN_ARM = re.compile(r'^\s*\(?(?:controls?|placebo)\b|^[^.;]{0,60}?\bserved as (?:the )?control|^\s*to the (?:[\w-]+ ){0,2}?(?:group|arm)\b(?![^.]{0,200}?\b(?:or|versus|vs|and (?:the|to|a|an))\b)|^\s*(?:in|of|from) (?:the|each|one|either) (?:[\w-]+ ){0,2}?(?:group|arm)s?\b'
                     r'|^\s*(?:in|from) (?!an? )(?:[\w-]+ ){1,2}(?:group|arm)\b|^\s*(?:in|to|into|for) each\b'
                     r'|^\s*\((?:[A-Za-z][\w-]*\s+){0,2}(?:group|arm)(?:\s+[A-Z0-9]{1,2})?[),;]'
                     r'|^\s*(?:[\w-]+\s+){0,4}\((?:[A-Z]{1,4}[- ])?(?:reference|control|placebo)(?: group)?\)', re.I)
# counts with no participant noun, only used as totals
_BARE_TOTAL = [re.compile(p, re.I) for p in (
    # "120 were randomized", "of whom 401 were randomly assigned", "(466) were randomized", "200 were included and
    # randomised", "screened and 15 were randomized", "49 consented to take part", "(120; Rome II) were recruited"
    r'(?:^|[.;:(,]\s*|\btotal of\s+|\bof (?:whom|which)\s+|\band\s+)' + NUM + r'(?:[;,][^().]{1,30})?\)?\s+'
    r'(?:\([^()]{1,30}\)\s+)?(?:[a-z]+\s+)?(?:of (?:whom|which)\s+)?(?:(?:were|was)\s+(?:\w+\s+(?:and\s+)?)?'
    + _TOTAL_VERB + r'|' + _INTRANS + r')\b',
    # "enrolled 60.", "randomized 48 and ...", "included 27 PwMS who", "enrolling 2157 Europeans aged"
    r'\b' + _ACTIVE_VERB + r'(?: from (?:the )?(?-i:[a-z]+))?\s+' + NUM + r'(?:\s*\(\d[\d.]*\s*%\))?(?=\s*(?:[.,;)]|and\b|in\b|into\b|to\b)|((?:,?\s+[\w\'’-]+\.?){1,7}?)'
    r'(?=\s*(?:[,.;(]|who\b|with\b|aged\b|from\b|at\b|between\b|in\b|to\b|into\b)))',
    # "We recruited 147 evaluable of a planned 250"
    r'\b(?:randomi[sz]ed|enrolled|recruited|included)\s+' + NUM + r'\s+(?:\w+\s+)?of (?:a|the) (?:planned|target(?:ed)?|intended|anticipated)\b',
    # "We randomised 82.3% (144/175) of those recruited"
    r'\b(?:randomi[sz]ed|enrolled|recruited|included)\s+\d+(?:\.\d+)?\s*%\s*\(' + NUM + r'\s*/\s*\d+\)',
    # "Total enrolment was 40"
    r'\btotal (?:enrol(?:l)?ment|recruitment|sample(?: size)?|number of (?:participants|patients|subjects)|'
    r'study population) (?:was|were|of|comprised)\s+' + NUM + r'(?![\w%]|\s*(?:%|percent))',
    # "The study group was 114 of MS patients", "Study group consisted of 105 pregnant women"
    r'\bstudy (?:group|population|sample|cohort) (?:was|were|consisted of|comprised|included|involved)\s+(?:of\s+)?' + NUM + r'(?![\w%]|\s*(?:%|percent))',
    # "80 active RMS were prospectively enrolled": any noun, up to 8 words, then a total verb
    NUM + r'((?:\s+(?:\([^()]{1,30}\)|[^\s.;:,()]+)){1,8}?)\s+(?:(?:were|have been|had been)\s+(?:\w+\s+){0,2}?)?'
    + _TOTAL_VERB + r'\b',
    # "150 (total cohort) of an eligible population of 183"
    NUM + r'\s*\((?:the )?(?:total|whole|entire|full) (?:cohort|sample|population|study population)\)',
    # "Of the 200 recruited, 185 participants ..."
    r'(?<!cohort )(?<!sample )(?<!pool )\bof (?:the |all |all the )?' + NUM + r'\s+(?:\w+\s+)?(?:recruited|randomi[sz]ed|enrolled|consented|included|'
    r'randomly (?:divided|assigned|allocated))\b',
    # "Eight of 45 patients were excluded": the whole the dropouts came from
    r'\b\d+\s+(?:\(\d[\d.]*\s*%\)\s+)?(?:of|out of) (?:the |all )?' + NUM + r'\s+(?:[\w-]+\s+){0,3}?(?:(?:were|was)\s+'
    r'(?:excluded|withdrawn|lost)|withdrew|dropped out|discontinued|completed|finished|died)\b')]
_OF_TOTAL = (8, 9)  # "Of the N recruited", "8 of 45 ... excluded": exempt from the "of" rules
_FREE_WORDS = (1, 6)  # patterns with free words (group 2) that must pass the between-words check

# a count after "of" ("Of 1361 assessed") is a pool, not the total ("a total of" excepted)
_NOT_TOTAL_PRE = re.compile(r'(?<!total )\bof\s*$', re.I)
# completer, analysed and screening counts are never the randomized total
_NOT_TOTAL_POST = re.compile(r'^[^.;]{0,40}?\b(?:complet|analy[sz]|finish|remain|drop|withdr|lost|excluded|'
                             r'screen|assessed|evaluated|eligib|approached|contacted|invited|declin)', re.I)
# screening pools are never the sample: "We screened 300 patients", "900 patients were evaluated"
_SCREEN_PRE = re.compile(r'\bscreen(?:ed|ing)\s+(?:a total of\s+)?$', re.I)
_SCREEN_POST = re.compile(r'^[^.;]{0,30}?\b(?:(?:were|was)\s+)?(?:screened|assessed for eligibility|'
                          r'approached|contacted|invited|declined)\b|^\s*(?:were|was) evaluated\b(?=(?:[^.;]|\.(?=\d)){0,160}?(?:eligib|inclusion|criteria|screen))', re.I)

# ---- counts that are not the sample
# "796 women experienced a confirmed CVD event", "300 lung cancer cases and matched controls"
_EVENT_POST = re.compile(r'^\s*(?:who|that)\s+(?:were|was) (?:\w+ )?deficient\b'
                         r'|^\s*(?:(?:receiving|taking|treated with|given|on|from)\s+(?:[\w-]+\s+){1,2})?'
                         r'(?:experienced|developed|died|suffered|sustained|reported|achieved|responded|'
                         r'(?:were|was|had been|have been) (?:\w+ )?(?:diagnosed|deficient)|(?:were|was) (?:classified|categori[sz]ed) as|'
                         r'had (?:a|an|at least|no|any)\b)', re.I)
_CASECTRL_POST = re.compile(r'^\s*and (?:\w+ )?controls\b', re.I)  # only after "N cases" 
# background burden: "an estimated 370000 children die", "approximately 64000 men and women are HIV positive"
_HEDGE_PRE = re.compile(r'(?:\bapproximately|\ban estimated|\bestimated|\bnearly|\baround|\broughly|\bsome|[~∼])\s*$', re.I)
_PRESENT_POST = re.compile(r'^\s*(?:[\w-]+\s+){0,3}?(?:are|die|dies|live|suffer)\b', re.I)
_BURDEN = re.compile(r'\b(?:each|every|per) year\b|\bannually\b|\bper annum\b', re.I)
_ATTRITION = re.compile(r'^[^.;]{0,60}?\b(?:withdrew|dropped out|discontinued|did not complete|(?:were|was) (?:lost|withdrawn|excluded))\b', re.I)
# one of several parallel groups: "... to TRE and 123 to IDG", "350 women with GDM and 1416 women ..."
_PARALLEL = re.compile(r'^(?:[^.;:(),]|,(?= and \d+ an? )|(?<=\d)\.(?=\d)|\([^()]{0,40}\)){0,150}?\b(?:and|vs\.?|versus) (?:the |in )?(\d+)\s+(?:without\b|(?:[\w\'’/-]+\s+){0,3}?(?:subject|controls?|a|an|' + W[3:]
                       + r'\b|(?:in|to|with|received|were|was)\b)', re.I)
# planned wording around a candidate, and anywhere in a protocol abstract
_PLAN_PRE = re.compile(r'\b(?:will|aims? to|aimed to|intends? to|intended to|plans? to|planned|target(?:ed)?|'
                       r'expected to|anticipated|projected|sample size of)\b[^.;]{0,60}$', re.I)
_PLAN_POST = re.compile(r'^[^.;]{0,60}?\b(?:will|are being|is being|power|to be (?:randomi|enrol|recruit|includ|allocat|assign|screen)\w*|(?:are|is) expected|(?:was|were|is|are) '
                        r'(?:planned|calculated|estimated|required|needed)(?! to (?:receive|undergo|have|start)))\b', re.I)
_PROTOCOL = re.compile(
    r'\bwill (?:be )?(?:\w+ )?(?:recruit|enrol|randomi|allocat|assign|includ)|\bthere will be\b'
    r'|\b(?:aims?|plans?|planned|intends?|expects?|expected|projected) to (?:recruit|enrol|randomi|includ)'
    r'|\b(?:plan|aim|goal|objective) is to (?:\w+ )?(?:select|recruit|enrol|randomi|includ)'
    r'|\b(?:this|the|our) (?:[\w-]+ )?(?:trial|study) will (?:compare|assess|evaluate|test|examine|investigate|determine)'
    r'|\bplanned (?:sample|enrol|recruit|number|total|size|\d)|\bof (?:a|the) planned\b'
    r'|\b(?:enrol(?:l)?ment|recruitment|sample size) target\b|\btarget (?:is|sample size is)\b'
    r'|\bexpected to (?:complete|be (?:enrolled|recruited|randomi))'
    r'|\b(?:are|is) being (?:randomly )?(?:recruited|enrolled|randomi|assigned|allocated)|\bto be randomi[sz]ed', re.I)
# pools: "assessed 134 ... for eligibility", "From 1248 patients pre-screened", "745 patients ... were approached"
_POOL_PRE = re.compile(r'(?:\b(?:screen|pre-?screen|assess|approach|examin|invit|contact|identifi)\w*|^|[.;]\s*from|\bfrom)'
                       r'\s+(?:a total of\s+|the\s+|all\s+)?$', re.I)
_POOL_POST = re.compile(r'^(?:[^.;]|\.(?=\d)){0,150}?\b(?:(?:were|was)\s+(?:\w+\s+)?(?:screened|pre-?screened|assessed|approached|'
                        r'examined|invited|contacted|identified|evaluated|considered|interviewed)|for eligibility|'
                        r'eligible|met (?:the )?(?:\w+ )?criteria)\b', re.I)
# the report's own sample: "This study was conducted with 1054 participants", "the present analysis included 312"
_OWN_PRE = re.compile(r'(?:^|[.;]\s+)(?:a|the) (?:[\w-]+ )?sub(?:set|group|sample) of\s*$|\b(?:this|the present|the current|our) (?:[\w-]+ ){0,2}?(?:study|analysis|sub-?study|'
                      r'investigation|report)\b(?: (?:was|is))?(?: (?:conducted|performed|carried out))?'
                      r'(?: (?:with|in|on|among|of|includ(?:ed|es)|compris(?:ed|es)|enroll?(?:ed|s)))(?: a total of| the)?\s*\(?\s*(?:[nN]\s?=\s?)?$', re.I)
# "n =" that is a source population or parent cohort: "Kuopio Osteoporosis Study (n = 13100)"
_SOURCE_PRE = re.compile(r'(?:(?-i:\b[A-Z][\w\'-]*\s+(?:Study|Survey|Cohort|Register|Registry))(?:\s*\([A-Z]+\))?|\b(?:population|'
                         r'random sample|source|parent|main (?:trial|study)|original (?:trial|study)|registry|register|subgroup of|drawn from)\b)'
                         r'[^.;]{0,80}?[(,]\s*$', re.I)
_SAMPLE_CALC_POST = re.compile(r'^\s*(?:\w+\s*)?,\s*(?:α|alpha|β|beta|power)\b', re.I)
_ARM_POST = re.compile(r'^\s*(?:\w+\s+)?(?:per|in each|each|for each|in both)\b', re.I)
# "n = 100 enrolled": the n = value names the total itself
_NEQ_TOTAL_POST = re.compile(r'^\s*\)?\s*(?:(?:were|was)\s+)?(?:enrolled|randomi[sz]ed|recruited)\b', re.I)
# "n = 30) were randomly categorized / divided / allocated": the whole population before it is split
_NEQ_WHOLE_POST = re.compile(r'^\s*[)\]]\s*(?:(?:were|was)\s+(?:\w+\s+){0,2}?(?:randomi[sz]ed|divided|allocated|assigned|'
                             r'categori[sz]ed|enrolled|recruited|included|split|stratified)|underwent randomi)', re.I)
# "(n=44 and 43 in the curcumin and control group)": a list of arms
_NEQ_LIST_POST = re.compile(r'^\s*(?:(?:and|or|vs\.?|versus)\s*\d|,\s*\d+\s*(?:,|and\b|or\b))', re.I)
# "For the control patients (n=25)": an arm named before it
_ARM_WORD_PRE = re.compile(r'\b(?:control|placebo|intervention|treatment|treated|experimental|active|sham)\b'
                           r'(?:\s+[\w-]+){0,2}\s*[(\[,]\s*$', re.I)
# the analysis set that is the randomized total
_ITT_PRE = re.compile(r'(?:intention[- ]to[- ]treat|\b(?-i:m?ITT)|full analysis)(?: (?:population|set|analys[ie]s|cohort|sample))?'
                      r'\s*[(\[,:]?\s*$', re.I)
# an n = inside the brackets right after a participant count is part of its breakdown
_NEQ_BREAKDOWN_PRE = re.compile(r'(?<![\w.,])\d+(?!\s?-?\s?' + UNIT + r'\b)\s+(?:[\w-]+\s+){0,4}?(?:[a-z]+-)?' + W + r'\s*[(\[](?:[^()\[\]]|\([^()]*\))*$', re.I)
# the report's own sample stated without a participant noun
_OWN_BARE = [re.compile(p, re.I) for p in (
    NUM + r'\s*\((?:the )?(?:total|whole|entire|full) (?:cohort|sample|population|study population)\)',  # "150 (total cohort)"
    # "Serum samples were available for 396 (95.0%) of the original trial", "data were available ... for 1173 participants"
    r'(?<!follow-up )(?<!follow up )\b(?:data|samples?|measurements|specimens|records)\b(?:(?!outcome|follow)[^.;]){0,30}?\b(?:were|was) available\b[^.;\d]{0,60}?\bfor\s+' + NUM + r'(?!\s*,\s*\d|\s+of (?:the )?\d)')]
# several trials pooled: "3377 participants in the STEP 1, 2, and 3 trials", "SCALE ... (N = 2339) and SCALE Diabetes (N = 584) trials"
_POOLED = re.compile(r'(?<![\w.,])\d+\s+(?:[\w-]+\s+){0,2}?' + W + r'\s+(?:in|from|across|of) (?:the )?'
                     r'(?:[\w-]+[ _])?\d+(?:, ?\d+)*,? (?:and|or) \d+ trials\b|\([nN]\s?=\s?\d+\)\s+trials\b', re.I)
# "A subset of 46 participants with prediabetes", "A representative subsample of 200": the report's own sample
_OWN_SUB = re.compile(r'(?:^|[.;]\s+)(?:a|the) (?:[\w-]+ )?sub(?:set|group|sample) of\s*$', re.I)
_SUB_PRE = re.compile(r'\bsub[- ]?(?:cohort|group|set|sample)\s*[(\[,]\s*$'
                      r'|\b(?:subgroup|sub-?analysis|per[- ]protocol|completers?)\b[^.;()]{0,80}[(\[,]\s*$'
                      # "in participants who increased metformin (n = 1894)", "for patients taking antidepressants (N = 4)"
                      r'|\b(?:in|among|for) (?:the |those )?(?:participants|patients|subjects|individuals|those|women|men) '
                      r'(?:who|taking|receiving|with)\b[^.;()]{0,80}[(\[,]\s*$', re.I)
_ARM_PRE = re.compile(r'(?<![\w-])(?:groups?|arms?)\b[^.;]{0,100}$', re.I)


def _year(v):
    return 1900 <= v <= 2039


def _ok(t, m, pre=True, share=True):
    """Rejection rules for a number match m whose digits are group 1 (pre=False skips the word-before rules)."""
    s, e = m.span(1)
    v = int(m.group(1))
    before, post = t[max(0, s - 40):s], t[e:e + 40]
    if v < 1 or (_year(v) and re.search(r'\b' + _TIME + r'\s*$', before, re.I)):
        return False
    if _UNIT_AFTER.match(post) or _RANGE_AFTER.match(post) or _RANGE_BEFORE.search(before):
        return False
    if pre and not _OWN_SUB.search(before) and (_PRE_BAD.search(before) or _PRE_BAD.search(re.sub(r'\s*\([^()]{1,8}\)\s*$', ' ', before))
                or _LABEL_PRE.search(before)):
        return False  # "On day (D) 1", "CECT 7347", "TRILOGY 2 enrolled"
    if _SUBSET_POST.match(post):  # "6 of these children"
        return False
    if share and _SHARE_POST.match(post) and not _TOTAL_POST.match(re.sub(r'^\s*\([^()]*\)', '', post + t[e + 40:e + 100])):
        return False  # "124 (52.8%) were boys"; "Fifty-six (78%) participants were randomized" stays
    sent = _sentence(t, s)
    burden = _BURDEN.search(sent) and not re.search(_TOTAL_VERB, sent, re.I)
    if _HEDGE_PRE.search(before) and (_PRESENT_POST.match(post) or burden):
        return False
    if burden or _planned(t, s, m.end()):
        return False
    return True


def _sentence(t, i, semicolon=True):
    """The sentence (or ';' clause) around position i; semicolon=False keeps ';' clauses together."""
    a = max([x.end() - 1 for x in _STOP.finditer(t, 0, i)] or [-1])
    if semicolon:
        a = max(a, t.rfind('; ', 0, i))
    b = _STOP.search(t, i)
    return t[a + 1:b.start() if b else len(t)]


_STOP = re.compile(r'(?<!\bvs)(?<!\be\.g)(?<!\bi\.e)(?<!\bal)(?<!\bapprox)(?<!\bca)(?<!\b[A-Z])\. ')


def _planned(t, s, e):
    return bool(_PLAN_PRE.search(t[max(0, s - 80):s]) or _PLAN_POST.match(t[e:e + 80]))


def _noun_cands(t):
    raw, pre_bad = [], []
    for m in sorted(list(_iter_overlapping(_NOUN, t)) + list(_iter_overlapping(_NOUN_ACR, t)), key=lambda m: m.start(1)):
        if not _between_ok(m.group(2)):
            continue
        if (not _ok(t, m) and _ok(t, m, pre=False) and t[m.end():m.end() + 1] == ','
                and re.search(r'(?:^|[.;]\s+)out of\s*$', t[max(0, m.start(1) - 20):m.start(1)], re.I)
                and not re.search(r'screen|eligib|assess', m.group(0), re.I)):
            pass
        elif not _ok(t, m):
            if _ok(t, m, pre=False):  # "The study group included 13 men and 19 women": still pairs with 19
                pre_bad.append(m)
            continue
        if _SCREEN_PRE.search(t[max(0, m.start(1) - 30):m.start(1)]) or _SCREEN_POST.match(t[m.end():m.end() + 200]):
            continue
        if (_EVENT_POST.match(t[m.end():m.end() + 40]) or _attrition(t, m) or _in_arm(t, m) or _in_breakdown(t, m)
                or (m.group(0).lower().endswith('cases') and _CASECTRL_POST.match(t[m.end():m.end() + 40]))):
            continue
        if re.search(r'\b(?:new|incident)\b', m.group(2), re.I) and m.group(0).lower().endswith('cases'):
            continue  # "224 new cases of depression"
        ab = _AND_BEFORE.search(t[max(0, m.start(1) - 60):m.start(1)])
        if ab and not re.search(r'\b' + W + r'\b', ab.group(0), re.I):
            continue  # "14 female and 18 male swimmers": the second of two groups
        if re.match(r',\s*\d[\d.]*\s*%', t[m.end():m.end() + 12]) and re.search(r'[(\[]\s*$', t[max(0, m.start(1) - 3):m.start(1)]):
            continue  # "(4 patients, 11.43%)": a result share
        if _share_after(t, m.end()) and not _TOTAL_POST.match(re.sub(r'^\s*[(\[][^()\[\]]*[)\]]', '', t[m.end():m.end() + 80])):
            continue  # "liraglutide [44 subjects (21.8%)]": a result share, not the sample
        raw.append(m)
    # parallel groups: both the first count and the one after "and" go ("350 women ... and 1416 women")
    second = {p for p in (_parallel(t, m) for m in raw + pre_bad) if p is not None}
    return [m for m in raw if _parallel(t, m) is None and m.start(1) not in second], second


def _between_ok(g):
    """Words between a count and its noun: no number, unit or event word ("300 or 500 mg", "224 new cases")."""
    if re.search(r'\((?:[^()]*\s)?(?:group|arm)\b', g, re.I):
        return False  # "23 type 2 diabetics (group B) subjects": one arm
    g = re.sub(r'\([^()]*\)', ' ', g)
    g = re.sub(r'\bbirth[- ]?weight\b|\bcigarettes?\s*$', ' ', g, flags=re.I)  # "68 very low birth weight neonates"
    for w in re.split(r'[\s,]+', g.strip()):
        if not w:
            continue
        if w[0].isdigit() or w.lower() in ('control', 'placebo') or any(_BAD_WORD.match(p) for p in w.split('-') if p and not p[0].isdigit()):
            return False
    return True


def _share_after(t, e):
    """'(21.8%)' or '[9.6%]' right after position e."""
    return bool(re.match(r'\s*[(\[]\s*\d[\d.]*\s*%\s*[)\]]', t[e:e + 20]))


def _attrition(t, m):
    """'6 patients in the oat groups and 5 in the control group withdrew': a dropout count, unless a total
    verb comes first ('120 patients were randomized and 6 withdrew'). Completer counts stay as a fallback."""
    post = t[m.end():m.end() + 80]
    a = _ATTRITION.match(post)
    tp = _TOTAL_POST.match(post)
    return bool(a and (not tp or a.end() <= tp.end()))


def _in_arm(t, m):
    """'271 infants were included in DHA group', '10 patients in the metformin arm': the count of one arm."""
    post = t[m.end():m.end() + 300]
    tp = _TOTAL_POST.match(post)
    return bool(_IN_ARM.match(post) or (tp and _IN_ARM.match(post[tp.end():])))


def _in_breakdown(t, m):
    """'(6 males, 5 females, 0.2 g/kg)', '(44 males; 46 females)': a part of a breakdown in parentheses."""
    s = m.start(1)
    depth, o = 0, -1
    for i in range(s - 1, max(-1, s - 200), -1):  # the innermost "(" or "[" still open at s
        if t[i] in ')]':
            depth += 1
        elif t[i] in '([':
            if depth == 0:
                o = i
                break
            depth -= 1
    if o < 0:
        return False
    depth, c = 0, -1
    for i in range(s, min(len(t), s + 120)):  # and the bracket that closes it
        if t[i] in '([':
            depth += 1
        elif t[i] in ')]':
            if depth == 0:
                c = i
                break
            depth -= 1
    if c < 0:
        return False
    if o == s - 1 and re.search(r'(?<![\w.,])\d+\s+(?:[\w-]+\s+){0,3}?' + W + r'\s*$', t[max(0, o - 60):o], re.I):
        return True  # "232 mothers (273 infants) assigned to ...": the same group counted another way
    if re.search(r'(?<![\w.,])\d+(?:\s+[\w-]+){0,2}\s*$', t[max(0, o - 40):o]):
        return True  # "31 GHD (mean age 8.7 years, 18 boys) children": a part of the count before the bracket
    inner = re.sub(r'\([^()]*\)', ' ', t[o + 1:c])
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
    if (re.search(r'\b(?:enrolled|recruited|screened|included|consented|registered)\b', p.group(0)[:p.start(1)], re.I)
            and re.match(r'\s+(?:were|was)\s+(?:\w+\s+)?(?:randomi[sz]ed|randomly)\b', tail, re.I)):
        return None  # "168 patients enrolled and 156 were randomly assigned": a funnel, not two groups
    gap = re.sub(r'\([^()]*\)', ' ', p.group(0)[:p.start(1)])
    if any(not _UNIT_AFTER.match(gap[g.end():]) for g in re.finditer(r'(?<![\w.,/-])\d+(?![\w.,%-])', gap)):
        return None  # "66 patients with 43 hematologic and 23 solid": "and 23" pairs with 43, not 66
    if re.fullmatch(r'\s*(?:and|vs\.?|versus)\s+(?:the\s+)?', gap, re.I) and not re.match(r'\s+(?:[\w\'’/-]+\s+){0,3}?' + W, t[m.end() + p.end(1):], re.I):
        return None  # "We enrolled 15 patients and 7 received all 4 cycles": a subset, not a second group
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
    post = re.sub(r'^\s*[(\[]\s*\d[\d.]*\s*%\s*[)\]]', '', t[m.end():m.end() + 80])  # "87 patients (81%) randomized"
    tp = _TOTAL_POST.match(post)
    if _pool(t, m) and not (tp and re.search(r'\beligible\b', m.group(0), re.I)):
        return False  # "745 patients ... were approached"; "150 eligible patients were recruited" stays
    nt = _NOT_TOTAL_POST.match(post)
    if nt and (not tp or nt.end() <= tp.end()):
        return False  # a completer / screening word comes before (or without) the total verb
    if not tp:  # "66 patients with 43 hematologic and 23 solid malignancies, were randomized"
        tp = _TOTAL_POST_LONG.match(post + t[m.end() + 80:m.end() + 120])
        if tp and _NOT_TOTAL_POST.match(tp.group(0)):
            tp = None
    return bool(tp or _TOTAL_PRE.search(t[max(0, s - 45):s]))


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
        if re.search(r'\bextension\b', _sentence(t, s), re.I):
            continue  # "during the 8-week, open-label extension study (n = 58)": a later subset
        if _ITT_PRE.search(pre):  # "intention-to-treat (n = 189) and per-protocol (n = 170)"
            out.append(m)
            continue
        if _NEQ_BREAKDOWN_PRE.search(pre):  # "Forty-seven women (57 yr; Cr, n = 23; Pl, n = 24) were randomized"
            continue
        if _NEQ_TOTAL_POST.match(t[e:e + 30]):  # "n = 100 enrolled, n = 69 completers"
            out.append(m)
            continue
        # another "n =" close by (a "per group" one does not count) means these are arms
        near = [o for j, o in enumerate(ms) if j != i and j not in per_group
                and _sentence(t, o.start(), False) == _sentence(t, s, False)]
        if len(near) >= 2 and all(o.start() > s for o in near) and not _NEQ_LIST_POST.match(t[e:e + 20]):
            v, rest = int(m.group(1)), sum(int(o.group(1)) for o in near)
            if 0.85 * v <= rest <= v:  # "(n=30) were randomly categorized ... curcumin (n=15) and placebo (n=15)"
                out.append(m)
                continue
        if _NEQ_WHOLE_POST.match(t[e:e + 60]) and not near:
            out.append(m)  # "Female patients with knee OA (n=30) were randomly categorized into 2 groups"
            continue
        if near or i in per_group or _ARM_PRE.search(pre) or _NEQ_LIST_POST.match(t[e:e + 20]) or _ARM_WORD_PRE.search(pre):
            continue
        out.append(m)
    return out


def _totals(t, nouns, second):
    out = [m for m in nouns if _is_total(t, m)]
    for i, rx in enumerate(_BARE_TOTAL):
        for m in _iter_overlapping(rx, t):
            s = m.start(1)
            if i in _FREE_WORDS and m.group(2) and (not _between_ok(m.group(2)) or (i == 6 and re.search(r'\b(?:and|or)\b', m.group(2)))):
                continue
            if i == 1 and m.group(2) and not re.search(r'(?:\b' + W + r'|' + _ACRONYM + r')\s*$', m.group(2), re.I):
                # the lazy words may stop at an inner comma: "1729 U.K., Singapore, and New Zealand women aged"
                w = re.match(r'(?:,?\s+[\w\'’.-]+){0,6}?,?\s+(?:[a-z]+-)?' + W + r'\b', t[m.end(1):m.end(1) + 120], re.I)
                if not w or not _between_ok(w.group(0)[:w.group(0).rfind(' ')]):
                    continue  # "included 27 PwMS who", not "included 8 individual cognitive tests"  # "included 27 PwMS who", not "included 8 individual cognitive tests"
            if i == 6 and not re.search(r'\b(?:were|been)\s+(?:\w+\s+){0,2}?\S+$|' + _INTRANS,
                                        m.group(0)[m.end(2) - m.start(0):], re.I):
                continue  # "2 prospective randomized ... studies included": "randomized" there is an adjective
            if i in _OF_TOTAL:  # "16 out of 40 recruited": the "of" and "out of" rules do not apply
                if (_planned(t, s, m.end()) or re.search(r'screen|eligib|assess', m.group(0), re.I)
                        or re.search(r'\b(?:sub(?:set|group|population|sample|cohort)|scores?|aged?|doses?) $', t[max(0, m.start() - 20):m.start()], re.I)):
                    continue
            elif not _ok(t, m, share=i != 1):  # "we recruited 142 (22%) participants"
                continue
            if i not in _OF_TOTAL and _NOT_TOTAL_PRE.search(t[max(0, s - 10):s]):
                continue
            if i == 6 and (_SCREEN_PRE.search(t[max(0, s - 30):s]) or _NOT_TOTAL_POST.match(t[m.end(1):m.end()])):
                continue
            ab = _AND_BEFORE.search(t[max(0, s - 60):s])
            if ab and re.search(r'\b(?:enrolled|recruited|screened|included|consented)\s+and\s+$', ab.group(0), re.I):
                ab = None  # "168 patients enrolled and 156 were randomly assigned": the next step of a funnel
            if _parallel(t, m) is not None or _in_arm(t, m) or s in second or ab:
                continue
            if _planned(t, s, m.end(1)):
                continue
            out.append(m)
    return sorted(out, key=lambda m: m.start(1))


def trial_n(ab: str) -> int | None:
    """Total participants stated in a trial abstract, or None when none is stated."""
    if not ab:
        return None
    t = prep(ab)
    nouns, second = _noun_cands(t)
    totals = _totals(t, nouns, second)
    if _PROTOCOL.search(t):
        return int(totals[0].group(1)) if totals else None
    if _POOLED.search(t):
        return None  # "3377 participants in the STEP 1, 2, and 3 trials": several trials pooled, no single total
    two = _two_studies(t, totals + nouns)
    if two is not None:  # "In Protocol 1, 240 patients were randomized ... In Protocol 2, 742": no combined total
        return two or None
    neq = _neq_cands(t)
    # "A sub cohort (n = 17, ...) submitted a urine sample": a subset, unless it is the only count
    # ("In a PREDIMED sub-cohort (n = 169), lipoprotein subclasses ...")
    sub = [m for m in neq if _SUB_PRE.search(t[max(0, m.start() - 110):m.start()])]
    if sub and (nouns or len(sub) < len(neq)):
        neq = [m for m in neq if m not in sub]
    own = [m for m in nouns + neq if _OWN_PRE.search(t[max(0, m.start(1) - 70):m.start(1)])]
    own += [m for rx in _OWN_BARE for m in rx.finditer(t) if _ok(t, m, pre=False) or _SHARE_POST.match(t[m.end(1):])]
    own.sort(key=lambda m: m.start(1))
    if own:  # "This study was conducted with 1054 participants" (an ancillary study of a larger trial)
        return int(own[0].group(1))
    first = neq[0] if neq else (nouns[0] if nouns else None)
    default = int(first.group(1)) if first else None
    rand = [m for m in totals if _randomized(t, m)]
    if rand and rand[0] is not totals[0]:  # "168 patients enrolled and 156 were randomly assigned" -> 156
        return int(rand[0].group(1))
    if totals:
        v = int(totals[0].group(1))
        if default is None or v >= default or _pool(t, first) or totals[0] is (rand[0] if rand else None):
            return v
    return default


_RAND = re.compile(r'\b(?:(?:were|was|been|underwent)\s+(?:\w+\s+){0,2}?)randomi[sz](?:ed|ation)(?! (?:controlled|clinical|double|placebo|trial|study|cross|parallel|design|phase|order|sequence|fashion|manner))'
                   r'|\brandomly (?:assigned|allocated|divided)\b', re.I)


def _randomized(t, m):
    """A total tied to randomization ('156 were randomly assigned', 'Of 93 randomized participants')."""
    s = m.start(1)
    pre = t[max(0, s - 25):s]
    raw = t[m.end(1):m.end(1) + 80]
    skip = re.match(r'\s*[(\[][^()\[\]]*[)\]]', raw)  # "87 patients (81%) randomized"
    off = m.end(1) + (skip.end() if skip else 0)
    # up to the next count: "168 enrolled and 156 were randomized"
    post = re.split(r'\. |; |(?<![\w.,])\d', t[off:m.end(1) + 80])[0]
    if _in_breakdown(t, m):
        return False  # "31 GHD (mean age 8.7 years, 18 boys) children were randomised": 18 is a part
    if (re.search(r'\b(?:randomi[sz]ed|randomly (?:assigned|allocated))\s+$', pre, re.I)
            or re.match(r'\s+randomi[sz]ed\s+(?:[\w-]+\s+){0,2}?' + W, t[m.end(1):m.end(1) + 60], re.I)):  # "Of 93 randomized participants"
        return True
    r = _RAND.search(post)
    if not r:
        return False
    rest = t[off + r.end():off + r.end() + 150].split('. ')[0].split('; ')[0]
    # "50 ... were randomly assigned to receive probiotics" names one arm; "to CBD (n=89) or placebo" names all
    return not re.match(r'\s+to\b', rest) or bool(re.search(
        r'\b(?:or|either|versus|vs|one of|both|groups|arms|\d+ (?:\w+ )?(?:groups|arms))\b', rest, re.I))


def _pool(t, m):
    """'we assessed 134 individuals for eligibility', '745 patients ... were approached', '138 patients ... were
    examined', 'From 36 eligible participants': a pool that the randomized total was drawn from."""
    s = m.start(1)
    if re.search(r'\beligible\b', m.group(0), re.I):
        return True  # "Among 106 eligible lung transplant recipients, 49 consented"
    return bool(_POOL_PRE.search(t[max(0, s - 40):s]) or _POOL_POST.match(t[m.end():m.end() + 120]))


def _two_studies(t, cands):
    """Counts inside two differently labelled studies or protocols ('In Protocol 1, ...; In Protocol 2, ...').
    Returns None when there are not two such studies, else the count of the only labelled study whose sentence
    says randomized ('In study 1, 1644 recruits were observed. In study 2, a randomized trial, 250 men') or 0
    (two trials, no combined total)."""
    labels, rand = {}, {}
    for m in sorted(cands, key=lambda m: m.start(1)):
        sent = _sentence(t, m.start(1))
        lab = re.findall(r'\b(?:in|for) (?:protocol|study|trial|experiment|part|cohort)[ _]?(\w{1,3})\b', sent, re.I)
        if lab and lab[-1].lower() not in labels:
            labels[lab[-1].lower()] = int(m.group(1))
            rand[lab[-1].lower()] = bool(re.search(r'randomi[sz]', sent, re.I))
    if len(labels) < 2 or len(set(labels.values())) < 2:
        return None
    r = [k for k in labels if rand[k]]
    return labels[r[0]] if len(r) == 1 else 0
