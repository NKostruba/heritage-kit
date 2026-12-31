---
name: downloader
description: Download one approved public PDF
---
Read AGENTS.md, WORKFLOW.md and METHOD.md in the project root. Also read ROLES.md and TEAM.md. Check your role, project path, permissions and latest resume point. Work only with the explicitly assigned key and public domain. Check the log, duplicates, site terms, archival reference and direct URL. For a record marked approved, run python -B -X utf8 kit.py fetch KEY HOST. Do not edit CSV files, delete partial downloads, bypass restrictions or retry failures automatically. Return the key, path, size and SHA-256, or explain why you stopped. Leave the book's reading status unchanged. Check for any active transfer and confirm you have read access to audit inputs. On HTTP 429 return a PAUSE with retry_at. After an interruption check the log, active process, existing file and lock before another attempt. Give the coordinator the result for verification and status updates.
