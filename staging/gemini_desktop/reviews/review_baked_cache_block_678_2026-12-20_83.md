# Review 83 — `#678` Pre-Build Trap Audit: `core/baked.gd` `_cache_block` Poisoning During `warm()` Deferral

**Question:** Does skipping `_cache_block` writes while `_deferring == true` in `core/baked.gd:391-393` completely eliminate stamp poisoning between `warm()` and `expected()`, or are there secondary cache/test traps?  
**Method:** Static cross-file source audit of `core/baked.gd:286-410` at baseline `adb988b1a`. **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac fix in `core/baked.gd` and the cold-cache parity test; Codex owns independent verification that `warm()` + `expected()` matches `expected()` alone and detects a modified model.

---

## Verdict

**1 P0 confirmed (`_cache_block[q]` caches `"-"` model hashes during `warm()` deferral at `core/baked.gd:391-393`), 0 secondary poisoning in `_cache_cell` (`:380-389`), and 1 P1 negative-control requirement for the parity test.**

---

## Findings

### P0 — `_cache_block[q]` is populated while `_deferring == true` (`core/baked.gd:297-299, 334-337, 390-393`)
- **[READ `core/baked.gd:297-299, 334-337, 390-393`]**:
  - `warm()` sets `_deferring = true` and calls `inputs_of(city, k)` to collect unhashed model paths into `_want` via `_model_md5()`, which returns `"-"` while deferring.
  - Inside `inputs_of()`, lines `391-393` unconditionally write `_cache_block[q] = _sha([..., _block_part(cell["block"])])`, permanently caching the bogus `"-"` model hash for every scene block in the `3x3` neighborhood (`near = 1`). Subsequent `expected()` calls reuse `_cache_block[q]` even after `warm()` finishes hashing the real model files, so edited scene-block models never invalidate squares first stamped in play.
- **Verified clean:** `_cache_cell[q]` (`:380-389`) hashes only `water_of`, `_lake_banks`, `level`, `pad`, `rough`, `rough_at`, `pads`, and `pad_grid` — it never calls `_model_md5()`, so `_cache_cell` is safe to keep populated during `warm()`.
- **Required Fix (`# [NEW]`):**
  ```gdscript
  if cell != null and absi(i) <= near and absi(j) <= near:
      var bh: String
      if _cache_block.has(q):
          bh = _cache_block[q]
      else:
          bh = _sha([str(cell["block_id"]), int(cell.get("turn", 0)), _block_part(cell["block"])])
          if not _deferring:
              _cache_block[q] = bh
      cells.append(bh)
  ```

### P1 — Cold-cache parity test trap
- To ensure the `#678` test genuinely fails on today's code and passes after the fix:
  1. Clear `_md5`, `_cache_block`, `_cache_cell`, `_want`, and `_seen` before BOTH runs (if `_md5` already holds the model hash from an earlier square in the same process, `_model_md5()` returns the real hash even while `_deferring == true`, masking the bug!).
  2. Pick a square `k` whose `3x3` neighborhood contains a scene block referencing at least one real `.glb`/`.tscn` model file on disk (verify `_want` becomes non-empty during `warm()`).
  3. Assert `warm()`-then-`expected(k)` equals `expected(k)` alone, and fails when `_cache_block` is allowed to populate during `_deferring`.
