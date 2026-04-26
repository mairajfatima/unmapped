"""
skills_mapper.py
Maps free-text user input (education, experience, skills) to ISCO occupation codes.
Uses keyword matching — no ML needed for a 5-hour build.
"""

KEYWORD_TO_ISCO = {
    # Electronics / Tech repair
    "phone repair": "7421",
    "mobile repair": "7421",
    "phone technician": "7421",
    "electronics repair": "7421",
    "device repair": "7421",
    "hardware repair": "7421",
    "computer repair": "7421",
    "laptop repair": "7421",

    # Software / Coding
    "coding": "2512",
    "programming": "2512",
    "software": "2512",
    "developer": "2512",
    "web development": "2512",
    "python": "2512",
    "javascript": "2512",
    "html": "2512",
    "app development": "2512",

    # Business / Entrepreneurship
    "business": "1120",
    "entrepreneur": "1120",
    "self employed": "1120",
    "shop owner": "1120",
    "vendor": "1120",
    "trading": "1120",
    "market seller": "1120",
    "own business": "1120",

    # Retail / Sales
    "sales": "5220",
    "retail": "5220",
    "selling": "5220",
    "shop assistant": "5220",
    "cashier": "5220",
    "market stall": "5220",

    # Agriculture / Farming
    "farming": "6111",
    "agriculture": "6111",
    "crop": "6111",
    "farm": "6111",
    "field work": "6111",
    "harvest": "6111",
    "planting": "6111",

    # Teaching / Education
    "teaching": "3340",
    "teacher": "3340",
    "tutor": "3340",
    "education": "3340",
    "school": "3340",
    "training others": "3340",

    # Construction
    "construction": "7112",
    "building": "7112",
    "masonry": "7112",
    "carpentry": "7112",
    "plumbing": "7112",
    "electrician": "7112",
    "labour": "7112",

    # Office / Admin
    "office": "4110",
    "clerk": "4110",
    "admin": "4110",
    "data entry": "4110",
    "secretary": "4110",
    "receptionist": "4110",

    # Healthcare
    "health": "5321",
    "nurse": "5321",
    "caregiver": "5321",
    "health worker": "5321",
    "community health": "5321",
    "patient care": "5321",

    # Food / Processing
    "food": "7511",
    "butcher": "7511",
    "food processing": "7511",
    "cooking": "7511",
    "catering": "7511",
}

# Education level to a score (used in profile)
EDUCATION_SCORE = {
    "none": 1,
    "primary": 2,
    "secondary": 3,
    "vocational": 4,
    "tertiary": 5,
}

# Portable skill tags derived from informal experience
INFORMAL_SKILL_TAGS = {
    "languages": "Multilingual communication",
    "social media": "Digital literacy",
    "youtube": "Self-directed learning",
    "customer": "Customer relations",
    "manage": "Team or resource management",
    "repair": "Technical troubleshooting",
    "sell": "Sales and negotiation",
    "teach": "Knowledge transfer",
    "organise": "Organisational skills",
    "budget": "Financial management",
    "online": "Digital literacy",
    "mobile money": "Fintech / digital payments",
    "group": "Community organisation",
}


def map_to_isco(experience_text: str, skills_text: str) -> str:
    """
    Given free-text experience and skills, return the best matching ISCO code.
    Falls back to '1120' (entrepreneur) if nothing matches.
    """
    combined = (experience_text + " " + skills_text).lower()

    scores = {}
    for keyword, isco in KEYWORD_TO_ISCO.items():
        if keyword in combined:
            scores[isco] = scores.get(isco, 0) + 1

    if not scores:
        return "1120"  # default: entrepreneur/self-employed

    return max(scores, key=scores.get)


def extract_portable_skills(informal_text: str, languages: list) -> list:
    """
    Extract human-readable portable skill tags from informal experience.
    """
    skills = []
    text_lower = informal_text.lower()

    for keyword, skill_label in INFORMAL_SKILL_TAGS.items():
        if keyword in text_lower and skill_label not in skills:
            skills.append(skill_label)

    if languages and len(languages) > 1:
        skills.append(f"Multilingual ({', '.join(languages)})")

    # Always give credit for self-teaching
    if any(w in text_lower for w in ["youtube", "online", "self", "taught", "learned"]):
        if "Self-directed learning" not in skills:
            skills.append("Self-directed learning")

    return skills if skills else ["Practical hands-on experience"]


def build_profile(form_data: dict) -> dict:
    """
    Takes raw form input, returns a structured skills profile.
    This is the core of Module 1.
    """
    name = form_data.get("name", "User")
    age = form_data.get("age", "")
    education = form_data.get("education", "secondary")
    experience = form_data.get("experience", "")
    skills = form_data.get("skills", "")
    languages = form_data.get("languages", [])
    country = form_data.get("country", "ghana")

    isco_code = map_to_isco(experience, skills)
    portable_skills = extract_portable_skills(experience + " " + skills, languages)

    profile = {
        "name": name,
        "age": age,
        "country": country,
        "education_level": education,
        "education_score": EDUCATION_SCORE.get(education, 3),
        "isco_code": isco_code,
        "portable_skills": portable_skills,
        "languages": languages,
        "raw_experience": experience,
        "raw_skills": skills,
        "profile_version": "1.0",
        "standard": "ISCO-08 / ESCO aligned",
        "note": "This profile is portable across borders and sectors. Generated by UNMAPPED."
    }

    return profile