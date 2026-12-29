"""Dynamic question bank — deterministic answer keys (AI invent pannaadhu).
Difficulty 1 beginner, 2 intermediate, 3 advanced. Correct answer position
learner+exposure seed vachu shuffle — answer position balance aagum."""
import hashlib
import random

# id, concept, difficulty, question, options, correct_index, explain_tanglish
_BANK = [
 ("q-print-1","print",1,"print(20) output enna?",["20","\"20\"","print","error"],0,"Number quotes illaama print aagum."),
 ("q-print-2","print",2,"print(\"Tea\", 20) output?",["Tea 20","Tea20","error","20 Tea"],0,"Comma space oda serthu print pannum."),
 ("q-var-1","variables",1,"price = 20, print(price) output?",["20","price","\"price\"","error"],0,"Variable value dhaan theriyum."),
 ("q-var-2","variables",2,"x = 5; x = x + 1; print(x)?",["6","5","x+1","error"],0,"Box value update aagum: 5+1=6."),
 ("q-num-1","numbers",1,"20 * 4 = ?",["80","24","204","5"],0,"Multiply: 20*4=80."),
 ("q-num-2","numbers",2,"10 / 4 Python la?",["2.5","2","error","14"],0,"/ divide decimal answer kudukum."),
 ("q-input-1","input",1,"input() answer type enna?",["text (string)","number","list","boolean"],0,"input eppovum text; int() vachu maathanum."),
 ("q-cond-1","conditions",1,"marks=50, if marks>=40: print('Pass') output?",["Pass","Fail","onnum illa","error"],0,"50>=40 true, Pass print aagum."),
 ("q-cond-2","conditions",2,"== enna seiyum?",["equal-aa check pannum","value save pannum","add pannum","delete pannum"],0,"= save, == check."),
 ("q-loop-1","loops",1,"range(3) values?",["0,1,2","1,2,3","0,1,2,3","3"],0,"range 0 la start, 3 varaikkum illa."),
 ("q-loop-2","loops",2,"total=0; for i in range(1,4): total+=i; print(total)?",["6","3","10","0"],0,"1+2+3=6."),
 ("q-func-1","functions",1,"def enna seiyum?",["function create pannum","print pannum","loop start pannum","file open pannum"],0,"def peru vacha velai create pannum."),
 ("q-func-2","functions",2,"return vs print?",["return answer thirumba kudukum","rendume onnu","print dhaan return","return screen kaattum"],0,"return value caller ku pogum."),
 ("q-list-1","lists",1,"items=['tea','coffee']; items[0]?",["tea","coffee","error","2"],0,"Counting 0 la irundhu."),
 ("q-list-2","lists",2,"len([1,2,3])?",["3","2","6","error"],0,"len count sollum."),
 ("q-str-1","strings",1,"'mohamed'.upper()?",["MOHAMED","mohamed","Mohamed","error"],0,"upper periya letter."),
 ("q-dict-1","dictionaries",1,"prices={'tea':20}; prices['tea']?",["20","tea","error","0"],0,"Peru (key) solli value."),
 ("q-err-1","errors",2,"try/except edhukku?",["error handle panna","fast panna","print panna","loop panna"],0,"Crash aagaama handle."),
 ("q-oop-1","oop",2,"Class na enna?",["blueprint/plan","object","function","list"],0,"Class plan, object porul."),
 ("q-oop-2","oop",3,"self enna?",["andha object eh","class peru","error","keyword print"],0,"self = current object."),
 ("q-mod-1","modules",1,"import math apram sqrt epdi?",["math.sqrt(16)","sqrt.math(16)","import sqrt","math[sqrt]"],0,"Module peru dot function."),
 ("q-html-1","html",1,"Periya heading tag edhu?",["<h1>","<head>","<big>","<title>"],0,"h1 dhaan periya heading."),
 ("q-css-1","css",1,"h1 colour maatha CSS?",["h1 { color: teal; }","h1 color teal","<color teal>","h1=teal"],0,"Selector { property: value; }"),
 ("q-js-1","javascript",1,"JS la screen la kaatta?",["console.log()","print()","echo","show()"],0,"JS console.log, Python print."),
 ("q-dom-1","dom",2,"fetch() enna seiyum?",["server kitta data kekkum","page delete pannum","colour maathum","file save pannum"],0,"fetch API data vaangum."),
 ("q-sql-1","sql",1,"students peru edukka SQL?",["SELECT name FROM students","GET name students","print students","name SELECT"],0,"SELECT column FROM table."),
 ("q-join-1","sql_join",2,"JOIN edhukku?",["rendu table connect panna","table delete panna","sort panna","backup panna"],0,"id vachu table join."),
 ("q-api-1","fastapi",2,"FastAPI route enna return pannum?",["dictionary -> JSON","photo","print mattum","error"],0,"dict JSON aagum."),
 ("q-auth-1","auth",2,"Password epdi save pannanum?",["hash panni","plain text","peru la","save panna koodadhu"],0,"Hash dhaan safe."),
 ("q-git-1","git",1,"Code history save panna command?",["git commit","git save","git print","git run"],0,"add apram commit, apram push."),
 ("q-cap-1","capstone",1,"Capstone first step?",["chinna problem + plan","periya app direct","deploy first","README last"],0,"Plan first, apram build."),
 ("q-docker-1","deployment",2,"Docker enna seiyum?",["app-a box la pack pannum","code ezhudhum","database delete","design pannum"],0,"Pack panni enga vena run."),
]
QUESTIONS = [{"id": i, "concept": c, "difficulty": d, "question": q,
              "options": o, "answer": a, "explain_tanglish": e}
             for i, c, d, q, o, a, e in _BANK]


def pick_question(concept: str, mastery: float, seen_ids: set, seed_key: str):
    target = 1 if mastery < 0.4 else 2 if mastery < 0.75 else 3
    pool = [q for q in QUESTIONS if q["concept"] == concept] or QUESTIONS
    fresh = [q for q in pool if q["id"] not in seen_ids] or pool
    fresh.sort(key=lambda q: (abs(q["difficulty"] - target), q["id"]))
    chosen = fresh[0]
    rng = random.Random(hashlib.sha256(f"{seed_key}:{chosen['id']}".encode()).hexdigest())
    order = list(range(len(chosen["options"])))
    rng.shuffle(order)
    return chosen, order
