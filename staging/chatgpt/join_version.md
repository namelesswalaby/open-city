# Joining | How can both players see differing builds?

A mod warning already exists. At 4f398c0a core/mod_loader.gd:240–285 hashes sorted relative paths and content, skips uid/import sidecars and sends the list reliably. core/main.gd:6040 displays missing, extra and changed mods to the guest. There is no equivalent core comparison in the join path. Expected both sides to identify a difference even at identical displayed versions. No failure line or last-green range for this missing feature.

```sh
git grep -nE 'auth_callback|send_auth|complete_auth' -- core/net.gd core/main.gd | wc -l
# 0
```

0.086 s. This checks for an admission handshake. Source inspection of Net.host/join (49–76), _on_joined and _on_peer_connected (2018–2031) confirms that entry proceeds on connection.

## Smallest compatible change · design

Assume advisory comparison. Rejecting guests with different mods would break the intentional mixed-mod session in tools/broken_mods.py:224. Reuse loaded mod hashes in load order and hash core once per session. Compare full values. Warn only the affected peers, leaving the detailed MODCHECK intact. Send from the host before greeting and reply directly to the host. This does not block replication.

```diff
--- a/core/net.gd
+++ b/core/net.gd
@@
+signal build_warning(message: String)
+var build_pair := PackedStringArray()
+
+func build_ids() -> PackedStringArray:
+    if build_pair.is_empty():
+        var entries := PackedStringArray()
+        for m in Mods.mods:
+            entries.append(JSON.stringify([m["id"], m["hash"]]))
+        build_pair = PackedStringArray([Mods._fingerprint("res://core"), JSON.stringify(entries).sha256_text()])
+    return build_pair
+
+@rpc("authority", "call_remote", "reliable")
+func offer_build(core_id: String, mods_id: String) -> void:
+    var ids := build_ids()
+    answer_build.rpc_id(1, ids[0], ids[1])
+    _compare_build("Host", core_id, mods_id)
+
+@rpc("any_peer", "call_remote", "reliable")
+func answer_build(core_id: String, mods_id: String) -> void:
+    var peer := multiplayer.get_remote_sender_id()
+    if multiplayer.is_server() and peer > 1:
+        _compare_build("Guest %d" % peer, core_id, mods_id)
+
+func _compare_build(who: String, c: String, m: String) -> void:
+    var ids := build_ids()
+    var differences := PackedStringArray()
+    if c != ids[0]:
+        differences.append("core")
+    if m != ids[1]:
+        differences.append("mods")
+    if not differences.is_empty():
+        build_warning.emit("%s differs in %s. Use the same game copy and mods." % [who, ", ".join(differences)])
+
 func host(port: int = PORT) -> Error:
@@
 func reset() -> void:
+    build_pair.clear()
--- a/core/main.gd
+++ b/core/main.gd
@@
     Mods.checked.connect(_on_mod_check)
+    Net.build_warning.connect(func(message: String):
+        print("BUILD WARNING ", message)
+        status_line("build", message, Ui.WARN, Ui.SMALL))
@@
 func _on_peer_connected(id: int) -> void:
     if multiplayer.is_server():
+        var ids := Net.build_ids()
+        Net.offer_build.rpc_id(id, ids[0], ids[1])
         world_save.greet(id)
```

Scope is loose-file builds supporting this RPC on both ends. A legacy peer without the RPC cannot return a reliable verdict. Hashes flag accidental differences only. No compiled test, packaged-resource enumeration or timing measured. Acceptance requires matching copies quiet, a core-only change warning both sides, a mod-only change retaining MODCHECK details, and an unaffected third player seeing no warning.

Next — zip_size.md.
