import re


BLOOM_LEVELS = {
    "Remember": [
        "define", "list", "name", "identify", "state",
        "recall", "mention", "what is", "who is"
    ],

    "Understand": [
        "explain", "describe", "summarize", "discuss",
        "interpret", "classify", "illustrate", "why"
    ],

    "Apply": [
        "apply", "demonstrate", "calculate", "solve",
        "use", "perform", "execute", "show how"
    ],

    "Analyze": [
        "analyze", "differentiate", "compare", "contrast",
        "examine", "investigate", "distinguish", "relate"
    ],

    "Evaluate": [
        "evaluate", "justify", "assess", "criticize",
        "defend", "judge", "recommend", "validate"
    ],

    "Create": [
        "design", "develop", "construct", "formulate",
        "create", "propose", "build", "prepare"
    ]
}


def classify_question(question):

    question = question.lower()

    scores = {}

    for level, keywords in BLOOM_LEVELS.items():

        score = 0

        for keyword in keywords:

            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, question):
                score += 1

        scores[level] = score

    highest_score = max(scores.values())

    if highest_score == 0:
        return "Understand"

    for level, score in scores.items():

        if score == highest_score:
            return level


def analyze_bloom_distribution(questions):

    distribution = {
        level: 0 for level in BLOOM_LEVELS
    }

    for question in questions:

        level = classify_question(question)

        distribution[level] += 1

    return distribution