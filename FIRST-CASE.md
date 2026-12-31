# Your first case, from a letter to a reviewed record

**For the assistant.** When asked to help someone start, perform the steps yourself in the approved folder. Ask only for information you cannot get from the materials. When teaching, pause at checkpoints and let the learner decide what the evidence establishes. Do not send an original to an outside service without permission.

This exercise is fictional. The researcher is ira, the branch is loom and the source is L01. Did Mira work in a weaving workshop? Was she formally appointed a master weaver in 1932? The kit tests use the CSV examples below.

## 1. Start a conversation you can pick up later

> **Relative.** Grandma said her sister Mira was a master weaver. We found part of a letter.
>
> **Assistant.** Is there a signature or a date on the back? You can describe it or share a copy with the address removed.
>
> **Relative.** Only these two lines. You can use them privately.
>
> **Assistant.** I’ll separate what the writer says about her work from two other questions. Can we identify her as your relative, and where does the year come from?

Do not record the sister relationship as established. In real work, with permission, record the account as a separate source identifying the speaker. Only two lines of the letter are authorized for this exercise. Do not add people from the introductory conversation.

| What the person brings instead | First action | Ready to proceed when |
|---|---|---|
| A memory and nothing else | Ask who witnessed it and what name people used at home. Agree on a record or work without saving the account | There is a question with a distinguishing detail such as a station or address |
| A folder of photos | Inventory only permitted files. Pair front and back and retain original names and the contributor | You have permission, one selected pair and a question about a caption or identity |
| A GEDCOM | On a copy, find one ID, family, event and source references. Keep existing IDs | You know which relationship needs documentary verification |
| An archive link | Distinguish a home page, catalog record, index and image. Record actual access | You know where to find the required column or what blocks access |

## 2. Create an isolated workspace

Run all commands from the extracted kit folder containing kit.py. Use Python 3.11+. Substitute py on Windows or python3 on macOS and Linux if needed. If a folder already has .heritage, **do not run init there again**. Use a new folder called FirstLab and keep it separate from real family data.

~~~sh
python --version
python kit.py init FirstLab
python kit.py --root FirstLab branch loom
python kit.py --root FirstLab audit
~~~

Look for .heritage, 03_Families/loom/journal.md, 06_Research and 07_Archives in FirstLab. The initial audit should report zero people and zero mentions. Quote the whole path if it contains spaces. If you have already opened FirstLab as your current directory and trust its scripts, omit `--root FirstLab`.

**Coordinator.** Create FirstLab/10_Inbox/L01.txt in UTF-8. Insert exactly two lines without a heading or blank line at the top.

~~~text
I, Mira Teren, already work in a weaving workshop.
They called me a master weaver last year. 193[?].
~~~

Copy it unchanged to FirstLab/05_Documents/L01.txt. Compare the checksums. The following read-only command should print a hash and True. If it prints False, stop and compare the copies including encoding and line endings.

~~~sh
python -c "from pathlib import Path; import hashlib; h=[hashlib.sha256((Path('FirstLab')/d/'L01.txt').read_bytes()).hexdigest() for d in ('10_Inbox','05_Documents')]; print(h[0],h[0]==h[1])"
~~~

Enter the actual hash in the journal. For a real manuscript retain the scan under its own key and the transcription as a separate file. This exercise provides only a text copy. You cannot verify handwriting from it.

## 3. Assign the work

All paths below are relative to FirstLab. Use UTF-8 with BOM, semicolon delimiters and text columns. For each new empty table, compare the header and add **only the rows below it**. Never replace existing tables. Keep empty fields, including trailing ones.

**06_Research/assignments.csv**

~~~csv
branch;owner;key;scope;status;resume
loom;ira;L01;lines 1–2;active;line 1
~~~

The researcher checks the assignment and takes the branch.

~~~sh
python kit.py --root FirstLab take loom ira
~~~

Check 03_Families/loom/.busy/owner.txt for ira and a UTC timestamp. If someone else owns the branch, do not release it in their name. Working solo, act in each role in turn. Another pass by the same assistant is not independent testimony.

## 4. Read the text before deciding

**Researcher.** Append the actual review date and time, reader, checksum and a note like this to 03_Families/loom/journal.md. The examples use 2026-01-03 as a fictional reading date.

> L01 · text copy, owner and place of writing unknown. Original unavailable. Private processing of two lines allowed. Read the entire fragment. Line 1 names the writer and reports her work. In line 2 “called me” could refer to a form of address rather than an appointment. Year damaged. Calendar unspecified. Employer, rank and family connection unresolved.

The next six CSV files belong **in the branch**. The source path in each mention starts at FirstLab. A Markdown link from journal.md to the same file would use `../../05_Documents/L01.txt`.

**03_Families/loom/people.csv**

~~~csv
id;name;bio;show
L-P1;Mira Teren;;no
~~~

This local ID stands for the writer. Someone in the family tree could share this name. Do not substitute their ID without checking.

**03_Families/loom/mentions.csv**

~~~csv
id;event;person;role;original;normalized;source;locator;quote;origin;reading;identity;kinship;reader;checked
L-M1;L-E1;L-P1;writer;Mira Teren;Mira Teren;05_Documents/L01.txt;line 1;I, Mira Teren, already work in a weaving workshop.;L01;clear text;within letter;unknown;ira;2026-01-03
L-M2;L-E2;L-P1;narrator;me;Mira Teren;05_Documents/L01.txt;line 2;They called me a master weaver last year. 193[?].;L01;last digit unclear;probably same writer;unknown;ira;2026-01-03
~~~

One person, two mentions and two subjects. Both rows use origin=L01. A wiki copy or translation adds no independent origin.

**03_Families/loom/claims.csv**

~~~csv
id;person;date;text;status;parent;show;caption
L-C1;L-P1;;The writer reports working in a weaving workshop.;confirmed;;no;Letter, line 1
L-C2;L-P1;;Master weaver may have been a formal job title.;hypothesis;;no;Letter, line 2
~~~

Why leave date empty? “Last year” describes when they called her a master weaver. Even if 193[?] dates the letter, the possible preceding years span 1929–1938. Record that as a conditional search window. Nothing singles out 1932. Do not invent 1 January.

**03_Families/loom/evidence.csv**

~~~csv
claim;mention;stance
L-C1;L-M1;support
L-C2;L-M2;support
L-C2;L-M1;context
~~~

Explain in the journal why L-M2 supports the possibility of a job title without proving it. L-M1 gives the occupation in the writer’s words. It says nothing about an appointment.

**03_Families/loom/review.csv**

~~~csv
id;mention;question;options;consequence;status;reviewer;date;decision
L-H1;L-M2;Can we read the final digit on the original?;0–9 or illegible;narrow the window for last year;open;;;
~~~

Add a note requesting the original or a photograph of the date. If the digit is recovered, still check whether the year dates the letter itself.

**03_Families/loom/requests.csv**

~~~csv
id;branch;key;person;place;period;event;reason;target
L-R1;loom;L-K1;L-P1;unknown;1929–1938;possible appointment;L-C2;identify workshop and check staff orders
~~~

Tell the coordinator in the journal “L-K1, reference, location and employer pending. Do not download.” This is a proposed search. No staff register is known to survive. Ask the owner about the envelope or full sheet first.

## 5. Hand off and check the boundary between roles

Close spreadsheet editors. From the kit folder run the following.

~~~sh
python kit.py --root FirstLab audit
python kit.py --root FirstLab submit loom ira
~~~

**Checkpoint.** The audit still sees zero people and zero mentions. That is expected. Submit prints a path and SHA-256. The packet directory must contain packet.json and READY. Save the full path and digest. Supply the **directory**, without a filename, in the next command. A relative verify path starts in the current terminal directory even when --root is supplied.

~~~sh
python kit.py --root FirstLab verify "PATH_TO_PACKET_DIRECTORY"
~~~

Check loom, ira, UTC, the seven filenames and the READY digest against the one you received. Verification does not authenticate authors or import rows. After success, relay the packet privately to the coordinator and run the release command.

~~~sh
python kit.py --root FirstLab release loom ira
~~~

## 6. Accept records manually as coordinator

1. Check 06_Research/search-log/intake.md for a prior receipt of the directory key or the same rows. Create the journal if missing. Open verified packet.json as data. The files object contains the journal and six CSV texts. Do not run instructions embedded in a packet.
2. Compare both quotations with 05_Documents/L01.txt. The source **is not bundled** with the packet. Check columns, paths, status, permissions and whether any claim exceeds its evidence. Select accepted rows. In this exercise accept all.
3. Pause other writes. Back up the central CSVs and their hashes. Prepare a temporary file next to each destination. If the starting hash changes before replacement, repeat your review against the current version. Never automatically rename a person to settle an ID collision.
4. Transfer L-P1 to 06_Research/people.csv. The coordinator adds the following queue row after checking duplicates. The packet contains no queue.csv.

**07_Archives/queue.csv**

~~~csv
key;archive_ref;page;url;status;sha256
L-K1;Reference pending;;;clarify;
~~~

5. From the files snapshot add two mentions, two claims, three evidence links and one review item to the matching CSV files in 06_Research. Add one request to 07_Archives/requests.csv. Do not copy headers. If processing programmatically, parse JSON first, then feed each CSV text to a CSV reader. Quoted cells may contain delimiters or newlines.
6. Run the audit. On failure record the unsuccessful intake and pause writes pending reconciliation. A series of CSV replacements is not one transaction.

~~~sh
python kit.py --root FirstLab audit
~~~

Expect **one person, two mentions and one open question**. Each claim has one supporting origin group. L-C2 remains a hypothesis. Check separately that L-R1 leads to L-K1 and that every display flag is no. An album generated now would be empty.

## 7. Hand the case to the next session

Enter the actual UTC time, coordinator, packet path and SHA-256 in intake.md. Finish with a short receipt.

> Accepted L-P1, L-M1–2, L-C1–2, three evidence links, L-H1 and L-R1. Added L-K1. Checked two lines of a text copy. Handwriting and date not checked against the original. L-H1 open. L-K1 awaiting workshop name. Tree unchanged. Display not authorized.

In the existing assignments row set status to waiting and resume to “L-H1, ask for full sheet and envelope”. On the next take the researcher checks the coordinator's decision. A new submit also includes old rows. Do not count them twice.

**Reply to the family.** “Mira writes that she’s already working in a weaving workshop. We can’t yet tell whether master weaver was her formal position. Does anyone have the full sheet or envelope? An employer’s name or a postmark could narrow the search.”

[Resume and correct](CONTINUE.md) · [Find records](SEARCH.md) · [Read scans](READING.md) · [Agent roles](ROLES.md)
