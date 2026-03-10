"""
Smoke tests for interactive_app.py
Tests all backend helpers without launching Streamlit.
Run: python smoke_test.py
"""
import ast, sys, traceback

PASS, FAIL = "✓", "✗"
results = []

def test(name, fn):
    try:
        fn()
        results.append((PASS, name))
    except Exception as e:
        results.append((FAIL, f"{name} — {e}"))
        traceback.print_exc()

# ── Copy helpers here (same source as app, no Streamlit dep) ─────────────────
import re
from datetime import datetime, timedelta, timezone

ALL_SKILLS = [
    'python', 'sql', 'r', 'scala', 'java', 'spark', 'hadoop',
    'machine learning', 'deep learning', 'nlp', 'llm', 'gpt', 'generative ai',
    'scikit-learn', 'sklearn', 'tensorflow', 'pytorch', 'keras',
    'xgboost', 'lightgbm', 'catboost', 'random forest', 'gradient boost',
    'pandas', 'numpy', 'statsmodels', 'scipy',
    'tableau', 'power bi', 'looker', 'metabase', 'superset',
    'postgresql', 'mysql', 'sql server', 'bigquery', 'snowflake', 'redshift',
    'databricks', 'dbt', 'aws', 'gcp', 'azure', 'sagemaker', 'vertex ai',
    'docker', 'kubernetes', 'git', 'airflow', 'mlflow',
    'a/b test', 'hypothesis testing', 'time series', 'forecasting',
    'etl', 'pipeline', 'feature engineering', 'logistic regression',
    'regression', 'classification', 'clustering',
    'insurance', 'fintech', 'banking', 'risk', 'actuarial',
]
METRO_MAP = {
    'washington': ['washington', 'dc', 'northern virginia', 'nova', 'maryland', 'dmv'],
    'new york':   ['new york', 'nyc', 'brooklyn', 'queens', 'new jersey', 'nj'],
    'san francisco': ['san francisco', 'sf', 'bay area', 'silicon valley', 'san jose', 'oakland'],
    'los angeles':['los angeles', 'la'],
    'chicago':    ['chicago', 'il'],
    'austin':     ['austin', 'tx'],
    'seattle':    ['seattle', 'bellevue', 'wa'],
    'boston':     ['boston', 'cambridge', 'ma'],
    'atlanta':    ['atlanta', 'ga'],
    'dallas':     ['dallas', 'fort worth', 'tx'],
}
TARGET_TITLES = [
    'data scientist', 'senior data scientist', 'staff data scientist',
    'data analyst', 'senior data analyst', 'machine learning engineer',
    'ml engineer', 'applied scientist', 'quantitative analyst', 'risk analyst',
    'analytics engineer', 'business intelligence analyst',
    'bi developer', 'decision scientist', 'research scientist',
]

def extract_skills(resume):
    lower = resume.lower()
    return [s for s in ALL_SKILLS if s in lower]

def build_location_terms(work_pref, city):
    base = ['remote'] if 'remote' in work_pref.lower() else []
    if city.strip():
        c = city.strip().lower()
        base.append(c)
        for metro, terms in METRO_MAP.items():
            if metro in c or c in metro:
                base.extend(terms)
    return list(dict.fromkeys(base))

def passes_location(job, location_terms, work_pref):
    r = job.get('is_remote')
    is_remote = r is True or str(r).lower() in ('true', '1')
    loc = ' ' + str(job.get('location', '') or '').lower() + ' '
    if 'remote' in work_pref.lower() and (is_remote or 'remote' in loc):
        return True
    if work_pref == 'Remote Only':
        return False
    return any(t in loc for t in location_terms)

def _parse_sal(text):
    text = text.replace(',', '')
    amounts = []
    for m in re.finditer(r'\$?\s*(\d{2,3})\s*[kK]\b', text):
        amounts.append(int(m.group(1)) * 1000)
    for m in re.finditer(r'\$\s*(\d{3})(\d{3})\b', text):
        amounts.append(int(m.group(1) + m.group(2)))
    return max((a for a in amounts if 30_000 <= a <= 600_000), default=None)

def passes_salary(job, min_sal):
    def clean(v):
        try:   return None if v is None or (isinstance(v, float) and v != v) else int(v)
        except: return None
    lo, hi = clean(job.get('min_amount')), clean(job.get('max_amount'))
    if hi is not None:
        ok = hi >= min_sal
        return ok, (f'${lo or 0:,}–${hi:,}' if ok else '')
    if lo is not None:
        ok = lo >= int(min_sal * 0.65)
        return ok, (f'${lo:,}+' if ok else '')
    parsed = _parse_sal(str(job.get('description', '')))
    if parsed is not None:
        return parsed >= min_sal, (f'~${parsed:,}' if parsed >= min_sal else '')
    return True, ''

def score_job(job, resume_skills, work_pref, location_terms):
    title = str(job.get('title', '')).lower()
    text  = title + ' ' + str(job.get('description', '')).lower()
    score, matched = 0, []
    for t in TARGET_TITLES:
        if t in title:
            score += 40; matched.append(t.title()); break
    else:
        for w in ['data', 'scientist', 'analyst', 'machine learning', 'engineer']:
            if w in title: score += 15; break
    for sk in resume_skills:
        if sk in text: score += 4; matched.append(sk)
    r   = job.get('is_remote')
    loc = str(job.get('location', '')).lower()
    is_remote = r is True or str(r).lower() in ('true','1') or 'remote' in loc
    if is_remote and 'remote' in work_pref.lower():
        score += 5; matched.append('Remote')
    elif any(t in loc for t in location_terms if t != 'remote'):
        score += 5
    return min(score, 100), matched[:14]

# ─────────────────────────────────────────────────────────────────────────────
# TEST CASES
# ─────────────────────────────────────────────────────────────────────────────

def t_syntax():
    with open(__file__.replace('smoke_test', 'interactive_app')) as f:
        src = f.read()
    tree = ast.parse(src)
    assert tree is not None

def t_extract_skills_basic():
    resume = "Experienced with Python, SQL, and machine learning. Used pandas and scikit-learn daily."
    found = extract_skills(resume)
    assert 'python' in found
    assert 'sql' in found
    assert 'machine learning' in found
    assert 'pandas' in found
    assert 'scikit-learn' in found

def t_extract_skills_empty():
    assert extract_skills("") == []

def t_extract_skills_no_match():
    assert extract_skills("I enjoy cooking and hiking.") == []

def t_location_remote_only():
    terms = build_location_terms("Remote Only", "")
    assert 'remote' in terms
    assert len(terms) == 1

def t_location_hybrid_dc():
    terms = build_location_terms("Hybrid", "Washington DC")
    assert 'washington' in terms or 'dc' in terms or 'washington dc' in terms
    assert 'dmv' in terms

def t_location_ny():
    terms = build_location_terms("Hybrid", "New York")
    assert 'nyc' in terms

def t_passes_location_remote_job():
    job = {'is_remote': True, 'location': 'United States'}
    assert passes_location(job, ['remote'], 'Remote Only') is True

def t_passes_location_remote_loc_string():
    job = {'is_remote': False, 'location': 'Remote'}
    assert passes_location(job, ['remote'], 'Remote Only') is True

def t_passes_location_onsite_filtered():
    job = {'is_remote': False, 'location': 'San Francisco, CA'}
    # Remote Only — onsite job should fail
    assert passes_location(job, ['remote'], 'Remote Only') is False

def t_passes_location_onsite_in_city():
    job = {'is_remote': False, 'location': 'Washington, DC'}
    terms = build_location_terms("Hybrid", "Washington DC")
    assert passes_location(job, terms, 'Hybrid') is True

def t_salary_listed_above_min():
    job = {'min_amount': 100_000, 'max_amount': 160_000, 'description': ''}
    ok, lbl = passes_salary(job, 120_000)
    assert ok is True
    assert '$100,000' in lbl or '$100' in lbl

def t_salary_listed_below_min():
    job = {'min_amount': 50_000, 'max_amount': 80_000, 'description': ''}
    ok, _ = passes_salary(job, 120_000)
    assert ok is False

def t_salary_not_listed():
    job = {'min_amount': None, 'max_amount': None, 'description': 'Great role, competitive pay'}
    ok, lbl = passes_salary(job, 120_000)
    assert ok is True  # no salary info → let through
    assert lbl == ''

def t_salary_parsed_from_description():
    job = {'min_amount': None, 'max_amount': None,
           'description': 'This role pays $140,000–$160,000 per year.'}
    ok, lbl = passes_salary(job, 130_000)
    assert ok is True
    assert '140,000' in lbl or '~$' in lbl

def t_salary_k_notation():
    assert _parse_sal('Salary: $125k-$145k') == 145_000

def t_salary_nan_handling():
    import math
    job = {'min_amount': float('nan'), 'max_amount': float('nan'), 'description': ''}
    ok, _ = passes_salary(job, 100_000)
    assert ok is True  # NaN treated as no salary listed

def t_score_great_match():
    job = {
        'title': 'Senior Data Scientist',
        'location': 'Remote',
        'is_remote': True,
        'description': 'We use python, sql, machine learning, pandas, xgboost, sklearn, forecasting.',
    }
    skills = ['python', 'sql', 'machine learning', 'pandas', 'xgboost', 'scikit-learn']
    sc, kws = score_job(job, skills, 'Remote Only', ['remote'])
    assert sc >= 60, f"Expected >= 60, got {sc}"
    assert len(kws) > 0

def t_score_irrelevant_job():
    job = {
        'title': 'Marketing Manager',
        'location': 'New York',
        'is_remote': False,
        'description': 'Manage social media campaigns and brand partnerships.',
    }
    sc, _ = score_job(job, ['python', 'sql'], 'Remote Only', ['remote'])
    assert sc < 30, f"Expected < 30, got {sc}"

def t_score_capped_at_100():
    job = {
        'title': 'Senior Data Scientist',
        'location': 'Remote', 'is_remote': True,
        'description': ' '.join(ALL_SKILLS),  # every skill in description
    }
    sc, _ = score_job(job, ALL_SKILLS, 'Remote Only', ['remote'])
    assert sc <= 100, f"Score {sc} exceeds 100"

def t_avatar_color_deterministic():
    from interactive_app import avatar_color
    assert avatar_color("Google") == avatar_color("Google")
    assert avatar_color("Apple") == avatar_color("Apple")

def t_company_initials():
    from interactive_app import company_initials
    assert company_initials("Google LLC") == "GL"
    assert company_initials("Amazon") == "AM"
    assert company_initials("JP Morgan Chase") == "JC"

def t_tier_fn():
    from interactive_app import tier
    c, l, cls = tier(75)
    assert cls == 'great'
    c, l, cls = tier(55)
    assert cls == 'good'
    c, l, cls = tier(30)
    assert cls == ''

# ─────────────────────────────────────────────────────────────────────────────
# RUN ALL
# ─────────────────────────────────────────────────────────────────────────────
TESTS = [
    ("Syntax check",                    t_syntax),
    ("extract_skills — basic",          t_extract_skills_basic),
    ("extract_skills — empty",          t_extract_skills_empty),
    ("extract_skills — no match",       t_extract_skills_no_match),
    ("location terms — remote only",    t_location_remote_only),
    ("location terms — hybrid DC",      t_location_hybrid_dc),
    ("location terms — New York",       t_location_ny),
    ("passes_location — remote job",    t_passes_location_remote_job),
    ("passes_location — 'Remote' string",t_passes_location_remote_loc_string),
    ("passes_location — filtered out",  t_passes_location_onsite_filtered),
    ("passes_location — in-city",       t_passes_location_onsite_in_city),
    ("passes_salary — above min",       t_salary_listed_above_min),
    ("passes_salary — below min",       t_salary_listed_below_min),
    ("passes_salary — not listed",      t_salary_not_listed),
    ("passes_salary — parsed from desc",t_salary_parsed_from_description),
    ("passes_salary — $k notation",     t_salary_k_notation),
    ("passes_salary — NaN handling",    t_salary_nan_handling),
    ("score_job — great match",         t_score_great_match),
    ("score_job — irrelevant job",      t_score_irrelevant_job),
    ("score_job — capped at 100",       t_score_capped_at_100),
    ("avatar_color — deterministic",    t_avatar_color_deterministic),
    ("company_initials",                t_company_initials),
    ("tier() helper",                   t_tier_fn),
]

print("\n" + "═" * 58)
print("  JOBMATCH SMOKE TEST SUITE")
print("═" * 58)

for name, fn in TESTS:
    test(name, fn)

print()
for status, name in results:
    color = "\033[92m" if status == PASS else "\033[91m"
    reset = "\033[0m"
    print(f"  {color}{status}{reset}  {name}")

passed = sum(1 for s, _ in results if s == PASS)
failed = sum(1 for s, _ in results if s == FAIL)
print()
print("═" * 58)
print(f"  {passed} passed  ·  {failed} failed  ·  {len(results)} total")
print("═" * 58 + "\n")

sys.exit(0 if failed == 0 else 1)
