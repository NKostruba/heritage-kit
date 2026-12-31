# Heritage Kit 1.8.0 · Family history with AI assistants

**English** · [Українська](https://github.com/NKostruba/heritage-kit/blob/main/uk/README.md) · [MIT](LICENSE)

[Website](https://nkostruba.github.io/heritage-kit/) · [Explore the album](https://nkostruba.github.io/heritage-kit/demo.html)

> “My great-grandmother made clothes in Poltava. We only have one photograph. How can we find out more about her?”

Heritage Kit helps you turn a family memory into a question you can investigate. Start with a photograph, a letter or a story. Your assistant will help you set up a workspace, find a source and distinguish what it actually says from what the family remembers. You can start without a family tree.

## Start here

**[Download Heritage Kit](https://github.com/NKostruba/heritage-kit/releases/latest/download/Heritage-Kit.zip)** · [Standalone English skill](https://github.com/NKostruba/heritage-kit/releases/latest/download/heritage-start.zip)

**English is the default from 1.5.1.** For existing Ukrainian projects use the [Ukrainian kit](https://github.com/NKostruba/heritage-kit/releases/latest/download/Heritage-Kit-uk.zip) or [Ukrainian skill](https://github.com/NKostruba/heritage-kit/releases/latest/download/heritage-start-uk.zip). New projects record their edition in .heritage-language. Older ones are identified by their local view.html template.

1. Extract the full kit. Double-click [START.html](START.html) for a prompt you can copy. You can also open the [fictional family album](demo.html) directly in a browser.
2. Open the extracted folder containing kit.py in Codex or Claude Code. For English in a Git clone, open the repository root.
3. In Codex type `$heritage-start`. In Claude Code type `/heritage-start`. Tell the assistant about someone you want to learn more about. If you have no documents, a memory is enough.

If the command is missing, start a new session in that folder and say “Read .agents/skills/heritage-start/SKILL.md and guide me through my first family history search.”

**Standalone installation.** If you chose heritage-start.zip instead, extract the heritage-start folder into ~/.agents/skills for Codex or ~/.claude/skills for Claude Code. On Windows, ~ is your user profile folder. Check that heritage-start contains SKILL.md and assets/kit/kit.py. Open a new session in your working folder. Both languages use the same skill name. Keep one personal installation at a time and preserve any existing copy.

**Choose one edition per workspace.** The two editions use different words for claim status, evidence stance and pending archive references. Keep existing Ukrainian workspaces on the Ukrainian edition. You can ask the assistant to reply in another language without changing stored values or original quotations.

## Work through a first case with your assistant

**[From two lines of a letter to a reviewed record](FIRST-CASE.md)** walks through the commands, all eight CSV files and expected results. Try this in a fresh session.

> Guide me through FIRST-CASE.md in a new training folder called FirstLab. First ask me what the letter can establish. Once I answer, prepare the tables yourself. Show what the coordinator sees before handoff and after acceptance. Keep training records out of my real project.

| Where you are | What to open |
|---|---|
| You have a name and a rough year, but no archive reference | [Find the institution, inventory, register and image](SEARCH.md) |
| The dates and columns on a spread do not line up | [Read a scan, save an enlargement and verify the row](READING.md) |
| Several agents or people share a project | [Assign work and review handoffs](ROLES.md) |
| You are returning after a pause or have new evidence | [Resume, correct the conclusion and check dependent records](CONTINUE.md) |

**Existing project?** Extract the new release into a separate directory. It does not update older instructions automatically. Open the new kit and give the assistant the exact path to the existing workspace in the same language edition. Start with a read-only check using `python kit.py --root "PROJECT_PATH" audit`. If column headers differ, compare them on a separate copy first. Never run init over an existing archive.

## Checks for existing projects

| Question | Tool |
|---|---|
| Which ancestors depend on a disputed step? Which witnesses appear again? | [Relationship paths and events by ID](LINKS.md) |
| Did we read the whole register or count a spread twice? | [Coverage log checker](COVERAGE.md) |
| Which claims depend on a corrected word? Do quotations and the saved album match? | [Dependencies, sampling and display checks](CHECKS.md) |

These local checks leave the tables unchanged. Reports can include private IDs. The [comparison with four upstream projects](CHECKS.md) links to the specific revisions reviewed.

## Research workshop

Start with the problem in front of you. Each exercise gives you evidence to interpret before you compare your decision with a worked example. All practice families are fictional. The first exercise also includes two real archival catalog entries.

| Your situation | Try this |
|---|---|
| The surname, age and even the entry number match | [Two boys named Lev](PRACTICE.md) · spot five errors in tables that pass the structural audit |
| You cannot tell which household a person came from | [Three generations](FIELDWORK.md) · reconcile age ranges, namesakes and a parish change using seven excerpts |
| You have a photo, family story or wartime notification | [Life stories](STORIES.md) · check a family account against newspapers or distinguish a disappearance from a burial |
| Two people need the same register | [Two branches, one entry](OPERATIONS.md) · divide the work, identify coverage gaps and hand off two packets |

Try asking **“Guide me through the two boys named Lev exercise. Show me the source and one question at a time. Let me propose my own solution first.”** To work on your own, run `python practice.py start Lab` in the extracted folder. Open Lab/05_Documents/K9.txt and follow the [instructions](PRACTICE.md).

## Research together

Two relatives can investigate different branches in a [shared folder](TEAM.md). The coordinator assigns page ranges and reviews incoming records. Family researchers send requests to a single downloader. A second reader independently checks uncertain passages. The presenter builds an offline HTML album using only approved fields.

[Roles and workflow](WORKFLOW.md) · [Checking evidence](METHOD.md) · [Shared folders](TEAM.md)

**Privacy.** Keep family workspaces outside public repositories. Never include family records, scans or personal details in commits or public issues. Before using a cloud assistant, agree on what it may process. Local storage does not guarantee local AI processing.

## Where we started

[Andrii Popovych’s genealogy-kit](https://github.com/AndriiPopovych/genealogy-kit) was our starting point. Its combination of practical family research experience, instructions, templates and tools helped us organize our own research. Heritage Kit develops that approach for families sharing a workspace, coordinating agents and reviewing each other’s findings.

Three other projects shaped our methods.

- [mattprusak/autoresearch-genealogy](https://github.com/mattprusak/autoresearch-genealogy) inspired our approach to fragile family links and interview preparation.
- [DenisSergeevitch/ex-ussr-kinship-research](https://github.com/DenisSergeevitch/ex-ussr-kinship-research) informed our source tracking. Several copies of one record still represent a single line of evidence.
- [Mistok’s reading room](https://github.com/mistok-wiki/chytalnia) helped us develop ways of searching local newspapers, using indexes and checking narratives against original documents.

## Try it manually

Use [Python](https://www.python.org/downloads/) 3.11 or later. Open a terminal in the folder containing kit.py. Substitute py on Windows or python3 on macOS and Linux if needed. The demo needs no third-party packages, API keys, server or internet connection.

~~~sh
python --version
python -B -X utf8 test_kit.py
python -B -X utf8 kit.py init Demo --demo
cd Demo
python -B -X utf8 kit.py audit
python -B -X utf8 kit.py show
cd ..
~~~

Open Demo/11_Publications/album.html. Find Levko, select his father and follow the children back to Orysia. Compare C6 with line 4 of Demo/05_Documents/letter.txt. Why is the date still a hypothesis? Look at HR1 in review.csv. Everyone in the example is fictional.

## Start a private workspace

~~~sh
python kit.py init MyFamily
cd MyFamily
python kit.py branch north
python kit.py audit
~~~

Use a new folder. The initializer refuses to overwrite an existing one. If you already have a GEDCOM, place a copy in 01_Tree and keep its IDs. There is no automatic tree import. Otherwise assign stable IDs. Place an authorized copy of your first document in 10_Inbox. Start with one person and one event.

## Connect an assistant

Choose a client and follow its official installation and sign-in instructions. If both clients are in use, give them separate assignments.

- [Codex CLI](https://developers.openai.com/codex/cli/) can be installed with `npm install -g @openai/codex` when Node.js and npm are available. Check `codex --version` and run `codex` in the project folder. In the desktop app, open that same folder. See AGENTS.md and the [profiles](https://developers.openai.com/codex/subagents/) in .codex/agents.
- [Claude Code](https://code.claude.com/docs/en/setup) can be installed with `winget install Anthropic.ClaudeCode` on Windows or `brew install --cask claude-code` on macOS with Homebrew. Follow the linked guide for Linux. Restart the terminal, check `claude --version` and run `claude`. CLAUDE.md imports AGENTS.md. Find [profiles](https://code.claude.com/docs/en/sub-agents) in .claude/agents.

Review the scripts and rules before trusting the folder. Check that both hidden profile directories survived extraction. Never include passwords. Try this in a separate session opened in Demo.

> Read the project rules. Identify the workspace, the five roles and what each may write. As coordinator, ask the reviewer to read line 4 in 05_Documents/letter.txt independently without giving them our interpretation. Then compare their reading with C6 and HR1. Run audit and have the presenter check the demo album. Leave HR1 open. Stay offline. If agent profiles are unavailable, give me assignments for two separate sessions.

Agents run on request. For separate sessions, ask each assistant to read the relevant role file from .claude/agents or .codex/agents. See [sample prompts](WORKFLOW.md).

## Research controls in 1.6

Review [relationship types and working hypotheses](RELATIONSHIPS.md), [source hashes and dependencies](PROVENANCE.md) and [approved image excerpts](EXCERPTS.md). For an existing 1.5 workspace, use the [upgrade rehearsal and rollback guide](UPGRADE.md) before switching tools.

## Sharing and license

Share the original release ZIP. A working folder may contain private logs, addresses and handoff packets. For a family viewing, use only a reviewed album.html. Visible data is embedded as plain text. Editing a CSV does not recall older copies.

The code, instructions and fictional example are distributed under the [MIT License](LICENSE). Personal family materials are outside the distribution.

The Living Archive demo uses fictional AI illustrations. Personal albums embed local fonts and approved excerpts. The demo portraits never stand in for your relatives. [Manrope](assets/manrope-LICENSE.txt) and [Cormorant Garamond](assets/cormorant-garamond-LICENSE.txt) retain the SIL Open Font License. For 1.5.x, 1.6.0 or 1.7.0 follow the [upgrade guide](UPGRADE.md), review permissions and regenerate your album.

## Choose an album theme

Preview [Archive](https://nkostruba.github.io/heritage-kit/demo.html?theme=archive), the light default, or [Generations](https://nkostruba.github.io/heritage-kit/demo.html?theme=generations), the full-page portrait design. Both are built into one offline album. The header switch changes the current view without editing records or saving a preference. To set the opening theme, run one command after checking permissions, then verify the album.

~~~sh
python kit.py show
python kit.py show --theme generations
~~~

Run `python checks.py album` in the workspace. Each build replaces the same album.html and updates its private dependency snapshot.
