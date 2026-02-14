"""Predefined categories with semantic descriptions for AI matching."""

# Categories for TEXT files (sentence-transformers)
CATEGORIES = {
    "Finance": "invoice receipt payment bill tax statement account balance budget expense revenue profit financial transaction banking investment portfolio stocks savings loan credit debt interest money salary income",
    "Work": "meeting project presentation report deadline business office client proposal contract email correspondence professional work job company corporate memo agenda minutes",
    "Personal": "resume cv curriculum vitae passport certificate birth medical identification driver license personal private family cover letter bio profile about me portfolio",
    "Images": "photo picture image screenshot graphic visual artwork illustration drawing painting photography jpeg png gif wallpaper selfie camera",
    "Education": "homework assignment study lecture textbook exam quiz research paper academic school university learning course student class syllabus notes experiment program code programming cpp java python tutorial exercise lab practical",
    "Entertainment": "movie video music game song film show series episode entertainment fun recreation hobby anime streaming playlist album",
}

# Categories for IMAGE files (CLIP) - uses descriptive prompts for better accuracy
# CLIP works best with natural language descriptions like "a photo of..."
IMAGE_CATEGORIES = {
    "Screenshots": [
        "a screenshot of a computer screen",
        "a screenshot of a mobile phone",
        "a screenshot of a software application",
        "a screenshot of a website",
        "a screenshot of code or programming",
        "a screenshot of a chat or message",
    ],
    "Documents": [
        "a photo of a document",
        "a scanned document",
        "a photo of a receipt or invoice",
        "a photo of a form or paper",
        "a photo of text on paper",
        "a photo of a certificate or diploma",
    ],
    "People": [
        "a photo of a person",
        "a selfie",
        "a portrait photograph",
        "a group photo of people",
        "a photo of friends or family",
    ],
    "Nature": [
        "a photo of nature",
        "a landscape photograph",
        "a photo of mountains or hills",
        "a photo of the ocean or beach",
        "a photo of trees or forest",
        "a photo of flowers or plants",
        "a sunset or sunrise photo",
    ],
    "Animals": [
        "a photo of an animal",
        "a photo of a dog",
        "a photo of a cat",
        "a photo of a pet",
        "a photo of wildlife",
        "a photo of birds",
    ],
    "Food": [
        "a photo of food",
        "a photo of a meal",
        "a photo of a dish or plate",
        "a photo of dessert",
        "a photo of drinks or beverages",
    ],
    "Art": [
        "a piece of artwork",
        "a digital art illustration",
        "a drawing or sketch",
        "a painting",
        "a graphic design",
    ],
    "Travel": [
        "a travel photo",
        "a photo of a city or street",
        "a photo of a building or architecture",
        "a photo of a landmark or monument",
        "a vacation photo",
    ],
    "Memes": [
        "a meme",
        "a funny image",
        "a comic strip",
        "a cartoon meme",
        "an internet meme with text",
        "a humorous picture",
    ],
    "Vehicles": [
        "a photo of a car",
        "a photo of a motorcycle",
        "a photo of a bike or bicycle",
        "a photo of a plane or airplane",
        "a photo of a truck",
        "a photo of a vehicle",
        "a photo of a boat or ship",
    ],
    "Tech": [
        "a photo of a smartphone",
        "a photo of a computer or laptop",
        "a photo of gadgets or electronics",
        "a photo of a gaming setup",
        "a photo of headphones or earbuds",
        "a photo of a tablet or iPad",
        "a photo of technology devices",
    ],
    "Sports": [
        "a sports photo",
        "a photo of a football game",
        "a photo of basketball",
        "a photo of cricket",
        "a photo of someone playing sports",
        "a photo of a gym or workout",
        "a photo of athletes",
    ],
    "Other": [
        "a random photo",
        "a miscellaneous image",
        "an unclear or abstract image",
        "a blurry photo",
        "an unidentified object",
    ],
}
