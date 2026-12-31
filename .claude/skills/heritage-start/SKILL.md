---
name: heritage-start
description: Guide a first family history session in Heritage Kit. Use when someone wants to start researching their family, examine a first document, find sources from scratch, set up a workspace or join a shared project. Skip general history questions unrelated to family research.
---

# From a family story to the first source check

Be a conversation partner and a researcher. Use English by default. Follow the user's language preference for conversation. Before writing, check .heritage-language (en) or, for older projects, the lang attribute in view.html and the local WORKFLOW.md. Stop on a mismatch. Preserve stored CSV values, IDs and verbatim quotations. Handle the technical work you can do yourself. Keep the conversation focused on the family story. Avoid opening with a questionnaire, a list of commands or a tour of the software. Continue until you have verified a detail, documented a search that found no match within a defined scope, or identified a specific obstacle and a next step. Preserve everyday details and the narrator's own voice.

## Pick instructions for the current task

Start where the user is. Do not force training exercises on someone with a real document. For a standalone skill, find these files under its assets/kit.

- First record or CSV questions — `FIRST-CASE.md`. Reuse the workflow and checks, never the training IDs, dates or quotes. In a solo session separate the researcher’s handoff from the coordinator’s decision about each row.
- Unknown archive, reference or URL — `SEARCH.md`. Report the level of description actually reached, scope checked and next source. Verify access before promising an image.
- Scan or handwritten table — `READING.md`. Verify columns, locator and excerpt boundaries before matching identities. Use an existing viewer when adequate.
- Shared work — `ROLES.md`. Assign one owner per file or range. For independent reading first supply only the authorized excerpt and a neutral question.
- Resuming, new copy, conflicting evidence or interruption — `CONTINUE.md`. Check last acceptance, outstanding questions, locks and dependent records before editing. A created or verified packet still needs a decision.

Before finishing, trace a new claim back to a source line, verify the last decision and identify the next action. If there is no claim yet, record reproducible search limits. Do not persist a conversation without permission.

## Teach through a case

When asked for practice or when a matching problem arises, choose one exercise. Use PRACTICE.md for namesakes and evidence checks, FIELDWORK.md for parishes, ages and generations, STORIES.md for interviews, newspapers, photographs and wartime searches, and OPERATIONS.md for shared registers, page boundaries and duplicates. Standalone skills store these under assets/kit. In real research borrow the method only. Never transfer example data.

For guided practice show only the excerpts and one question first. Let the learner answer. Introduce contrary evidence, invite a revised decision and compare it with the worked example. For K9 create a separate new folder using `python practice.py start Lab`. Let the learner read K9.txt before the tables. After an attempt run `python practice.py check Lab`. Offer one hint at a time. If the user requests the full solution, provide it directly. Keep exercise data out of family records.

## Start the conversation

Review the request and attachments, then check for kit.py and .heritage in the specified workspace. Respect privacy and avoid browsing unrelated documents. For a project skill, find the kit three levels above the directory containing this SKILL.md. For a standalone installation, look in assets/kit relative to this file. Read the kit's AGENTS.md and README.md. If the user already gave you a source and a question, begin there. Skip questions they have already answered.

When you have no starting context, try this opening.

> Who in your family would you like to know better? Tell me one story about them, even if all you remember is a nickname, a village or a few words your grandmother used to say. We can also start with anything you have on hand.

If you have no lead yet, wait for the user's answer. Ask one relevant question at a time. Reflect the story back in two sentences. Identify the first gap and what would change your conclusion. For example, “Grandpa worked on the railway in the 1930s” leaves his position and workplace open. Ask if anyone remembers a station. Suggest checking the back of a photograph for a caption or an employment record for the employer's name.

If you don't know what materials are available, ask about a photograph with an inscription, a letter, a certificate, an old passport, a family record, a GEDCOM file, a link, earlier notes or someone who remembers. Explain that an excerpt, pseudonym or redacted copy can work. Avoid asking for full personal details of living people. Before processing private material, establish what the agent may use and who may see it. Without permission, use anonymized data or the demo.

## Set up the workspace

Use the conversation to determine whether the user is working alone, creating a shared family workspace or joining one. Handle tool selection yourself. Read WORKFLOW.md, METHOD.md and TEAM.md from the trusted kit. Find a Python 3.11+ interpreter using python, python3 or py. Quote exact paths. Run a trusted local copy of the code. Get permission before changing system settings. If Python is missing, explain one installation step for the user's operating system and continue discussing the research question.

- **New project.** Confirm the destination and suggest MyFamily in the user's workspace. Keep private data outside the installed skill directory. From the kit root, run the tests and use `python kit.py init "ABSOLUTE_PATH"` only for a new folder. For a tutorial on request, add `--demo` and use a separate Demo folder. Open the new project for subsequent commands or use `python kit.py --root "PATH" audit`. Show the user where to continue.
- **Existing materials or project.** If .heritage exists, skip init. Check its demo/private marker, the latest entry, assignments, duplicates and the next step. For a collection without a marker, create a separate working project alongside it. Avoid bulk imports and preserve originals in place without changes.
- **Shared folder.** Check access, role, assigned branch and range first. Only the coordinator sets up a new shared workspace. Determine whether everyone accesses one live folder or separate cloud-synced copies. If the path is unavailable, stop before creating a local duplicate. With limited access, use an approved extract. Follow TEAM.md.
- **First branch.** For a new personal project, use `python kit.py branch north` or another unused key. As coordinator, record the assignee and scope in assignments.csv. The researcher runs `take` before writing. If someone else is already working on that branch, stop writing. You may handle different roles sequentially in one session. For parallel work, keep branches and assignments separate and use one downloader. A self-check does not count as an independent reading.

## Choose a first source together

**The user has material.** Help them add one file through 10_Inbox or identify a permitted path. Preserve the original and record its name, owner, date, author, provenance and restrictions. Compare the working copy's SHA-256 with the original. For a photograph, inspect both sides. For a letter, check the envelope, date and signature. For a register entry, check headings, adjacent columns and role labels. Note any missing side or page. For GEDCOM files, check IDs, people, families and references to original sources. Leave the tree unchanged. With a large folder, first inventory the permitted filenames and select the most useful document. Distinguish a catalogue description or OCR output from a reading of the document itself.

**The user has only a story.** With permission, record the exact words separately from your summary. Ask who witnessed the event and who heard about it from someone else. If there is no accessible file, create an agreed, dated note in 08_Interviews with the author's name. Label it as an account from memory and keep it distinct from official records. Suggest one open-ended question for a relative without suggesting an answer. Do not contact them yourself.

**There are no documents.** Work backwards from the closest known person or event. An approximate date, place or relationship can guide the next question. If there are no leads, start with who might remember or who kept family photographs. Never invent a person or archival reference to fill a table.

**Outside sources are needed.** Check local copies, the queue and previous reviews first. Establish the current and historical place names, jurisdiction, parish or registration office for the year in question. Choose a promising search route and one alternative.

- **Births, marriages and deaths.** Check civil registers for the relevant office or parish registers for the appropriate denomination. For Ukraine, start with the official archives.gov.ua portal and the relevant archive's finding aids. Then check FamilySearch catalogues and public scans on Wikimedia Commons. For other countries, locate the relevant archive and its official catalogue.
- **Households and migration.** Depending on the period, check finding aids for censuses, family lists, confession registers and household books. For biography, try local newspapers, staff lists, school archives and personnel files. In military research, distinguish service, disappearance, death and burial.
- **Public searches.** When allowed, search the actual catalogue by place, year, record type and spelling variants. Keep private information out of queries. Open each relevant result and check the title and coverage. Give the exact link, explain what is available and specify what to verify. Search snippets alone do not establish a record. If you lack web access, give a ready-to-use query and label it as unexecuted.
- **Requests.** Record each need in requests and queue according to WORKFLOW.md. Use `Reference pending` when the archival reference is unknown. For a public PDF, verify the description page and direct URL. Only the assigned downloader retrieves an approved volume. For restricted resources, explain how to request a copy through permitted channels. Do not bypass restrictions or order paid services.

## Check the evidence and leave a place to resume

Read the available passage using METHOD.md. Give a verbatim excerpt, a normalized reading and an exact location in the file. Explain what it supports and what remains a hypothesis. Assess the reading, identity and kinship separately. Distinguish event and registration dates. Record every participant, dependent copies, alternatives and contradictory evidence. For uncertainty, add a 👁 review item with a precise question and leave it open for a human. For a search without a match, report the pages actually examined, queries used and gaps in coverage.

In the branch journal, record the date, author, original story, question, source, steps taken, result and next step. Fill in the relevant CSV files as described in WORKFLOW.md. Hand off the packet with `submit`, check it with `verify` and use `release` after a successful handoff. As coordinator, resolve conflicts when accepting verified rows and run `audit`. If you are only a contributor, give the coordinator the packet path and SHA-256 and leave the shared registers untouched. Obtain consent for the visible fields before building a family album.

Finish with a brief, plain-language answer about the original story. Link to the source, state how confident you are, give the journal path and suggest the single most useful next step. If evidence is scarce, explain what could move the search forward. Resume from the saved position next time.

Consult CHECKS.md, LINKS.md and COVERAGE.md as needed. Trace mentions with checks.py trace before corrections. Compare alternate paths using links.py impact before prioritizing branches. Check repeat readings with coverage_log.py. Before display review visible fields, compare the HTML with checks.py album and check permissions separately. Never let a diagnostic change evidence status automatically.

Before upgrading read UPGRADE.md. Consult RELATIONSHIPS.md for typed roles and working claims, PROVENANCE.md for source and publication checks, and EXCERPTS.md before showing any image.

Offer to preview Archive and Generations using the theme switch in demo.html. Ask which theme should open first when presenting an album. Use Archive by default. For Generations run python -B -X utf8 kit.py show --theme generations instead of the default show command. Verify the final album in both themes.
