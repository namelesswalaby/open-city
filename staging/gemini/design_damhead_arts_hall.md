# Damhead Performing Arts Hall (`damhead_arts_hall`)

## Already there
- **Existing models (`mods/base/models/damhead_*` — 21 total)**: `damhead_bait_shack`, `damhead_bakery`, `damhead_boathouse`, `damhead_boutique_inn`, `damhead_brewery`, `damhead_church`, `damhead_courthouse`, `damhead_fine_dining_terrace`, `damhead_glass_courtyard_home`, `damhead_hillside_duplex`, `damhead_ice_cream` (HOLD), `damhead_library`, `damhead_outlet`, `damhead_penthouse_flats`, `damhead_realty_office`, `damhead_rescue_house`, `damhead_spa`, `damhead_store`, `damhead_tavern`, `damhead_terraced_villa`, `damhead_water_office`.
- **Town plan (`docs/towns/damhead.md:44, 48, 57, 104`)**: Damhead's City Centre district on the rail-trail is anchored by a monumental *"performing arts hall... an absurdly expensive concert hall"* facing the fountain plaza and lawn. No performing arts hall exists yet.

## Why it exists
The flagship civic showpiece of Damhead's City Centre — a Neoclassical Indiana-limestone concert hall whose soaring verdigris-copper acoustic dome, monumental six-column Corinthian-proportioned portico, warm bronze marquee, and marble grand lobby embody Damhead's civic ambition along the 8:30 evening walk.

## Size and layout
- **Overall bounds**: ~`28.2 × 23.6 × 18.4 m` (X width × Z depth × Y height), origin on ground at middle (`y = 0.00 m`), `+Z` fountain-plaza portico front, `-Z` backstage & loading elevation.
- **Main Neoclassical limestone hall (`x = -13.0..+13.0`, `z = -9.5..+7.5`, `26.0 × 17.0 m`, parapet `y = 11.40 m`)**:
  - Rusticated pale Indiana-limestone podium (`y = 0.00..3.60 m`) with recessed stone joint courses, monumental upper limestone pilasters, tall multi-pane bronze-framed arched lobby & gallery windows (`y = 4.20..9.20 m`), classic projecting dentil cornice (`y = 10.60..11.00 m`), and continuous rooftop stone balustrade parapet (`y = 11.00..11.80 m`).
- **Monumental six-column front portico & bronze marquee (`x = -9.2..+9.2`, `z = +7.5..+10.8`)**:
  - Wide flush-approach travertine entrance plaza (`y = 0.04 m`) flanked by two low limestone planter terraces with evergreen hedges and four tall bronze civic globe lamp posts.
  - Six `9.8 m` tall fluted-proportioned limestone columns supporting a grand triangular classical pediment (`y = 10.5..13.8 m`) with blank recessed frieze plaque (`sign_panel` 1).
  - Projecting dark-bronze & warm-lit glass theatre marquee canopy (`8.8 × 2.2 m`, `y = 3.85..4.55 m`) centered over the three lobby entry bays, carrying a crisp blank illuminated marquee board (`sign_panel` 2).
- **Soaring Acoustic Rotunda Drum & Verdigris-Copper Dome (`y = 11.40..18.40 m`)**:
  - Stepped 12-sided Indiana-limestone rotunda drum (`R = 7.4 m`, `y = 11.40..13.80 m`) with 12 clerestory gallery windows separated by coupled pilasters and cornice ring.
  - Smooth ribbed 12-sided verdigris-copper dome (`y = 13.80..17.10 m`), crowned by a warm-lit bronze lantern cupola and gilded spire finial reaching `y = 18.40 m`.
- **Walkable Grand Marble Lobby (`x = -12.4..+12.4`, `z = +1.0..+7.2`, `FLOOR_Y = 0.04 m`)**:
  - Step-free open `2.20 × 2.85 m` central bronze double doors plus flanking side entry doors (`+Z`), and a flush rear stage-door alcove (`-Z`).
  - Interior: patterned cream-and-terracotta marble floor, curved walnut-and-brass central box-office & concierge desk, twin grand marble-and-brass sweeping staircases ascending to a closed dress-circle overlook balcony (`y = 4.20 m`), tall walnut auditorium portals guarded by velvet stanchions, warm brass chandelier drums overhead, and two blank framed season-playbill display boards (`sign_panel` 3 & 4) on the east/west lobby piers.

## Signs (blank)
- `sign_panel` 1: `9.60 × 0.72 m` classical limestone-framed pediment frieze plaque (`+Z`, `y = 10.75 m`).
- `sign_panel` 2: `6.80 × 0.56 m` bronze-framed marquee signboard centered over the front portico doors (`+Z`, `y = 4.22 m`).
- `sign_panel` 3 & 4: two `1.40 × 1.80 m` illuminated bronze playbill poster cases flanking the front entrance (`+Z`, exterior colonnade piers) plus matching lobby display frames inside.

## Parts and checks
- **2 parts**: `damhead_arts_hall` (visual mesh) + `solid-colonly` (perimeter walls with open portico doors, portico columns, grand lobby interior floor/wall/stairs, roof & dome shell).
- **Views to check**: front (`+Z`) six-column portico, triangular pediment, bronze marquee & blank signs, flanking planters & globe lamps, 12-sided limestone drum & verdigris-copper dome; back (`-Z`) clean limestone rear fly-tower/stagehouse massing, loading bay, cornice balustrade, and grounded plaza.
