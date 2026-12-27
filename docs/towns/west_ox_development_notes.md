# West Ox development · December 26, 4:39 PM Eastern

walaby authorized isolated development on Mark and Sherry. Keep integration, release and cleanup on hold. The [design](west_ox_spec.md) was a local file on the Windows PC when this was written.

## Start from the published revision

GitHub main was 13c18b0f6, version 0.1.1057. Mark confirmed that exact HEAD on west-ox/terrain with one subscription Sonnet builder running. Sherry has the same commit locally. Start west-ox/buildings there on external storage only after S5 completes and verifies. At last check S5 had processed 54,000 of 97,517 main checkout entries. The bounded wait ends by 8 PM Eastern. No verified backup means no modeling start.

| Checkout | HEAD | Version | Relationship to published main |
| --- | --- | --- | --- |
| Mark original | 3acfcc76d | 0.1.845 | 589 behind |
| Sherry primary | f302b0306 | 0.1.726 | 1,605 behind |
| PC local main | e2d31c374 | 0.1.1059 | 4 ahead, also has local edits |
| PC Damhead | 27029c232 | 0.1.1060 | 1 ahead on a separate branch with more edits in progress |

Do not replace working files in any of these checkouts. Version numbers do not establish ancestry.

## Integration checks

Run `python -B .test/helm/west-ox-20261226/check_bases.py` at the repository root. The script compares committed snapshots and accepts additional local refs. It checks placement records in the 784-square strip and the three entire road records. It does not check every surface, active edit, or road connection.

The PC main map and generator are identical to published main. Among the three existing West Ox blocks, the local scene change is the painted town limit sign in w5. Preserve it. The NW combined branch, four SW branches, edge fix and committed Damhead station share the three original road records and block placements. The NW and SW generators and Damhead's uncommitted Lake Line changes need reconciliation before regenerating the map. The edge fix overlaps active PC work in city.gd and map_view.gd.

Mark reported two through crossings beyond the middle bridge. The first isolated piece connects to the middle approach and preserves the other roads pending a safe layout. The single-crossing requirement is still open. Verify the final route, joint geometry, section boundaries, Windows day and night views and multiplayer before integration.
