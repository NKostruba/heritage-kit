# Resume a case, process new evidence and correct a decision

Use this when returning to your own folder or taking over from someone else. The second section continues [the letter exercise](FIRST-CASE.md). All new findings here are hypothetical. Keep them out of real family records.

## 1. Recover the current state from files

> Resume the loom branch. Before changing anything, identify the workspace, last accepted decision, pending handoffs and the document that could change the conclusion. Do not start over.

1. Check the root, .heritage marker and language of the tables. The demo marker identifies training data. A manually created FirstLab also has a private marker, so the marker alone cannot establish provenance. Do not search neighboring private folders automatically.
2. Check 06_Research/assignments.csv and 03_Families/loom/.busy/owner.txt if present. Stay read-only if someone else has the assignment. Check that everyone is on the same live share and not separate synchronized copies.
3. Read the end of the branch journal.md and relevant entries in 06_Research/search-log/intake.md. Identify the last accepted packet by key and SHA-256. Random directory names under handoffs are not chronological. The utc field in packet.json dates the snapshot, not the coordinator’s decision.
4. Check pending packets with READY using verify as described in [team handoffs](TEAM.md). Never import an incomplete packet without READY. Skip accepted rows. For an updated proposal compare the previous accepted row, current central row and proposed change.
5. Trace the open claim to its file. For L-C2 find both evidence rows, look up L-M2 and L-M1 in mentions, and compare lines 2 and 1 of L01.txt. Then check L-H1, L-R1 and L-K1. Compare file hashes against the journal rather than relying on modification dates.
6. Run `python kit.py --root FirstLab audit` from the kit folder if authorized to read all tables. With restricted access, ask the coordinator for the result covering your branch. Identify your next action and stopping condition before writing.

**Expected report.** “L01 lines 1–2 accepted. L-C2 remains a hypothesis. We need an image of the date for L-H1 or an employer name for L-K1. Reading the same text copy again cannot recover the digit.”

## 2. Accept new material while preserving the previous reading

Suppose the owner supplies a permitted enlargement of the same letter and says “I read 1934. I can see the corner and crossbar of the four.” This is a fictional reviewer. No such image is supplied. This is a decision exercise. **Do not close L-H1 in FirstLab based on this paragraph.**

| Step | What to record in a real investigation | What to retain |
|---|---|---|
| Intake | New file, hash, contributor, date received, source of enlargement, terms of use | Original L01 text copy and its hash |
| Independent review | Ask for a reading before revealing previous suggestions. Record reader, date, location in image, handwriting features and alternatives | The “193[?]” quotation in L-M2 |
| Revised reading | A new mention ID, exact path and locator. For the same passage in the same letter keep origin=L01 and event L-E2 | Count of independent sources |
| Human decision | With a real human response, record history in the journal and enter reviewer, date and decision in review. Close only the specific question the human resolved | Status of the job title and identification with a relative |
| Revised search | If 1934 is established as the writing date, “last year” points to 1933. Propose a narrower period for L-R1 under the existing book key. Keep the prior interval in the journal | Do not say “appointed in 1933” |

**Counterexample.** The date 1934 belongs to a later annotation on the envelope. Close the digit question only following human review. Open a separate question about its relationship to the letter. Restore the broader conditional window and record why.

## 3. Handle contradictory evidence

Suppose a staff order lists a different job. First compare the employer, period and person. Could the two roles coexist? An order from a different year or an excerpt without the full name may provide only context.

- **Separate claims.** “People called her that” and “she was formally appointed” need distinct keys. Preserve the writer’s words. Add a claim about a formal appointment only if supported.
- **Direct contradiction.** Link a new mention to the same claim using oppose and explain why in the journal. Suspend display during review. A confirmed claim with direct opposition stops audit. Preserve the evidence, reassess the decision and consider disputed status. Never delete an objection to pass a test.
- **Namesake.** Assign a separate local ID, note the distinguishing detail and separate mentions by actual role. For a mistaken merge, record both old and new IDs in the journal and review both families.
- **Dependent texts.** Follow the mention through evidence to all dependent claims, rows with person or parent, review, requests, profiles, notes, wiki, captions and album fields. Confirm exact keys in text search results. For example L-C1 also matches L-C10.

## 4. Troubleshoot by symptom

| Symptom | First check | Safe response |
|---|---|---|
| Folder exists during init | Is there a project marker? | Use the correct existing root or choose a fresh name |
| Only the researcher sees the work | Was intake recorded? Is this the central CSV? | Hand off the packet and wait for acceptance. Do not duplicate rows |
| Checksum changes | Is this the copy named in the locator? | Pause intake, retain both versions and request a new packet if needed |
| Wrong column count | Delimiter, quotes, trailing empty fields and line breaks inside quotations | Use a CSV reader with delimiter=';'. Preserve source wording |
| Missing source | Is the path relative to the project root? Is the drive mounted? | Restore access to the verified copy. Never create an empty stand-in |
| Duplicate key or parent cycle | Which person points to which parent? What are the two underlying mentions? | Check child → one parent direction, generation shifts and namesakes |
| Partial update after interruption | Compare starting hashes, backup, snapshot and journal | Coordinator reconciles in a separate copy and runs audit before applying changes. Preserve concurrent edits |

## 5. Display and closeout

Only expose approved records. If L-C1 is authorized but other details are restricted, review L-P1 name and bio plus L-C1 text, date and caption. Set both rows to yes only with approval for all visible fields. Keep L-C2 at no. No consent is given in this exercise, so leave all records hidden.

After changes run audit and show. Inspect the new 11_Publications/album.html offline. Search the HTML text for an excluded name or distinctive private phrase. Check captions, parent links and search. A failed show may leave an older file available. Do not present it as updated. Copies already shared must be addressed separately.

**Pause note.** Time and actor, packet key, accepted and rejected rows, last locator read, exact gap, old and new status, pending human decisions, next owner, first column to inspect and what would change the conclusion. Confirm the branch is released and report one clear finding to the family.
