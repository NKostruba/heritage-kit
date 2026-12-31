# Upgrade from 1.5.x or 1.6.0 to 1.7.0

Use the trusted new kit in the **same language** as the original. Run from a separate folder. Keep your project outside the distribution. Stop editors, downloads, sync and other agents. Make a separate backup. Use a private, fully local disk with enough room for a second copy, and a parent directory with appropriate access restrictions. For a network workspace, coordinate a maintenance window and work on a complete offline snapshot. In the commands below, replace Family and Family2 with the full paths of the original project and a new folder alongside it. Quote paths containing spaces.

~~~sh
python -B -X utf8 upgrade.py Family Family2
python -B -X utf8 upgrade.py Family Family2 --apply
python -B -X utf8 upgrade.py Family2 --verify
python -B -X utf8 kit.py --root Family2 audit
~~~

## Which backup should I check?

| Source workspace | How to identify it | New private snapshot |
|---|---|---|
| 1.5.x | No schema marker, complete legacy kit | `09_Backups/upgrade-v1/manifest.json` |
| 1.6.0 | Schema 2, language marker, 53 bundled files | `09_Backups/upgrade-v1.6/manifest.json` |

Version 1.7.0 still uses schema 2. Run the new edition from its extracted folder and use absolute project paths if necessary. A previous upgrade-v1 folder is retained byte for byte. Where its manifest is present, the tool checks the archived originals against that record. Later edits to active journals and tables are expected. The new manifest covers those edits and the earlier archive. When both snapshots exist, --verify checks the newer snapshot.

Keep the new interface assets together with the kit. A local file at a new asset path stops the upgrade. Preserve it separately and reconcile paths in a working copy before retrying. Do not copy old scripts over the new edition. Review changes in the .bak files and port only the customizations you still need.

## Procedure

1. The first command checks the old kit layout, language, central tables, paths, handoff checksums and collisions without creating a copy. The list compares the installed kit to the new release. Differences include release changes and possible local edits. No download is needed.
2. Only --apply stages a full sibling copy. Originals stay in Family. Old bundled files, including customized scripts, templates and instructions, are preserved as inactive .bak files next to the new manifest, retaining subfolders. Other files, including custom tools in 12_Tools and existing albums, keep their original paths and bytes. Review customizations manually before reusing them. The new copy gets the current kit, .heritage-schema 2, the language marker and any missing central relationships.csv and decisions.csv headers. Existing valid sidecars are preserved. No relationship is inferred.
3. Before publishing the new directory, the tool checks the staged copy against its expected inventory and rereads the source. It refuses to overwrite a destination, including one created during copying. Use Windows, Linux or macOS with exclusive directory rename support. Stop on conflicts such as pending handoffs, .busy, lock files, partial transfers, Git metadata, hard links, symbolic links, reparse points, filename collisions or an unknown schema. Resolve them at the source with the coordinator. Never force an unlock or remove history just to pass the check.
4. Save the printed SHA-256 for the new manifest.json separately. Immediately run --verify and compare the printed digest with your record. The manifest contains private path names and before/after hashes. It is an initial snapshot, not an ongoing edit log or a signature. Later edits will change verification results. The check covers regular file contents and folder names, not permissions, ownership or timestamps. Check access rights, pending cases and album permissions before sharing. Existing albums keep the previous design. After verification and a permissions review, run `python -B -X utf8 kit.py --root Family2 show` to rebuild the local album with the new design.

**Rollback.** Keep Family unchanged until acceptance. If checks fail, continue from Family and inspect any leftover staging folder privately. If work has already resumed in Family2, preserve its later edits separately and reconcile them before switching back. The migration does not synchronize folders or defend against hostile concurrent writes. Test on disposable data with `python -B -X utf8 test_upgrade.py`.
