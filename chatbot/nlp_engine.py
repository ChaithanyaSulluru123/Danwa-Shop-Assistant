import re
from datetime import time

from django.db.models import Count
from django.utils import timezone
from shop.models import Shop


CONVERSATION_RESPONSES = {
    "hi": "Hi! How can I help you?",
    "hello": "Hello! How can I help you?",
    "hey": "Hey! How can I help you?",
    "good morning": "Good morning! How can I help you?",
    "good afternoon": "Good afternoon! How can I help you?",
    "good evening": "Good evening! How can I help you?",
    "how are you": "I'm doing great! How can I help you find a shop?",
    "bye": "Bye! Have a nice day!",
    "goodbye": "Goodbye! See you again!",
    "see you": "See you! Take care!",
    "thanks": "You're welcome!",
    "thank you": "Happy to help!",
    "who are you": (
        "I am Danwa Shop Management Chatbot, "
        "developed using Python and Django."
    ),
    "what are you": "I am an NLP-based chatbot that helps you discover shops.",
    "are you a bot": "Yes! I am your Danwa Shop Assistant.",
    "are you a chatbot": "Yes! I am a Shop Management Chatbot.",
    "help": (
        "I can find shops by category, distance, rating, "
        "opening time, closing time and currently open status."
    ),
    "what can you do": (
        "I can find cake shops, food hubs, salons, grocery shops, "
        "restaurants and bakeries based on your requirements."
    ),
    "how can you help me": (
        "Tell me what type of shop you need. "
        "I can search by distance, rating, opening time and availability."
    ),
}

INTENT_KEYWORDS = {
    "LOWEST_RATED": [
        "lowest rated", "lowest rating", "lowest ratings", "least rated",
        "worst rated", "worst rating", "worst ratings"
    ],
    "HIGHEST_RATED": [
        "highest rated", "highest rating", "highest ratings", "best rated",
        "top rated", "most rated"
    ],
    "FARTHEST": ["farthest", "furthest", "most distant"],
    "NEAREST": ["nearest", "closest"],
    "OPEN_NOW": [
        "open now", "currently open", "open shops",
        "which shops are open"
    ],
    "ALL_SHOPS": ["all shops"],
}

CATEGORY_KEYWORDS = {
    "cake_hub": [
        "cake", "cakes", "sweet shop", "sweet shops",
        "sweets shop", "sweets shops"
    ],
    "food_hub": ["food hub", "food hubs", "food shop", "food shops"],
    "salon": ["salon", "salons", "beauty parlour", "beauty parlor"],
    "grocery": ["grocery", "groceries", "supermarket", "mart"],
    "restaurant": ["restaurant", "restaurants"],
    "bakery": ["bakery", "bakeries"],
}

FOOD_CATEGORIES = ["food_hub", "restaurant", "bakery", "cake_hub"]

FOOD_WORDS = {"food", "eat", "eating", "hungry"}

SHOP_WORDS = {
    "shop", "shops", "cake", "cakes", "salon", "salons",
    "grocery", "groceries", "restaurant", "restaurants",
    "bakery", "bakeries", "sweet", "sweets", "mart",
    "supermarket", "nearest", "closest", "farthest",
    "furthest", "distance", "within", "between", "rating",
    "rated", "highest", "lowest", "best", "worst", "open",
    "opens", "opening", "close", "closes", "closing",
    "shut", "shuts", "shutting",
    "currently", "all", "find", "search", "show", "list",
    "display", "top", "first", "above", "below", "under",
    "over", "minimum", "maximum", "related", "area",
    "near", "far", "available", "before", "after",
} | FOOD_WORDS

RATING_LOOKUPS = {
    "above": "gt",
    "over": "gt",
    "greater than": "gt",
    "below": "lt",
    "under": "lt",
    "less than": "lt",
    "at least": "gte",
    "minimum": "gte",
    "at most": "lte",
}

TIME_PATTERN = r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b"


def normalize_message(message):
    text = re.sub(r"[-_]", " ", message.lower().strip())
    text = re.sub(r"[^\w\s.:]", "", text)
    return re.sub(r"\s+", " ", text)


def expand_time_range(text):
    def expand(match):
        start, end, period = match.groups()
        start_period = period

        if int(start.split(":")[0]) % 12 > int(end.split(":")[0]) % 12:
            start_period = "am" if period == "pm" else "pm"

        return f"between {start} {start_period} and {end} {period}"

    return re.sub(
        r"(?:\b(?:between|from) )?\b(\d{1,2}(?::\d{2})?) (?:to|and) "
        r"(\d{1,2}(?::\d{2})?)\s*(am|pm)\b",
        expand,
        text
    )


def contains_any(text, keywords):
    return any(
        re.search(r"(?<!\w)" + re.escape(keyword) + r"(?!\w)", text)
        for keyword in keywords
    )


def find_match(text, keyword_map):
    for name, keywords in keyword_map.items():
        if contains_any(text, keywords):
            return name
    return None


def is_valid_shop_question(text):
    return bool(
        set(text.split()) & SHOP_WORDS
        or re.search(r"\b\d+(?:\.\d+)?\s*(?:km|kilometers?)\b", text)
    )


def extract_distance_range(text):
    match = re.search(
        r"(?:between|from)\s+"
        r"(\d+(?:\.\d+)?)\s*(?:km|kilometers?)?\s+"
        r"(?:and|to)\s+"
        r"(\d+(?:\.\d+)?)\s*(?:km|kilometers?)",
        text
    )
    if match:
        return sorted((float(match.group(1)), float(match.group(2))))
    return None


def extract_distance_limit(text):
    match = re.search(
        r"(?:within|under|below|less than|up to)"
        r"\s+(\d+(?:\.\d+)?)\s*(?:km|kilometers?)",
        text
    )
    return float(match.group(1)) if match else None


def extract_rating(text):
    number = (
        r"(\d+(?:\.\d+)?)"
        r"(?![\d.]*\s*(?:km|kilometers?|am|pm|minutes?|shops?)\b)(?!\.?\d|:)"
    )

    match = re.search(
        rf"\b({'|'.join(RATING_LOOKUPS)})\s+(?:an? )?"
        rf"(?:(?:rating|rated) (?:of )?)?{number}",
        text
    )
    if match:
        return RATING_LOOKUPS[match.group(1)], float(match.group(2))

    match = re.search(
        r"\b([0-5](?:\.\d+)?)(?: stars?| rating)? "
        r"(?:or|and) (?:above|higher|more|better)\b",
        text
    )
    if match:
        return "gte", float(match.group(1))

    return None


def to_time(match):
    hour = int(match.group(1))
    minute = int(match.group(2) or 0)

    if not 1 <= hour <= 12 or minute > 59:
        return None

    hour %= 12

    if match.group(3) == "pm":
        hour += 12

    return time(hour, minute)


def extract_requested_time(text):
    match = re.search(
        r"(\d+)\s+minutes?\s+(before|after)\s+" + TIME_PATTERN,
        text
    )

    if not match:
        at_time = re.search(
            r"(?<!that )(?<!which )\bopen (?:at|till|until) " + TIME_PATTERN,
            text
        )

        if at_time:
            return to_time(re.search(TIME_PATTERN, at_time.group(0)))

        return None

    base_time = to_time(re.search(TIME_PATTERN, match.group(0)))

    if base_time is None:
        return None

    minutes = int(match.group(1))
    total_minutes = base_time.hour * 60 + base_time.minute

    if match.group(2) == "before":
        total_minutes -= minutes
    else:
        total_minutes += minutes

    total_minutes %= 1440

    return time(total_minutes // 60, total_minutes % 60)


def apply_time_filter(shops, text):
    if extract_requested_time(text) is not None:
        return shops

    if re.search(r"\b(close|closes|closing|shut|shuts|shutting)\b", text):
        field = "closing_time"
    elif re.search(r"\b(open|opens|opening)\b", text) or text.startswith("between"):
        field = "opening_time"
    else:
        return shops

    matches = list(re.finditer(TIME_PATTERN, text))

    if not matches:
        return shops

    target = to_time(matches[0])

    if target is None:
        return shops

    if len(matches) >= 2 and re.search(r"\bbetween\b", text):
        end = to_time(matches[1])

        if end is not None:
            end_lookup = "lt" if field == "opening_time" else "lte"
            return shops.filter(
                **{
                    f"{field}__gte": target,
                    f"{field}__{end_lookup}": end
                }
            )

    context = text[:matches[0].start()] + " " + text[matches[0].end():]

    if re.search(
        r"\b(or earlier|or before|at or before|no later than|"
        r"before|earlier|by|up to)\b",
        context
    ):
        lookup = "lte"
    elif re.search(
        r"\b(or later|or after|at or after|after|later)\b",
        context
    ):
        lookup = "gte"
    else:
        lookup = "exact"

    return shops.filter(**{f"{field}__{lookup}": target})


def extract_limit(text):
    if re.search(r"\b(all|everything)\b", text):
        return 100

    match = (
        re.search(r"\b(?:top|first)\s+(\d+)\b", text)
        or re.search(r"\b(\d+)\s+shops?\b", text)
    )

    if match:
        return int(match.group(1))

    if re.search(
        r"\b(?:a|one|nearest|closest)\s+"
        r"(?:cake|grocery|food|salon|bakery|restaurant)?\s*shop\b",
        text
    ):
        return 1

    return 10


def is_shop_open(shop, current_time):
    opening = shop.opening_time
    closing = shop.closing_time

    if opening <= closing:
        return opening <= current_time <= closing

    return current_time >= opening or current_time <= closing


def get_most_popular_categories():
    categories = list(
        Shop.objects.values("type")
        .annotate(total=Count("id"))
        .order_by("-total", "type")
    )

    if not categories:
        return "No shops are currently listed."

    highest_count = categories[0]["total"]

    top_categories = [
        item for item in categories
        if item["total"] == highest_count
    ]

    category_names = dict(Shop.SHOP_TYPES)

    if len(top_categories) == 1:
        item = top_categories[0]
        return (
            f"{category_names[item['type']]} has the most shops "
            f"with {item['total']} shops listed."
        )

    result = "\n".join(
        f"{category_names[item['type']]}: {item['total']} shops"
        for item in top_categories
    )

    return (
        f"The following categories have the most shops, "
        f"with {highest_count} shops each:\n\n{result}"
    )


def format_shops(shops):
    if not shops:
        return "No matching shops found."

    return "\n\n".join(
        f"Shop: {shop.name}\n"
        f"Category: {shop.get_type_display()}\n"
        f"Distance: {shop.distance} km\n"
        f"Rating: {shop.rating}/5\n"
        f"Opening: {shop.opening_time.strftime('%I:%M %p')}\n"
        f"Closing: {shop.closing_time.strftime('%I:%M %p')}"
        for shop in shops
    )


def wants_rating_sort(text):
    distance_first = (
        r"\b(distance (over|rather than|instead of|more than) (the )?ratings?|"
        r"ratings? (doesnt|does not|dont|do not) matter|"
        r"(distance|nearness) not (the )?ratings?)\b"
    )
    rating_first = (
        r"\b(best|great|top)\b|"
        r"\bgood\b(?! (morning|afternoon|evening))|"
        r"\b(by|on) ratings?\b|"
        r"\bratings? (matters?|first|is (more |most )?important|"
        r"over distance|rather than|instead of|more than distance)\b|"
        r"\b(care|prefer|prioriti[sz]e|focus)\b[\w\s]*\bratings?\b"
    )
    return not re.search(distance_first, text) and bool(
        re.search(rating_first, text)
    )


def get_chatbot_response(message):
    if not isinstance(message, str) or not message.strip():
        return "Please enter a valid question."

    text = expand_time_range(normalize_message(message).rstrip(". "))

    if text in CONVERSATION_RESPONSES:
        return CONVERSATION_RESPONSES[text]

    if re.fullmatch(
        r"(what|how) (all )?(can|do) (you|u) (help( me)?( to)?( with)?|do)"
        r"( (search|find|look))?( for)?( me)?",
        text
    ):
        return CONVERSATION_RESPONSES["help"]

    if (
        re.search(r"\b(which|what)\s+categor(y|ies)\b", text)
        and re.search(r"\b(most|highest|maximum|largest)\b", text)
    ) or re.search(
        r"\b(most popular|highest number|largest number)\b.*\bcategory\b",
        text
    ):
        return get_most_popular_categories()

    shops = Shop.objects.all()

    named_shops = [
        shop for shop in shops
        if normalize_message(shop.name) in text
    ]

    if len(named_shops) == 1:
        return "I found the following shop:\n\n" + format_shops(named_shops)

    if named_shops:
        named_shops.sort(key=lambda s: (s.distance, -s.rating))
        return (
            f"I found {len(named_shops)} matching shop(s):\n\n"
            + format_shops(named_shops)
        )

    name_search = (
        re.search(r"\bwith (?:the word )?([\w ]+?) in (?:the |their |its )?names?\b", text)
        or re.search(
            r"\b(?:named|called|names? (?:contains?|containing|includes?|has)) "
            r"([\w ]+)$",
            text
        )
    )

    if name_search:
        term = name_search.group(1)
        matching = Shop.objects.filter(name__icontains=term)
        category = find_match(
            text.replace(name_search.group(0), " "), CATEGORY_KEYWORDS
        )

        if category:
            matching = matching.filter(type=category)

        matching = sorted(matching, key=lambda s: (s.distance, -s.rating))

        if not matching:
            return f"No shops have '{term}' in their name."

        return (
            f"I found {len(matching)} shop(s) with '{term}' in the name:\n\n"
            + format_shops(matching)
        )

    if not is_valid_shop_question(text):
        return (
            "Sorry, I couldn't understand your question. "
            "Please ask me about shops, categories, distance, "
            "ratings, opening times or currently open shops."
        )

    intent = find_match(text, INTENT_KEYWORDS)

    if intent == "ALL_SHOPS":
        shops = list(shops.order_by("distance"))
        return f"I found {len(shops)} shop(s):\n\n" + format_shops(shops)

    category = find_match(text, CATEGORY_KEYWORDS)

    if category:
        shops = shops.filter(type=category)
    elif contains_any(text, FOOD_WORDS):
        shops = shops.filter(type__in=FOOD_CATEGORIES)

    distance_range = extract_distance_range(text)

    if distance_range:
        minimum, maximum = distance_range
        shops = shops.filter(
            distance__gte=minimum,
            distance__lte=maximum
        )
    else:
        distance = extract_distance_limit(text)

        if distance is not None:
            shops = shops.filter(distance__lte=distance)

    rating_filter = extract_rating(text)

    if rating_filter:
        lookup, rating = rating_filter
        shops = shops.filter(**{f"rating__{lookup}": rating})

    shops = list(apply_time_filter(shops, text))

    requested_time = extract_requested_time(text)

    if requested_time and re.search(r"\b(still open|open (at|till|until))\b", text):
        shops = [
            shop for shop in shops
            if is_shop_open(shop, requested_time)
            and (
                shop.closing_time != requested_time
                or re.search(r"\bopen (till|until)\b", text)
            )
        ]
    elif intent == "OPEN_NOW":
        current_time = timezone.localtime().time().replace(tzinfo=None)
        shops = [
            shop for shop in shops
            if is_shop_open(shop, current_time)
        ]

    if intent == "HIGHEST_RATED" or (
        intent in (None, "OPEN_NOW") and wants_rating_sort(text)
    ):
        shops.sort(key=lambda s: (-s.rating, s.distance))
    elif intent == "LOWEST_RATED":
        shops.sort(key=lambda s: (s.rating, s.distance))
    elif intent == "FARTHEST":
        shops.sort(key=lambda s: (-s.distance, -s.rating))
    elif (
        intent is None
        and re.search(r"\b(open|opens|opening)\b.*\bbetween\b", text)
        and len(re.findall(TIME_PATTERN, text)) >= 2
    ):
        shops.sort(key=lambda s: (s.opening_time, s.distance))
    else:
        shops.sort(key=lambda s: (s.distance, -s.rating))

    extreme = re.search(r"\b(earliest|latest)\b", text)

    if not extreme and not re.search(TIME_PATTERN, text):
        extreme = re.search(r"\b(early)\b", text)
    hours = re.search(r"\b(open|opens|opening|close|closes|closing|shut|shuts|shutting)\b", text)

    if extreme and hours and shops:
        closing = hours.group(1).startswith(("clos", "shut"))

        def minutes(shop):
            value = shop.closing_time if closing else shop.opening_time
            total = value.hour * 60 + value.minute
            if closing and shop.closing_time <= shop.opening_time:
                total += 1440
            return total

        pick = max if extreme.group(1) == "latest" else min
        target = pick(minutes(shop) for shop in shops)

        shops = sorted(
            (shop for shop in shops if minutes(shop) == target),
            key=lambda s: (s.distance, -s.rating)
        )
    else:
        shops = shops[:extract_limit(text)]

    if not shops:
        return (
            "No shops match your requirements. "
            "Please try another search."
        )

    return f"I found {len(shops)} matching shop(s):\n\n" + format_shops(shops)