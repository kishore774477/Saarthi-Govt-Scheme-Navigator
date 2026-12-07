"""Scheme eligibility rules, encoded as data (JSON-logic trees), not as
scattered if/else in application code.

IMPORTANT, and repeated in the README and the dashboard: these criteria are
representative simplifications of commonly published rules for real Indian
central and Tamil Nadu state schemes, built for a rules-engine demo. They
are NOT fetched from any live government source, thresholds and years
change, and several real schemes (e.g. PM-JAY) use deprivation-category
criteria far more complex than modeled here. This project is a
transparency/explainability demo for how an eligibility rules engine could
work -- never a substitute for checking the official scheme portal or a
government office before anyone relies on it.
"""
from dataclasses import dataclass, field


@dataclass
class Scheme:
    key: str
    name_en: str
    name_ta: str
    level: str  # "central" | "state_tn"
    summary_en: str
    summary_ta: str
    benefit_en: str
    benefit_ta: str
    documents_en: list
    documents_ta: list
    rule: dict


SCHEMES = [
    Scheme(
        key="pm_kisan", name_en="PM-KISAN", name_ta="பிஎம்-கிசான்", level="central",
        summary_en="Income support for small and marginal land-holding farmer families.",
        summary_ta="சிறு மற்றும் குறு நில உடைமை விவசாய குடும்பங்களுக்கான வருமான ஆதரவு.",
        benefit_en="₹6,000 per year in three instalments, direct bank transfer.",
        benefit_ta="ஆண்டுக்கு ₹6,000, மூன்று தவணைகளில், வங்கிக் கணக்கில் நேரடியாக.",
        documents_en=["Land ownership record (patta/chitta)", "Aadhaar card", "Bank passbook"],
        documents_ta=["நில உடைமை ஆவணம் (பட்டா/சிட்டா)", "ஆதார் அட்டை", "வங்கி பாஸ்புக்"],
        rule={"all": [
            {"field": "occupation", "op": "==", "value": "farmer"},
            {"field": "land_holding_acres", "op": "<=", "value": 5.0},
            {"not": {"field": "is_income_tax_payee", "op": "==", "value": True}},
            {"not": {"field": "is_government_employee", "op": "==", "value": True}},
        ]},
    ),
    Scheme(
        key="nsap_old_age", name_en="National Old Age Pension (NSAP)", name_ta="தேசிய முதுமை ஓய்வூதியம்", level="central",
        summary_en="Monthly pension for elderly citizens from poor households.",
        summary_ta="ஏழை குடும்பங்களைச் சேர்ந்த முதியோருக்கான மாதாந்திர ஓய்வூதியம்.",
        benefit_en="₹200/month (age 60-79) or ₹500/month (age 80+), central share; most states top this up.",
        benefit_ta="மாதம் ₹200 (வயது 60-79) அல்லது ₹500 (வயது 80+), மத்திய பங்கு; பெரும்பாலான மாநிலங்கள் கூடுதலாக தருகின்றன.",
        documents_en=["Age proof", "BPL ration card", "Aadhaar card", "Bank passbook"],
        documents_ta=["வயது சான்று", "பிபிஎல் ரேஷன் கார்டு", "ஆதார் அட்டை", "வங்கி பாஸ்புக்"],
        rule={"all": [
            {"field": "age", "op": ">=", "value": 60},
            {"field": "is_bpl", "op": "==", "value": True},
        ]},
    ),
    Scheme(
        key="pmay_g", name_en="PM Awas Yojana - Gramin", name_ta="பிஎம் ஆவாஸ் யோஜனா - கிராமீண்", level="central",
        summary_en="Assistance to build a pucca house for houseless or kutcha-house rural families.",
        summary_ta="வீடற்ற அல்லது மண் வீடு உள்ள கிராமப்புற குடும்பங்களுக்கு பக்கா வீடு கட்ட உதவி.",
        benefit_en="₹1.2 lakh (plains) / ₹1.3 lakh (hilly/difficult areas) construction assistance.",
        benefit_ta="₹1.2 லட்சம் (சமவெளி) / ₹1.3 லட்சம் (மலை/கடினப் பகுதி) வீடு கட்ட உதவி.",
        documents_en=["SECC household record / BPL card", "Aadhaar card", "Land document (if any)", "Bank passbook"],
        documents_ta=["SECC குடும்ப ஆவணம் / பிபிஎல் கார்டு", "ஆதார் அட்டை", "நில ஆவணம் (இருப்பின்)", "வங்கி பாஸ்புக்"],
        rule={"all": [
            {"field": "house_type", "op": "in", "value": ["kutcha", "landless"]},
            {"field": "annual_income", "op": "<=", "value": 120000},
        ]},
    ),
    Scheme(
        key="pudhumai_penn", name_en="Pudhumai Penn Scheme", name_ta="புதுமை பெண் திட்டம்", level="state_tn",
        summary_en="Monthly assistance for girl students from TN govt/aided schools who join undergraduate study.",
        summary_ta="தமிழக அரசு/நிதியுதவி பள்ளிகளில் பயின்று, இளநிலை படிப்பில் சேரும் பெண் மாணவிகளுக்கு மாத உதவி.",
        benefit_en="₹1,000 per month until the undergraduate course is completed.",
        benefit_ta="இளநிலை படிப்பு முடியும் வரை மாதம் ₹1,000.",
        documents_en=["12th mark sheet", "College admission proof", "Aadhaar card", "Bank passbook"],
        documents_ta=["12ஆம் வகுப்பு மதிப்பெண் சான்று", "கல்லூரி சேர்க்கை ஆவணம்", "ஆதார் அட்டை", "வங்கி பாஸ்புக்"],
        rule={"all": [
            {"field": "state", "op": "==", "value": "TN"},
            {"field": "gender", "op": "==", "value": "female"},
            {"field": "school_type", "op": "in", "value": ["govt", "aided"]},
            {"field": "is_student", "op": "==", "value": True},
            {"field": "class_level", "op": "==", "value": "undergraduate_first_year"},
        ]},
    ),
    Scheme(
        key="marriage_assistance", name_en="Moovalur Ramamirtham Ammaiyar Marriage Assistance", name_ta="மூவலூர் இராமாமிர்தம் அம்மையார் திருமண உதவித் திட்டம்", level="state_tn",
        summary_en="One-time financial assistance for the marriage of women from poor or vulnerable households.",
        summary_ta="ஏழை அல்லது பாதிக்கப்படக்கூடிய குடும்பங்களைச் சேர்ந்த பெண்களின் திருமணத்திற்கான ஒரு முறை நிதியுதவி.",
        benefit_en="₹25,000 one-time assistance (amount varies by category in the real scheme).",
        benefit_ta="₹25,000 ஒரு முறை உதவி (உண்மையான திட்டத்தில் வகைப்படி மாறுபடும்).",
        documents_en=["Income certificate", "Marriage invitation/proof", "Aadhaar card", "Bank passbook"],
        documents_ta=["வருமான சான்றிதழ்", "திருமண அழைப்பிதழ்/சான்று", "ஆதார் அட்டை", "வங்கி பாஸ்புக்"],
        rule={"all": [
            {"field": "state", "op": "==", "value": "TN"},
            {"field": "gender", "op": "==", "value": "female"},
            {"field": "applying_for_marriage_assistance", "op": "==", "value": True},
            {"any": [
                {"field": "is_bpl", "op": "==", "value": True},
                {"field": "is_widow", "op": "==", "value": True},
            ]},
        ]},
    ),
    Scheme(
        key="pm_scholarship_sc_st", name_en="Post-Matric Scholarship for SC/ST Students", name_ta="பட்டப்படிப்பு-பிந்தைய கல்வி உதவித்தொகை (எஸ்சி/எஸ்டி)", level="central",
        summary_en="Scholarship for SC/ST students studying post-matriculation, from low-income families.",
        summary_ta="குறைந்த வருமானம் உள்ள எஸ்சி/எஸ்டி மாணவர்களுக்கான பட்டப்படிப்பு-பிந்தைய கல்வி உதவித்தொகை.",
        benefit_en="Tuition fee reimbursement plus a monthly maintenance allowance.",
        benefit_ta="கல்விக் கட்டண திருப்பிச் செலுத்துதல் மற்றும் மாத பராமரிப்பு உதவித்தொகை.",
        documents_en=["Caste certificate", "Income certificate", "Bonafide student certificate", "Bank passbook"],
        documents_ta=["சாதி சான்றிதழ்", "வருமான சான்றிதழ்", "மாணவர் சான்றிதழ்", "வங்கி பாஸ்புக்"],
        rule={"all": [
            {"field": "caste_category", "op": "in", "value": ["sc", "st"]},
            {"field": "is_student", "op": "==", "value": True},
            {"field": "annual_income", "op": "<=", "value": 250000},
        ]},
    ),
    Scheme(
        key="pmjay", name_en="Ayushman Bharat PM-JAY", name_ta="ஆயுஷ்மான் பாரத் பிஎம்-ஜே.ஏ.ஒய்", level="central",
        summary_en="Health insurance cover for hospitalisation, for poor and vulnerable families.",
        summary_ta="ஏழை மற்றும் பாதிக்கப்படக்கூடிய குடும்பங்களுக்கான மருத்துவமனை சேர்க்கை காப்பீடு.",
        benefit_en="Cashless hospitalisation cover up to ₹5 lakh per family per year.",
        benefit_ta="ஒரு குடும்பத்திற்கு ஆண்டுக்கு ₹5 லட்சம் வரை பணமில்லா மருத்துவமனை காப்பீடு.",
        documents_en=["Ration card / SECC record", "Aadhaar card"],
        documents_ta=["ரேஷன் கார்டு / SECC ஆவணம்", "ஆதார் அட்டை"],
        rule={"all": [
            {"field": "is_bpl", "op": "==", "value": True},
            {"field": "annual_income", "op": "<=", "value": 180000},
        ]},
    ),
    Scheme(
        key="atal_pension", name_en="Atal Pension Yojana", name_ta="அடல் ஓய்வூதியத் திட்டம்", level="central",
        summary_en="Voluntary pension scheme for working-age citizens not covered by statutory social security.",
        summary_ta="சட்டப்பூர்வ சமூகப் பாதுகாப்பு இல்லாத உழைக்கும் வயது குடிமக்களுக்கான தன்னார்வ ஓய்வூதியத் திட்டம்.",
        benefit_en="Guaranteed monthly pension of ₹1,000-5,000 after age 60, based on contribution.",
        benefit_ta="60 வயதிற்குப் பிறகு, பங்களிப்பைப் பொறுத்து மாதம் ₹1,000-5,000 உத்தரவாத ஓய்வூதியம்.",
        documents_en=["Aadhaar card", "Bank/post office savings account"],
        documents_ta=["ஆதார் அட்டை", "வங்கி/தபால் நிலையச் சேமிப்புக் கணக்கு"],
        rule={"all": [
            {"field": "age", "op": ">=", "value": 18},
            {"field": "age", "op": "<=", "value": 40},
            {"not": {"field": "is_income_tax_payee", "op": "==", "value": True}},
        ]},
    ),
]

SCHEMES_BY_KEY = {s.key: s for s in SCHEMES}
