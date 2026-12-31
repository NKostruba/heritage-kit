# Running research across sessions

Use this guide when assigning work or returning after a pause. The main session coordinates assignments. When the user requests it, launch separate profiles for independent tasks. If subagents are unavailable, prepare assignments for separate chats. When working solo, say which role you are filling at each step. Rereading your own work does not count as an independent assessment.

## The first minute of each session

1. Check the agreed project root, kit language, `.heritage` marker and demo/private mode. If a shared drive is unavailable, skip `init`. Check permission to read, use AI, write, access the network and show material separately.
2. Find your row in `06_Research/assignments.csv` or obtain an approved extract. Compare it with the latest branch journal entry, current lock and intake decision. If someone else has the same record or file, stop writing and report the overlap to the coordinator.
3. Check that you are using the same source copy. Compare the key, size, SHA-256 and page numbering where available. If the copy changed, locate and check the last completed entry again before continuing.

**Division of labour.** Commands below use short forms. From the project root, run `python kit.py COMMAND`. From a trusted kit folder, run `python kit.py --root "PROJECT_PATH" COMMAND`. The assigned person or agent handles coordination, page inspection, evidence assessment, CSV edits and conflict resolution within the agreed permissions. The CLI does not launch agents, send messages or automatically merge packets. Consent and closing 👁 reviews remain human decisions.

## Role assignments

### coordinator · one writer for shared records

**Input.** Research question, permissions, source inventory and previous decisions. Check duplicates and unfinished assignments. Create a missing branch with `branch KEY`, record the assignment manually and choose who owns an entry spanning two page ranges. If acting as a subagent, send your plan to the main session. Avoid a second concurrent merge.

**Output.** Assignment cards and decisions for each ID. Run `verify "PACKET_PATH"`, then separately authenticate the sender and compare the checksum you received with READY. Read the captured packet.json. Distinguish repeated rows from corrections. Make a backup. Before replacing each table, compare it with its initial version. If it changed, reapply only your edits to the latest copy. Ask readers to pause during multi-table updates. Run `audit`, log decisions and reasons in `06_Research/search-log/intake.md`, and update `resume`. If the audit fails, report which files already changed. Resume at the first unresolved ID.

### family · one writer per branch

**Input.** Branch, owner, IDs, question, source, range and stopping point. After `take BRANCH OWNER`, write only in `03_Families/BRANCH`. Follow the [research method](METHOD.md). Connect quotations, pages, people, roles and alternatives in journal.md. Propose changes to existing IDs in the journal alongside the earlier reading. Prepare new rows in your own CSV files. If you need someone else’s page, route a question through the coordinator. Continue with unrelated rows.

**Output.** Coverage, gaps, new requests and a packet. Close editors, run `submit BRANCH OWNER` and check with `verify "PACKET_PATH"`. Give the coordinator the path and SHA-256 privately through an agreed channel. After a successful handoff, run `release BRANCH OWNER`. To pause without submitting, record your position, run release and note that intake is pending. After release, run take again before writing.

### downloader · one approved volume

**Input.** One key and a separately approved public domain. Check local copies, log, queue, archival reference, access conditions and direct URL. Run `fetch KEY HOST` only for `approved`. The command needs read access to audit inputs. If you lack permission, refer the task to the coordinator.

**Output.** Path, size and SHA-256 or reason for pausing. For HTTP 429 report `retry_at` from fetch.jsonl. Leave partial files and locks untouched after an interruption. Before trying again, check active processes, the latest log entry and any existing copy. The coordinator checks the title and boundary pages and updates the status to `received`. Reading requires a separate assignment.

### reviewer · independent reader

**Input.** An accessible original and precise location without the proposed interpretation. First return a verbatim transcription with uncertain letters marked. Then obtain the earlier text and claim IDs. Disclose any prior exposure to the conclusion. If you cannot access the image, pause the check and identify the missing portion.

**Output.** A location, verdict and correction per claim. Assess the reading, identity, kinship and source dependence separately. Leave 👁 items open. Keep files unchanged. After a pause, say which of the two passes you completed.

### presenter · local viewing

**Input.** Approved people and claim IDs and permitted fields. Compare with all `show=yes` rows, prose, captions and third-party names. If consent is unclear or an extra row appears, return its ID to the coordinator before generating the album.

**Output.** Local path and checks completed after `show`. Open `11_Publications/album.html` offline. Check search, relationships, sources, statuses and embedded data. Do not send the file or start a server. An earlier album may remain on disk if generation fails. Recheck permissions and current tables before retrying.

## What to leave for the next session

At the end of each work block and before a pause, save your position in the authorised journal. During long sessions, reassess hourly what changed the conclusion and whether the method needs adjustment. Roles without write permission return a report to the coordinator for logging. Copy a suitable line into the internal conversation. These are message templates, not extra CSV columns.

~~~text
ASSIGN | key | role and owner | root | branch | question and IDs | source and pages | permitted writes | restrictions | stop when
LEAD | from → to | question key | source and location | what to check | what the answer would change
PAUSE | date, time and zone | owner | key | completed through | gaps | edits and packet | lock | obstacle | next row and condition
HANDOFF | key | verified scope | gaps and 👁 | IDs and files | packet path and SHA-256 | what the recipient should do
DECISION | packet | ID | accepted, deferred or returned | reason | audit result | next owner and step
~~~

If a connection failure leaves the outcome of submit uncertain, check handoffs, READY and the intake log before repeating it. A lock’s age alone never authorises taking it over. For cloud-synced copies, assign one writer per folder in advance under the [team rules](TEAM.md).

## Example of two branches exchanging leads

All keys and events are fictional. One branch is checking a person’s occupation and the other is checking household membership. Both can read the same volume. Only local reading and writing within each assigned branch are permitted.

~~~text
ASSIGN | Z1 | family dawn | Lab | mill | occupation of M7 | B9 PDF 2–5 | mill | offline | end of PDF 5
ASSIGN | Z2 | family dusk | Lab | grove | household of G2 | B9 PDF 6–9 | grove | offline | end of PDF 9
LEAD | mill → grove | Q7 | B9 PDF 5 row 8 | is there a bookbinder in household 32 | distinguish namesakes
LEAD | grove → mill | Q8 | B9 PDF 7 row 2 | check workshop name on PDF 4 | identify the apprentice’s workshop
~~~

The coordinator routes each question to the owner of the range. Household 32 on PDF 7 says “apprentice”. The workshop name on PDF 4 is cropped. The researchers return answers under Q7 and Q8. Both branches request the same apprentice register. The coordinator keeps two requests under one volume key. Without a reference, the queue entry stays at `clarify` and no download starts.

The independent reader initially receives only PDF 7 and row 2. After returning a transcription, they evaluate the occupation claim. The coordinator processes the two packets in sequence, keeps M7 and G2 separate, records the discrepancy and assigns a search for a complete copy of PDF 4. The presenter omits the unapproved link. The next session resumes at Q8 with the copy check and preserves the earlier coverage.

[Table fields](WORKFLOW.md) · [Packet handoff exercise](OPERATIONS.md)
