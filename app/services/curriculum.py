"""Zero-to-developer curriculum — 30 lessons, ALL 30 PLAYABLE.

Honest status: every lesson has explain + example + exercise + hints +
Puriyala. Web/SQL/Git/Docker lessons use a labelled Python simulation
practice (real syntax explained in the lesson; real tools in Build Studio /
AI Teacher), because the safe practice interpreter runs Python only.
"""

ROADMAP = [
    {"stage": 1, "slug": "python-basics", "title": "Python Basics", "status": "playable",
     "topics": ["print", "variables", "numbers", "input", "conditions", "loops", "functions", "lists"]},
    {"stage": 2, "slug": "python-next", "title": "Python Next Level", "status": "playable",
     "topics": ["strings", "dictionaries", "files", "errors", "modules", "OOP basics"]},
    {"stage": 3, "slug": "dsa", "title": "Problem Solving & DSA", "status": "playable",
     "topics": ["logic", "arrays/strings", "searching/sorting", "stack/queue", "Big-O"]},
    {"stage": 4, "slug": "web", "title": "Web: HTML/CSS/JavaScript", "status": "playable",
     "topics": ["HTML", "CSS", "JavaScript", "DOM", "fetch API"]},
    {"stage": 5, "slug": "sql-api", "title": "SQL & Backend APIs", "status": "playable",
     "topics": ["SQL tables", "SELECT/JOIN", "FastAPI", "auth", "testing"]},
    {"stage": 6, "slug": "git-deploy", "title": "Git, Projects & Deployment", "status": "playable",
     "topics": ["Git/GitHub", "capstone project", "Docker", "cloud deploy", "portfolio"]},
    {"stage": 7, "slug": "interview", "title": "Interview Preparation", "status": "outline",
     "topics": ["coding questions", "project explain", "HR questions", "resume"]},
]

ANALOGIES = {
    "print": {"shop": "Shop board la 'Open' nu ezhudhuradhu maadhiri — print screen la kaattum.",
              "bike": "Bike meter la speed theriyuradhu maadhiri — print value-a screen la kaattum.",
              "food": "Menu card la dish peru theriyuradhu maadhiri — print screen la kaattum.",
              "cricket": "Scoreboard la score theriyuradhu maadhiri — print screen la kaattum.",
              "general": "Notebook la ezhudhi kaatturadhu maadhiri — print screen la kaattum."},
    "variables": {"shop": "Variable na peru vacha dabba. 'price' dabba la 20 vacha, price na 20.",
                  "bike": "Variable na peru vacha box. 'speed' box la 60 vacha, speed na 60.",
                  "food": "Variable na peru vacha paathiram. 'sugar' la 2 spoon vacha, sugar na 2.",
                  "cricket": "Variable na peru vacha box. 'score' box la 100 vacha, score na 100.",
                  "general": "Variable na peru vacha box. Peru solli value edukalam."},
    "numbers": {"shop": "Bill calculation maadhiri: 4 tea x 20 rupees = 80.",
                "bike": "Petrol calculation: 2 litre x 100 rupees = 200.",
                "food": "4 dosa x 60 rupees = 240, adhe calculation dhaan code la.",
                "cricket": "6 ball la ovvoru ball 4 runs na total 24.",
                "general": "Calculator maadhiri dhaan, aana code la ezhudhurom."},
    "input": {"shop": "Customer kitta 'enna venum?' nu kekkuradhu maadhiri input kelvi kekkum.",
              "bike": "Petrol bunk la 'evlo litre?' nu kekkuradhu maadhiri.",
              "food": "Hotel la order kekkuradhu maadhiri — input answer vaangum.",
              "cricket": "Umpire kitta score kekkuradhu maadhiri.",
              "general": "Kelvi ketu answer vaanguradhu dhaan input."},
    "conditions": {"shop": "Stock irundha sell pannu, illana 'illa' nu sollu — adhu dhaan if/else.",
                   "bike": "Petrol irundha po, illana bunk po — condition base panni mudivu.",
                   "food": "Pasicha saapidu, illana wait pannu.",
                   "cricket": "Score 200 mela na win, illana lose.",
                   "general": "Condition true na oru velai, false na vera velai."},
    "loops": {"shop": "10 customer-kum bill podanum na ore velaya 10 time — adhu loop.",
              "bike": "Tyre suthuradhu maadhiri — ore velai marubadiyum marubadiyum.",
              "food": "10 dosa sudanum na ore step 10 time.",
              "cricket": "6 ball oru over — ore velai 6 time.",
              "general": "Ore velaya pala time seiyuradhu dhaan loop."},
    "functions": {"shop": "Bill podura velaya oru peru vachu save panna, eppo venum naalum koopdalam.",
                  "bike": "Bike start panra steps set — oru peru vacha function.",
                  "food": "Tea podura recipe — peru vachu, eppo venum naalum use pannalam.",
                  "cricket": "Bowling action set — repeat panna ready.",
                  "general": "Peru vacha velai set, marubadiyum use pannalam."},
    "lists": {"shop": "Shelf la porul list maadhiri — pala porul ore idathula varisaiya.",
              "bike": "Tool kit la tools varisaiya vachirukuradhu maadhiri.",
              "food": "Menu list maadhiri — pala dish ore list la.",
              "cricket": "Team players list maadhiri — 11 peru varisaiya.",
              "general": "Pala value ore variable la varisaiya vachukuradhu dhaan list."},
}


def _playable(slug, concept, title, explain, example, mistakes, exercise, hints, stage="python-basics"):
    return {"slug": slug, "stage": stage, "concept": concept, "title": title,
            "status": "playable", "explain_tanglish": explain, "code_example": example,
            "common_mistakes": mistakes, "exercise": exercise, "hints": hints}


PLAYABLE_LESSONS = [
    _playable("python-print", "print", "print — Screen la kaattu",
              "print() bracket kulla irukkuradha screen la kaattum. Text na quotes: "
              "print(\"Vanakkam\"). Number na quotes venaam: print(20).",
              "print(\"Vanakkam\")\nprint(20)",
              ["Print capital P — Python small p dhaan puriyum", "Text ku quotes podaama viduradhu"],
              {"prompt": "Unga peru print pannunga. Example: print(\"Mohamed\")",
               "check": "any_text_print"},
              ["print( nu start pannunga", "Peru quotes kulla: print(\"...\")"]),
    _playable("python-variables", "variables", "Variables — Peru vacha box",
              "Variable na peru vacha box. price = 20 na price box la 20. "
              "print(price) panna 20 theriyum. Variable ku quotes poda koodadhu.",
              "price = 20\nprint(price)",
              ["print(\"price\") quotes potta peru dhaan theriyum, value theriyaadhu",
               "Variable peru spelling maathi ezhuduradhu"],
              {"prompt": "price = 20 create panni print(price) pannunga. Output 20 varanum.",
               "expected_output": "20"},
              ["First line: price = 20", "Second line: print(price) — quotes illaama"]),
    _playable("python-numbers", "numbers", "Numbers & Calculation",
              "Python calculator maadhiri: + add, - subtract, * multiply, / divide. "
              "Numbers ku quotes poda koodadhu, quotes potta text aayidum.",
              "price = 20\nquantity = 4\ntotal = price * quantity\nprint(total)",
              ["\"20\" quotes potta calculation nadakaadhu"],
              {"prompt": "price=20, quantity=4, total calculate panni print pannunga. Output 80.",
               "expected_output": "80"},
              ["total = price * quantity", "print(total)"]),
    _playable("python-input", "input", "input — User kitta kelunga",
              "input() user kitta kelvi kekkum, answer-a variable la save pannum. "
              "Answer eppovum text dhaan varum; number calculation ku int() venum.",
              "name = input(\"Unga peru enna? \")\nprint(\"Vanakkam\", name)",
              ["input answer text — calculation ku int(input(...)) venum"],
              {"prompt": "shop = input(\"Shop peru enna? \") ezhudhi print(shop) pannunga. "
                         "(Test answer automatic-aa 'Sri Lakshmi Stores' varum)",
               "expected_output": "Sri Lakshmi Stores", "simulated_input": ["Sri Lakshmi Stores"]},
              ["shop = input(\"Shop peru enna? \")", "print(shop)"]),
    _playable("python-conditions", "conditions", "if / else — Mudivu edukkuradhu",
              "if condition true na ulla code run aagum, illana else run aagum. "
              "if line kadaisila ':' podanum, ulla lines ku 4 space vidanum.",
              "marks = 50\nif marks >= 40:\n    print(\"Pass\")\nelse:\n    print(\"Fail\")",
              ["if line la ':' marandhururadhu", "Ulla line ku space vidaama ezhuduradhu",
               "= (save) vs == (equal-aa check) confuse aaguradhu"],
              {"prompt": "stock = 0 vachu, stock > 0 na print(\"Irukku\"), illana print(\"Illa\") "
                         "ezhudhunge. Output: Illa",
               "expected_output": "Illa"},
              ["stock = 0", "if stock > 0:", "    print(\"Irukku\")", "else:", "    print(\"Illa\")"]),
    _playable("python-loops", "loops", "for loop — Marubadiyum marubadiyum",
              "for loop ore velaya pala time seiyum. range(3) na 0,1,2 — moonu time. "
              "Ulla lines ku 4 space vidanum.",
              "for i in range(3):\n    print(\"Vanakkam\")",
              ["range(3) 1 la irundhu start nu nenaikuradhu — 0 la irundhu dhaan",
               "Loop ulla line ku space vidaama viduradhu"],
              {"prompt": "for loop vachu 1, 2, 3 print pannunga (ovvonna thani line). "
                         "Hint: range(1, 4) use pannunga.",
               "expected_output": "1\n2\n3"},
              ["for i in range(1, 4):", "    print(i)"]),
    _playable("python-functions", "functions", "Functions — Peru vacha velai",
              "Function na peru vacha velai set. def vachu create pannuvom, peru solli "
              "koopduvom. return vachu answer thirumba kudukum.",
              "def total(price, qty):\n    return price * qty\n\nprint(total(20, 4))",
              ["Function create panni koopdaama viduradhu", "return vs print confuse"],
              {"prompt": "def double(n): return n * 2 — aprom print(double(10)) pannunga. Output 20.",
               "expected_output": "20"},
              ["def double(n):", "    return n * 2", "print(double(10))"]),
    _playable("python-lists", "lists", "Lists — Varisaiya vachuko",
              "List pala value ore variable la varisaiya vachukum: items = [\"tea\", \"coffee\"]. "
              "Counting 0 la irundhu: items[0] first. len(items) evlo irukku nu sollum. "
              "append() pudhu item add pannum.",
              "items = [\"tea\", \"coffee\"]\nprint(items[0])\nprint(len(items))",
              ["First item index 1 nu nenaikuradhu — 0 dhaan", "List ku [] bracket marandhururadhu"],
              {"prompt": "items = [\"tea\", \"coffee\", \"juice\"] create panni print(len(items)) "
                         "pannunga. Output 3.",
               "expected_output": "3"},
              ["items = [\"tea\", \"coffee\", \"juice\"]", "print(len(items))"]),
    _playable("python-strings", "strings", "Strings — Text velai",
              "String na text. .upper() periya letter, .lower() chinna letter. "
              "f-string la value text kulla serkalam: f\"Total {total}\".",
              "name = \"mohamed\"\nprint(name.upper())\nprint(f\"Vanakkam {name}\")",
              ["upper() bracket marandhururadhu", "f-string la f podaama viduradhu"],
              {"prompt": "name = \"mohamed\" vachu print(name.upper()) pannunga. Output MOHAMED.",
               "expected_output": "MOHAMED"},
              ["name = \"mohamed\"", "print(name.upper())"], stage="python-next"),
    _playable("python-dictionaries", "dictionaries", "Dictionaries — Peru-value jodi",
              "Dictionary peru-value jodi vachukum: prices = {\"tea\": 20}. "
              "prices[\"tea\"] na 20. Shop rate list maadhiri.",
              "prices = {\"tea\": 20, \"coffee\": 30}\nprint(prices[\"tea\"])",
              ["Key ku quotes podaama viduradhu", "[] vs {} confuse"],
              {"prompt": "prices = {\"tea\": 20, \"coffee\": 30} create panni print(prices[\"coffee\"]) pannunga. Output 30.",
               "expected_output": "30"},
              ["prices = {\"tea\": 20, \"coffee\": 30}", "print(prices[\"coffee\"])"], stage="python-next"),
    _playable("python-errors", "errors", "Error Handling — try/except",
              "try kulla risk code, except kulla error vandha enna pannanum. "
              "Program crash aagaama safe-aa handle pannum.",
              "try:\n    print(10 / 0)\nexcept:\n    print(\"Error handle panniten\")",
              ["except la colon marandhururadhu", "try/except rendu laiyum space"],
              {"prompt": "try la print(10 / 0), except la print(\"Safe\") ezhudhunge. Output Safe.",
               "expected_output": "Safe"},
              ["try:", "    print(10 / 0)", "except:", "    print(\"Safe\")"], stage="python-next"),
    _playable("python-oop", "oop", "OOP Basics — Class & Object",
              "Class na blueprint (veedu plan), object na adhu la irundhu senja porul. "
              "__init__ object create aagum bodhu run aagum, self andha object.",
              "class Shop:\n    def __init__(self, name):\n        self.name = name\n\ns = Shop(\"Sri Stores\")\nprint(s.name)",
              ["self podaama viduradhu", "Class peru capital letter la start panna nalla practice"],
              {"prompt": "class Shop, __init__ la self.name = name, s = Shop(\"Sri\") create panni print(s.name) pannunga. Output Sri.",
               "expected_output": "Sri"},
              ["class Shop:", "    def __init__(self, name):", "        self.name = name",
               "s = Shop(\"Sri\")", "print(s.name)"], stage="python-next"),
]

PLAYABLE_LESSONS += [
    _playable("python-files", "files", "Files & Data Save — Notes App",
              "Real app la data file/DB la save aagum. Practice la list la notes save panni "
              "append vachu add pannuvom — adhe logic dhaan file save oda base.",
              "notes = []\nnotes.append(\"Tea 20\")\nprint(len(notes))",
              ["append bracket marandhururadhu"],
              {"prompt": "notes = [] create panni, notes.append(\"Tea\") aprom print(len(notes)) pannunga. Output 1.",
               "expected_output": "1"},
              ["notes = []", "notes.append(\"Tea\")", "print(len(notes))"], stage="python-next"),
    _playable("dsa-logic", "logic", "Logic Building — Sum Pattern",
              "Problem-a chinna step-aa pirikuradhu dhaan logic. Total sum ku: total=0, "
              "ovvoru number-aiyum add pannunga.",
              "total = 0\nfor i in range(1, 5):\n    total += i\nprint(total)",
              ["total first 0 podaama viduradhu"],
              {"prompt": "1 la irundhu 10 varaikkum sum print pannunga. Output 55.",
               "expected_output": "55"},
              ["total = 0", "for i in range(1, 11):", "    total += i", "print(total)"], stage="dsa"),
    _playable("dsa-arrays", "arrays", "Arrays — Biggest Number",
              "List la periya number kandupidikka: first-a biggest nu vachu, ovvonnaiyum compare pannunga.",
              "marks = [40, 85, 60]\nbig = marks[0]\nfor m in marks:\n    if m > big:\n        big = m\nprint(big)",
              ["big first value podaama 0 vachururadhu (negative numbers la thappu)"],
              {"prompt": "marks = [40, 85, 60] la biggest print pannunga. Output 85.",
               "expected_output": "85"},
              ["big = marks[0]", "for m in marks:", "    if m > big:", "        big = m", "print(big)"], stage="dsa"),
    _playable("dsa-search-sort", "search_sort", "Searching — Item Irukka?",
              "Linear search: ovvoru item-aa check panni theduradhu. Binary search sorted list la paadhi paadhiya thedum — fast.",
              "items = [\"tea\", \"coffee\"]\nfound = 0\nfor x in items:\n    if x == \"coffee\":\n        found = 1\nprint(found)",
              ["== ku badhila = poduradhu"],
              {"prompt": "items = [\"tea\", \"coffee\"] la coffee irundha print(1) varura maadhiri ezhudhunge. Output 1.",
               "expected_output": "1"},
              ["found = 0", "for x in items:", "    if x == \"coffee\":", "        found = 1", "print(found)"], stage="dsa"),
    _playable("dsa-stack-queue", "stack_queue", "Stack — Plate Aduppu",
              "Stack: last potta plate dhaan first edukka mudiyum (LIFO). append podum, pop edukkkum.",
              "stack = []\nstack.append(10)\nstack.append(20)\nprint(stack.pop())",
              ["pop empty list la panna error"],
              {"prompt": "stack la 10, 20 append panni print(stack.pop()) pannunga. Output 20.",
               "expected_output": "20"},
              ["stack = []", "stack.append(10)", "stack.append(20)", "print(stack.pop())"], stage="dsa"),
    _playable("dsa-big-o", "big_o", "Big-O — Speed Puriyunga",
              "Big-O code evlo fast nu sollum. Oru loop = O(n). Loop kulla loop = O(n²) slow. "
              "Interview la kandippa kepanga.",
              "count = 0\nfor i in range(5):\n    count += 1\nprint(count)",
              ["Rendu nested loop speed-a romba korachudum"],
              {"prompt": "count loop vachu range(5) evlo time run aagudhu nu print pannunga. Output 5.",
               "expected_output": "5"},
              ["count = 0", "for i in range(5):", "    count += 1", "print(count)"], stage="dsa"),
]

PLAYABLE_LESSONS += [
    _playable("python-modules", "modules", "Modules & pip — Ready-made Tools",
              "Module na ready-made tool box. import math panna maths tools varum: "
              "math.sqrt(16) = 4.0. pip install vachu vera library download pannalam "
              "(real computer la). Practice la safety kaaga math mattum allowed.",
              "import math\nprint(math.sqrt(16))\nprint(math.ceil(4.2))",
              ["import math podaama math.sqrt use panradhu", "pip package peru spelling thappu"],
              {"prompt": "import math panni print(math.sqrt(25)) pannunga. Output 5.0.",
               "expected_output": "5.0"},
              ["import math", "print(math.sqrt(25))"], stage="python-next"),
    _playable("web-html", "html", "HTML — Page Structure",
              "HTML web page oda skeleton: <h1> periya heading, <p> paragraph, "
              "<button> button. Tag open <h1>, close </h1>. Practice simulation: "
              "HTML line-a Python print la ezhudhi paarunga — real page Build Studio la try pannalam.",
              "print(\"<h1>Vanakkam</h1>\")\nprint(\"<p>En first page</p>\")",
              ["Close tag </h1> marandhururadhu", "Tag spelling thappu"],
              {"prompt": "print vachu <h1>Vanakkam</h1> output kaattunga.",
               "expected_output": "<h1>Vanakkam</h1>"},
              ['print("<h1>Vanakkam</h1>")'], stage="web"),
    _playable("web-css", "css", "CSS — Style & Layout",
              "CSS page-a azhaga kaattum: h1 { color: teal; } na heading teal colour. "
              "flexbox items-a varisaiya arrange pannum. Practice simulation: CSS rule-a print pannunga.",
              "print(\"h1 { color: teal; }\")",
              ["Semicolon ; marandhururadhu", "Curly bracket {} close pannaama viduradhu"],
              {"prompt": "print vachu indha CSS rule output kaattunga: h1 { color: teal; }",
               "expected_output": "h1 { color: teal; }"},
              ['print("h1 { color: teal; }")'], stage="web"),
    _playable("web-javascript", "javascript", "JavaScript Basics",
              "JavaScript browser la run aagum: let name = \"Mohamed\"; "
              "console.log(\"Vanakkam \" + name); — Python print maadhiri dhaan. "
              "Practice simulation Python la adhe logic ezhudhunge.",
              "name = \"Mohamed\"\nprint(\"Vanakkam\", name)",
              ["JS la let/const podaama variable create panradhu", "console.log spelling"],
              {"prompt": "name = \"Mohamed\" vachu print(\"Vanakkam\", name) pannunga. Output: Vanakkam Mohamed",
               "expected_output": "Vanakkam Mohamed"},
              ['name = "Mohamed"', 'print("Vanakkam", name)'], stage="web"),
    _playable("web-dom-fetch", "dom", "DOM & Fetch API",
              "DOM na page oda parts, JavaScript vachu maathalam. fetch() server kitta "
              "data kekkum, answer JSON (dictionary maadhiri) varum. Practice simulation: "
              "server response dictionary la irundhu value edukkuradhu.",
              "response = {\"item\": \"tea\", \"price\": 20}\nprint(response[\"price\"])",
              ["fetch answer vara wait pannaama use panradhu (await marandhururadhu)"],
              {"prompt": "response = {\"item\": \"tea\", \"price\": 20} la price print pannunga. Output 20.",
               "expected_output": "20"},
              ['response = {"item": "tea", "price": 20}', 'print(response["price"])'], stage="web"),
    _playable("sql-basics", "sql", "SQL Basics — Tables & SELECT",
              "SQL database kitta kekkura language: SELECT name FROM students WHERE marks > 40; "
              "na 40 mela marks edutha students peru kodu. Practice simulation: list la filter panradhu adhe logic.",
              "students = [{\"name\": \"Asha\", \"marks\": 85}, {\"name\": \"Ravi\", \"marks\": 30}]\n"
              "for s in students:\n    if s[\"marks\"] > 40:\n        print(s[\"name\"])",
              ["WHERE condition podaama ella data-vum edukkuradhu", "Table/column peru spelling"],
              {"prompt": "students list la marks > 40 irukkura peru print pannunga. Output Asha.",
               "expected_output": "Asha"},
              ['students = [{"name": "Asha", "marks": 85}, {"name": "Ravi", "marks": 30}]',
               "for s in students:", '    if s["marks"] > 40:', '        print(s["name"])'], stage="sql-api"),
    _playable("sql-join", "sql_join", "SQL JOIN & PostgreSQL",
              "JOIN rendu table-a connect pannum: student peru oru table, marks vera table, "
              "id vachu join. PostgreSQL real database — indha app-um adhu dhaan use pannudhu. "
              "Practice simulation: rendu dictionary combine panradhu.",
              "student = {\"name\": \"Asha\"}\nmarks = {\"marks\": 85}\n"
              "print(student[\"name\"], marks[\"marks\"])",
              ["Join condition (id = id) podaama ella row-um mix aaguradhu"],
              {"prompt": "student peru + marks serthu print pannunga. Output: Asha 85",
               "expected_output": "Asha 85"},
              ['student = {"name": "Asha"}', 'marks = {"marks": 85}',
               'print(student["name"], marks["marks"])'], stage="sql-api"),
    _playable("api-fastapi", "fastapi", "Backend API — FastAPI",
              "API na app-um server-um pesura vazhi. FastAPI la @app.get(\"/menu\") route "
              "dictionary return pannum, adhu JSON aagum. Indha app oda backend FastAPI dhaan. "
              "Practice simulation: menu return panra function.",
              "def get_menu():\n    return {\"tea\": 20}\n\nprint(get_menu()[\"tea\"])",
              ["Route path spelling thappu", "return podaama print mattum panradhu"],
              {"prompt": "def get_menu(): return {\"tea\": 20} — print(get_menu()[\"tea\"]) pannunga. Output 20.",
               "expected_output": "20"},
              ["def get_menu():", '    return {"tea": 20}', 'print(get_menu()["tea"])'], stage="sql-api"),
    _playable("api-auth-testing", "auth", "Auth, JWT & Testing",
              "Auth na login check. Password plain-aa save panna koodadhu — hash panni save pannanum. "
              "JWT login apram kudura digital ID card. pytest code correct-aa nu test pannum. "
              "Practice simulation: password check function.",
              "def check(password):\n    return password == \"1234\"\n\nprint(check(\"1234\"))",
              ["Password plain text la save panradhu", "= vs == confuse"],
              {"prompt": "def check(password): return password == \"1234\" — print(check(\"1234\")) pannunga. Output True.",
               "expected_output": "True"},
              ["def check(password):", '    return password == "1234"', 'print(check("1234"))'], stage="sql-api"),
    _playable("git-github", "git", "Git & GitHub",
              "Git code history save pannum: git add, git commit -m \"first\", git push. "
              "GitHub online la code vachu portfolio kaattalam. Friendly Python code GitHub la dhaan irukku. "
              "Practice simulation: commit list la add panradhu.",
              "commits = []\ncommits.append(\"first\")\nprint(len(commits))",
              ["Commit message podaama viduradhu", "Push pannaama local laye vachukuradhu"],
              {"prompt": "commits = [] la \"first\" append panni print(len(commits)) pannunga. Output 1.",
               "expected_output": "1"},
              ["commits = []", 'commits.append("first")', "print(len(commits))"], stage="git-deploy"),
    _playable("project-capstone", "capstone", "Capstone Project",
              "Capstone na sondha real project: problem, plan, build, README, live demo. "
              "Interview la idhu dhaan proof. Build Studio la ippove start pannalam. "
              "Practice: unga project plan steps list la podunga.",
              "plan = [\"idea\", \"build\", \"deploy\"]\nprint(len(plan))",
              ["Romba periya idea eduthu mudikkaama viduradhu", "README ezhudhaama viduradhu"],
              {"prompt": "plan = [\"idea\", \"build\", \"deploy\"] create panni print(len(plan)) pannunga. Output 3.",
               "expected_output": "3"},
              ['plan = ["idea", "build", "deploy"]', "print(len(plan))"], stage="git-deploy"),
    _playable("deploy-docker-cloud", "deployment", "Docker & Cloud Deploy",
              "Deploy na app-a internet la poduradhu. Docker app-a box la pack pannum, "
              "Render maadhiri cloud la run aagum — Friendly Python Render la dhaan live. "
              "Practice simulation: app config dictionary.",
              "config = {\"app\": \"friendly\", \"port\": 8000}\nprint(config[\"port\"])",
              ["Secret key code la direct-aa ezhuduradhu", "Port number thappu"],
              {"prompt": "config = {\"app\": \"friendly\", \"port\": 8000} la port print pannunga. Output 8000.",
               "expected_output": "8000"},
              ['config = {"app": "friendly", "port": 8000}', 'print(config["port"])'], stage="git-deploy"),
]

_PLAYABLE_SLUGS = {l["slug"] for l in PLAYABLE_LESSONS}

_OUTLINE = [
    ("python-files", "python-next", "files", "Files — Save & Read",
     "Data-va file la save panni marubadiyum padikuradhu; CSV/JSON basics."),
    ("python-modules", "python-next", "modules", "Modules & pip",
     "Ready-made library use panradhu, pip install, import epdi work aagum."),
    ("dsa-logic", "dsa", "logic", "Logic Building",
     "Problem-a chinna chinna step-aa pirikuradhu; pattern problems practice."),
    ("dsa-arrays", "dsa", "arrays", "Arrays & Strings Problems",
     "Two-pointer, sliding window maadhiri interview pattern basics."),
    ("dsa-search-sort", "dsa", "search_sort", "Searching & Sorting",
     "Linear/binary search, sorting epdi work aagum, eppo edhu use pannanum."),
    ("dsa-stack-queue", "dsa", "stack_queue", "Stack, Queue, Linked List",
     "Plate aduppu (stack), queue varisai — data structure basics."),
    ("dsa-big-o", "dsa", "big_o", "Big-O — Speed Measure",
     "Code evlo fast nu solla oru language; interview la kandippa kepanga."),
    ("web-html", "web", "html", "HTML — Page Structure",
     "Web page oda skeleton: heading, paragraph, button, form."),
    ("web-css", "web", "css", "CSS — Style & Layout",
     "Colour, spacing, flexbox — page-a azhaga kaatturadhu."),
    ("web-javascript", "web", "javascript", "JavaScript Basics",
     "Browser la run aagura language; button click, value change."),
    ("web-dom-fetch", "web", "dom", "DOM & Fetch API",
     "Page-a JavaScript vachu maathuradhu, server kitta data kekkuradhu."),
    ("sql-basics", "sql-api", "sql", "SQL Basics — Tables & SELECT",
     "Database table la data vachu, SELECT/WHERE vachu edukkuradhu."),
    ("sql-join", "sql-api", "sql_join", "SQL JOIN & PostgreSQL",
     "Rendu table join panna, real database PostgreSQL use panna."),
    ("api-fastapi", "sql-api", "fastapi", "Backend API — FastAPI",
     "Indha app oda backend maadhiri API create panradhu, routes, JSON."),
    ("api-auth-testing", "sql-api", "auth", "Auth, JWT & Testing",
     "Login system, password safe-aa vachukuradhu, pytest vachu test."),
    ("git-github", "git-deploy", "git", "Git & GitHub",
     "Code history save panna, GitHub la push panna, portfolio start."),
    ("project-capstone", "git-deploy", "capstone", "Capstone Project",
     "Sondha real project: plan, build, README, demo — interview ku idhu dhaan proof."),
    ("deploy-docker-cloud", "git-deploy", "deployment", "Docker & Cloud Deploy",
     "App-a internet la poduradhu: Docker, Render/Vercel, domain, HTTPS."),
]

OUTLINE_LESSONS = [
    {"slug": slug, "stage": stage, "concept": concept, "title": title, "status": "outline",
     "explain_tanglish": explain + " (Indha lesson outline dhaan — full exercise version "
                                   "adutha update la varum. Ippo AI Teacher kitta idha pathi kelunga.)",
     "code_example": "", "common_mistakes": [], "exercise": None, "hints": []}
    for slug, stage, concept, title, explain in _OUTLINE if slug not in _PLAYABLE_SLUGS
]

LESSONS = PLAYABLE_LESSONS + OUTLINE_LESSONS
assert len(LESSONS) == 30, len(LESSONS)

DIAGNOSTIC = [
    {"id": "d1", "concept": "print", "question": "Screen la 'Vanakkam' kaatta enna ezhudhanum?",
     "options": ["print(\"Vanakkam\")", "Print Vanakkam", "show Vanakkam"], "answer": 0},
    {"id": "d2", "concept": "variables", "question": "price = 20 na enna artham?",
     "options": ["price box la 20 vachachu", "price-um 20-um equal-aa nu check", "20 print aagum"],
     "answer": 0},
    {"id": "d3", "concept": "numbers", "question": "print(10 * 3) output enna?",
     "options": ["103", "30", "10*3"], "answer": 1},
    {"id": "d4", "concept": "loops", "question": "Ore velaya 10 time seiyya edhu use pannalam?",
     "options": ["loop (for)", "print", "variable"], "answer": 0},
    {"id": "d5", "concept": "functions", "question": "Function na enna?",
     "options": ["Peru vacha velai set, marubadiyum use pannalam", "Oru number", "Error message"],
     "answer": 0},
]

# Puriyala: 9 explanation styles rotate aagum — Explain Until You Understand.
PURIYALA_STYLES = ["vera_example", "step_by_step", "interest_analogy", "real_life",
                   "code_walkthrough", "common_mistake", "chinna_exercise",
                   "summary_one_line", "teach_back"]


def puriyala_explanation(lesson: dict, attempt: int, interest: str) -> tuple[str, str, bool]:
    """Return (explanation, style, more_available). 9 style rotate, aprom summary."""
    concept, title = lesson["concept"], lesson["title"]
    analogy = ANALOGIES.get(concept, {}).get(interest) or \
        ANALOGIES.get(concept, {}).get("general", "")
    example = lesson.get("code_example") or ""
    mistakes = lesson.get("common_mistakes") or []
    style = PURIYALA_STYLES[attempt % len(PURIYALA_STYLES)]
    texts = {
        "vera_example": f"Vera angle la paakalaam. {lesson['explain_tanglish']}",
        "step_by_step": f"Step by step: 1) Lesson peru: {title}. 2) Example code paarunga:\n{example}\n"
                        "3) Ovvoru line-um enna seiyudhu nu vaai vittu sollunga. 4) Aprom exercise try pannunga.",
        "interest_analogy": analogy or f"{title} — unga interest example la yosichu paarunga.",
        "real_life": f"Real life la idhu enga varum? {analogy} Code la adhe velai dhaan nadakkum, "
                     "aana computer seiyum.",
        "code_walkthrough": f"Code line by line:\n{example}\nFirst line la irundhu, ovvoru line mudinjadhum "
                            "enna value maarudhu nu yosinga.",
        "common_mistake": ("Ellarum panra thappu: " + "; ".join(mistakes)) if mistakes else
                          "Thappu panna bayapada venaam — error message dhaan teacher. Red line paarunga.",
        "chinna_exercise": "Chinna try: example code la oru number/text maathi run panni paarunga. "
                           "Output enna varum nu munaadiye guess pannunga, aprom check pannunga.",
        "summary_one_line": f"Oru line summary: {lesson['explain_tanglish'].split('.')[0]}.",
        "teach_back": "Ippo neenga teacher: indha concept-a friend ku explain panra maadhiri "
                      "2 line la AI Teacher chat la ezhudhunge. Thappu irundha naan correct panren.",
    }
    more = attempt + 1 < len(PURIYALA_STYLES)
    return texts[style], style, more


PROJECTS = [
    {"level": 1, "title": "Tea Shop Bill Calculator", "skills": ["print", "variables", "numbers", "input"],
     "description_tanglish": "Tea/coffee quantity ketu total bill print panra program.",
     "milestones": ["Menu print pannu", "Quantity input vaangu", "Total calculate + print"]},
    {"level": 2, "title": "Marks Pass/Fail Checker", "skills": ["conditions", "input"],
     "description_tanglish": "Marks input vachu Pass/Fail + grade sollum.",
     "milestones": ["Marks input", "if/elif grade logic", "Result print"]},
    {"level": 3, "title": "Expense Tracker (List)", "skills": ["lists", "loops", "functions"],
     "description_tanglish": "Daily selavu list la add panni total + average kaattum.",
     "milestones": ["Expense add function", "Loop vachu total", "Average print"]},
    {"level": 4, "title": "Shop Stock Manager", "skills": ["dictionaries", "functions", "files"],
     "description_tanglish": "Porul stock add/remove, low-stock alert. (Outline skills thevai)",
     "milestones": ["Stock dictionary", "Add/remove functions", "File la save"]},
    {"level": 5, "title": "Sondha Web App + Deploy", "skills": ["html", "fastapi", "git", "deployment"],
     "description_tanglish": "Capstone: sondha idea, web app, GitHub, live link. Interview proof.",
     "milestones": ["Idea + plan", "Backend API", "Frontend", "Deploy + README"]},
]

INTERVIEW_QUESTIONS = [
    {"topic": "python", "question": "Variable na enna? Example oda sollunga.",
     "hint_tanglish": "Peru vacha box example sollunga: price = 20."},
    {"topic": "python", "question": "List kum tuple kum enna difference?",
     "hint_tanglish": "List maathalam (mutable), tuple maatha mudiyaadhu."},
    {"topic": "python", "question": "Function yen use panrom?",
     "hint_tanglish": "Ore velaya marubadiyum ezhudhaama reuse panna."},
    {"topic": "dsa", "question": "Binary search epdi work aagum?",
     "hint_tanglish": "Sorted list la naduvula paathu, paadhi paadhiya kammi pannum."},
    {"topic": "project", "question": "Unga project pathi 2 minute sollunga.",
     "hint_tanglish": "Problem → solution → technology → enna kathukiteenga."},
    {"topic": "hr", "question": "Tell me about yourself.",
     "hint_tanglish": "Peru, college, skill, project, goal — 4 line ready veinga."},
    {"topic": "hr", "question": "Yen indha company?",
     "hint_tanglish": "Company work + unga skill connect panni sollunga."},
    {"topic": "sql", "question": "SELECT query epdi ezhudhuveenga?",
     "hint_tanglish": "SELECT peru FROM students WHERE marks > 40;"},
]
