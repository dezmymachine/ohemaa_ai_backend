FOOD_DATABASE = [
    {
        "name": "White Rice",
        "gi": 73,
        "category": "Carb",
        "pcos_friendly": False,
        "alternatives": ["Brown Rice", "Unripe Plantain"],
    },
    {
        "name": "Brown Rice",
        "gi": 50,
        "category": "Carb",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "Ripe Plantain",
        "gi": 55,
        "category": "Carb",
        "pcos_friendly": False,
        "alternatives": ["Unripe Plantain", "Yam"],
    },
    {
        "name": "Unripe Plantain",
        "gi": 40,
        "category": "Carb",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "Fufu (white cassava)",
        "gi": 70,
        "category": "Carb",
        "pcos_friendly": False,
        "alternatives": ["Fufu from cocoyam", "Fufu from unripe plantain"],
    },
    {
        "name": "Kenkey",
        "gi": 45,
        "category": "Carb",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "Yam",
        "gi": 54,
        "category": "Carb",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "White Bread",
        "gi": 75,
        "category": "Carb",
        "pcos_friendly": False,
        "alternatives": ["Whole grain bread", "Hausa Koko"],
    },
    {
        "name": "Beans",
        "gi": 28,
        "category": "Protein",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "Cowpeas",
        "gi": 28,
        "category": "Protein",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "Tilapia",
        "gi": 0,
        "category": "Protein",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "Garden Eggs",
        "gi": 15,
        "category": "Vegetable",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "Kontomire",
        "gi": 15,
        "category": "Vegetable",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "Groundnut Soup",
        "gi": 25,
        "category": "Protein/Fat",
        "pcos_friendly": True,
        "alternatives": [],
    },
    {
        "name": "Malt",
        "gi": 65,
        "category": "Drink",
        "pcos_friendly": False,
        "alternatives": ["Water", "Unsweetened Bissap", "Unsweetened Koko"],
    },
    {
        "name": "Fanta",
        "gi": 68,
        "category": "Drink",
        "pcos_friendly": False,
        "alternatives": ["Water", "Bissap without sugar"],
    },
]

TOP_FRIENDLY = [f["name"] for f in FOOD_DATABASE if f["pcos_friendly"]][:5]


def recommend(food_query: str) -> dict:
    query = food_query.strip().lower()

    for food in FOOD_DATABASE:
        if query in food["name"].lower() or food["name"].lower() in query:
            if food["pcos_friendly"]:
                return {
                    "matched_food": food["name"],
                    "pcos_friendly": True,
                    "gi_index": food["gi"],
                    "recommendation": f"{food['name']} is PCOS-friendly with a glycemic index of {food['gi']}. It's a good choice.",
                    "alternatives": [],
                }
            else:
                alts = food["alternatives"]
                alt_str = " or ".join(alts) if alts else "lower-GI options"
                return {
                    "matched_food": food["name"],
                    "pcos_friendly": False,
                    "gi_index": food["gi"],
                    "recommendation": f"{food['name']} has a high glycemic index of {food['gi']}, which can worsen insulin resistance. Try {alt_str} instead.",
                    "alternatives": alts,
                }

    return {
        "matched_food": None,
        "pcos_friendly": None,
        "gi_index": None,
        "recommendation": f"No exact match for '{food_query}'. Here are some PCOS-friendly Ghanaian foods to consider.",
        "alternatives": TOP_FRIENDLY,
    }
