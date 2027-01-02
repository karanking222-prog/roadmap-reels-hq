DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH
PEXELS = HTTPS + "images" + DOT + "pexels" + DOT + "com" + SLASH + "photos" + SLASH

def px(pid):
    return PEXELS + str(pid) + SLASH + "pexels-photo-" + str(pid) + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"

ENGLISH_TOPICS = [
    {
        "id": "women_kitchen_hacks_1",
        "niche": "women_hacks",
        "lang": "en",
        "voice": "en-US-JennyNeural",
        "ta_title": "4 Genius Kitchen Hacks Every Woman Needs",
        "subtitle": "Save time, mess & money in your kitchen today",
        "labels": [
            "Stop Pots Boiling Over",
            "Peel Garlic In 5 Seconds",
            "Keep Herbs Fresh 2 Weeks",
            "Remove Fridge Odor Fast"
        ],
        "voice_lines": [
            "Place a dry wooden spoon across a boiling pot—the wood breaks surface bubbles so milk or pasta water never overflows.",
            "Microwave a whole garlic bulb for fifteen seconds—the cloves slide right out of their skins with zero effort.",
            "Wrap fresh coriander or mint in a damp paper towel inside an airtight box to keep it crisp for two weeks.",
            "Place a small open bowl of baking soda at the back of your fridge to absorb strong food odors overnight."
        ],
        "photos": [px(4259140), px(4197493), px(4198023), px(5824901)]
    },
    {
        "id": "women_wardrobe_hacks_1",
        "niche": "women_hacks",
        "lang": "en",
        "voice": "en-US-JennyNeural",
        "ta_title": "4 Smart Clothing & Bag Hacks For Women",
        "subtitle": "Look polished in half the time every morning",
        "labels": [
            "Fix Stuck Zipper Instantly",
            "Remove Makeup Stains Fast",
            "De-Wrinkle Without Ironing",
            "Double Closet Hanger Space"
        ],
        "voice_lines": [
            "Rub a plain bar of soap or pencil tip along a stuck handbag or dress zipper—it glides smoothly in seconds.",
            "Dab a drop of micellar water on a cotton pad to lift foundation or lipstick smudges off collars without washing.",
            "Hang wrinkled outfits in the bathroom during a hot shower—the steam relaxes fabric creases in ten minutes.",
            "Slide a soda can tab over one hanger hook to hang a second outfit vertically and double your closet space."
        ],
        "photos": [px(1152077), px(3373736), px(996329), px(325876)]
    },
    {
        "id": "women_work_study_hacks_1",
        "niche": "women_hacks",
        "lang": "en",
        "voice": "en-US-JennyNeural",
        "ta_title": "4 Smart Routines For Busy Working & Studying Women",
        "subtitle": "Stay organized at home, college, and work",
        "labels": [
            "The 10-Minute Night Reset",
            "2-Minute Morning Outfit Rule",
            "45-Min Deep Focus Timer",
            "Sunday 20-Min Meal Prep"
        ],
        "voice_lines": [
            "Spend ten minutes every night clearing your desk and kitchen counter so you wake up to zero morning stress.",
            "Pick your outfit, bag, and water bottle before bed to save twenty rushed minutes every morning.",
            "Work or study in focused forty-five-minute blocks with your phone in another room to finish twice as fast.",
            "Chop base vegetables and soak lentils every Sunday evening so weekday cooking takes under fifteen minutes."
        ],
        "photos": [px(669615), px(3735657), px(4145190), px(1640777)]
    }
]
