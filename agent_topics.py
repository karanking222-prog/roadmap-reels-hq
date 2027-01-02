from topics_english import ENGLISH_TOPICS

TOPICS = list(ENGLISH_TOPICS)

def get_niche_for_slot(slot, scores):
    pool = ["ai_tools", "finance", "health", "fitness"] if slot == "morning" else ["skincare", "haircare"]
    return max(pool, key=lambda n: float(scores.get(n, 0)))
