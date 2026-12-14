# mod_docs | Which ambience keys need documentation?

## Sweep evidence · 48416465

Expected `^MOD_DOCS: PASS` (sweep pattern). First failure or timeout below. Recorded duration 2 s.

```text
  FAIL D1 every key read is in a table (11 read, 11 rows): missing ['falloff_m', 'offsets']
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/mod_docs.py
```

Last earlier green sweep 4329f534, first red 48416465.

82a7bdb8 added the crest emitters and range handling.

## Diagnosis

Shown. core/place_sound.gd:80–81 reads both. The fallback at 131 uses a single centered emitter. Line 189 starts distance handling. Add both rows to the key table parsed by tools/mod_docs.py:102–106.

## Builder proposal

```diff
--- a/mods/base/ambience/README.md
+++ b/mods/base/ambience/README.md
@@
 |---|---|---|---|
+| `offsets` | metres | {} | Block ID to [east, south] pairs from square centre. One centered source by default. |
+| `falloff_m` | metres | 0 | Distance beyond full level for another 6 dB reduction. Zero disables extra attenuation. |
```

Proposed hunk only. No edited build or negative control was run.

## Proved

Tested at `46ff0ca0` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Confirmed.** Documenting the two keys restores the table check. Removing the rows reproduces both missing names.

**candidate · PASS · 0.11 s**

```text
$ python3 tools/mod_docs.py
MOD_DOCS: PASS
```

**original · FAIL · 0.1 s**

```text
$ python3 tools/mod_docs.py
  FAIL D1 every key read is in a table (11 read, 11 rows): missing ['falloff_m', 'offsets']
MOD_DOCS: FAIL (1)
```

Trial diff

```diff
--- a/mods/base/ambience/README.md
+++ b/mods/base/ambience/README.md
@@ -13,2 +13,4 @@
 |---|---|---|---|
+| `offsets` | metres | {} | Block ID to [east, south] pairs from square centre. One centered source by default. |
+| `falloff_m` | metres | 0 | Distance beyond full level for another 6 dB reduction. Zero disables extra attenuation. |
 | `title` | text | the file's name | what logs and checks call it |
```

Next — red_sounds.md.
