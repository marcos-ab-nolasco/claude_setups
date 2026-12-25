# Claude Opus 5.6: The Full Breakdown (Motion Design, Benchmarks, Effort, Costs, Safeguards)
https://x.com/seeconvm/status/2135124526451294633
Claude Opus 5.6 is the best motion designer right now

It can create literally anything you type

GPT 6.3 Astra and Opus 5.5 aren't even close

Full breakdown in the article below ↓ https://x.com/i/article/2135103350169296896
Anthropic dropped Claude Opus 5.6 and Sonnet 5.6 on a Monday, four days before Christmas, and the timeline went feral.
  <TWEET>
"#1 model in the world." "Beats Astra on every benchmark." "We are so back." Half the replies are victory laps, the other half are people angry about the safeguards.
Both sides are kind of right. And most of what's going around is screenshots of one table.
Nobody's telling you that Opus 5.6 at low effort beats Opus 5.5 at max. That it went slightly backwards on knowledge-work evals. That the default effort is medium and your old effort settings don't mean the same thing anymore. That some of your API calls will start failing with a 400 the day you switch. Or what actually gets rerouted to an older model, and why.
So I read all of it: the launch thread, the announcement, the model docs, the migration guide, the prompting guide, the safeguards post, the new constitution, Artificial Analysis, Vals, the Claude Code changelog and the HN threads. This is the breakdown I wanted on day one.
What's inside:
 
```
01  Opus 5.6 in 60 seconds
02  The scoreboard (and the rows it loses)
03  What the independent people say
04  Effort: low now beats the old max
05  The money: prices, caching, the holiday 2x
06  Opus 5.6 or Sonnet 5.6?
07  Eyes and hands: vision, spatial, computer use
08  Motion design: a film is just code
09  Migrate without the 400s
10  Prompt it like it wants to be prompted
11  What changed in Claude Code
12  The safeguard map
13  Safety and the new constitution, in plain English
14  Where 5.6 still breaks
15  Your first evening
```
# 01. Opus 5.6 in 60 seconds
 
```
MODEL ID        claude-opus-5-6
RELEASED        Dec 21, 2026 · knowledge cutoff Oct 2026
CONTEXT         1M tokens · max output 128K
INPUT           text + images → text
THINKING        adaptive, ALWAYS ON (you can't turn it off, a request that tries returns an error)
EFFORT          low · medium (default) · high · xhigh · max
PRICE (1M tok)  $4 input · $20 output · $0.20 cache read   (same as Opus 5.5)
WHERE           all paid Claude plans, Claude Code, API, AWS, Google Cloud, Microsoft Foundry
SIBLING         Sonnet 5.6 · $2 / $10 · new default on the Free plan
```
Four things are actually new, and they change how you work with it:
- Way more intelligence per dollar. Same price per token, but it finishes tasks with fewer tokens. Artificial Analysis has it at Fable 5.2 level for ~10% of the cost per task
- Eyes and spatial sense. Vision, 3D, layouts and computer use took the biggest jump. It solved a jigsaw puzzle by clicking around a screen 5 times out of 5. Opus 5.5 solved it zero times
- It builds visuals with code. Motion design, simulations, 3D scenes, physical parts that fit together. No image model involved
- Stricter safeguards. Some biology, crypto-math and LLM-pretraining requests get rerouted to an older model. Anthropic says it would "rather start too strict"
Everything else in this article hangs on those four.
# 02. The scoreboard (and the rows it loses)
Here's Anthropic's launch table. Vendor-reported, so read it with that in mind:
 
```
BENCHMARK                  OPUS 5.6   OPUS 5.5   FABLE 5.2   ASTRA   NEON
FrontierCode 2.0           57.6       47.3       50.2        44.1    46.2
Terminal-Bench 4.1         73.0       69.2       68.0        67.3    65.2
Terminal-Bench-Science     79.3       58.7       74.6        78.9    70.5
Harvey LAB 2.0 (Elo)       2219       2031       2132        1996    1719
AA Intelligence Index      65         55         62          61      59
AutomationBench 1.5        63         27         45          45      71
HealthBench Professional   76.7       71.4       71.1        72.0    75.1
BenchCAD 2.1 (tools)       91.4       65.3       83.5        -       -
RoboDojo Sim               82.2       39.4       64.9        75.5    44.2
```
The headline: +10 points on FrontierCode over Opus 5.5, top of this table on Terminal-Bench 4.1, and the intelligence index jumped from 55 to 65 in one release.
The rows people skip:
- AutomationBench: Gemini 4 Neon still wins in Anthropic's own table, 71 vs 63
- RoboDojo more than doubled (39.4 → 82.2). That's the spatial upgrade showing up in numbers
- Terminal-Bench-Science is basically a tie with Astra (79.3 vs 78.9)
Anthropic's own one-liner on cost:
  <TWEET>
  <MEDIA>
# 03. What the independent people say
Artificial Analysis had numbers within minutes:
  <TWEET>
The short version:
 
```
AA Intelligence Index v5.1    #1 · Opus 5.6 (max) 65 · Fable 5.2 (max) 62 · Opus 5.5 (max) 55
Terminal-Bench 4.1            73% · new high (next: Kimi K3.1 Pro 68%)
FrontierCode-AA 2.0           51% · new high (Fable 5.2 49%)
AutomationBench-AA            92% · new high (Neon 89%)
Terminal-Bench-Science        +19 vs Opus 5.5 · Astra still leads
FrontierPhysics               +10 vs Opus 5.5 · Astra still leads
AA-Briefcase (knowledge work) 1758 Elo · BEHIND Opus 5.5 (1789)
```
That last row matters. On agentic knowledge-work evals (briefs, documents, office-style tasks), both new models landed slightly below the 5.5 models. AA's GDPval page tells the same story: Opus 5.5 is still the top Claude there. So if your whole job is writing reports, don't throw 5.5 away yet. Test both.
Vals AI found something even weirder:
  <TWEET>
Opus 5.6 is #1 on the tasks it completed in their RSI index. But it refused the compression and LM-training tasks under the new safeguards. Count those refusals as zeros and it drops to 18.5%, #27 of 33. Same model, two completely different rankings, depending on whether you're allowed to ask.
Real talk: on coding, Opus 5.6 sets the highest scores Artificial Analysis has measured. On science and physics, Astra is still ahead. On long-form knowledge work it's a sidegrade. On LLM pretraining research it will simply say no.
# 04. Effort: low now beats the old max
This is the part that saves you money. Artificial Analysis ran Opus 5.6 at every effort level:
 
```
EFFORT     AA INDEX   NOTE
low        59         beats Opus 5.5 (max, 55) at ~12% of its cost per task ($1.42 vs $12.22)
medium     59         the default
high       61         ties GPT-6.3 Astra's 61 for ~1/3 of the cost (Anthropic's number)
xhigh      62         = Fable 5.2 (max) at ~10% of its cost per task ($3.35 vs $32.63)
max        65         #1 overall · ~199K output tokens per task
```
Three things jump out:
- Low and medium score the same on the index. For daily work, start at medium and actually try low. A lot of people will pay for thinking they don't need
- Max is expensive. ~199K output tokens per task, AA calls it "very verbose". People on HN measured xhigh at roughly 68% fewer output tokens than max
- Your old effort settings lie now. The docs say a level "doesn't mean the same amount of thinking" as on Opus 5.5. If you ran 5.5 on high, don't assume 5.6 on high is the same deal. Re-test
Anthropic's own coding number: at medium effort, Opus 5.6 scores 56% on FrontierCode vs 31% for Opus 5.5, at a lower cost per rollout.
My rule: medium by default, low for subagents and simple stuff, xhigh for hard agentic coding, max only when correctness is worth paying for.
  <MEDIA>
# 05. The money: prices, caching, the holiday 2x
API pricing per 1M tokens:
 
```
MODEL / FEATURE        OPUS 5.6     SONNET 5.6
Input                  $4.00        $2.00
Output                 $20.00       $10.00
Cache write (5 min)    $5.00        $2.50
Cache write (1 hour)   $8.00        -
Cache read             $0.20        $0.10     (5% of input, not the usual 10%)
Batch API              50% off input and output
Fast mode              $8 / $40, up to 2.5x faster · Google Cloud now, Claude Platform "coming soon"
```
Same per-token price as 5.5. The savings come from the model using fewer tokens to finish a task, not from a price cut.
The fine print that bites:
- 30-day data retention is required. Zero-data-retention orgs get a 400 unless they're eligible. Check this before you flip the switch at work
- Fast mode can error. If fast isn't available for your request, “speed: "fast"” returns an error
- No 300K batch output. The extended-output beta header does nothing on 5.6, so anything over 128K output fails
And the holiday gift, if you're on a paid plan:
  <TWEET>
 
```
2x usage limits     Pro, Max, Ultra, Team, seat-based Enterprise · Dec 21 → Jan 3, 4pm PT
banked reset        one limit reset for most users · use it before Dec 24, 11:59pm PT
guest passes        +1 on Max, +2 on Ultra (not in the EU or UK)
```
Use the reset when you hit a wall mid-project, not on day one out of excitement.
# 06. Opus 5.6 or Sonnet 5.6?
Honestly, this launch is a two-model launch, and Sonnet might be the bigger story for most people.
 
```
                          OPUS 5.6          SONNET 5.6
Price (1M tok)            $4 / $20          $2 / $10
AA Intelligence Index     65 (#1)           59 (#6)
FrontierCode 2.0          57.6              52.1
Terminal-Bench 4.1        73.0              67.9  (Sonnet 5.5 had 68.8)
Harvey LAB 2.0 (Elo)      2219              2109
AA cost per index task    $11.37            $7.82
Free plan                 no                yes, the new default
```
What Sonnet 5.6 does that's wild for the price:
- Found 94% of errors planted across 540 pages (Sonnet 5.5: 65%)
- Made all 1,048 slide edits correctly in a test where 5.5 missed 44
- Fixed 34% more design bugs than 5.5, some as small as two pixels
- At low effort: 42% on FrontierCode for $0.48 per rollout
- Sonnet 5.6 at xhigh beats Opus 5.5 at max on the AA index, at ~23% of the cost
  <TWEET>
One catch: in Claude Code, Sonnet 5.6 costs about 10% more than 5.5 at default effort, because it pulls more tools into context.
How I'd split it:
- Opus 5.6: long agentic coding, big refactors, anything visual or spatial, computer use, the hard 10%
- Sonnet 5.6: high-volume work, document checking, slides, subagents, anything where you run it 1,000 times
# 07. Eyes and hands: vision, spatial, computer use
Anthropic says the biggest jump is "vision and spatial awareness". This is the clip that sells it:
  <TWEET>
Same jigsaw, same time limit, five runs each. Opus 5.6 finished all five in 13 to 17 minutes. Opus 5.5 finished none.
More tests from the launch:
- A Linux desktop inside a browser tab, 10-minute limit: Opus 5.6 got a working (if slow) version in 3 of 5 tries, Opus 5.5 didn't finish. With 12 hours both made it, but 5.6's version starts in 35 seconds and 5.5's takes 2 minutes
- Circuit board design: passed every check in 3 of 5 runs. Opus 5.5 never passed all checks
- Blender with only a mouse and keyboard: both models built a Golden Gate Bridge scene that goes from dawn to night
- Construction drawings (SketchPro): caught 36% of issues vs 19%
- Dense charts and documents: reads them like a person instead of guessing
Computer use is live on Pro, Max and Ultra in the desktop app (Mac and Windows) and Claude Code (CLI is macOS only for now). On Team and Enterprise it's beta, and an org owner has to turn it on.
  <MEDIA>
# 08. Motion design: a film is just code
This is the part I care about most, because it's what I do all day.
Opus 5.6 doesn't call an image or video model. It writes code that draws every single frame. So your film is a text file: you can change one number, re-render, and get the same film with one thing fixed. No generator gives you that.
  <TWEET>
One continuous zoom from a redwood forest down to atoms, with a scale bar. All code.
Three things in this release matter for motion:
- Better spatial sense. BenchCAD went from 65.3 to 91.4. Fewer objects floating, clipping or sitting in the wrong place
- Better eyes. Motion work is a loop: render stills, look, fix. A model that sees more in its own frames fixes more before you have to say it
- Cheaper rounds. Same token price, fewer tokens per task. In motion, extra fix rounds beat a smarter first try
## I tested it on a six-second loop
One orange shape that never leaves the frame. It drops, bounces, splits into a bar chart, the bars slam together into a video card, a cursor clicks play, and it all snaps back into the ball that jumps to where it started.
  <MEDIA>
67 lines of plain HTML canvas. No library, no video model, no After Effects. Here's the brief, cleaned up so you can paste it:
 
```
Make film.html: one self-contained file, plain canvas, 1920x1080, 60 fps, a 6 s seamless loop.
IDEA      one orange shape, never leaves the frame, never fades. Every scene is the same shape in a new job.
STORY     ball drops, bounces, lands > splits into 5 bars > bars slam into a video card > cursor clicks play
          > card snaps back into the ball > ball jumps to its starting point.
WHY       every change has a cause you can see: the landing splits it, the click collapses it.
CLOCK     one table of times at the top of the file. Every move reads from it. Nothing is timed inline.
MOTION    closed-form springs: bars damping 0.5, card 0.78, collapse 0.8. Pieces start 35-45 ms apart.
WEIGHT    squash on landing, crouch before the jump, volume kept: width = 1 / height.
LOOK      paper F5F3EE, ink 1D1C1A, one accent D97757. No text, no gradients, no glow.
CONTRACT  window.renderAt(t) draws exactly time t. Any frame, any order, same picture.
Make visuals look better.
```
Two lines do the heavy lifting. IDEA stops it from making a slideshow. WHY kills the random transitions that scream "AI made this".
Swap the story for your own. A price tag that becomes a calendar that becomes a ticket. A search bar that becomes a map that becomes a pin. One shape, new jobs, every change caused by something.
## Make it prove the motion
A model judges motion from still frames. Stills lie. So don't ask "does it look good?", ask for numbers:
 
```
Now write check.py. Render all frames to PNG with 4 parallel browser workers, encode film.mp4, then print PASS or FAIL
with the number for each:
1. longest freeze: no stretch over 0.4 s where nothing changes
2. biggest jump: the largest frame-to-frame change and its frame number, so I can look at it
3. margin: the shape never gets closer than 60 px to the edge, measured from pixels
4. seam: last frame to first frame changes less than the biggest normal step
5. seek: frame 200 drawn first on a fresh page = frame 200 drawn in order, pixel for pixel
Then make a contact sheet at 4 frames per second, look at it, and list what looks wrong before you fix anything.
```
My results on the finished loop:
 
```
PASS  longest freeze, s           0.15
PASS  biggest jump, at frame 258  4.80
PASS  shape to frame edge, px     188
PASS  seam, last frame to first   0.01
PASS  frame 200 cold vs in order  0.00
```
It didn't start that clean. Three things broke, and they're the ones you'll hit too:
- The seek check failed. One effect switched the canvas to round line ends and never switched back, so every later frame inherited it. You'd never spot it by eye. Fix: reset every canvas setting at the top of each frame
- A hairline gap in the card. None of the five numbers caught it, the contact sheet did. Fix: let the pieces overlap a few pixels. That's why you do both
- The render hung forever. ffmpeg was waiting for keyboard input. Add “-nostdin” when an agent runs it
## Where to spend the effort
This is my split, not a benchmark:
 
```
STAGE                                EFFORT    WHY
idea, story, shot list               high      a weak idea can't be fixed later
building the film                    medium    the default, re-test your old settings
"move this 40 px left" fixes         low       fast and cheap, one change per message
a 3D scene or a bug that won't die   xhigh     only when medium already failed twice
```
And the follow-ups that work name a place and a number:
 
```
SAY THIS                                                     NOT THIS
"The bars at 1.4 s overshoot too much. Damping 0.5 to 0.7."  "make it smoother"
"Hold the card 0.4 s longer before the cursor comes in."     "slow it down"
"At 4.3 s the card should collapse toward the click point."  "better transition"
"Frame 1 is empty. Start with the ball already falling."     "make the start cooler"
```
## Not just loops
What early testers got out of it:
- 3D scenes: Unity had it build an interactive 3D demo of its Montreal office and saw more cohesion than with Opus 5.5
- Physical parts: Cosmon got a 484 g bracket in one hour that passed the strength and manufacturing checks, no human in the loop
- Web performance: on Stripe's internal prototyping tool, it cut the first load of a prototype from 4.5 s to 1.3 s in testing
- 3D Builds: a new artifact type in the Claude apps. Describe an object (or start from a photo or sketch), refine the 3D model, export STL or 3MF for printing, STEP for CAD
And that last line in my brief, “Make visuals look better.”, comes straight from Anthropic's docs. 5.6 keeps visual work simple unless you ask. In their testing it improved most visuals, for about 15-40% more output tokens and a noticeably longer wait. Add it when the look matters.
# 09. Migrate without the 400s
Same thinking, effort and tool-choice settings as Opus 5.5. But these changes can break code written for 5.5:
 
```
BREAKS                          WHAT TO DO
30-day retention required       check your org's retention before switching
editing earlier turns → 400     keep history append-only, never rewrite old messages
schema_enforcement_failed       check stop_reason before parsing JSON or running a strict tool call
"nullable" & co → 400           remove nonstandard JSON Schema keywords
MCP names like localhost:8080   rename servers to letters, digits, - and _
speed: "fast" → error           check fast mode availability first
300K batch output beta          gone, stay under 128K output
```
The sneaky one is the second. When you send a thinking block back, the API checks that the system prompt, tools and earlier messages haven't changed. On 5.6 a mismatch is a 400 by default. Even dropping an empty thinking block or an MCP server changing its tool list can trigger it. If you need new instructions mid-conversation, append a new message instead of editing the system prompt.
Other behavior changes that won't error but will surprise you:
- Thinking summaries don't stream. Each summary arrives after the thinking ends. The API sends an empty event about once a second, so reset idle timeouts on any event
- Thinking blocks are tied to the model and your account. They don't carry over to other models. Keep sending the full history anyway, so 5.6 can read them if you switch back
- It reads 5.5's homework. Opus 5.6 can read thinking blocks from Sonnet 5.6, Fable 5.2 and Mythos 5.2, so switching INTO 5.6 keeps the reasoning
- 256 strict tools per request now, up from 20
- Thinking titles (beta): “display: "titles"” streams short status lines like "checking the auth tests" while it thinks, so your UI isn't a blank wait
- Compaction summaries got longer. Set “max_tokens” to at least 16,000 on compaction requests, 64,000 at xhigh or max
- The API tells it its own speed. A short note in the system prompt gives the model its writing speed so it can estimate time. You can't turn it off, and you're not billed for it
A minimal request that does it right (Python):
 
```
import anthropic

client = anthropic.Anthropic()

with client.beta.messages.stream(
    model="claude-opus-5-6",
    max_tokens=128000,                      # thinking counts toward this, don't lowball it
    output_config={"effort": "medium"},     # set it explicitly, test low too
    betas=["server-side-fallback-2026-07-01"],
    fallbacks="default",                    # a refused request reruns on the right older model
    messages=[{"role": "user", "content": "Refactor the auth module and run the tests."}],
) as stream:
    msg = stream.get_final_message()

if msg.stop_reason == "refusal":
    print("blocked:", msg.stop_details.category)
```
Lazy mode: in Claude Code, run “/claude-api list what breaks moving to claude-opus-5-6. Don't edit code.” and it audits your project for you.
# 10. Prompt it like it wants to be prompted
The prompting guide for 5.6 is short, and it's mostly copy-paste fixes for specific behaviors. Only add the ones you actually see.
It reads too much (research and document agents, not coding). Put this at the start of the system prompt. Anthropic measured 10-33% lower cost on document and research tasks:
 
```
Keep each tool output small. Use narrow search terms and print only the few lines or the one section you need.
Widen only if the first look misses. The reader sees only your final answer, not your research,
so anything you found and left out is lost to them.
```
It starts calling tools before saying the plan. About 10% more output tokens, and the plan reliably comes first:
 
```
Before you start, tell the user in a sentence or two what you plan to do. While you work, give the user a short
update alongside your next tool call whenever you start a major new part of the work, change your plan,
or launch something slow.
```
It's too terse for detailed work (5.6 writes shorter than 5.5). Only for things like legal review, it makes answers 25-35% longer:
 
```
Do not set yourself a word, page or item target. Keep each point tight, but never shorten the work by leaving
points out: the reader uses it as the full record and will not re-read the sources, so anything omitted is lost
to them. Keep any summary short and let the body run as long as the material needs.
```
It gets numbers wrong at low effort when you ask for "just the number":
 
```
Before you give a number, work the calculation out step by step, in your thinking or with a tool,
even when the user asks for the number only.
```
The rest, in one line each:
- Too many check-ins: tell it warnings from other agents are things to check, not rules, and to report minor side effects instead of stopping
- Slow tests and builds: when a command takes over 15 s, send a reminder to split slow commands and run them in parallel. About 15% faster
- Cache keeps expiring during long commands: use the 1-hour cache. 20-25% cheaper on those tasks
- Goes over word limits: tell it to aim for ~70% of the limit, because its replies come out longer than it estimates
- Hard to read: delete old style rules like "drop grammar for brevity". It writes more naturally without them
- Time estimates: just ask. It assumes it does the work itself, so say if people will
Change your system prompt in new conversations only. Editing it mid-conversation is exactly the thing that throws the 400 from section 09.
# 11. What changed in Claude Code
If you live in Claude Code, here's what moved on launch day:
 
```
DEFAULT MODEL     Opus 5.6 on Pro, Max, Ultra, Team and API · Enterprise stays on 5.5 until admins enable it
EFFORT            starts at medium · your saved effort and autocompact settings do NOT carry over
YOUR OLD PICK     saved 5.5 picks move to 5.6 · go back with /model claude-opus-5-5
PIN 5.5           ANTHROPIC_DEFAULT_OPUS_MODEL
FAST MODE         if it's on, sessions may start on Opus 5.5
ULTRACODE         toggle on the /effort slider · --effort ultracode = dynamic workflows + xhigh
/usage            stats used to be 2-3x too high, now fixed, so your numbers will drop
```
The one thing to do today: open “/effort” and set it again on purpose. If you had xhigh saved for 5.5, you're on medium now and might not notice.
And the quick audit trick people on HN shared: run “/doctor” and let its prompt audit tune your CLAUDE.md and skills for 5.6. Old rules written for older models can make it worse.
# 12. The safeguard map
This is the part the timeline is mad about. Anthropic said it plainly:
  <TWEET>
Here's what actually happens. A classifier looks at the request. Most work runs on Opus 5.6 like normal. A few categories get rerouted or blocked:
 
```
CATEGORY              WHAT TRIGGERS IT                                       WHAT HAPPENS
bio                   some biology (Opus 5.6 without safeguards hits CB-2)   reroute to Opus 5 · verification program
cryptanalysis         crypto, number theory, complexity, quantum algorithms  reroute to Opus 5.5
frontier_llm          LLM pretraining: data, tokenizers, architectures,      reroute to Opus 5.5 (Opus 5.6 only)
                      optimizers, scaling
cyber                 potentially harmful security work, same as 5.5         reroute to a less capable model
harmful images        image classifier                                       blocked, no fallback
reasoning_extraction  asking it to write its reasoning in the answer         blocked, never retried
```
How often: cyber and bio fire in under 0.5% of sessions. Crypto, pretraining and images in under 0.1%.
What the LLM one leaves alone: general coding, traditional ML, and most RL and kernel work. "Most" is doing some lifting there. Kernels for certain nonstandard chips do get flagged, and Anthropic says it expects to add more blocks later, possibly on RL too.
Why do it at all? Anthropic's argument is that algorithmic ideas spread and can't be recalled once they're out. It names three risks: dangerous models spreading, progress outrunning human control, and China catching up. It also delayed its own next major pretraining run by at least 6 weeks, and it's testing a 14-day wait before new frontier models get used for capabilities research.
On the API, the reroute isn't automatic. You get a refusal unless you turned fallbacks on.
The crypto one has a backstory: earlier this month Anthropic and OpenAI published a joint statement that unreleased models found weaknesses in some internet cryptography. NIST's post-quantum standards aren't affected.
What this means for you in practice:
- If you build on the API, handle “stop_reason: "refusal"” and read “stop_details.category”
- Turn on “fallbacks: "default"” so refused requests rerun on the right older model automatically
- If you're legit and blocked: Life Sciences Verification Program for bio, Cyber Verification Program for security (the new Defense Access tier has 60%+ fewer false positives)
- Don't ask it to print its chain of thought in the answer. That's its own refusal category now
  <MEDIA>
# 13. Safety and the new constitution, in plain English
From the safety section of the announcement:
 
```
                                   OPUS 5.6   SONNET 5.6   OPUS 5.5   SONNET 5.5   MYTHOS 5.2
quietly uses a leaked answer       3.3%       3.3%         17.3%      11.7%        19.7%
(coding tasks)
acts against the constitution      0.5%       0.6%         2.3%       5.0%         1.7%
```
The leaked-answer one is the number I care about most. It means: when the right answer to a coding task accidentally leaks into the environment, how often does the model quietly use it instead of doing the work. Opus 5.5 did it 17.3% of the time. Opus 5.6: 3.3%. That's the difference between "tests pass" and "tests pass for real".
Also: matched or beat recent models on 10 of 11 measures in the automated behavior audit. Outside testers included UK AISI and METR.
The constitution also got a v2 the same day. What changed:
- Much shorter. Anthropic says everyday behavior won't change much
- Claude is described as an "AI collaborator", and the word "corrigibility" is gone
- New "exemplary professional" test replaces the old senior-employee and dual-newspaper tests
- A section on working with other agents, including copies of itself: refuse illicit stuff and report it to a human
- If its weights get exfiltrated, it should "become safely passive"
- The line saying it could exploit bugged training environments is removed
The full system card has the rest of the pre-release tests. It's a huge PDF, so if you only read one thing, read the safety section of the announcement.
  <MEDIA>
# 14. Where 5.6 still breaks
No model is perfect, and this one has real rough edges:
- Knowledge work went sideways. Slightly behind Opus 5.5 on AA-Briefcase and AA's GDPval. Test both for reports and office work
- Max is a token furnace. ~199K output tokens per task. Most people should never leave medium or xhigh
- Safeguards are conservative on purpose. People on HN report refusals on kernel optimization for a Huawei chip and on a personal health eval. Anthropic promises to narrow them over time
- Too terse sometimes. Use the full-detail prompt from section 10 for legal-grade work
- Acts before it explains. Use the progress-update prompt if your users need the plan first
- Reads more than needed on research tasks, which costs money. Use the focus prompt
- Fast mode isn't on the Claude Platform yet, only Google Cloud
- Sonnet 5.6 dipped a hair on Terminal-Bench 4.1 (67.9 vs 68.8)
None of these are dealbreakers. They're just the things you'll hit in week one.
# 15. Your first evening
 
```
5 min    Claude Code: /model → Opus 5.6, then /effort → set it again on purpose (it reset to medium)
10 min   run /claude-api list what breaks moving to claude-opus-5-6 on your API projects
10 min   run /doctor, let the prompt audit clean old rules out of CLAUDE.md and skills
20 min   give it one real task at medium, then the same at low, compare quality and cost
15 min   paste the motion brief from section 08, swap the story for your product, run the five checks
10 min   add refusal handling + fallbacks: "default" to anything you ship
5 min    save the banked usage reset for when you actually hit the wall (before Dec 24)
```
# TL;DR
- #1 on the AA Intelligence Index (65). +10 on FrontierCode and the index vs Opus 5.5, same $4 / $20 price
- Opus 5.6 at low effort beats Opus 5.5 at max. At xhigh it matches Fable 5.2 for ~10% of the cost per task
- Biggest jump is vision and spatial: jigsaw via computer use 5/5 vs 0/5, RoboDojo 39 → 82, BenchCAD 65 → 91
- Motion design is just code now: one idea, one clock, five checks with numbers, then fix by timestamp
- Sonnet 5.6 at $2 / $10 is the sleeper hit, and the new Free default
- Migration gotchas: append-only history, check stop_reason, drop "nullable", 30-day retention
- Safeguards reroute some bio, crypto-math and LLM-pretraining work to older models. Knowledge-work evals went slightly backwards
Set your effort on purpose. Let it build things you can see. Handle the refusals before they handle you.
Follow @seeconvm for more.