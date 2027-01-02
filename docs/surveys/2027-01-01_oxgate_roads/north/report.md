# North shelf

[Before](before.png) · [After](after.png) · [Old entrance](before_entry.png) · [New entrance](after_entry.png) · [Lane](lane.png)

The road bends around the lower edge of the rise west of x −8050, reaching z 1710. Two 4.25 m lanes and 1.5 m shoulders run 4,850 m from the west boundary to x −4850. The final 1,400 m into the lots keeps the old 3.5 m lanes and 0.3 m shoulders. The narrow section starts at the feeder junction. The existing tight bend and its 11 m/s speed stay as they were.

The images show the same approach before and after. During the first camera run the hidden player died near the west entrance. The lane photos were retaken with traffic off. These are game images on Metal at the parent version 0.1.1140.

## Checks

- The map generator changed only row_1_1 and the separate lot approach. The south-west quick section and WAY_SMOOTH passed. WAYS, EARTH and RAMPS reported the same faults as the baseline.
- The first eastbound drive passed all 96 stretches but failed the lateral limit. The sedan moved 7.53 m from the centreline after waiting at x −8050. Half the paving is 5.75 m. A second run passed with 2.29 m maximum offset.
- The first westbound run stopped on the straight near x −7065. It finished only 23 of 96 stretches in 600 simulated seconds. With traffic off, it covered all 96. A second live run waited behind a Borg 220 near x −8050, then crossed and finished within 2.4 m of the pin. Maximum offset was 2.29 m. Both live directions kept full health.
- The lot approach passed all 14 stretches eastbound with 1.75 m maximum offset. No westbound lot run, Windows pictures or guest test. The two failed drives were intermittent. Their cause remains open.
