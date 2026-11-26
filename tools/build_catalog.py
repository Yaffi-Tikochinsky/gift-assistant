"""Builds data/catalog.json: the 15 products of data/catalog_sample.json (ids p001-p015, kept as they are,
because tests and demo gifts refer to them) plus generic product types written here.

Generic = no brand, no link, a plausible price in ILS (docs/DESIGN.md, decision 5).
Run once: python tools/build_catalog.py   (the output file is frozen and committed)
"""

import json
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
OCCASION_CODES = {"B": "birthday", "H": "holiday", "W": "wedding", "N": "housewarming", "G": "graduation",
                  "M": "bar_mitzvah", "T": "thanks", "A": "anniversary"}

# (name, description, price_ils, category, tags, occasions, (min_age, max_age), min_safe_age, delivery_days, attributes)
ITEMS = [
    # electronics
    ("מטען נייד 20,000mAh", "סוללה ניידת עם טעינה מהירה לשני מכשירים", 160, "electronics", ["tech", "travel", "practical"], "BGT", (14, 99), 10, 3, []),
    ("שעון מעורר עם תאריך עברי", "שעון דיגיטלי עם תאריך עברי ולועזי", 140, "electronics", ["home", "practical"], "BNT", (12, 99), 8, 3, []),
    ("סט ספרי סיפורים לנוער", "חמישה ספרי הרפתקאות בכריכה קשה", 220, "books", ["reading", "kids"], "BMH", (10, 16), 0, 4, []),
    ("מצלמה מיידית", "מצלמה שמדפיסה תמונה תוך שניות", 380, "electronics", ["photography", "creative", "trendy"], "BGM", (10, 99), 8, 4, []),
    ("אוזניות ספורט עמידות לזיעה", "אוזניות אלחוטיות עם תפס אוזן", 230, "electronics", ["sport", "running", "music"], "BG", (14, 99), 10, 3, []),
    ("צמיד כושר", "מודד צעדים, דופק ושינה", 199, "electronics", ["fitness", "sport", "tech"], "BG", (12, 99), 10, 3, []),
    ("מגהץ קיטור", "מגהץ אדים חזק עם סוליה קרמית", 260, "electronics", ["home", "practical"], "WN", (20, 99), 16, 4, []),
    ("מייבש שיער מקצועי", "מייבש שיער עם מפזר ומהירויות", 230, "electronics", ["beauty", "practical"], "BWT", (16, 99), 14, 3, []),
    ("מנורת לילה חכמה", "תאורה צבעונית עם שליטה מהטלפון", 120, "electronics", ["home", "tech", "decor"], "BN", (8, 99), 6, 3, []),
    ("מסגרת תמונות משפחתית מעץ", "קולאז׳ לשש תמונות משפחה", 150, "home", ["photography", "family", "home", "decor"], "BHA", (20, 99), 6, 5, []),
    ("מצלמה דיגיטלית קומפקטית", "מצלמה קטנה עם זום, לתמונות משפחה", 690, "electronics", ["photography", "family", "tech"], "BGA", (12, 99), 10, 5, []),
    ("טאבלט ציור לילדים", "לוח כתיבה אלקטרוני שנמחק בלחיצה", 70, "electronics", ["kids", "creative", "art"], "B", (4, 10), 3, 3, []),
    ("שעון יד דיגיטלי עמיד", "שעון ספורטיבי עם התראה ותאורה", 190, "electronics", ["practical", "sport"], "BM", (10, 99), 8, 3, []),
    ("מיקסר מטבח עומד", "מיקסר עם קערה ווים ללישה", 690, "home", ["baking", "kitchen", "practical"], "WN", (20, 99), 16, 5, []),
    # outdoors
    ("ערסל מטיולים", "ערסל קל עם רצועות לעצים", 140, "outdoors", ["outdoors", "hiking", "relaxing"], "BG", (12, 99), 8, 4, []),
    ("פנס ראש נטען", "פנס LED חזק עם טעינת USB", 95, "outdoors", ["outdoors", "hiking", "practical"], "BG", (10, 99), 8, 3, []),
    ("בקבוק שתייה תרמי", "שומר על קור 24 שעות", 110, "outdoors", ["outdoors", "practical", "fitness"], "BGT", (8, 99), 4, 3, []),
    ("אוהל קל לזוג", "אוהל שני אנשים, 2 ק\"ג", 650, "outdoors", ["outdoors", "hiking", "couple"], "BGA", (16, 99), 12, 6, []),
    ("מקלות הליכה", "זוג מקלות מתקפלים מאלומיניום", 180, "outdoors", ["hiking", "outdoors", "fitness"], "B", (16, 99), 10, 5, []),
    ("ערכת מנגל מתקפלת", "מנגל נייד עם כלים", 260, "outdoors", ["outdoors", "cooking", "family"], "BN", (20, 99), 18, 5, []),
    ("משקפת טבע", "משקפת 10x42 לצפייה בציפורים", 330, "outdoors", ["outdoors", "hiking", "nature"], "BG", (12, 99), 8, 5, []),
    ("כיסא מתקפל לשטח", "כיסא קל עם מחזיק כוס", 120, "outdoors", ["outdoors", "practical", "relaxing"], "BN", (12, 99), 6, 4, []),
    # food
    ("מארז קפה מיוחד", "שלושה סוגי פולי קפה טחונים טרי", 150, "food", ["coffee", "gourmet"], "BHT", (18, 99), 14, 3, ["kosher", "vegan"]),
    ("מארז תה פרימיום", "12 סוגי תה בקופסת עץ", 130, "food", ["tea", "gourmet", "relaxing"], "BHT", (16, 99), 10, 3, ["kosher", "vegan"]),
    ("מארז דבש וטעמים", "שלושה סוגי דבש וריבה", 110, "food", ["gourmet", "sweets"], "HT", (6, 99), 3, 3, ["kosher"]),
    ("סלסלת פירות מעוצבת", "פירות עונה בסלסלה", 180, "food", ["healthy", "gourmet"], "HT", (4, 99), 4, 1, ["kosher", "vegan"]),
    ("מארז שמן זית ותבלינים", "שמן זית כתית ותערובות תבלינים", 160, "food", ["cooking", "gourmet"], "HNT", (18, 99), 10, 3, ["kosher", "vegan"]),
    ("מארז עוגיות חמאה", "עוגיות אפויות בעבודת יד", 90, "food", ["sweets", "baking"], "BHT", (4, 99), 3, 2, ["kosher", "contains_dairy"]),
    ("מארז אגוזים קלויים", "תערובת אגוזים ושקדים", 120, "food", ["healthy", "gourmet"], "HT", (6, 99), 5, 2, ["kosher", "vegan", "contains_nuts"]),
    ("מארז גבינות בוטיק", "ארבע גבינות מחלבה קטנה", 210, "food", ["gourmet"], "HT", (12, 99), 3, 1, ["kosher", "contains_dairy"]),
    ("בקבוק יין אדום", "יין יבש מיקב ישראלי", 120, "food", ["wine", "gourmet"], "HNTA", (18, 99), 18, 2, ["kosher", "vegan"]),
    ("מארז חטיפים טבעוניים", "חטיפי פירות ודגנים", 85, "food", ["healthy", "sweets"], "BT", (4, 99), 3, 2, ["kosher", "vegan"]),
    ("מארז שוקולד חלב לילדים", "שוקולדים בצורות", 60, "food", ["sweets", "kids"], "BH", (3, 12), 3, 2, ["kosher", "contains_dairy"]),
    ("עוגת יום הולדת במשלוח", "עוגת שוקולד מעוצבת", 170, "food", ["sweets", "baking"], "B", (2, 99), 2, 1, ["kosher", "contains_dairy"]),
    # books
    ("ספר צילום טבע", "אלבום צילומים מרהיב של נופי הארץ", 190, "books", ["photography", "nature", "reading"], "BHT", (12, 99), 0, 3, []),
    ("ספר אפייה ביתית", "מתכונים ללחמים ועוגות", 120, "books", ["baking", "cooking"], "BN", (16, 99), 0, 3, []),
    ("ספר מדע פופולרי", "רב מכר על המוח והתודעה", 95, "books", ["reading", "stem"], "BGT", (16, 99), 0, 3, []),
    ("ספר קומיקס לילדים", "קומיקס הרפתקאות בהוצאה לילדים", 75, "books", ["reading", "kids", "art"], "BH", (8, 14), 0, 3, []),
    ("ספר ילדים מאויר", "סיפור לפני השינה בכריכה קשה", 70, "books", ["kids", "reading"], "B", (2, 7), 0, 3, []),
    ("ספר מסלולי טיול בארץ", "50 מסלולים עם מפות", 105, "books", ["hiking", "outdoors", "reading"], "BG", (14, 99), 0, 3, []),
    ("ספר הדרכה לשחמט", "מהפתיחה ועד סוף המשחק", 90, "books", ["strategy", "reading"], "BM", (10, 99), 0, 3, []),
    ("יומן כתיבה מעוצב", "מחברת עור עם עט", 95, "books", ["creative", "office", "personalized"], "BGT", (12, 99), 0, 3, []),
    ("ספר היסטוריה מאויר", "תולדות ירושלים בתמונות", 140, "books", ["reading", "judaica"], "BHM", (12, 99), 0, 3, []),
    ("ספר בישול לשבת וחג", "מתכונים לסעודות שבת וחג", 130, "books", ["cooking", "baking", "home"], "HNW", (20, 99), 0, 3, []),
    # toys
    ("לבני בנייה גדולות", "100 לבנים לפעוטות", 130, "toys", ["kids", "building"], "B", (2, 5), 2, 3, []),
    ("ערכת מדע לילדים", "20 ניסויים בכימיה ופיזיקה", 160, "toys", ["kids", "stem"], "BM", (8, 13), 8, 4, ["small_parts"]),
    ("מכונית על שלט", "מכונית שטח נטענת", 190, "toys", ["kids", "tech"], "B", (6, 12), 6, 3, ["small_parts"]),
    ("בובה רכה", "בובת פרווה גדולה", 90, "toys", ["kids"], "B", (0, 8), 0, 3, []),
    ("ערכת יצירה בחרוזים", "הכנת צמידים ושרשראות", 75, "toys", ["kids", "creative", "art"], "B", (6, 12), 6, 3, ["small_parts"]),
    ("מטבח צעצוע מעץ", "מטבח עם כלים וסירים", 420, "toys", ["kids", "family"], "B", (3, 7), 3, 6, []),
    ("טלסקופ לילדים", "טלסקופ עם חצובה וספר כוכבים", 280, "toys", ["kids", "stem", "nature"], "BM", (8, 14), 8, 5, []),
    ("קורקינט לילדים", "קורקינט מתקפל עם גלגלים מוארים", 220, "toys", ["kids", "sport", "outdoors"], "B", (5, 12), 5, 4, []),
    ("ערכת קסמים", "30 קסמים עם הוראות", 110, "toys", ["kids", "creative"], "B", (7, 12), 7, 3, ["small_parts"]),
    ("רכבת עץ", "מסילה וקרונות מעץ", 240, "toys", ["kids", "building"], "B", (3, 7), 3, 5, []),
    # games
    ("משחק קלפים מסיבה", "משחק צחוק ל-4 עד 10 משתתפים", 80, "games", ["family", "party"], "BHT", (12, 99), 8, 3, []),
    ("לוח שחמט מעץ", "לוח מתקפל עם כלים מגולפים", 190, "games", ["strategy", "family"], "BM", (8, 99), 6, 4, ["small_parts"]),
    ("משחק בנייה אסטרטגי", "משחק לוח של מסחר ובנייה", 210, "games", ["strategy", "family"], "BH", (10, 99), 8, 3, ["small_parts"]),
    ("משחק זיכרון לילדים", "קלפי זיכרון מאוירים", 55, "games", ["kids", "family"], "B", (3, 8), 3, 3, []),
    ("פאזל תלת ממדי", "דגם של בניין מפורסם", 140, "games", ["puzzle", "building"], "BM", (12, 99), 10, 4, ["small_parts"]),
    ("משחק טריוויה", "1000 שאלות ידע כללי", 120, "games", ["family", "party"], "BH", (12, 99), 8, 3, []),
    ("משחק בריחה בקופסה", "חידות לפתרון ב-60 דקות", 130, "games", ["puzzle", "couple", "family"], "BA", (14, 99), 10, 3, []),
    ("משחק קופסה כלכלי", "משחק מסחר ונדל״ן לכל המשפחה", 150, "games", ["family", "strategy"], "BH", (8, 99), 6, 3, ["small_parts"]),
    ("סט דומינו מעץ", "דומינו מעץ בקופסה מעוצבת", 90, "games", ["family", "strategy"], "BH", (6, 99), 4, 3, ["small_parts"]),
    # home
    ("סט כוסות יין", "שש כוסות קריסטל", 190, "home", ["home", "wine"], "WNA", (20, 99), 14, 4, []),
    ("נר ריחני בצנצנת", "נר סויה בניחוח לבנדר", 85, "home", ["home", "relaxing", "decor"], "BHNT", (16, 99), 14, 3, []),
    ("שמיכת פליז רכה", "שמיכה לספה בצבעים שונים", 150, "home", ["home", "relaxing"], "BHN", (6, 99), 3, 4, []),
    ("עציץ סוקולנטים", "שלושה צמחים בכלי קרמיקה", 95, "home", ["home", "gardening", "decor"], "BNT", (12, 99), 6, 3, []),
    ("מכשיר אדים ארומתרפי", "מפזר ריח עם תאורה", 140, "home", ["home", "wellness", "relaxing"], "BN", (16, 99), 12, 4, []),
    ("סט סכינים למטבח", "חמש סכינים עם מעמד", 320, "home", ["cooking", "kitchen", "practical"], "WN", (20, 99), 18, 5, []),
    ("סיר לחץ חשמלי", "סיר רב תכליתי עם תוכניות בישול", 450, "home", ["cooking", "kitchen", "practical"], "WN", (20, 99), 16, 5, []),
    ("מטחנת קפה חשמלית", "מטחנה עם דרגות טחינה", 230, "home", ["coffee", "kitchen"], "BNW", (18, 99), 14, 4, []),
    ("תמונת קנבס מעוצבת", "הדפס אמנותי לסלון", 260, "home", ["decor", "art", "home"], "NWA", (20, 99), 6, 6, []),
    ("ערכת גינון למרפסת", "עציצים, אדמה וזרעי תבלינים", 120, "home", ["gardening", "home", "creative"], "BN", (10, 99), 8, 4, []),
    ("מערכת כלי אוכל", "סט צלחות ל-6 סועדים", 380, "home", ["kitchen", "home", "practical"], "WN", (20, 99), 14, 6, []),
    ("שעון קיר מעץ", "שעון שקט בעיצוב סקנדינבי", 170, "home", ["decor", "home"], "NW", (20, 99), 6, 5, []),
    ("מצעים יוקרתיים", "סט סאטן כותנה לזוגי", 340, "home", ["home", "couple"], "WA", (20, 99), 0, 5, []),
    # experience
    ("שובר לארוחה זוגית", "ארוחת שף לשניים במסעדה", 450, "experience", ["couple", "gourmet"], "AWB", (18, 99), 18, 0, []),
    ("שובר לעיסוי", "עיסוי של שעה בספא", 320, "experience", ["wellness", "relaxing"], "BAT", (18, 99), 18, 0, []),
    ("שובר לסדנת בישול", "סדנה של ערב בקבוצה קטנה", 290, "experience", ["cooking", "creative"], "BA", (16, 99), 14, 0, []),
    ("שובר לחדר בריחה", "משחק לקבוצה של עד 5", 350, "experience", ["puzzle", "family", "party"], "BG", (12, 99), 12, 0, []),
    ("שובר לטיסת כדור פורח", "זריחה מעל העמק", 1200, "experience", ["outdoors", "couple"], "BA", (16, 99), 12, 0, []),
    ("שובר לסדנת צילום", "סדנה מעשית בשטח", 380, "experience", ["photography", "creative", "outdoors"], "BG", (14, 99), 12, 0, []),
    ("שובר לשייט משפחתי", "שייט של שעה בכנרת למשפחה", 280, "experience", ["family", "outdoors", "nature"], "BH", (4, 99), 4, 0, []),
    ("שובר לרכיבה על סוסים", "רכיבה מודרכת של שעה", 260, "experience", ["outdoors", "nature", "family"], "BM", (8, 99), 8, 0, []),
    ("שובר לטיול ג׳יפים", "טיול ג׳יפים מודרך בגליל", 320, "experience", ["outdoors", "nature", "family"], "BG", (10, 99), 10, 0, []),
    ("מנוי חודשי לחדר כושר", "כניסה חופשית לחודש", 250, "experience", ["fitness", "sport"], "BG", (16, 99), 16, 0, []),
    # fashion
    ("צעיף צמר", "צעיף רך בצבעים חמים", 120, "fashion", ["fashion"], "BH", (14, 99), 0, 3, []),
    ("ארנק עור", "ארנק עם מקום לכרטיסים", 180, "fashion", ["fashion", "practical"], "BGT", (16, 99), 0, 3, []),
    ("כובע מצחייה", "כובע כותנה עם רקמה", 75, "fashion", ["fashion", "sport", "outdoors"], "B", (8, 99), 0, 3, []),
    ("גרביים מצחיקות", "מארז 5 זוגות בעיצובים", 60, "fashion", ["fashion", "trendy"], "BT", (10, 99), 0, 3, []),
    ("תיק גב עירוני", "תיק עם תא למחשב נייד", 240, "fashion", ["fashion", "office", "practical"], "BG", (14, 99), 0, 4, []),
    ("משקפי שמש", "משקפיים עם הגנת UV", 210, "fashion", ["fashion", "outdoors", "trendy"], "B", (14, 99), 0, 3, []),
    # jewelry and beauty
    ("שרשרת כסף עם תליון", "כסף 925 עם תליון לב", 260, "jewelry", ["jewelry", "personalized"], "BA", (14, 99), 8, 5, []),
    ("צמיד חרוזים בעבודת יד", "צמיד אבנים טבעיות", 120, "jewelry", ["jewelry", "trendy"], "BT", (12, 99), 8, 3, []),
    ("שעון יד קלאסי", "שעון אנלוגי עם רצועת עור", 450, "jewelry", ["fashion", "jewelry"], "BGM", (14, 99), 8, 4, []),
    ("ערכת טיפוח לגבר", "ג'ל רחצה, קרם ובושם", 180, "beauty", ["beauty", "wellness"], "BT", (18, 99), 16, 3, []),
    ("ערכת טיפוח לפנים", "סרום, קרם לחות ומסכה", 220, "beauty", ["beauty", "wellness"], "BT", (18, 99), 16, 3, []),
    ("ערכת אמבט מפנקת", "מלחי אמבט ושמנים", 140, "beauty", ["beauty", "relaxing", "wellness"], "BT", (16, 99), 14, 3, []),
    # judaica
    ("פמוטים מעוצבים", "זוג פמוטים לשבת", 240, "judaica", ["judaica", "home"], "WNH", (20, 99), 12, 5, []),
    ("גביע קידוש מכסף", "גביע עם צלחת", 380, "judaica", ["judaica"], "MWH", (12, 99), 8, 5, []),
    ("חנוכייה מעוצבת", "חנוכייה מנירוסטה לשמן", 210, "judaica", ["judaica", "decor"], "HN", (12, 99), 12, 4, []),
    ("ספר תהילים מהודר", "כריכה מעוטרת עם הקדשה", 150, "judaica", ["judaica", "reading", "personalized"], "MBT", (12, 99), 0, 5, []),
    ("מגש סדר פסח", "מגש קרמיקה מצויר", 230, "judaica", ["judaica", "home"], "HN", (20, 99), 6, 5, []),
    ("כיסוי חלה רקום", "כיסוי בד עם רקמה בעבודת יד", 120, "judaica", ["judaica", "home"], "WNH", (20, 99), 0, 4, []),
    # office
    ("עט נובע", "עט מתכת בקופסת מתנה", 160, "office", ["office", "personalized"], "GMT", (14, 99), 10, 3, []),
    ("מעמד למחשב נייד", "מעמד אלומיניום ארגונומי", 140, "office", ["office", "practical", "tech"], "GT", (16, 99), 8, 3, []),
    ("ספל חכם שומר חום", "ספל שמחמם את המשקה", 290, "office", ["coffee", "tech", "office"], "BT", (18, 99), 14, 4, []),
    ("מחברת חכמה", "מחברת שנסרקת לענן", 170, "office", ["office", "tech", "creative"], "GT", (14, 99), 8, 3, []),
    # sport
    ("מזרן יוגה", "מזרן מונע החלקה עם רצועה", 130, "sport", ["fitness", "wellness"], "BT", (12, 99), 6, 3, []),
    ("כדורגל מקצועי", "כדור מידה 5", 110, "sport", ["sport", "football", "outdoors"], "BM", (8, 99), 6, 3, []),
    ("משקולות מתכווננות", "זוג משקולות עד 10 ק\"ג", 260, "sport", ["fitness", "sport"], "B", (16, 99), 14, 5, []),
    ("רולר לעיסוי שרירים", "גליל קצף להתאוששות", 90, "sport", ["fitness", "wellness"], "BT", (14, 99), 10, 3, []),
    ("סל כדורסל לחצר", "סל עומד מתכוונן עם כדור", 290, "sport", ["sport", "outdoors", "family"], "BM", (8, 99), 6, 5, []),
    ("מחבט פאדל", "מחבט עם כדורים לחוף", 120, "sport", ["sport", "outdoors", "family"], "B", (10, 99), 8, 3, []),
    # pets
    ("מגש הגשה מעוצב", "מגש עץ וזכוכית לשולחן השבת", 170, "home", ["home", "decor"], "WNH", (20, 99), 6, 4, []),
    ("קופסת תכשיטים מעץ", "קופסה עם מגירות ומראה", 120, "home", ["jewelry", "decor"], "BT", (10, 99), 6, 3, []),
]


def build():
    sample = json.loads((DATA / "catalog_sample.json").read_text(encoding="utf-8"))
    catalog = list(sample)
    for i, (name, desc, price, category, tags, occ, (lo, hi), safe, days, attrs) in enumerate(ITEMS, len(sample) + 1):
        catalog.append({
            "id": f"p{i:03d}", "name": name, "description": desc, "price_ils": price, "category": category,
            "tags": tags, "occasion_tags": [OCCASION_CODES[c] for c in occ],
            "age_range": {"min": lo, "max": hi}, "min_safe_age": safe, "delivery_days": days,
            "attributes": attrs, "image_url": None, "url": None,
        })
    ids = [p["id"] for p in catalog]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate product ids")
    (DATA / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=1), encoding="utf-8")
    return catalog


if __name__ == "__main__":
    catalog = build()
    print(f"{len(catalog)} products, {len({p['category'] for p in catalog})} categories -> data/catalog.json")
