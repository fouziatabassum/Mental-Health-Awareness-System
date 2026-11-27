def phq9_severity(total: int) -> str:
    if total <= 4:
        return "Minimal"
    elif total <= 9:
        return "Mild"
    elif total <= 14:
        return "Moderate"
    elif total <= 19:
        return "Moderately Severe"
    else:
        return "Severe"


def gad7_severity(total: int) -> str:
    if total <= 4:
        return "Minimal"
    elif total <= 9:
        return "Mild"
    elif total <= 14:
        return "Moderate"
    else:
        return "Severe"


# Standard PHQ-9 item wording (public-domain screening instrument).
# NOTE: item index 8 (the 9th question) concerns self-harm ideation and is
# treated specially by the risk engine / API layer.
PHQ9_QUESTIONS = [
    "Little interest or pleasure in doing things",
    "Feeling down, depressed, or hopeless",
    "Trouble falling or staying asleep, or sleeping too much",
    "Feeling tired or having little energy",
    "Poor appetite or overeating",
    "Feeling bad about yourself, or that you are a failure, or have let yourself or your family down",
    "Trouble concentrating on things, such as reading or watching television",
    "Moving or speaking so slowly that other people could have noticed, or the opposite - being fidgety or restless",
    "Thoughts that you would be better off dead, or of hurting yourself in some way",
]

GAD7_QUESTIONS = [
    "Feeling nervous, anxious, or on edge",
    "Not being able to stop or control worrying",
    "Worrying too much about different things",
    "Trouble relaxing",
    "Being so restless that it is hard to sit still",
    "Becoming easily annoyed or irritable",
    "Feeling afraid, as if something awful might happen",
]

RESPONSE_OPTIONS = [
    "Not at all",
    "Several days",
    "More than half the days",
    "Nearly every day",
]
