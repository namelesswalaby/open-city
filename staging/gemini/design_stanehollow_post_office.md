# Design: Stanehollow Post Office & Township Annex (`stanehollow_post_office`)

## Chosen

- **Town**: Stanehollow (`staging/gemini/sheet_stanehollow_pub.md` through `sheet_stanehollow_farm.md`, plus Round 1's `design_stanehollow_garage.md`).
- **Building**: **`stanehollow_post_office`** — **Stanehollow Rural Post Office & Township Notice Annex**, a compact `8.0 × 7.0 m` single-storey limestone-and-clapboard civic outpost with a covered front porch, exterior blue drop box, glazed township bulletin case, walk-in PO-box vestibule, and service counter. Chosen as the **smallest** of Round 2's four buildings (`56 m²`, `5.20 m` ridge).
- **Access**: Step-free flush entry (`y = 0.04 m` floor with bevelled stone threshold) from the front porch (`+Z`) through an open `1.20 × 2.25 m` front door and a `1.10 × 2.15 m` flush rear mail-van loading door on `-Z` (measured cleanly for the `0.70 × 1.80 m` player).
- **Voice & money**: American Midwest rural township voice; relative price phrasing only (no currency units).

---

## Why Stanehollow lacks it (argued from Stanehollow's sheets and Round 1)

Stanehollow already has its social anchor (`The Plug and Feather` tavern), small roadside shops, chapel, farmstead, and — from Round 1 — its own repair shop (`stanehollow_garage`). What it completely lacks is any **civic or federal-service touchpoint**: nowhere to pick up registered letters, tractor parts shipped by parcel post, township water-district notices, or absentee ballots without driving twenty minutes to Oxgate's County Building. In rural Midwest counties, a tiny fourth-class post office tucked beside the main crossroad is the quiet daily pulse of the town — the one room where farmers, retirees, tavern cooks, and commuters cross paths every morning between `08:00` and noon.

---

## Why it is here (Star Trek V)

Built in 1954 on a corner of donated township pasture using fieldstone salvaged from an old culvert and white horizontal clapboard above, the little building started life as a one-clerk rural post office and township clerk's cupboard. Every ten years the regional postal board threatens to consolidate its route into Oxgate and replace it with a roadside cluster box, and every ten years the surrounding townships threaten to pack the county hearing room until the lease gets renewed. In 2030 it survives by doubling as the unofficial parcel pickup counter for farms whose gravel lanes delivery drones refuse to land on, and as the corkboard where every hay sale, road grading schedule, and lost-dog flyer gets pinned under glass.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Main Road, `-Y` in Blender); rear mail-van apron faces `-Z` (`+Y` in Blender); east is `+X`; west is `-X`.

- **Footprint**: `8.00 m` wide (`x = -4.00 .. +4.00`) × `7.00 m` deep (`z = -3.50 .. +3.50`), plus a `1.50 m` deep covered front timber porch (`z = +3.50 .. +5.00`) resting flush at grade (`y = 0.04 m`) under a sloped standing-seam porch roof supported by four white square posts.
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m` so the building seats cleanly on rural slopes.
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free concrete apron extending seamlessly onto front porch).
  - Outer walls: `0.28 m` thick — dressed fieldstone wainscot (`y = 0.00 .. 1.05 m`) topped by white-painted horizontal clapboard (`y = 1.05 .. 3.35 m`), interior clear ceiling `3.18 m`.
  - Pitched gable roof: dark weathered shingle (`#44494f`), gable ends east/west (`±X`), ridge at `y = 5.20 m`, `0.34 m` overhangs, modest square flagstaff bracket mounted on the front roof eave.
- **Doors (all measured for the `0.70 × 1.80 m` player)**:
  - **Front customer door (`+Z`)**: centred at `x = -0.80, z = +3.50`, open `1.20 × 2.25 m` flush doorway with dark-blue postal door leaf pinned open inward.
  - **Rear mail-van loading door (`-Z`)**: at `x = +1.40, z = -3.50`, open `1.10 × 2.15 m` flush doorway under a short `0.90 m` rear rain hood.
- **Walkable interior layout (`7.44 × 6.44 m` clear floor)**:
  - **Public vestibule & PO-box wall (`x = -3.72 .. +0.30, z = -0.40 .. +3.22`)**:
    - West wall (`x = -3.65`): bank of brushed-brass & steel **PO boxes** (`2.80 m` wide × `1.85 m` tall) set cleanly above a sorting ledge (`y = 0.88 m`).
    - Centre floor (`x = -1.20, z = +1.40`): completely clear turning & queuing bay (`> 2.2 m` clear).
  - **Service counter & clerk workroom (`x = +0.40 .. +3.72, z = -3.22 .. +3.22`)**:
    - Timber-and-brass **postal service counter** running north-south at `x = +0.55` (`y = 0.96 m`, with a low parcel scale, stamp caddy, and open parcel pass-through) and returning west at `z = -0.60` with a swing-open clerk gate (`1.00 m` gap) into the rear mail sorting room.
    - Rear sorting room (`z = -3.22 .. -0.60`): pigeonhole wooden **mail-sorting case** along the north wall (`x = -1.80, z = -3.00`), rolling canvas mail hamper, and stacked parcel shelves beside the rear loading door.
- **Exterior props (grounded on front porch & apron)**:
  - **Blue steel postal collection drop box** (`0.54 × 1.24 × 0.54 m`) bolted on the east front porch corner (`x = +3.10, z = +4.45`).
  - **Glazed township notice bulletin board** (`1.50 × 0.95 m`) mounted under the front porch roof on the east wall (`x = +2.10, y = 1.65, z = +3.54`) with blank `sign_panel` backing.
  - **Blank front fascia `sign_panel`** (`4.40 × 0.52 m`) centred along the front porch eave header (`y = 2.86, z = +5.04`).

---

## Three things a player can use

1. **Blue Postal Collection Box** (`street/mail_dropbox`, front-east porch at `+3.10, 0.04, +4.45`)
   - *When used*: `[E] Drop letter / Pull handle` clanks the heavy spring chute shut; knocking it with a truck (`loose_at: 11.0`) snaps the bolts and spills mail sacks across the gravel.
   - *Before You, After You*: Morning locals drop envelopes on their way past to `stanehollow_garage` or the farm road; at `15:30` the rural mail carrier steps out with a canvas tub, unlocks the side flap, and sweeps the box into the van.
2. **Brass PO-Box Bank & Sorting Ledge** (`props/pobox_wall`, interior west wall at `-3.55, 0.04, +1.20`)
   - *When used*: `[E] Check box` flips a small brass door open and reads a rotated local junk-mail / township flyer line (feed store sale, road grading on County 4, overdue library book from Oxgate).
   - *Before You, After You*: Between `08:30` and `11:30`, farmers and retirees stop inside for `15–40 s`, twist a key at the brass grid, tuck envelopes under their arm, and pause by the counter to talk weather with the postmaster.
3. **Glazed Township Notice Board** (`props/notice_board`, front porch wall at `+2.10, 1.65, +3.54`)
   - *When used*: `[E] Read notices` brings up a short list of current Stanehollow happenings (livestock auction times, tractor mechanic hours at `stanehollow_garage`, tavern trivia night at `The Plug and Feather`).
   - *Before You, After You*: Even after the post office locks at `16:00`, walkers pause under the porch lamp to read pinned flyers or shelter out of a passing rain shower.

---

## Sign & colours

- **Sign (`sign_panel`)**: `STANEHOLLOW POST OFFICE` (navy header `#243b55`, cream panel `#f0ece0`, muted brass border `#c49c42`).
- **Palette**: Dressed fieldstone `#8e897e`, white clapboard `#eceae0`, postal navy trim `#243b55`, weathered shingle roof `#44494f`, warm oak counter `#755436`, brushed brass PO boxes `#c6a14a`, collection-box blue `#255387`.

Next: `staging/gemini/stanehollow_post_office.py`.
