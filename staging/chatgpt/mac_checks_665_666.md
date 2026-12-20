# Two follow-up Mac checks

At 86e0f2479 the sources retained the conditions below. The full eaea97c sweep reported both failures. Recheck the assigned case against the current revision before editing. Work in the isolated checkout, one claim at a time, with the primary held.

- 665. The timer trial in tools/flybys.gd starts directly with the current location. Leaving the indoors override does not ensure the aircraft may fly there. Confirm on the actual map that the chosen test location permits takeoff before judging the eight seconds. Leave no-fly areas and game rules intact. Retain the timer negative control.
- 666. H5 in tools/debug_helpers.gd picks the first, middle and last entries of the whole vehicle list. Confirm which of those vehicles can actually spawn on land. Test three distinct land vehicle IDs using their definitions, and preserve the guest, slow-motion and gate checks. Do not change where boats spawn.
