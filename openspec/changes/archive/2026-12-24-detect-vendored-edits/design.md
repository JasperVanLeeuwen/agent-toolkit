# Design

## Approaches

1. **Hashes follow the files as committed, with `vendor record` (chosen by the owner).** The
   hashes always describe the folder as it should be: upstream plus the recorded local changes.
   Any later unrecorded edit is caught too. Costs one small command.
2. **Hashes of upstream, checked only while `localChanges` is empty.** No new command, but once
   one change is recorded every later edit goes unnoticed.
3. **No hashes; `validate` fetches upstream and compares.** No new field, but `validate` would
   need the network or a cache, and it runs offline today.

## Decisions

- `files` maps a POSIX path relative to the entry's `path` to `sha256:<64 hex>`, the format of
  `textfiles.content_hash`. A new `textfiles.folder_hashes(folder)` computes it for a folder, so
  `vendor` and `validate` hash the same way. Every file counts, hidden ones included: a stray file
  in a vendored folder is an addition.
- `validate` reports one error per entry, listing the changed, added and removed files. When
  `localChanges` is empty it says to undo the edit with `vendor update <name> --commit <commit>`,
  or list it and run `vendor record <name>`. When `localChanges` is not empty it says to list the
  change and run `vendor record <name>`.
- A missing or malformed `files` is an error that says to run `vendor update <name> --commit
  <commit>`, which records them after checking the folder against upstream; when `localChanges`
  is not empty, where an update would refuse, it says to run `vendor record <name>`.
- `vendor record <name>` exits 0 saying there is nothing to record when the hashes match. It exits
  1 writing nothing when they differ and `localChanges` is empty or the same as at the last record
  (stored as `recordedLocalChanges`), so each record needs a new or changed listing. Otherwise it
  writes `files` and `recordedLocalChanges`, prints each changed, added and removed path, and
  exits 0. It never fetches anything. It cannot check that the listing describes the edit: the
  reviewer of the `vendor.json` diff does. `vendor update` removes `recordedLocalChanges`, since it
  empties `localChanges`.
- `vendor update` writes `files` from the upstream files whenever it writes the entry. Its
  "already current" shortcut now also needs `files` to match, so an entry without hashes gets them.
