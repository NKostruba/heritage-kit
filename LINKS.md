# Finding the next link to check

These reports are private. They read the central CSV files, including rows marked `show=no`, and print to the terminal. Permission to view an album does not grant access to these reports. Check the kit language and run an audit first. For a new practice project, run `python kit.py init Demo --demo` once.

~~~sh
python kit.py --root Demo audit
python links.py --root Demo impact P1
python links.py --root Demo events P1
python links.py --self-test
~~~

## Two questions about the tree

In Demo the letter supplies confirmed links from P1 to P2 and P3. Both lists have a count of 2. There are no open links. Uncertainty about P4’s training has no bearing on parentage.

`impact` follows child-to-parent links in the `parent` field of claims.csv, skipping rejected and empty links. Use [--kind biological](RELATIONSHIPS.md) for a biological route. Missing types remain unknown. Working links remain open. Read the claim, evidence and objections before drawing conclusions. Recorded statuses do not measure evidence strength. Both hypothesis and disputed links remain open. Open rows appear even if another claim confirms the same pair.

- **Where does uncertainty begin?** First identify all IDs reachable through fully confirmed routes. The report assigns each remaining ID to a single first open pair using the shortest continuation from that boundary. Ties follow traversal order by ID. This is a way to organise checks. A second open link in the same chain may show zero.
- **What disappears from the report?** The report temporarily excludes every link for one pair and counts IDs no longer reachable through any remaining route, including hypotheses. Losses for different pairs may overlap. Do not add them up.

Imagine R → A and R → B. Both lines lead to C and onwards to D. If only A → C is disputed, the route through B preserves C and D. Both numbers for A → C are zero. If both links to C are disputed, the first gets C and D for review, but removing either single link leaves both people reachable. A shared ancestor counts once. Revising a status requires a separate decision.

## From a witness to the next document

In Demo, `events P1` returns E1 and E3. In the first event P1 is a daughter alongside P2 and P3. In the second she is the writer. Both mentions come from one letter. Check the other IDs at each event, repeat the command for one of them and compare the source locations. For one ID, appearing as godparent in one record and marriage witness in another gives two events. An index entry for the first record with the same `event` preserves another mention without increasing the event count.

The report uses exact `person` and `event` keys from mentions.csv. Give each event a stable key with a source or branch prefix and reuse that key for copies. Namesakes with different IDs remain separate. Participation in the same event does not establish kinship. Unsubmitted branch files are outside the report.

## Exercise · Whose parents are named?

All data are fictional. We are looking for the parents of T, who died long ago. A gap in a register leads us to check a possible brother and sister, both deceased. Keep a matrix in the private journal. Record a precise source location for each completed cell.

| Candidate and link to T | Birth or baptism | Marriage | Death, obituary or estate |
|---|---|---|---|
| U, called a brother in T’s letter, authorship to check | Pages for the relevant year missing | Entry 8 names parents K. and L. Mother’s birth surname omitted | Three reprints of one niece’s account, parents K. and L. |
| V, neighbour with the same surname | Entry 4 names parents K. and L. Mother’s birth surname R. | Index pages 2–6 yielded no match, full entries unread | Estate file search pending |

For each cell separately record birthplace, exact names, informant, origin group and search coverage. What is the difference between a missing page, a checked index and a search still to be done?

**Decision.** Three reprints have one origin. For V, matching both parents’ initials still fails to establish a link to T. For U, check what the writer meant by brother and whether both parents were shared. Seek the original letter and a list of heirs naming relationships. Keep a separate claim for each relationship. Do not add the surname R. to the biography of T’s mother without evidence.

[Method](METHOD.md) · [Search routes](SEARCH.md) · [Table fields](WORKFLOW.md)
