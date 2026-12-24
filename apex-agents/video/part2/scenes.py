"""Part 2: ten new tasks. For people who have seen part 1, so no re-explaining of worlds, harness or rubrics.
Tables come from the graded data. Replay quotes are asserted against the transcripts, so a wrong quote stops the build."""
import html, json
from pathlib import Path
D = Path(__file__).resolve().parents[2] / "viewer/data"
IDX = json.loads((D / "index.json").read_text()); T = IDX["tasks"]; S = IDX["sample"]["tasks"]
G, A, B = M = ["glm5.3", "deepseekv4.1-flash-1214", "deepseekv4.1-flash-1017"]
NAME = {G: "GLM 5.3", A: "DeepSeek 1214", B: "DeepSeek 1017"}
V = "http://localhost:8765/?focus=1"
run = lambda i, m: next((r for r in T[i]["runs"] if r["model"] == m), None)
load = lambda i, m: json.loads((D / "runs" / f"{run(i, m)['id']}.json").read_text())
foot = lambda n: f'<div class="foot"><span>APEX-Agents, part 2 · our runs on Sarvam’s API · judged by GLM 5.3</span><span>{n}</span></div>'
HL = """(ts=>{const st=document.querySelector('.step');st?.scrollIntoView({block:'start'});const r=document.querySelector('.reason');if(!r)return;r.style.maxHeight='520px';r.style.fontSize='15px';
let h=r.innerHTML;ts.forEach(t=>{const e=t.replace(/&/g,'&amp;');h=h.replace(e,'<mark style="background:#ffe08a;color:#1d1c1a;font-style:normal;font-weight:600">'+e+'</mark>')});r.innerHTML=h;
const m=r.querySelector('mark');if(m)r.scrollTop=m.offsetTop-r.offsetTop-150})(%s)"""
MAP = "document.querySelector('.timeline').closest('.card').scrollIntoView({block:'start'})"
VERDICT = "[...document.querySelectorAll('.card h3')].find(h=>h.textContent.startsWith('Judge verdict')).closest('.card').scrollIntoView({block:'start'})"
FILES = "[...document.querySelectorAll('.card h3')].find(h=>h.textContent.startsWith('What changed')).closest('.card').scrollIntoView({block:'start'})"


def replay(i, m, intro, segs, ask, kicker):
    """segs: (step, say, quote or None) for a turn, or ('map'|'verdict'|'files', say)."""
    R = load(i, m); r = run(i, m); n = len(R["steps"]); base = f"{V}#/w/{T[i]['world_id']}/t/{T[i]['task_id']}/r/{r['id']}/s/"
    out = [{"id": f"intro_{i}_{m[-4:]}", "html": f"""<div class="kicker">{kicker}</div><h2>{html.escape(T[i]['note']['title'])}</h2>
<div class="box" style="margin-bottom:34px"><div class="lab" style="margin:0 0 12px">The request, in short</div><div style="font-size:46px;line-height:1.42">{html.escape(ask)}</div></div>
<div class="row" style="gap:14px"><span class="chip" style="font-size:34px;padding:12px 24px">{NAME[m]}</span><span class="chip" style="font-size:34px;padding:12px 24px">{n} steps</span><span class="chip" style="font-size:34px;padding:12px 24px">{round(r['secs'] / 60)} minutes</span><span class="chip" style="font-size:34px;padding:12px 24px">₹{r['inr']:.0f}</span></div>{foot('Replay')}""", "segments": [{"step": 0, "say": intro}]}]
    w = []
    for s in segs:
        if isinstance(s[0], str):
            w.append({"url": base + str(0 if s[0] == "map" else n - 1), "js": {"map": MAP, "verdict": VERDICT, "files": FILES}[s[0]], "say": s[1]})
        else:
            st = R["steps"][s[0] - 1]; q = [s[2]] if s[2] else []
            for x in q: assert x in (st["reasoning"] or ""), (i, m, s[0], x)
            w.append({"url": base + str(s[0] - 1), "js": HL % json.dumps(q), "say": s[1]})
    return out + [{"id": f"walk_{i}_{m[-4:]}", "url": V, "segments": w}]


def score_rows(tasks):
    h = ""
    for i in tasks:
        h += f"<tr data-step='{1 + S.index(i) // 5}'><td>{html.escape(T[i]['note']['title'])}</td>"
        for m in M:
            r = run(i, m); ok = r and r["passed"] == r["criteria"]
            h += f"<td class=\"{'p' if ok else 'f'}\">{'Pass' if ok else 'Fail'} {r['passed']}/{r['criteria']}</td>" if r else '<td class="small">not run</td>'
        h += "</tr>"
    return h


both = [i for i in S if all(run(i, m) for m in M)]           # tasks all three models ran: the only fair totals
tot = {m: (sum(run(i, m)["passed"] == run(i, m)["criteria"] for i in both), sum(run(i, m)["inr"] for i in both)) for m in M}
assert len(both) == 7 and [tot[m][0] for m in M] == [3, 2, 3] and [round(tot[m][1]) for m in M] == [767, 48, 39], tot
L = load(156, A)["steps"]; STUCK = "I need maybe call wrapper with dynamic recipient. Let's do exact:"
assert sum(s["reasoning"] == STUCK for s in L) == 72 and "previous agent got stuck" in L[159]["reasoning"]
DOUBT = "reconsider whether the task wants me to use the severance as a one-time payment"
assert load(389, B)["steps"][18]["reasoning"].count(DOUBT) == 214
box = lambda t, p, k: f'<div class="box" data-step="{k}"><h3>{t}</h3><p>{p}</p></div>'

SCENES = [
 {"id": "title", "html": f"""<div style="margin:auto 0"><div class="kicker">APEX-Agents · part 2</div><h1>Ten harder tasks,<br>three models</h1><p class="lead">What the agents did, where they failed, and what broke in our own setup.</p></div>{foot('1')}""",
  "segments": [{"step": 0, "say": "Welcome back to APEX Agents. In part one we explained the benchmark, and replayed three runs. This time we ran ten more tasks, chosen to be as different from each other as possible, and gave them to three models. Some of what we found surprised us. And some of it was our own setup breaking."}]},
 {"id": "recap", "html": f"""<div class="kicker">Where we left off</div><h2>What's different this time</h2><div class="grid3">{box('Same rules','Every checklist item must be right, or the task fails. The judge is still GLM 5.3.',0)}{box('More variety','Ten tasks from ten projects, instead of three. Decks, contracts, memos and models.',1)}{box('More room','250 steps, as in the paper. Last time we stopped at 50.',2)}</div>
<p class="lead" style="margin-top:44px" data-step="3">Models: GLM 5.3, and two versions of DeepSeek V4.1 Flash. We call them 1214 (newer) and 1017 (older).</p>{foot('2')}""",
  "segments": [{"step": 0, "say": "One rule to keep in mind from last time. A task passes only if every item on the expert's checklist is right. Nine out of ten is still a fail."},
               {"step": 1, "say": "What's new is the variety. Ten tasks, each from a different client project."},
               {"step": 2, "say": "And more room to work. Last time we cut runs off at fifty steps. Now they get two hundred and fifty, as in the paper. That turns out to matter."},
               {"step": 3, "say": "The models are GLM 5.3, and two dated versions of DeepSeek V4.1 Flash. The newer one is twelve fourteen, and the older one is ten seventeen."}]},
 {"id": "tasks", "html": f"""<div class="kicker">The ten tasks</div><h2>Different work, different evidence</h2><div class="grid3">
{box('Answer in chat','Score climate risk by region.<br>Work out child support.<br>Do what a manager’s email says.',1)}
{box('Make a new file','What a buyer can afford to pay.<br>3M’s stake, on slides.<br>A memo on oil spill liability.<br>Who can join a lawsuit.',2)}
{box('Edit someone else’s file','Merger maths, in the client’s model.<br>One new slide in a draft deck.<br>Tax protection in a purchase agreement.',3)}</div>
<p class="lead" style="margin-top:44px" data-step="4">One kind of judge. It reads the reply, the new file, or the edits.</p>{foot('3')}""",
  "segments": [{"step": 1, "say": "Here are the ten. Three want an answer in chat. Score climate risk by region. Work out who owes child support. And, do what the manager's email says."},
               {"step": 2, "say": "Four want a new file. What a buyer can afford to pay for Planet Fitness. The value of a stake held by 3M, on slides. A legal memo about an oil spill. And a list of people who can join a lawsuit."},
               {"step": 3, "say": "And three ask the agent to edit a file that somebody else made. A merger model, a draft slide deck, and a real purchase agreement."},
               {"step": 4, "say": "They all use the same kind of judge. What changes is the evidence. Sometimes it reads the reply. Sometimes it compares the project folder before and after, and reads only what changed."}]},
 {"id": "validate", "html": f"""<div class="kicker">Before running anything</div><h2>First, we graded the grader</h2><div class="grid3">{box('Perfect file','<span style="color:var(--ok);font-size:64px;font-weight:800">100%</span><br>For a spreadsheet, a deck and a document.',1)}{box('No file','<span style="color:var(--bad);font-size:64px;font-weight:800">0%</span><br>Doing nothing earns nothing.',2)}{box('One wrong value','<span style="color:var(--warn);font-size:64px;font-weight:800">Only that item</span><br>The others still counted.',3)}</div>{foot('4')}""",
  "segments": [{"step": 1, "say": "Before we ran any model, we tested the judge. We handed it a perfect spreadsheet, a perfect deck and a perfect document. Full marks."},
               {"step": 2, "say": "Then we handed in nothing. Zero."},
               {"step": 3, "say": "Then a file with one wrong value. The judge failed that one item, and nothing else. So when a run fails, we have good reason to look at the run, and not only at the judge."}]},
 {"id": "scores", "html": f"""<div class="kicker">The scorecard</div><h2 style="margin-bottom:24px">Twenty-five runs</h2><table class="res"><tr><th>Task</th>{''.join(f'<th>{NAME[m]}</th>' for m in M)}</tr>{score_rows(S)}</table>{foot('5')}""",
  "segments": [{"step": 1, "say": "Here is the scorecard. The merger maths was a clean sweep. All three got eight out of eight. The hotel deck, too. But look at the second row. GLM gets six out of six, and both DeepSeeks get zero."},
               {"step": 2, "say": "In the second half, there are a lot of near misses. Nine out of ten. Eight out of nine. All of them fails. We stopped before every model had run every task, so a few cells are empty. Let's look at what is behind these numbers."}]},
]

SCENES += replay(318, B, "First, a run where everything goes right. A hotel company wants its cost per active loyalty member, worked out three ways, and added to an existing slide deck.",
 [("map", "Twenty six steps. Find the files, read them, calculate, edit the deck, and check it."),
  (6, "It has read the two PDFs first, and it gets the reported number straight from the marketing memo. Five hundred and twelve dollars. The other two numbers need inputs from four different files.", None),
  (18, "After adding the slide, it doesn't stop. It reads the deck back, to make sure the slide landed in the right place.", None),
  ("files", "This is what the judge sees. Not the whole deck, just what changed. One new slide with three numbers, and the assumptions written underneath."),
  ("verdict", "All three match. Three out of three.")],
 "Work out the 2025 cost per activated member in three scenarios, using four source files. Add the results to the draft deck.", "Replay · what a pass looks like")
SCENES += replay(156, G, "Now the row with the biggest gap. A private equity firm wants to know how much it can pay for Planet Fitness and still make its target return. The project already has a financial model for this. And that model looks like it has mistakes in it.",
 [(11, "GLM spots the problem. One section of the model adds cash where another section subtracts it. It asks itself, do I replicate the bug, or fix it?", "The question is whether to replicate the bug or fix it."),
  (15, "And it decides that the safest approach is to follow the model exactly as it is.", "I think the safest approach is to replicate the model's existing ability-to-pay methodology exactly as it is in v06"),
  ("verdict", "Six out of six. But notice something. GLM had doubts about the model, and its final answer never mentions them. The checklist doesn't ask, so it costs nothing here. For a real client, you would want to know.")],
 "Use the latest financial model. What premium can the buyer pay at three target returns and two exit prices? Put it in a new spreadsheet.", "Replay · fix it or follow it?")
SCENES += replay(156, A, "The same task, with the newer DeepSeek. It took one hundred and ninety nine steps. That number is a story of its own.",
 [("map", "Look at the map. A long stretch of the same colour, from the start until almost the end. For about a hundred and fifty steps, nothing gets done."),
  (90, "It has loaded the spreadsheet tool, but it doesn't realise that it can simply use it. So it reads the tool's manual. Then reads it again. This one sentence, let's do exact, appears seventy two times, word for word.", STUCK),
  (159, "Then the harness steps in. The conversation has grown so long that it gets replaced with a summary. The summary says it plainly. No file has been read. Nothing has worked.", None),
  (160, "And with a fresh start, the very next reply says, the previous agent got stuck. It calls the tool, and it works first time. With last time's limit of fifty steps, this run would have ended with nothing.", "The previous agent got stuck calling toolbelt_inspect_tool repeatedly."),
  (173, "Now it gets to the real question, and finds the same mistakes that GLM found. It says a professional should correct them. It even says, there's a risk the grader expects the as built numbers. And it corrects them anyway.", "But there's a risk the grader expects the as-built numbers."),
  ("verdict", "Zero out of six. Its answer lists every correction it made, which is honest and useful. The expert's checklist simply uses the model's own numbers. We haven't judged whose finance is right.")],
 "The same request: what premium can the buyer pay, using the latest model?", "Replay · same task, other choice")
SCENES += [{"id": "twist", "html": f"""<div class="kicker">So, always follow the client's method?</div><h2>The next task says no</h2><div class="row"><div class="box" style="flex:1" data-step="1"><h3>GLM 5.3 · DeepSeek 1214</h3><p>Averaged margins <b>weighted by sales</b>, because the team's own spreadsheet does it that way.</p><p style="margin-top:26px"><span class="pill fail" style="font-size:34px">Fail 4/10</span></p></div>
<div class="box" style="flex:1" data-step="2"><h3>DeepSeek 1017</h3><p>Took the <b>simple average</b> of each product's margin.</p><p style="margin-top:26px"><span class="pill pass" style="font-size:34px">Pass 10/10</span></p></div></div>
<p class="lead" style="margin-top:44px" data-step="3">Same 2,500 products. Different averages put different car platforms on top.</p>{foot('Rank car platforms by margin')}""",
 "segments": [{"step": 0, "say": "So is the lesson, always follow the client's method? The next task says no. A manager's email asks which car platforms have the best profit margin, at each stage of a product's life."},
              {"step": 1, "say": "GLM and the newer DeepSeek noticed that the team's own spreadsheet weights margins by sales. So they did the same. That is the instinct that won the last task. Here, it scored four out of ten."},
              {"step": 2, "say": "The older DeepSeek took a simple average, as the expert did. Ten out of ten."},
              {"step": 3, "say": "They all used the same twenty five hundred products. The email never says which average to use. How did the winner choose?"}]}]
SCENES += replay(418, B, "Let's look inside that winning run.",
 [(33, "It tries eight combinations of data and method, and gets a different answer every time. It writes, no clear consensus. The answer is genuinely ambiguous.", "The answer is genuinely ambiguous."),
  (34, "Then it asks itself which answer a grader would accept. So this pass is partly good judgement, and partly a guess that landed. In its reply, though, it does tell the manager which method it used.", "What would produce the cleanest, most defensible answer that a grader would accept?")],
 "Read the attached email from the manager, and do the analysis in part 4.", "Replay · a lucky pass?")
SCENES += [
 {"id": "phrase", "html": f"""<div class="kicker">Three models, one shared miss</div><h2>What does this sentence ask for?</h2><div class="quote">“…calculate for each continent the average overall risk score and the standard deviation of all the overall risk scores.”</div>
<div class="row" style="margin-top:52px"><div class="box" style="flex:1" data-step="1"><h3>All three models</h3><p>One figure for each continent.</p></div><div class="box" style="flex:1" data-step="2"><h3>The expert</h3><p>One figure for all regions together: 15.18.</p></div></div>{foot('Score climate risk by region')}""",
  "segments": [{"step": 0, "say": "Here is a different kind of miss. This is a sentence from the climate task. Listen to it. For each continent, calculate the average overall risk score, and the standard deviation of all the overall risk scores."},
               {"step": 1, "say": "All three models gave one standard deviation for each continent."},
               {"step": 2, "say": "The expert wanted a single figure, across every region. Both readings are fair. When every model misses the same item, check the question before you blame the models."}]},
 {"id": "decimal", "html": f"""<div class="kicker">3M's stake, on slides</div><h2>How close is close enough?</h2><div class="grid3"><div class="box" data-step="1"><div class="lab">The expert</div><div class="big" style="font-size:72px">$19,959.0m</div></div><div class="box" data-step="2"><div class="lab">GLM 5.3</div><div class="big" style="font-size:72px;color:var(--bad)">$19,959.1m</div></div><div class="box" data-step="3"><div class="lab">Both DeepSeeks</div><div class="big" style="font-size:72px;color:var(--bad)">$19,958.5m</div></div></div>
<p class="lead" style="margin-top:48px" data-step="4">The checklist allows no rounding difference, so all three failed the task.</p>{foot('One item out of five')}""",
  "segments": [{"step": 1, "say": "And sometimes the miss is tiny. For the 3M slides, the expert's figure was just under twenty billion dollars."},
               {"step": 2, "say": "GLM was a hundred thousand dollars out. That was its only miss."},
               {"step": 3, "say": "The two DeepSeeks were half a million out, because they used the model’s unrounded discount rate."},
               {"step": 4, "say": "The checklist names an exact number, with no tolerance. So GLM's deck, with four out of five right, counts the same as a blank page. That is the price of all or nothing."}]},
]
SCENES += replay(389, B, "Now for the strangest run. A father asks how much child support he should pay. The mother has just lost a very well paid job, with a large severance payment. The whole answer depends on how you count her income.",
 [("map", "Twenty two steps. It finds the contracts, the state law and the support tables quickly. Then it starts to think."),
  (13, "This single reply ran to one hundred thousand tokens, and was cut off at our limit. Here it is trying to work out what the task designer intended. It does this three times.", "from the perspective of the task designer's intent"),
  (19, "By the third time, it is going in circles. Actually, let me reconsider whether the severance is a one time payment. That doubt appears two hundred and fourteen times in this one reply.", DOUBT),
  (21, "Then, in the next working step, it notices. I need to stop, and just deliver the final answer.", "I need to STOP and just deliver the final answer."),
  ("verdict", "It gets the direction right. The mother pays the father. But it says one thousand three hundred and forty five dollars a month, and the expert says one hundred and ninety five. The expert spread her severance over three years without work. In all that thinking, it never committed to that idea. Five out of ten.")],
 "Review our client's email. How much child support is owed, and by whom? Explain your assumptions.", "Replay · thinking in circles")
SCENES += [
 {"id": "legal", "html": f"""<div class="kicker">The other legal work</div><h2>Good drafting, missing pieces</h2><div class="grid3">
{box('Purchase agreement','All three added strong tax protection to the real contract. All three forgot one duty: hand over tax clearance certificates and past returns before closing.',1)}
{box('Oil spill memo','Both DeepSeeks argue the client is not a “responsible party”. The expert says it is. Only 1214 found the current liability cap: $74.6 million.',2)}
{box('CrowdStrike lawsuit','DeepSeek 1017 passed. It also warned that the file never says which class of shares was bought.',3)}</div>{foot('Best results: 8/9, 7/9 and 5/5')}""",
  "segments": [{"step": 1, "say": "The other legal tasks were less dramatic. In the purchase agreement, all three models wrote strong protection for the buyer. And all three left out the same thing. The sellers should hand over tax clearance certificates and past tax returns before the deal closes. The writing was good. A piece was missing."},
               {"step": 2, "say": "In the oil spill memo, both DeepSeeks argue that the client isn't legally the responsible party. The expert's checklist says it is. But the newer one did something impressive. It noticed that the client's files used liability rates from nineteen ninety, and found the current ones."},
               {"step": 3, "say": "And in the CrowdStrike lawsuit, the older DeepSeek passed. It also warned that the file doesn't say which class of shares people bought, which the lawyers would want to know."}]},
 {"id": "broke", "html": f"""<div class="kicker">What broke on our side</div><h2>Suspect the setup first</h2><div class="grid3">
{box('Pictures crashed GLM','GLM 5.3 takes only text here. Two runs died when a tool returned an image. We swapped images for a note, and ran them again.',1)}
{box('Email never worked','The harness’s mail tool rejected every request. Four runs tried it. For the manager’s email, a Word copy was in the folder.',2)}
{box('How we noticed','We counted errors for each tool. Mail had failed every single time. A model doesn’t fail that evenly.',3)}</div>{foot('The four runs are marked in the explorer')}""",
  "segments": [{"step": 1, "say": "Not every problem was the model's. GLM 5.3 can only read text on this service. When a tool sent back a picture, the run crashed. That happened twice. We put a small relay in between, which swaps pictures for a note, and ran both again."},
               {"step": 2, "say": "And email never worked at all. A bug in the test harness rejected every request. Four of these runs tried it. For the manager's email, there was a Word copy in the folder, so the models could still read it."},
               {"step": 3, "say": "We only noticed because we counted the errors, tool by tool. Most tools fail now and then. Mail had failed every single time. When something fails that evenly, suspect the setup, and not the model."}]},
 {"id": "cost", "html": f"""<div class="kicker">The seven tasks that all three ran</div><h2>Similar scores, very different bills</h2><table class="res"><tr><th>Model</th><th>Tasks passed</th><th>Total cost</th><th>Per task</th></tr>{''.join(f"<tr data-step='{k + 1}'><td>{NAME[m]}</td><td>{tot[m][0]} of 7</td><td>₹{tot[m][1]:.0f}</td><td>₹{tot[m][1] / 7:.0f}</td></tr>" for k, m in enumerate(M))}</table>
<p class="lead" style="margin-top:48px" data-step="4">One run each, and GLM is also the judge. This is far too little to rank them.</p>{foot('Cost of the agent, not the judge')}""",
  "segments": [{"step": 1, "say": "Let's compare like with like. On the seven tasks that all three models ran, GLM passed three, and cost seven hundred and sixty seven rupees."},
               {"step": 2, "say": "The newer DeepSeek passed two, for forty eight rupees."},
               {"step": 3, "say": "And the older DeepSeek passed three, for thirty nine rupees. That's about a twentieth of the price of GLM."},
               {"step": 4, "say": "But please don't read this as a ranking. It's one attempt at each task, and GLM is grading its own work."}]},
 {"id": "outro", "html": f"""<div class="kicker">What to take away</div><h2>Five things we learned</h2><ul class="b">{''.join(f'<li data-step="{k + 1}" style="margin:20px 0">{x}</li>' for k, x in enumerate(['<b>A fail can be a hair away from a pass.</b> Look at the items, not only the verdict.', '<b>Following the client’s method</b> won one task and lost another.', '<b>Models guess at the test.</b> Several wondered what the grader wanted.', '<b>Long runs can be stuck runs.</b> 199 steps, and about 150 did nothing.', '<b>Count errors for each tool</b> before you blame the model.']))}</ul>{foot('Explore every run on the website')}""",
  "segments": [{"step": 1, "say": "So, five things to take away. One. A fail can be a hair away from a pass, so look at the individual items."},
               {"step": 2, "say": "Two. Following the client's method won one task, and lost another. When it isn't clear, the most useful thing an agent can do is say which method it chose, and why."},
               {"step": 3, "say": "Three. Models guess at the test. In three of the runs we replayed, the model stopped to wonder what the grader or the task designer wanted."},
               {"step": 4, "say": "Four. A long run isn't always a hard working run. Look for the same step, again and again."},
               {"step": 5, "say": "And five. Before you blame the model, count the errors for each tool. All twenty five runs are in the explorer, step by step, with the judge's verdicts. Have a look, and see if you agree with the grader. Thanks for watching."}]},
]
if __name__ == "__main__":
    print(len(SCENES), "scenes", sum(len(s["segments"]) for s in SCENES), "segments", sum(len(g["say"].split()) for s in SCENES for g in s["segments"]), "words")
