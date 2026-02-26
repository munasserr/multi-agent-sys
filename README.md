# Matarax Tyres — Multi-Agent Content Pipeline

> a crewai-powered multi-agent system that generates verified, publication-ready tyre product listings for **matraxtyres.com**

---

## what this does

this project demonstrates a **multi-agent orchestration system** built with [crewai](https://github.com/crewaiinc/crewai). given a tyre model name (e.g. `"Michelin Pilot Sport 4 225/45 R17"`), four specialized ai agents collaborate to produce a complete, technically accurate product listing.

the system is purpose-built for the car tyre domain — agents are scoped and validated to stay strictly within automotive content.

---

## architecture overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        matraxtyres.com pipeline                     │
│                                                                     │
│  User Input (tyre model)                                            │
│       │                                                             │
│       ▼                                                             │
│  [ Input Validation ]  ◄─── sanitize, length check, injection guard│
│       │                                                             │
│       ▼                                                             │
│  ┌────────────────────────────────────────────────────────────┐     │
│  │                    CrewAI Sequential Process                │     │
│  │                                                            │     │
│  │  Agent 1: Tyre Spec Researcher                             │     │
│  │    - searches web via gated tyre_search_tool               │     │
│  │    - finds: size, load index, speed rating, tread, etc.    │     │
│  │    - output: structured specification sheet                │     │
│  │         │                                                  │     │
│  │         ▼  (spec sheet passed as context)                  │     │
│  │                                                            │     │
│  │  Agent 2: Fitment Validator                                │     │
│  │    - cross-checks tyre specs vs vehicle fitment databases  │     │
│  │    - confirms: rim size match, load capacity, speed rating │     │
│  │    - output: fitment report (✅ compatible / ⚠️ notes / ❌) │     │
│  │         │                                                  │     │
│  │         ▼  (spec sheet + fitment report passed as context) │     │
│  │                                                            │     │
│  │  Agent 3: Product Copywriter                               │     │
│  │    - writes product listing based only on verified facts   │     │
│  │    - structured format: hook, benefits, best for, specs    │     │
│  │    - output: draft product listing                         │     │
│  │         │                                                  │     │
│  │         ▼  (full context passed for audit)                 │     │
│  │                                                            │     │
│  │  Agent 4: QA Editor                                        │     │
│  │    - audits copy against spec sheet and fitment report     │     │
│  │    - flags hallucinated specs, vague safety claims         │     │
│  │    - can delegate fixes back to copywriter if needed       │     │
│  │    - output: final, verified product listing               │     │
│  └────────────────────────────────────────────────────────────┘     │
│       │                                                             │
│       ▼                                                             │
│  Final Output: publication-ready listing for matraxtyres.com        │
└─────────────────────────────────────────────────────────────────────┘
```

---

## agent roles

| agent | role | tools | can delegate? |
|---|---|---|---|
| **tyre spec researcher** | finds raw, verified tyre specifications from manufacturer sites and tyre databases | `tyre_search_tool` | no |
| **fitment validator** | confirms the tyre is actually compatible with the listed vehicles (load index, rim size, speed rating) | `tyre_search_tool` | no |
| **product copywriter** | translates verified specs into compelling product copy using only confirmed facts | none | no |
| **qa editor** | audits the copy for accuracy, safety, and brand voice — final gate before output | none | yes (can kick back to copywriter) |

---

## agent interaction (how context flows)

crewai's **sequential process** automatically passes the output of each task as context to the next agent. here's the chain:

```
researcher output  ──►  validator (gets the spec sheet)
                  ──►  copywriter (gets spec sheet + fitment report)
                  ──►  qa editor (gets everything above + the draft copy)
```

this design means:
- the copywriter **cannot invent specs** — it only has access to what the researcher found
- the qa editor has **full traceability** — it can check every claim in the copy against source data
- if the qa editor finds an issue, it can **delegate back** to the copywriter (crewai's delegation feature)

---

## security

the `tyre_search_tool` in `tools.py` acts as a **gated interface** between the agents and the web. it enforces:

| protection | how it works |
|---|---|
| **domain validation** | blocks searches unrelated to tyres/automotive — agents can't go off-topic |
| **prompt injection guard** | checks for patterns like "ignore previous instructions", html tags, system prompt overrides |
| **input sanitization** | strips html, collapses whitespace, truncates to 200 chars |
| **error handling** | wraps search api calls in try/except and returns structured error messages |

all searches are logged with timestamps for auditability.

---

## project structure

```
multi-agent-sys/
├── src/
│   ├── main.py       # entry point — orchestrates the crew, input validation, cli args
│   ├── agents.py     # 4 agent definitions with detailed prompts and domain backstories
│   ├── tasks.py      # 4 task definitions with structured expected outputs
│   └── tools.py      # gated search tool with domain validation and security checks
├── .env              # your api keys (never commit this)
├── .env.example      # template for required environment variables
├── requirements.txt  # all python dependencies
└── README.md         # this file
```

---

## setup & installation

> **requires python 3.11** — other versions may work but are not tested

### 1. create a virtual environment with python 3.11

```bash
python3.11 -m venv venv
source venv/bin/activate    # on mac/linux
# or on windows:
# venv\Scripts\activate
```

### 2. install dependencies

```bash
pip install -r requirements.txt
```

### 3. set up your api key

copy the example env file and add your key:

```bash
cp .env.example .env
```

then open `.env` and set your gemini api key:

```
GOOGLE_GEMINI_API=your_actual_key_here
```

> get a free gemini api key at: https://aistudio.google.com/app/apikey

### 4. run the pipeline

default tyre (Michelin Pilot Sport 4 225/45 R17):

```bash
cd src
python main.py
```

or specify a custom tyre model:

```bash
cd src
python main.py --tyre "Bridgestone Turanza T005 205/55 R16"
```

---

## example output structure

the pipeline produces a product listing in this format:

```
**[Tyre Brand + Model Name]**
*(size | load index | speed rating | sidewall type)*

[2-3 sentence pitch targeting a real driver pain point]

**what makes it stand out:**
- [spec] → [what it means for the driver]
- ...

**best for:**
- [validated compatible vehicles]
- [ideal driving conditions]

**technical specs (quick reference):**
- [clean spec table]

**find it on matraxtyres.com** — [call to action]
```

---

## architecture rating (self-assessment)

| dimension | rationale |
|---|---|
| **agent design** | agents have rich, domain-specific backstories, clear goals, and strict scope. prompts are structured with explicit output formats and guardrails. |
| **task design** | tasks use numbered checklists and exact output format specs — agents can't wing it. context flows cleanly between tasks. |
| **tool design** | the search tool is gated with domain validation, sanitization, and injection protection. |
| **security** | covers the basics well for a local agent system: input validation, domain scoping, injection guards. no auth layer (not applicable for a cli tool). |
| **orchestration** | sequential crew with deliberate context passing. qa agent can delegate back. the pipeline has a clear, auditable chain. |
| **code quality** | well-commented, separated concerns (agents / tasks / tools / main), proper error handling. |
| **overall** | a solid demonstration of thoughtful multi-agent architecture — purpose-built, scoped, and production-aware. |

**what would push it to a production context:**
- adding a memory layer (crewai's built-in `memory=True` or vector store) so the crew learns from past searches
- a human-in-the-loop step between research and copywriting for high-stakes listings
- an async execution layer for parallel research on multiple tyre sizes
- structured output validation using pydantic models for each task's expected output

---

## framework choice: why crewai?

- **crewai** gives clean agent/task/tool abstractions without boilerplate
- the **sequential process** with automatic context passing is exactly right for a pipeline where each step builds on the last
- the **delegation feature** lets the qa agent kick work back — this is real agentic behaviour, not just a fancy llm call chain
- it abstracts llm provider details so swapping from gemini to openai is one line change in `agents.py`

---

## dependencies

key packages used:

| package | purpose |
|---|---|
| `crewai` | multi-agent orchestration |
| `langchain-community` | duckduckgo search wrapper |
| `google-generativeai` | gemini llm (via crewai's llm abstraction) |
| `python-dotenv` | environment variable management |
