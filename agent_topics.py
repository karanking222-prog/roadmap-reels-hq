from topics_tamil import TAMIL_TOPICS
from topics_english import ENGLISH_TOPICS

TOPICS = list(TAMIL_TOPICS) + list(ENGLISH_TOPICS)

def get_niche_for_slot(slot, scores):
    pool = ["health", "fitness", "ai_tools", "finance"] if slot == "morning" else ["skincare", "haircare"]
    return max(pool, key=lambda n: float(scores.get(n, 0)))
