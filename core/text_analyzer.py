from collections import Counter
import re

STOP_WORDS = {
    "the", "is", "are", "of", "and", "a", "an",
    "in", "to", "for", "with", "on", "by", "from",
    "this", "that", "it", "as", "be", "or", "at"
}


def analyze_text(text):

    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())

    total_words = len(words)

    filtered_words = [
        word for word in words if word not in STOP_WORDS
    ]

    word_frequency = Counter(filtered_words)

    return total_words, word_frequency


def extract_topics(word_frequency):

    topics = word_frequency.most_common(20)

    return topics