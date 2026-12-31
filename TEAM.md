# Working together in a shared folder

One person can run the entire project. With two or more people, agree on who will manage shared tables and backups. Everyone can use their own Codex or Claude Code session. Access to a drive does not imply consent to process its contents with cloud AI.

## Coordinator setup

1. Create a private group folder on a NAS or file server with individual user accounts. Disable guest access and public links. Connect over the local network or an approved secure channel. These examples assume drive R is already mapped. On macOS or Linux, replace `R:/Family` with the path to the mounted folder.
2. Run the following commands once from a trusted local copy of the kit. Each participant then runs a local copy of the same version and language of `kit.py`, placing `--root` before the command. Do not execute code from a shared drive if other people can edit it. Open the local folder containing the agent profiles and grant access to the necessary shared subfolders. Alternatively, open the project itself with its rules and scripts protected against changes.
3. Check permissions with test accounts and fictional data. If your session lacks access, stop. Keep the agent’s security controls enabled.

~~~powershell
python kit.py init R:/Family
python kit.py --root R:/Family branch north
python kit.py --root R:/Family branch south
~~~

| Role | Access |
|---|---|
| Coordinator | Manage registers, assignments, decisions, accepted packets and rules |
| Participant A, ira | Write to `03_Families/north` and a personal subfolder of `10_Inbox` |
| Participant B, max | Write to `03_Families/south` and a personal subfolder of `10_Inbox` |
| One downloader | Write to `05_Documents/archive-books` and create the log and lock in `07_Archives`. Protect CSV files against changes. Running `fetch` requires read access to audit inputs. With restricted access, have the coordinator run it. |
| Independent reader | Read only the assigned sources |
| Presenter | Write to `11_Publications` and read audit inputs if authorized |
| Guests | View only a separately reviewed album, with no access to the project root |

Set these permissions in the operating system. Agent profiles and names such as ira and max are conventions. They cannot enforce access limits. Give anyone without access to the central tables a minimal anonymized extract in a separate project. The coordinator transfers a copy of the original and returns its relative path. Show the agent only the permitted materials.

## Two people working at once

The coordinator records the branch, owner, source key, range, status and resumption point in `06_Research/assignments.csv`. For example, assign north / ira / K7 / PDF pages 1–8 and south / max / K7 / PDF pages 9–16. Give concurrent work on the same family separate branch keys. Both assignments refer to a single source.

~~~powershell
# Participant A
python kit.py --root R:/Family take north ira
# Participant B on their own computer
python kit.py --root R:/Family take south max
~~~

A successful `take` creates `.busy/owner.txt` inside the branch and records the name and UTC time. On a live share that supports atomic directory creation, a second `take` for that branch fails. This advisory lock cannot prevent someone from editing a file in Excel. Close spreadsheets before submitting.

~~~powershell
# After finishing work in your folder
python kit.py --root R:/Family submit north ira
# Once the packet is ready and checked
python kit.py --root R:/Family release north ira
~~~

The second participant substitutes `south max`. Send the printed packet path and checksum to the coordinator over an agreed private channel. The `submit` command snapshots `journal.md` and six CSV files in `handoffs/<random key>/packet.json`. Scans and photos stay behind. The `READY` file contains the SHA-256 checksum. Confirm that the packet is ready before releasing the branch. To pause without submitting, record where to resume and run `release` alone.

## Accepting a packet

- Run `python kit.py --root R:/Family verify "PATH_TO_PACKET_FOLDER"`. Compare `READY` with the checksum you received. The hash checks integrity. Verify the sender separately. Copy the accepted packet to the coordinator’s protected archive.
- Work from `packet.json` because the working files may already have changed. In `06_Research/search-log/intake.md`, record the packet key, time, author and the decision and reason for each ID. Another `submit` includes old rows too. Skip identical IDs with identical content. Refer discrepancies back to the author. Never import a whole packet automatically.
- Have only one coordinator write at a time. Make a backup, transfer approved rows using the [workflow](WORKFLOW.md) and compare each current table’s checksum with its initial value before replacing it. On conflict, reread the file and reapply only your changes. Ask readers to pause while replacing several CSVs. The changes do not form a single transaction. Run `python kit.py --root R:/Family audit` and confirm accepted IDs with the author.
- Keep backups on separate media with restricted access. Test restoring to another folder. Use `09_Backups` on the same drive for a short change history.

## Recovering from interruptions

If the network drops, stop writing and save a separate local draft. When the connection returns, check the latest `READY`, the intake log and `.busy`. If you are unsure whether `submit` succeeded, inspect existing packets first. Reject incomplete packets without `READY`. Locks do not expire. Contact the owner, confirm that work has stopped and record the handoff before releasing the branch. If `owner.txt` is damaged, the coordinator archives the entire `.busy` directory after checking it.

**OneDrive, Dropbox and other synced copies.** Two computers may both succeed in creating `.busy`. Assign separate branches in advance with one author per folder. Hand off a finished packet after synchronization completes. Use one primary computer for intake, downloads and album generation. Get separate consent before syncing any private data to the cloud.

Review [relationship types and working hypotheses](RELATIONSHIPS.md), [source hashes and dependencies](PROVENANCE.md) and [approved image excerpts](EXCERPTS.md). For an existing 1.5 workspace, use the [upgrade rehearsal and rollback guide](UPGRADE.md) before switching tools.
