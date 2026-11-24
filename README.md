# gift-agent

סוכן LangGraph לאיתור מתנות. התכנון המלא: [docs/DESIGN.md](docs/DESIGN.md).

**מצב נוכחי:** שלב א', צעד 5 מתוך 8 (המעקב ב-[docs/DESIGN.md](docs/DESIGN.md), "סדר בנייה").
- הסוכן מזהה את הנמען מהזיכרון (SQLite מקומי). אם הזיהוי עמום, הוא שואל "לאיזה דני?" דרך interrupt.
- הוא משלים בקוד את מה שאפשר:
  - תאריך יום הולדת, מתאריך הלידה.
  - תקציב, מחציון המתנות הקודמות.
- הוא שואל סבב אחד, בלבד, על מה שעדיין חסר. אחרי הסבב (או אחרי "פשוט תציע"), ברירות מחדל ממלאות את החסר ומוצגות כהנחות.
- הוא כותב כותרת "מתייחס ל...".
- הוא מחפש בקטלוג לדוגמה דרך הכלי `search_catalog`, ומציע 3 מתנות.
- עדיין אין מבקר ושער סגירה.

## הרצה

1. Python 3.12:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. מפתח Gemini במשתנה הסביבה `GOOGLE_API_KEY`.
3. LangSmith (לא חובה, בשביל trace): להוסיף ל-`.env` את `LANGSMITH_TRACING=true` ואת `LANGSMITH_API_KEY`.
4. טעינת נמענים ומתנות לדוגמה למשתמש `demo` (פעם אחת). הם נכתבים ל-`data/memory.sqlite`:

   ```powershell
   .\.venv\Scripts\python.exe seed_demo.py
   ```

5. הרצה. ייתכנו שני סוגי שאלות:
   - אם יש כמה נמענים מתאימים, הסוכן שואל איזה מהם. התשובה היא מספר.
   - אם חסרים שדות קריטיים, הסוכן שואל עליהם. תשובה ריקה מדלגת על השאלה.

   ```powershell
   .\.venv\Scripts\python.exe run.py "gift request text"
   ```

## בדיקות

| פקודה | מה בודקת | רשת |
|---|---|---|
| `python tests/check_catalog.py` | סינון, דירוג, ערבוב לפי seed, והכלי `search_catalog` | לא |
| `python tests/check_recipients.py` | התאמת נמען (שם, כינוי, קשר), חישוב גיל, interrupt "לאיזה דני?" והמשך | לא |
| `python tests/check_critical.py` | שדות חסרים, תקציב מחציון ההיסטוריה, יום ההולדת הבא, interrupt השאלות, סבב אחד בלבד | לא |

**אקראיות:** הכלי מערבב מוצרים עם אותו ציון רלוונטיות, ולכן הרצה חוזרת יכולה להחזיר תוצאות אחרות. לתוצאה ניתנת לשחזור מעבירים seed:

```python
graph.invoke(inputs, {"configurable": {"catalog_seed": 42}})
```

## קבצים

| קובץ | תפקיד |
|---|---|
| `graph.py` | State, צמתים וגרף |
| `critical.py` | שדות קריטיים: מה ידוע, מאיזה מקור, ומה חסר. קוד בלבד |
| `memory.py` | פתיחת SQLite (Store ו-checkpointer), נתוני דמו, היסטוריית מתנות, התאמת נמען, חישוב גיל |
| `data/demo_gifts.json` | רשומות מתנה בדויות לדוגמה, בשביל תקציב מההיסטוריה |
| `catalog.py` | טעינת הקטלוג והכלי `search_catalog` |
| `data/catalog_sample.json` | 15 מוצרים לדוגמה (בדויים, יוחלפו בקטלוג האמיתי) |
| `data/demo_recipients.json` | נמענים בדויים לדוגמה: שני דני, ויצחק עם הכינוי איציק |
| `run.py` | הרצה משורת הפקודה. כל ההדפסות והקלט כאן, לא בצמתים |
| `seed_demo.py` | כתיבת נמעני הדמו לזיכרון |
