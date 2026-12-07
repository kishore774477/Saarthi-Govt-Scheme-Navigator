"""The plan card's "LLM only for phrasing" is implemented here as fixed,
rule-based bilingual templates over the engine's real output -- not a live
LLM call -- for the same reproducibility/no-API-key reasons as every other
day in this series. See README Limitations.
"""


def summarize(results: list) -> dict:
    eligible = [r for r in results if r.eligible]
    if not eligible:
        en = "No scheme in this demo set matched your profile. See below for what would need to change for each one."
        ta = "இந்த டெமோ பட்டியலில் உங்கள் விவரங்களுக்கு பொருந்தும் திட்டம் எதுவும் இல்லை. ஒவ்வொன்றிற்கும் என்ன மாற வேண்டும் என்பதை கீழே காணவும்."
        return {"en": en, "ta": ta, "eligible_count": 0}

    names = ", ".join(r.name_en for r in eligible)
    names_ta = ", ".join(r.name_ta for r in eligible)
    en = f"You appear to match {len(eligible)} scheme(s): {names}. Check the documents list for each before applying."
    ta = f"நீங்கள் {len(eligible)} திட்டங்களுக்குப் பொருந்துகிறீர்கள்: {names_ta}. விண்ணப்பிக்கும் முன் ஒவ்வொன்றின் ஆவணப் பட்டியலையும் பாருங்கள்."
    return {"en": en, "ta": ta, "eligible_count": len(eligible)}
