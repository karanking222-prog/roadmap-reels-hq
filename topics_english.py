DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH
PEXELS = HTTPS + "images" + DOT + "pexels" + DOT + "com" + SLASH + "photos" + SLASH

def px(pid):
    return PEXELS + str(pid) + SLASH + "pexels-photo-" + str(pid) + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"

ENGLISH_TOPICS = [
    {
        "id": "women_homemaker_kitchen_1",
        "niche": "women_hacks",
        "lang": "ta",
        "voice": "ta-IN-ValluvarNeural",
        "ta_title": "இல்லத்தரசிகளின் சமையல் வேலையை பாதியாக்கும் 5 ரகசியங்கள்!",
        "subtitle": "சமையலறையில் நேரத்தையும் உழைப்பையும் மிச்சப்படுத்துங்கள்",
        "labels": ["பாத்திரத்தில் பால் பொங்காமல் தடுக்க", "5 வினாடியில் பூண்டு உரிக்க", "இட்லி பஞ்சு போல மென்மையாக", "வெங்காயம் நறுக்கும்போது கண்ணீர் வராமல்", "மிக்ஸி பிளேடு புதிது போல கூர்மையாக"],
        "voice_lines": [
            "பால் காய்ச்சும் பாத்திரத்தின் மேல் ஒரு உலர்ந்த மரக்கரண்டியை குறுக்கே வைத்தால் நுரை உடைந்து பால் வெளியே பொங்காது!",
            "முழு பூண்டை பதினைந்து வினாடிகள் வெறும் வாணலியில் சூடு செய்தால் கத்தி இல்லாமலேயே தோல் தானாக கழன்று வரும்!",
            "இட்லி மாவு அரைக்கும்போது ஒரு கைப்பிடி அவல் ஊறவைத்து சேர்த்து அரைத்தால் இட்லி மல்லிகைப்பூ போல மென்மையாக வரும்!",
            "வெங்காயம் நறுக்கும் முன் பதினைந்து நிமிடம் குளிர்பதனப் பெட்டியில் வைத்து நறுக்கினால் கண்களில் ஒரு சொட்டு கண்ணீர் கூட வராது!",
            "மாதம் ஒருமுறை மிக்ஸி ஜாரில் கல் உப்பு போட்டு முப்பது வினாடி ஓடவிட்டால் பிளேடு புதிது போல கூர்மையாகிவிடும்!"
        ],
        "queries": ["wooden spoon cooking pot", "fresh white garlic cloves", "south indian idli sambar", px(533342), "electric blender kitchen"],
        "backups": ["cooking pot stove", "garlic bulbs kitchen", "indian idli plate", "purple onion", "smoothie blender"],
        "must_show": [
            "Must show a cooking pot or wooden spoon used in cooking",
            "Must show white garlic bulbs or cloves",
            "Must show South Indian white steamed idli on a plate",
            "Must show red or purple onions—reject mushrooms",
            "Must show an electric kitchen blender or mixer jar—reject stone mortars"
        ]
    },
    {
        "id": "women_festive_beauty_1",
        "niche": "women_hacks",
        "lang": "ta",
        "voice": "ta-IN-ValluvarNeural",
        "ta_title": "விழாக்களுக்கு முன் முகம் ஜொலிக்க 5 இயற்கை ரகசியங்கள்!",
        "subtitle": "வீட்டிலேயே இயற்கையான பொலிவைப் பெறும் எளிய வழிகள்",
        "labels": ["கஸ்தூரி மஞ்சள் மற்றும் தயிர் பூச்சு", "குளிர்ந்த பன்னீர் முகத் துடைப்பான்", "மருதாணி அடர் சிவப்பாக பிடிக்க", "கருவளையம் நீங்க வெள்ளரி சாறு", "உதடு மென்மையாக தேன் பராமரிப்பு"],
        "voice_lines": [
            "விழாக்களுக்கு முதல் நாள் கஸ்தூரி மஞ்சளுடன் தயிர் கலந்து முகத்தில் பூசி கழுவினால் முகம் தங்கம் போல ஜொலிக்கும்!",
            "தினமும் இரவு தூங்கும் முன் பஞ்சில் சுத்தமான பன்னீர் நனைத்து முகத்தை துடைத்தால் சருமம் புத்துணர்ச்சியுடன் இருக்கும்!",
            "மருதாணி காய்ந்ததும் தண்ணீரில் கழுவாமல் கிராம்பு ஆவி பிடித்து தேங்காய் எண்ணெய் தடவினால் அடர் சிவப்பாக பிடிக்கும்!",
            "கண்களுக்கு கீழே உள்ள கருவளையம் மறைய குளிர்ந்த வெள்ளரி துண்டுகளை பத்து நிமிடம் வைத்து எடுங்கள்!",
            "சர்க்கரையுடன் சிறிது தேன் கலந்து உதட்டில் மென்மையாக தேய்த்தால் வறட்சி நீங்கி உதடு இயற்கையாக சிவப்பாகும்!"
        ],
        "queries": ["yellow turmeric powder bowl", "pink rose petals water", "indian bride henna hands", "fresh cucumber slices", "honey dipper golden jar"],
        "backups": ["turmeric spice spoon", "pink roses spa", "mehendi henna design", "cucumber spa facial", "natural honey bowl"],
        "must_show": [
            "Must show yellow turmeric powder in a bowl or spoon",
            "Must show pink rose petals or rose water",
            "Must show henna or mehendi patterns on hands",
            "Must show green cucumber slices",
            "Must show golden honey in a jar or spoon"
        ]
    },
    {
        "id": "women_hair_care_2",
        "niche": "women_hacks",
        "lang": "ta",
        "voice": "ta-IN-ValluvarNeural",
        "ta_title": "முடி உதிர்வை நிறுத்தி அடர்த்தியாக வளர 5 இயற்கை வழிகள்!",
        "subtitle": "பெண்களுக்கான வீட்டு வைத்திய கூந்தல் பராமரிப்பு",
        "labels": ["வெதுவெதுப்பான தேங்காய் எண்ணெய்", "ஊறவைத்த வெந்தய விழுது", "கறிவேப்பிலை மற்றும் நெல்லிக்காய்", "ஈர முடியில் சீப்பு தவிர்ப்பு", "இரும்புச்சத்து நிறைந்த கீரைகள்"],
        "voice_lines": [
            "வாரம் இருமுறை வெதுவெதுப்பான தேங்காய் எண்ணெயால் வேர்க்கால்களில் மசாஜ் செய்தால் ரத்த ஓட்டம் அதிகரித்து முடி வளரும்!",
            "இரவு ஊறவைத்த வெந்தயத்தை அரைத்து தலையில் தடவி இருபது நிமிடம் கழித்து கழுவினால் பொடுகு மற்றும் முடி உதிர்வு உடனே நிற்கும்!",
            "தினமும் காலையில் ஐந்து பச்சை கறிவேப்பிலை மற்றும் ஒரு நெல்லிக்காய் சாப்பிடுவது இளநரையை தடுத்து கூந்தலுக்கு கருமை தரும்!",
            "தலை குளித்தவுடன் ஈரமான முடியை உடனே சீப்பால் சீவாமல் நன்கு உலர்ந்த பின் பெரிய பற்கள் கொண்ட சீப்பால் சீவுங்கள்!",
            "முருங்கைக்கீரை மற்றும் பேரீச்சம்பழம் போன்ற இரும்புச்சத்து உணவுகளை வாரம் மூன்று முறை உணவில் கட்டாயம் சேருங்கள்!"
        ],
        "queries": [px(3993449), px(4046316), px(1640774), px(3993324), px(1435735)],
        "backups": ["coconut oil bowl", "herbal paste bowl", "fresh green leaves", "woman brushing hair", "spinach healthy food"],
        "must_show": [
            "Must show coconut oil or hair care treatment",
            "Must show natural herbal paste or seeds in bowl",
            "Must show fresh green leaves or fruits",
            "Must show woman combing or caring for long hair",
            "Must show fresh green leafy vegetables or healthy food"
        ]
    }
]
