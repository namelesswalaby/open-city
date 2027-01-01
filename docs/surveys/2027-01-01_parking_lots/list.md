# Region parking access

Static audit of 1838 squares, 1041 block types. One lot is a parking area in a placed square. Separate halves divided by a walk are separate entries. A multi-square site can occupy several entries. Unmarked spaces inferred from parked cars include private drives. Counts are placements, including repeats.

|Place|Lots|Blocked|Connected|Unknown|Marked lots|Marked blocked|Bays|
|---|---:|---:|---:|---:|---:|---:|---:|
|Oxgate|1300|1016|229|55|149|97|7028|
|North Side|974|974|0|0|50|50|917|
|North East|677|677|0|0|99|99|1683|
|Industry|253|253|0|0|55|55|792|
|East Side|178|177|1|0|37|36|674|
|South Side|142|142|0|0|13|13|225|
|Downtown|73|73|0|0|28|28|465|
|Unfinished Park|5|5|0|0|0|0|0|
|Old Wyrlstone|3|3|0|0|0|0|0|
|Co-op Corner|2|2|0|0|0|0|0|
|Courts|2|2|0|0|0|0|0|
|Front Gate Bus Loop|2|2|0|0|0|0|0|
|Park Road Crossing|2|2|0|0|0|0|0|
|Capitol|1|1|0|0|1|1|12|
|Food Pantry|1|1|0|0|1|1|12|
|Social Services and Job Center|1|1|0|0|1|1|36|
|South Wend Boat Launch|2|1|0|1|0|0|0|
|South Wing|1|1|0|0|1|1|36|
|MRMC|5|0|0|5|5|0|1152|
|Omni Mart, the Quarry Road|1|0|1|0|0|0|0|
|The Branches|2|0|0|2|2|0|310|
|Walaby's Road Stop|17|0|17|0|17|0|552|
|Wendwater Laboratories|5|0|0|5|5|0|1152|
|Region|3649|3333|248|68|464|382|15046|

## Six checks

- **mega_mart · connected**. Square (8,−3), turn 1. Six striped spans of 33.6 / 2.8 = 12. The 8 m mouth at local (43,13) rotates to (−13,43). Its far side is the store road from the east lights.
- **oxgate_north_71_64 · connected**. Two 12-bay kits. The 6 m strip at x 1.2…7.2 runs from z 36 to the south kerb at 43. Removing GrocerLotWayIn restores the full walk.
- **oxgate_stadium_68_76 · connected**. Five single rows of 12. The two 20 m openings centered at x ±31 cover the entire z 39…43 south walk. The street begins at 43.
- **oxgate_strip_3w · blocked**. Oxgate Motors, (−65,78). Two rows of 12. The 61 × 78 pad ends at x 39. The east street starts at 43 and the highway runs at 50. No cut.
- **oxgate_strip_9w · blocked**. Used cars, (−65,84). Two rows of eight. The 55 × 78 pad ends at x 39. The walk continues to 43 on the highway side.
- **oxgate_county_76_81 · blocked**. County, (−76,81). Four rows of 24 minus four under the blue. The 6.2 m entrance at z 11.7 and exit at 29.3 are painted from 39 to 43. The shader clips both at 39.

The --break run removes just the grocer’s painted cut in memory. The 24-bay lot turns blocked. The normal report uses the intact map.

Windows 903 and tools/driveways.gd cover Mega Mart’s store road, traffic exclusion, stoplight, sedan and bus turns, truck clearance and suppression of street posts and furniture. The guest check covers the second player. This audit uses static geometry.

The normal street walk is a ground shader band. A named paint rectangle that reaches 43 m on paper is clipped at 39 m unless paint_reach is wider. On a way, the kerb and walk come from the way look. An uncut walk blocks access regardless of whether the car can climb its kerb.

## Reading the tables

Square (i,j) × quarter turns. Middle x,z is in metres from the square centre after rotation. Add (100i,100j) for world metres. A zero means no marked bays counted. The JSON has individual placements and world coordinates. A connected result needs a route to at least one parking target.

The 0.5 m grid uses a conservative 2.5 m square footprint for 2.2 m width, with 3 m headroom. It follows ground paint in order, clips at paint_reach, subtracts walks and obstacles, and floods from lanes across shared edges. It approximates solid triangles by horizontal bounds. A narrow route may be rejected. Parked vehicles identify spaces and can move. Turning circles, slopes and live traffic are outside the check.

Unknowns include layered floors, irregular paving and uncertain crossings. Other limits include procedural trees and street furniture, water banks, ditches, earthworks, way junctions and elevation changes, imported node transforms, non-box shapes, door geometry and model-only markings. Some inferred bays or unmarked pads may be missed or misclassified. See per-placement issues in JSON.

## Lots by place

### Oxgate

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|oxgate_glass_79_83 · 1 rows|(-79,83)×0|-27.5,11.2|12|connected · open paving to street|
|oxgate_glass_80_84 · 1 parked|(-80,84)×0|-16,-21.4|0|connected · via adjacent square (-79, 84)|
|oxgate_glass_79_84 · 1 parked|(-79,84)×0|6,-38|0|connected · open paving to street|
|oxgate_glass_79_84 · 2 parked|(-79,84)×0|-17,-39|0|connected · open paving to street|
|oxgate_glass_80_86 · 1 Court|(-80,86)×0|10,43.5|0|connected · via adjacent square (-80, 87)|
|oxgate_glass_79_86 · 1 Court|(-79,86)×0|-9.5,43.5|0|connected · via adjacent square (-79, 87)|
|oxgate_glass_80_87 · 1 Court|(-80,87)×0|10,-6.5|0|connected · paved link to col_-5_1|
|oxgate_glass_79_87 · 1 Court|(-79,87)×0|-9.5,-6.5|0|connected · via adjacent square (-80, 87)|
|oxgate_glass_76_83 · 1 CrewLot|(-76,83)×0|-29.15,5|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_glass_77_84 · 1 parked|(-77,84)×0|-2,38.4|0|connected · via adjacent square (-77, 83)|
|oxgate_packing_75_75 · 1 parked|(-75,75)×0|-11,20.6|0|connected · via adjacent square (-76, 75)|
|oxgate_packing_76_75 · 1 parked|(-76,75)×0|8,20.4|0|connected · via adjacent square (-77, 75)|
|oxgate_packing_76_75 · 2 parked|(-76,75)×0|-41,19|0|connected · via adjacent square (-77, 75)|
|oxgate_cereal_80_73 · 1 Court|(-80,73)×0|-11.5,0|0|connected · paved link to col_-5_1|
|oxgate_cereal_79_73 · 1 parked|(-79,73)×0|40.9,36|0|connected · via adjacent square (-79, 74)|
|oxgate_cereal_80_74 · 1 Court|(-80,74)×0|-11.5,-29.25|12|unknown · possible route; check tree scatter or mesh paving|
|oxgate_cereal_80_74 · 2 Drivers|(-80,74)×0|-11.5,1.15|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_cereal_80_74 · 3 Drivers|(-80,74)×0|-11.5,1.15|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_cereal_80_74 · 4 Drivers|(-80,74)×0|-11.5,1.15|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_cereal_80_75 · 1 ReceivingLot|(-80,75)×0|-15,-30|0|connected · via adjacent square (-80, 74)|
|oxgate_mill_78_73 · 1 rows|(-78,73)×0|5,0.2|12|connected · via adjacent square (-79, 73)|
|oxgate_mill_77_73 · 1 EastCourt|(-77,73)×0|27.25,20|12|blocked · no street on this square; no paved route through neighbor|
|oxgate_mill_76_73 · 1 EastCourt|(-76,73)×0|-25.5,20|0|unknown · fence across frontage; no clear alternative; no door-clear frontage found|
|oxgate_boilers_74_72 · 1 StaffLot|(-74,72)×0|30,47.7|0|blocked · mill_street_north: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_boilers_74_72 · 2 TriangleLot|(-74,72)×0|30.1,3.9|72|blocked · mill_street_north: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_boilers_73_72 · 1 StaffLot|(-73,72)×0|-29.5,47.7|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_boilers_73_72 · 2 TriangleLot|(-73,72)×0|-30,3.9|72|blocked · no street on this square; no paved route through neighbor|
|oxgate_boilers_74_73 · 1 CarLot|(-74,73)×0|-14,25.5|36|blocked · mill_street: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_boilers_74_73 · 2 StaffLot|(-74,73)×0|30,-4|120|blocked · mill_street: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_boilers_73_73 · 1 StaffLot|(-73,73)×0|-29.5,-4|120|blocked · no street on this square; no paved route through neighbor|
|oxgate_boilers_74_74 · 1 CarLot|(-74,74)×0|-14,-42.7|12|blocked · fence across frontage; no clear alternative|
|oxgate_boilers_73_74 · 1 rows|(-73,74)×0|-31.5,-44|24|blocked · no street on this square; no paved route through neighbor|
|oxgate_freight_79_76 · 1 Parking|(-79,76)×0|-14.05,-18.95|48|connected · open paving to street|
|oxgate_freight_78_76 · 1 parked|(-78,76)×0|-5,-39.2|0|connected · via adjacent square (-79, 76)|
|oxgate_freight_76_76 · 1 parked|(-76,76)×0|38,-6|0|connected · open paving to street|
|oxgate_freight_75_76 · 1 parked|(-75,76)×0|-33,-16|0|connected · via adjacent square (-76, 76)|
|oxgate_market_78_77 · 1 parked|(-78,77)×0|-23,-22|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_market_78_77 · 2 parked|(-78,77)×0|14,11.6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_market_78_78 · 1 LotNorth|(-78,78)×0|0,-20.6|92|blocked · painted LotInNorth clipped at 39 m; walk to 43 m|
|oxgate_market_79_77 · 1 Bays|(-79,77)×0|-13,4.12|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_market_79_78 · 1 parked|(-79,78)×0|-13,-11.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_market_80_77 · 1 Bays|(-80,77)×0|18,-2.53|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_market_80_77 · 2 parked|(-80,77)×0|-27,-5.4|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_market_80_78 · 1 Bays|(-80,78)×0|14,4.12|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_south_70_95 · 1 Drive2|(-70,95)×0|-18.95,31.65|0|connected · paved link to row_6_1|
|oxgate_south_70_95 · 2 Drive1|(-70,95)×0|-37.47,34.89|0|connected · paved link to row_6_1|
|oxgate_south_70_95 · 3 Drive4|(-70,95)×0|18.56,34.6|0|connected · paved link to row_6_1|
|oxgate_south_70_96 · 1 Drive3|(-70,96)×0|6.75,-33.56|0|connected · paved link to row_6_1|
|oxgate_south_70_96 · 2 Drive2|(-70,96)×0|-2.04,-34.15|0|connected · paved link to row_6_1|
|oxgate_south_70_96 · 3 Drive4|(-70,96)×0|33.71,-30.22|0|connected · paved link to row_6_1|
|oxgate_south_69_95 · 1 Lot|(-69,95)×0|29.75,23|18|connected · paved link to row_6_1|
|oxgate_south_69_95 · 2 Drive1|(-69,95)×0|-33.19,-27.32|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_95 · 3 Drive2|(-69,95)×0|-32.33,-8.33|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_96 · 1 Drive1|(-69,96)×0|-24.01,-32.56|0|connected · paved link to row_6_1|
|oxgate_south_69_96 · 2 Drive2|(-69,96)×0|35.88,-34.74|0|connected · paved link to row_6_1|
|oxgate_south_68_95 · 1 Drive4|(-68,95)×0|25.3,36.17|0|connected · paved link to row_6_1|
|oxgate_south_68_95 · 2 Drive1|(-68,95)×0|-38,37.8|0|connected · paved link to row_6_1|
|oxgate_south_68_95 · 3 Drive2|(-68,95)×0|-5.52,34.16|0|connected · paved link to row_6_1|
|oxgate_south_68_96 · 1 Drive3|(-68,96)×0|9.71,-33.21|0|connected · paved link to row_6_1|
|oxgate_south_68_96 · 2 Drive2|(-68,96)×0|-8.31,-32.9|0|connected · paved link to row_6_1|
|oxgate_south_68_96 · 3 Drive4|(-68,96)×0|23.51,-37.59|0|connected · paved link to row_6_1|
|oxgate_south_67_95 · 1 Drive3|(-67,95)×0|25.8,35.65|0|connected · paved link to row_6_1|
|oxgate_south_67_95 · 2 Drive1|(-67,95)×0|-35.1,32.7|0|connected · paved link to row_6_1|
|oxgate_south_67_95 · 3 Drive2|(-67,95)×0|-8.86,31.71|0|connected · paved link to row_6_1|
|oxgate_south_67_96 · 1 Drive1|(-67,96)×0|-39.5,-38.19|0|connected · paved link to row_6_1|
|oxgate_south_67_96 · 2 Drive2|(-67,96)×0|-9.07,-34.45|0|connected · paved link to row_6_1|
|oxgate_south_66_95 · 1 Drive1|(-66,95)×0|7.52,33.71|0|connected · paved link to oxgate_heron_lane, row_6_1|
|oxgate_south_66_96 · 1 Drive1|(-66,96)×0|31.07,11.56|0|connected · via adjacent square (-65, 96)|
|oxgate_south_66_96 · 2 Drive2|(-66,96)×0|-40.01,-34.22|0|connected · paved link to oxgate_heron_lane, row_6_1|
|oxgate_south_65_95 · 1 Drive2|(-65,95)×0|-17.01,36.48|0|connected · paved link to col_-4_2, oxgate_heron_lane, row_6_1|
|oxgate_south_63_97 · 1 parked|(-63,97)×0|38,-14|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_south_62_97 · 1 parked|(-62,97)×0|-39,-32|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_south_58_98 · 1 parked|(-58,98)×0|-29,-27|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_south_67_87 · 1 Drive2|(-67,87)×0|-21.46,29.5|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_87 · 2 Drive1|(-67,87)×0|-34.55,28.48|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_87 · 3 Drive3|(-67,87)×0|16.25,30.26|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_87 · 1 Drive2|(-66,87)×0|-17.19,32.63|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_88 · 1 LotSide|(-68,88)×0|-24.1,-25|12|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_88 · 2 Drive4|(-68,88)×0|30.7,24.3|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_88 · 3 Drive2|(-68,88)×0|31.47,3.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_88 · 1 Drive3|(-67,88)×0|-28.94,21.39|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_88 · 2 Drive2|(-67,88)×0|-31.74,0.12|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_88 · 3 Drive9|(-67,88)×0|42.24,29.62|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_88 · 1 Drive2|(-66,88)×0|20.56,-30.07|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_88 · 2 Drive1|(-66,88)×0|-32.55,-32.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_88 · 3 Drive8|(-66,88)×0|-16.38,32.01|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_88 · 4 Drive9|(-66,88)×0|-0.06,30.6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_89 · 1 Drive2|(-68,89)×0|35.45,-37.55|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_67_89 · 1 Drive1|(-67,89)×0|-31.19,-33.5|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_89 · 2 Drive2|(-67,89)×0|-35.07,-15.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_89 · 1 Drive2|(-66,89)×0|-0.52,-33.09|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_89 · 2 Drive3|(-66,89)×0|14.99,-30.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_89 · 3 Drive1|(-66,89)×0|-24.23,-29.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_90 · 1 Lot|(-68,90)×0|-21.3,5.8|48|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_90 · 2 Drive4|(-68,90)×0|36.72,36.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_90 · 1 Drive3|(-67,90)×0|-29.65,-11.54|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_90 · 2 Drive6|(-67,90)×0|25.76,35.12|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_90 · 3 Drive1|(-67,90)×0|-32.6,-35.57|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_90 · 1 Drive2|(-66,90)×0|-32.52,32.08|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_90 · 2 Drive3|(-66,90)×0|-11.38,36.11|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_91 · 1 Drive4|(-70,91)×0|-3.81,-31.41|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_91 · 2 Drive2|(-70,91)×0|31.63,28.6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_91 · 3 Drive1|(-70,91)×0|32.57,-25.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_91 · 4 Drive5|(-70,91)×0|-42.37,31.65|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_91 · 1 Drive4|(-69,91)×0|21.48,-31.06|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_91 · 2 Drive5|(-69,91)×0|37.91,-28.57|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_91 · 1 Drive1|(-68,91)×0|32.06,-36.69|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_91 · 2 Drive2|(-68,91)×0|34.71,9.68|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_91 · 3 Drive3|(-68,91)×0|-35.71,-31.92|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_91 · 1 Drive3|(-67,91)×0|-27.22,15.19|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_91 · 2 Drive4|(-67,91)×0|33.73,-10.19|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_91 · 3 Drive6|(-67,91)×0|30.94,37.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_91 · 1 Drive1|(-66,91)×0|-32.64,-36.6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_91 · 2 Drive4|(-66,91)×0|6.29,-32.52|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_92 · 1 Lot_71_92|(-70,92)×0|-36.1,-23|24|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_92 · 2 Drive4|(-70,92)×0|31.12,-1.22|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_92 · 3 Drive8|(-70,92)×0|-11.57,29.64|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_92 · 4 Drive2|(-70,92)×0|29.41,-27.21|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_92 · 1 Drive1|(-69,92)×0|-35.07,-16.28|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_92 · 2 Drive2|(-69,92)×0|22.82,32.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_92 · 1 Drive1|(-68,92)×0|31.61,-36.7|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_92 · 2 Drive2|(-68,92)×0|30.3,-2.01|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_92 · 3 Drive3|(-68,92)×0|28.25,6.79|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_92 · 1 Drive8|(-67,92)×0|30.76,21.74|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_67_92 · 2 Drive7|(-67,92)×0|32.22,-2.09|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_67_92 · 3 Drive5|(-67,92)×0|31.03,-23.44|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_66_92 · 1 Drive3|(-66,92)×0|-30.01,27.14|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_93 · 1 Drive3|(-70,93)×0|28.35,17.14|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_93 · 2 Drive1|(-70,93)×0|30.52,-24.96|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_93 · 1 Drive6|(-69,93)×0|26.06,33.34|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_93 · 2 Drive4|(-69,93)×0|5.77,-29.54|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_93 · 3 Drive2|(-69,93)×0|-30.61,4.25|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_93 · 1 Drive3|(-68,93)×0|29.15,-32.49|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_93 · 2 Drive8|(-68,93)×0|38.36,31.63|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_93 · 3 Drive2|(-68,93)×0|-0.67,-31|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_93 · 4 Drive5|(-68,93)×0|-30.99,32.63|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_93 · 1 Drive3|(-67,93)×0|-29.26,31.76|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_93 · 2 Drive4|(-67,93)×0|-10.25,33.22|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_93 · 3 Drive2|(-67,93)×0|31.46,-16|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_93 · 1 Drive4|(-66,93)×0|40.87,29.9|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_93 · 2 Drive3|(-66,93)×0|-34.49,9.56|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_93 · 3 Drive1|(-66,93)×0|-30.7,-31.52|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_65_93 · 1 Drive4|(-65,93)×0|3.93,27.78|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_65_93 · 2 Drive1|(-65,93)×0|-35.94,28.59|0|unknown · no readable parking surface under target|
|oxgate_south_65_93 · 3 Drive2|(-65,93)×0|-17.19,28.68|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_94 · 1 Drive1|(-70,94)×0|35.65,-40.35|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_94 · 2 Drive2|(-70,94)×0|33.44,7.08|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_94 · 1 Drive4|(-69,94)×0|14.41,-29.89|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_94 · 2 Drive1|(-69,94)×0|-29.9,-6.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_94 · 1 Drive2|(-68,94)×0|13.02,-32.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_94 · 2 Drive1|(-68,94)×0|-27.44,-29.31|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_94 · 1 Drive3|(-67,94)×0|-18.63,-34.03|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_94 · 2 Drive4|(-67,94)×0|-4.84,-30.13|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_67_94 · 3 Drive1|(-67,94)×0|32.38,20.36|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_94 · 1 Drive3|(-66,94)×0|-34.14,30.18|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_94 · 2 Drive2|(-66,94)×0|-34.08,13.23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_66_94 · 3 Drive1|(-66,94)×0|-31.97,-20.39|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_65_94 · 1 Drive3|(-65,94)×0|24.77,-31.75|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_65_94 · 2 Drive2|(-65,94)×0|-21.52,-34.23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_87 · 1 Drive2|(-69,87)×0|-33.22,31.92|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_87 · 2 Drive8|(-69,87)×0|19.94,32.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_69_87 · 3 Drive7|(-69,87)×0|3.41,34.07|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_87 · 1 Drive2|(-68,87)×0|-27.47,31.28|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_68_87 · 2 Drive7|(-68,87)×0|22.86,30.46|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_88 · 1 Drive2|(-73,88)×0|32.52,10.8|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_88 · 2 Drive4|(-73,88)×0|-23.25,29.68|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_88 · 1 Drive3|(-72,88)×0|-30.72,30.49|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_88 · 2 Drive2|(-72,88)×0|-34.35,-7.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_88 · 3 Drive4|(-72,88)×0|30.05,-12.84|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_88 · 4 Drive1|(-72,88)×0|-32.16,-33.6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_88 · 1 Drive3|(-71,88)×0|-34,-19.87|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_88 · 2 Drive9|(-71,88)×0|11.28,35.54|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_88 · 3 Drive1|(-71,88)×0|20.53,-29.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_70_88 · 1 Drive1|(-70,88)×0|6.64,-31.41|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_69_88 · 1 LotYard|(-69,88)×0|24,8.1|24|blocked · fence across frontage; no clear alternative|
|oxgate_south_69_88 · 2 Drive4|(-69,88)×0|-35.39,-32.56|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_74_89 · 1 Drive2|(-74,89)×0|27.81,-11.5|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_89 · 2 Drive3|(-74,89)×0|30.34,22.16|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_89 · 3 Drive6|(-74,89)×0|-15.93,-32.43|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_89 · 1 Drive4|(-73,89)×0|-31.96,-22.7|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_89 · 2 Drive3|(-73,89)×0|32.51,31.99|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_89 · 3 Drive1|(-73,89)×0|29.9,-25.39|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_89 · 1 Drive1|(-72,89)×0|-33.92,9.74|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_89 · 2 Drive3|(-72,89)×0|18.6,-29.37|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_89 · 1 Drive1|(-71,89)×0|-35.79,-32.1|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_89 · 2 Drive2|(-71,89)×0|-16.86,-31.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_75_90 · 1 Drive3|(-75,90)×0|9.92,31.69|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_75_90 · 2 Drive2|(-75,90)×0|-31.81,28.73|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_74_90 · 1 Drive3|(-74,90)×0|-1.07,32.44|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_90 · 2 Drive4|(-74,90)×0|34.88,-34.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_90 · 1 Drive7|(-73,90)×0|-32.02,-7.19|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_72_90 · 1 Drive4|(-72,90)×0|-30.7,-9.31|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_90 · 2 Drive3|(-72,90)×0|-30.61,-26.5|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_75_91 · 1 Drive2|(-75,91)×0|1.85,-34.1|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_75_91 · 2 Drive3|(-75,91)×0|17.01,-27.46|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_75_91 · 3 Drive1|(-75,91)×0|-40.6,-31.21|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_91 · 1 Drive8|(-74,91)×0|34.97,6.68|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_91 · 2 Drive1|(-74,91)×0|-32.68,-33.34|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_91 · 1 Drive2|(-73,91)×0|34.31,14.6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_91 · 2 Drive1|(-73,91)×0|31.33,-21.14|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_91 · 3 Drive4|(-73,91)×0|-32.59,-34.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_91 · 4 Drive6|(-73,91)×0|-32.05,35.03|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_91 · 1 Drive3|(-72,91)×0|-31.02,-36.14|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_91 · 2 Drive1|(-72,91)×0|5.11,-30.06|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_91 · 3 Drive10|(-72,91)×0|24.34,32.82|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_91 · 4 Drive4|(-72,91)×0|-28.33,0.3|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_91 · 1 Drive2|(-71,91)×0|-32.07,-34.03|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_91 · 2 Drive3|(-71,91)×0|-30.84,31.11|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_75_92 · 1 Drive3|(-75,92)×0|29.08,30.72|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_75_92 · 2 Drive1|(-75,92)×0|-15.52,33.09|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_92 · 1 Drive2|(-74,92)×0|-11.3,30.22|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_92 · 2 Drive3|(-74,92)×0|31.61,-1.32|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_92 · 3 Drive1|(-74,92)×0|-31.41,34.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_92 · 1 Drive1|(-73,92)×0|32.62,-18.9|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_92 · 2 Drive7|(-73,92)×0|-34.12,14.88|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_92 · 3 Drive4|(-73,92)×0|-31.49,-26.4|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_92 · 4 Drive3|(-73,92)×0|34.76,27.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_92 · 1 Drive2|(-72,92)×0|36.38,34.98|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_72_92 · 2 Drive3|(-72,92)×0|-33.45,-23.81|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_72_92 · 3 Drive1|(-72,92)×0|-0.36,34.31|0|blocked · fence across frontage; no clear alternative|
|oxgate_south_71_92 · 1 Lot|(-71,92)×0|45,-23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_92 · 2 Drive4|(-71,92)×0|-1.86,-29.53|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_92 · 3 Drive1|(-71,92)×0|-29.83,27.94|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_75_93 · 1 Drive2|(-75,93)×0|7.48,-28.32|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_75_93 · 2 Drive3|(-75,93)×0|-39.96,6.52|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_75_93 · 3 Drive1|(-75,93)×0|-21.85,-32.71|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_93 · 1 Drive4|(-74,93)×0|35.47,-12.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_93 · 2 Drive2|(-74,93)×0|-7.92,-28.08|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_74_93 · 3 Drive3|(-74,93)×0|30.33,-26.25|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_93 · 1 Drive1|(-73,93)×0|-30.72,-18.06|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_93 · 2 Drive3|(-73,93)×0|-29.13,14.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_93 · 3 Drive2|(-73,93)×0|-29.68,3.63|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_93 · 1 Drive4|(-72,93)×0|35.94,-34.72|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_93 · 2 Drive3|(-72,93)×0|17.18,-31.03|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_93 · 3 Drive2|(-72,93)×0|-10.88,-31.61|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_72_93 · 4 Drive1|(-72,93)×0|-30.96,-32.26|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_93 · 1 Drive1|(-71,93)×0|-24.44,-35.78|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_93 · 2 Drive3|(-71,93)×0|16.25,-28.56|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_71_93 · 3 Drive2|(-71,93)×0|2.45,-30.32|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_south_73_94 · 1 parked|(-73,94)×0|9.54,-34.93|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_73_94 · 2 parked|(-73,94)×0|29.55,19.2|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_73_94 · 3 parked|(-73,94)×0|20.58,7.09|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_73_94 · 4 parked|(-73,94)×0|-21.77,-19.35|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_72_94 · 1 parked|(-72,94)×0|-32.45,27.91|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_76_93 · 1 Drive2|(-76,93)×0|33.32,6.97|0|connected · paved link to oxgate_kiln_end|
|oxgate_south_76_93 · 2 Drive3|(-76,93)×0|30.25,-37.11|0|connected · paved link to oxgate_kiln_end|
|oxgate_south_76_93 · 3 Drive1|(-76,93)×0|30.68,-23.15|0|connected · paved link to oxgate_kiln_end|
|oxgate_south_76_92 · 1 Drive1|(-76,92)×0|33.12,38.24|0|connected · paved link to oxgate_kiln_end|
|oxgate_south_76_92 · 2 Drive3|(-76,92)×0|34.62,-40.58|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_south_76_92 · 3 Drive2|(-76,92)×0|27.76,-1.44|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_south_76_94 · 1 parked|(-76,94)×0|42.34,29.58|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_76_91 · 1 Drive1|(-76,91)×0|34.13,32.3|0|connected · paved link to oxgate_kiln_end|
|oxgate_south_76_91 · 2 Drive4|(-76,91)×0|34.87,-19.72|0|connected · paved link to oxgate_kiln_end|
|oxgate_south_75_94 · 1 parked|(-75,94)×0|-40.43,-41.04|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_75_94 · 2 parked|(-75,94)×0|-33.1,-10.24|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_75_94 · 3 parked|(-75,94)×0|-30.84,29.79|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_75_95 · 1 parked|(-75,95)×0|14.12,10.99|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_75_95 · 2 parked|(-75,95)×0|-23.21,16.59|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_75_96 · 1 Drive3|(-75,96)×0|-28.01,-37.04|0|connected · paved link to oxgate_kiln_end, row_6_1|
|oxgate_south_75_96 · 2 Drive1|(-75,96)×0|40.24,-18.82|0|connected · via adjacent square (-74, 96)|
|oxgate_south_74_97 · 1 parked|(-74,97)×0|25.75,38.25|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_74_96 · 1 Drive3|(-74,96)×0|29.33,-33.85|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_south_74_96 · 2 Drive2|(-74,96)×0|1.91,-35.92|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_south_74_96 · 3 parked|(-74,96)×0|9.05,24.41|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_73_98 · 1 parked|(-73,98)×0|23.71,-7.64|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_72_98 · 1 parked|(-72,98)×0|-32,-1.18|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_71_98 · 1 parked|(-71,98)×0|3.15,-11.9|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_70_98 · 1 parked|(-70,98)×0|30.44,21.28|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_70_98 · 2 parked|(-70,98)×0|-22.03,-22.46|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_70_97 · 1 parked|(-70,97)×0|0.23,8.43|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_69_97 · 1 parked|(-69,97)×0|-13.8,-4.68|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_68_97 · 1 parked|(-68,97)×0|-24.62,24.11|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_68_98 · 1 parked|(-68,98)×0|-19.84,-7.75|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_66_98 · 1 parked|(-66,98)×0|-7.29,3.85|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_66_98 · 2 parked|(-66,98)×0|4.63,1.45|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_65_96 · 1 parked|(-65,96)×0|-4.86,-2.11|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_74_95 · 1 Drive1|(-74,95)×0|37.79,34.97|0|connected · paved link to oxgate_heron_lane, row_6_1|
|oxgate_south_73_96 · 1 Drive3|(-73,96)×0|1.97,-30.52|0|connected · paved link to row_6_1|
|oxgate_south_73_96 · 2 Drive4|(-73,96)×0|28.29,-33.4|0|connected · paved link to row_6_1|
|oxgate_south_73_95 · 1 Drive3|(-73,95)×0|2.2,36.33|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_south_73_95 · 2 Drive1|(-73,95)×0|-39.54,35.16|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_south_72_96 · 1 Drive1|(-72,96)×0|-36.78,-32.47|0|connected · paved link to oxgate_bottom_street, row_6_1|
|oxgate_south_72_95 · 1 Drive2|(-72,95)×0|-15.36,15.69|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_south_71_96 · 1 Drive2|(-71,96)×0|-31.81,-32.33|0|connected · paved link to row_6_1|
|oxgate_south_71_96 · 2 Drive4|(-71,96)×0|22.07,-31.25|0|connected · paved link to row_6_1|
|oxgate_south_71_96 · 3 Drive3|(-71,96)×0|7.22,-33.09|0|connected · paved link to row_6_1|
|oxgate_big_70_81 · 1 Pad2|(-70,81)×0|-14.85,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_70_81 · 2 Pad6|(-70,81)×0|-14.85,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_70_81 · 3 Pad7|(-70,81)×0|14.85,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_70_81 · 4 parked|(-70,81)×0|24.45,-36.6|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_70_82 · 1 Pad8|(-70,82)×0|34.35,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_70_82 · 2 parked|(-70,82)×0|25.55,-36.6|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_70_82 · 3 parked|(-70,82)×0|24.25,36.6|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_70_83 · 1 Pad2|(-70,83)×0|-4.65,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_70_83 · 2 Pad6|(-70,83)×0|-14.85,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_70_83 · 3 parked|(-70,83)×0|25.25,36.6|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_71_81 · 1 Pad3|(-71,81)×0|14.85,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_71_81 · 2 Pad5|(-71,81)×0|-34.35,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_71_81 · 3 parked|(-71,81)×0|6.35,36.6|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_71_83 · 1 Pad3|(-71,83)×0|4.65,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_71_83 · 2 Pad5|(-71,83)×0|-34.35,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_71_83 · 3 parked|(-71,83)×0|5.85,-36.6|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_81 · 1 Pad1|(-72,81)×0|-14.85,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_81 · 2 Pad5|(-72,81)×0|-4.65,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_81 · 3 Pad7|(-72,81)×0|34.35,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_81 · 4 parked|(-72,81)×0|-31.8,-6.3|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_81 · 5 parked|(-72,81)×0|-15.15,36.6|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_82 · 1 Pad2|(-72,82)×0|-4.65,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_82 · 2 Pad4|(-72,82)×0|34.35,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_82 · 3 parked|(-72,82)×0|-12.45,36.6|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_83 · 1 Pad2|(-72,83)×0|-14.85,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_83 · 2 Pad6|(-72,83)×0|-14.85,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_big_72_83 · 3 parked|(-72,83)×0|25.85,36.6|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_court_78_81 · 1 Bays|(-78,81)×0|14,-4.88|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_court_78_81 · 2 parked|(-78,81)×0|-20,-6.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_court_78_82 · 1 LotNorth|(-78,82)×0|0,-18.25|68|blocked · painted LotInNorth, LotInSouth clipped at 39 m; walk to 43 m|
|oxgate_court_78_82 · 2 LotSouth|(-78,82)×0|0,20.6|92|blocked · painted LotInNorth, LotInSouth clipped at 39 m; walk to 43 m|
|oxgate_court_79_81 · 1 LotNorth|(-79,81)×0|0,-20.6|92|blocked · painted LotInNorth, LotInSouth clipped at 39 m; walk to 43 m|
|oxgate_court_79_81 · 2 LotSouth|(-79,81)×0|0,18.25|68|blocked · painted LotInNorth, LotInSouth clipped at 39 m; walk to 43 m|
|oxgate_court_79_82 · 1 Bays|(-79,82)×0|14,4.88|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_court_79_82 · 2 parked|(-79,82)×0|-26.2,6.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_court_80_81 · 1 Bays|(-80,81)×0|-19,4.88|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_court_80_81 · 2 parked|(-80,81)×0|17.6,6.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_court_80_82 · 1 Bays|(-80,82)×0|-19,-4.88|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_court_80_82 · 2 parked|(-80,82)×0|20.4,-6.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_hall_75_77 · 1 Bays|(-75,77)×0|14,4.88|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_hall_75_78 · 1 DriveDock|(-75,78)×0|0,-33.05|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_hall_75_78 · 2 DriveDock|(-75,78)×0|0,-33.05|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_hall_76_77 · 1 LotNorth|(-76,77)×0|0,-18.25|68|blocked · painted LotInNorth, LotInSouth clipped at 39 m; walk to 43 m|
|oxgate_hall_76_77 · 2 LotSouth|(-76,77)×0|0,20.6|92|blocked · painted LotInNorth, LotInSouth clipped at 39 m; walk to 43 m|
|oxgate_hall_76_78 · 1 Bays|(-76,78)×0|14,4.88|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_hall_77_77 · 1 Bays|(-77,77)×0|14,-4.88|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_porch_70_84 · 1 Pad6|(-70,84)×0|32.5,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_70_84 · 2 Pad11|(-70,84)×0|19.5,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_70_84 · 3 parked|(-70,84)×0|28,-36.8|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_70_85 · 1 Pad3|(-70,85)×0|-6.5,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_70_85 · 2 parked|(-70,85)×0|-9.9,-36.8|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_70_86 · 1 Pad3|(-70,86)×0|-6.5,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_70_86 · 2 Pad8|(-70,86)×0|-19.5,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_70_86 · 3 parked|(-70,86)×0|-23.8,36.8|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_71_84 · 1 Pad4|(-71,84)×0|6.5,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_71_84 · 2 Pad7|(-71,84)×0|-32.5,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_71_85 · 1 Pad9|(-71,85)×0|-6.5,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_71_86 · 1 Pad3|(-71,86)×0|-6.5,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_71_86 · 2 parked|(-71,86)×0|15.3,36.8|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_72_84 · 1 Pad4|(-72,84)×0|6.5,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_72_84 · 2 Pad10|(-72,84)×0|6.5,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_72_84 · 3 parked|(-72,84)×0|2.8,36.8|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_72_85 · 1 Pad4|(-72,85)×0|6.5,-5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_72_85 · 2 parked|(-72,85)×0|-36.1,36.8|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_porch_72_86 · 1 Pad8|(-72,86)×0|-19.5,5.95|0|blocked · painted MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_county_75_81 · 1 Visitors|(-75,81)×0|18,-33.2|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_75_81 · 2 Impound|(-75,81)×0|0,26.9|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_75_81 · 3 ImpoundIn|(-75,81)×0|-14.6,40.7|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_75_81 · 4 rows|(-75,81)×0|2,11.6|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_75_81 · 5 parked|(-75,81)×0|-19,-22.4|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_75_82 · 1 Lot|(-75,82)×0|0,-20.6|92|connected · open paving to street|
|oxgate_county_75_82 · 2 Lot2|(-75,82)×0|0,20.6|92|connected · open paving to street|
|oxgate_county_76_81 · 1 Lot|(-76,81)×0|0,20.6|92|blocked · painted LotIn, MouthWest, MouthEast clipped at 39 m; walk to 43 m|
|oxgate_county_76_82 · 1 Bays|(-76,82)×0|-3.6,-9.6|24|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_77_81 · 1 Bays|(-77,81)×0|-25.5,5.1|12|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_77_81 · 2 parked|(-77,81)×0|21.6,4.6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_77_81 · 3 parked|(-77,81)×0|33.4,4.4|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_77_81 · 4 parked|(-77,81)×0|28.05,23.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_77_82 · 1 Pad|(-77,82)×0|-31.5,2.4|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_county_77_82 · 2 parked|(-77,82)×0|-20.2,-12.6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_campus_67_78 · 1 parked|(-67,78)×0|-12.9,-9.8|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_campus_67_78 · 2 parked|(-67,78)×0|26.2,-9.6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_campus_67_78 · 3 parked|(-67,78)×0|4.6,2.4|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_campus_67_78 · 4 parked|(-67,78)×0|-20.2,24.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_quad_67_77 · 1 parked|(-67,77)×0|-28.1,-6.1|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_quad_67_77 · 2 parked|(-67,77)×0|-2.1,-6.1|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_quad_67_77 · 3 parked|(-67,77)×0|2,-35.3|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_quad_67_77 · 4 parked|(-67,77)×0|28.1,-6.1|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_quad_67_77 · 5 parked|(-67,77)×0|-15.1,6.1|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_quad_67_77 · 6 parked|(-67,77)×0|15.1,6.1|0|unknown · possible route; check tree scatter or mesh paving|
|oxgate_stadium_68_76 · 1 Lot|(-68,76)×0|0,-2.5|60|connected · south mouths x ±31, each 20 m through z 39–43|
|oxgate_row_c · 1 parked|(-69,66)×1 (-67,67)×2 (-69,68)×0|see results|0|(-69,66)×1 (24,18) · blocked, farm_town_street_ns: 0.15 m kerb and 3.7 m walk; no cut<br>(-67,67)×2 (-18,24) · blocked, farm_town_street_ew: 0.15 m kerb and 3.7 m walk; no cut<br>(-69,68)×0 (18,-24) · blocked, farm_town_street_ew: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_row_a · 1 parked|(-68,66)×3 (-70,68)×0 (-68,68)×0|see results|0|(-68,66)×3 (-24,-18) · blocked, farm_town_street_ns: 0.15 m kerb and 3.7 m walk; no cut<br>(-70,68)×0 (-68,68)×0 (18,-24) · blocked, farm_town_street_ew: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_row_b · 1 parked|(-70,67)×2 (-68,67)×2 (-67,68)×0 (-69,69)×1|see results|0|(-70,67)×2 (-68,67)×2 (-18,24) · blocked, farm_town_street_ew: 0.15 m kerb and 3.7 m walk; no cut<br>(-67,68)×0 (18,-24) · blocked, farm_town_street_ew: 0.15 m kerb and 3.7 m walk; no cut<br>(-69,69)×1 (24,18) · blocked, farm_town_street_ns: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_steves · 1 parked|(-69,67)×2|14,17|0|blocked · farm_town_street_ew: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_flats_bottle_1 · 1 CarPark|(-79,95)×0|23,21.05|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_viaduct_2 · 1 parked|(-78,88)×0|2.9,6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_flats_viaduct_2 · 2 parked|(-78,88)×0|29.23,6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_flats_viaduct_3 · 1 parked|(-77,88)×0|-27.02,6|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_flats_viaduct_3 · 2 parked|(-77,88)×0|9.33,6|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_flats_viaduct_3 · 3 parked|(-77,88)×0|19.34,6|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_flats_kiln_2 · 1 parked|(-78,89)×0|24.3,-6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_kiln_2 · 2 parked|(-78,89)×0|21.35,6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_kiln_2 · 3 parked|(-78,89)×0|31.1,6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_kiln_3 · 1 parked|(-77,89)×0|-14.87,-6|0|blocked · fence across frontage; no clear alternative|
|oxgate_flats_kiln_3 · 2 Drive7|(-77,89)×0|-14.57,34|0|connected · open paving to street|
|oxgate_flats_sand_2 · 1 parked|(-78,90)×0|7.9,-6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_sand_2 · 2 parked|(-78,90)×0|27.4,-6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_flint_2 · 1 parked|(-78,91)×0|-27.4,-6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_flint_2 · 2 parked|(-78,91)×0|11.6,-6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_flint_2 · 3 parked|(-78,91)×0|27.4,-6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_flint_2 · 4 Drive14|(-78,91)×0|27.1,32|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_lime_2 · 1 parked|(-78,92)×0|-11.6,-6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_lime_2 · 2 parked|(-78,92)×0|7.9,-6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_lime_2 · 3 Drive6|(-78,92)×0|27.1,-32|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_lime_2 · 4 parked|(-78,92)×0|31.1,-6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_flats_ash_2 · 1 parked|(-78,93)×0|-20.33,-6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_flats_ash_2 · 2 parked|(-78,93)×0|10.44,-6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_flats_ash_2 · 3 parked|(-78,93)×0|-30.59,6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_flats_cullet_2 · 1 parked|(-78,94)×0|-29.78,-6|0|blocked · fence across frontage; no clear alternative|
|oxgate_flats_cullet_2 · 2 parked|(-78,94)×0|3.44,-6|0|blocked · fence across frontage; no clear alternative|
|oxgate_flats_bottle_2 · 1 parked|(-78,95)×0|-37.15,-6|0|blocked · fence across frontage; no clear alternative|
|oxgate_flats_bottle_2 · 2 parked|(-78,95)×0|-26.99,-6|0|blocked · fence across frontage; no clear alternative|
|oxgate_flats_bottle_2 · 3 parked|(-78,95)×0|-30.69,6|0|blocked · fence across frontage; no clear alternative|
|oxgate_flats_bottom_2 · 1 parked|(-78,96)×0|-29.12,6|0|blocked · fence across frontage; no clear alternative|
|oxgate_flats_bottom_2 · 2 parked|(-78,96)×0|-5.66,6|0|blocked · fence across frontage; no clear alternative|
|oxgate_strip_1w · 1 Pad|(-65,76)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_1e · 1 Pad|(-64,76)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_2w · 1 Pad|(-65,77)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_2e · 1 Pad|(-64,77)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_3w · 1 Pad|(-65,78)×0|8.5,0|24|blocked · pad stops at 39 m; no cut through 4 m walk|
|oxgate_strip_3e · 1 Pad|(-64,78)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_4w · 1 Pad|(-65,79)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_4e · 1 Pad|(-64,79)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_5w · 1 Pad|(-65,80)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_5e · 1 Pad|(-64,80)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_6w · 1 Pad|(-65,81)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_6e · 1 Pad|(-64,81)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_7w · 1 Pad|(-65,82)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_7e · 1 Pad|(-64,82)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_8w · 1 Pad|(-65,83)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_8e · 1 Pad|(-64,83)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_strip_9w · 1 Pad|(-65,84)×0|11.5,0|16|blocked · pad stops at 39 m; no cut through 4 m walk|
|oxgate_strip_9e · 1 Pad|(-64,84)×0|0,0|36|blocked · pad stops at 39 m; no cut through 4 m walk; 12 m grass verge on highway side|
|oxgate_hospital_a2 · 1 VisitorsLot|(-63,78)×0|5.5,3|84|blocked · painted walk across street frontage; no clear opening|
|oxgate_hospital_b2 · 1 VisitorsLot|(-62,78)×0|-5,3|108|blocked · fence across frontage; no clear alternative|
|oxgate_hospital_c2 · 1 StaffLot|(-61,78)×0|-5.5,3|96|blocked · fence across frontage; no clear alternative|
|oxgate_medical_a1 · 1 MedparkLot|(-63,76)×0|5.5,-21|108|blocked · painted walk across street frontage; no clear opening|
|oxgate_medical_b1 · 1 MedparkLot|(-62,76)×0|0,-21|120|blocked · painted walk across street frontage; no clear opening|
|oxgate_medical_c1 · 1 MedparkLot|(-61,76)×0|-5.5,-21|108|blocked · painted walk across street frontage; no clear opening|
|oxgate_clinic_a1 · 1 ClinicparkLot|(-60,77)×0|0,28|72|blocked · painted walk across street frontage; no clear opening|
|oxgate_clinic_a2 · 1 ClinicparkLot|(-60,78)×0|0,-33|36|blocked · painted walk across street frontage; no clear opening|
|oxgate_mainnorth_a1 · 1 DragparkLot1|(-63,79)×0|5.5,15|48|blocked · painted walk across street frontage; no clear opening|
|oxgate_mainnorth_b1 · 1 DragparkLot1|(-62,79)×0|0,15|60|blocked · painted walk across street frontage; no clear opening|
|oxgate_mainnorth_c1 · 1 DragparkLot1|(-61,79)×0|-5.5,15|48|blocked · painted walk across street frontage; no clear opening|
|oxgate_dealer_a1 · 1 DragparkLot2|(-60,79)×0|0,8|56|blocked · painted walk across street frontage; no clear opening|
|oxgate_mainsouth_a1 · 1 DragparkLot3|(-63,80)×0|5.5,-15.5|48|blocked · painted walk across street frontage; no clear opening|
|oxgate_mainsouth_b1 · 1 DragparkLot3|(-62,80)×0|0,-15.5|48|blocked · painted walk across street frontage; no clear opening|
|oxgate_mainsouth_c1 · 1 DragparkLot3|(-61,80)×0|0,-15.5|72|blocked · painted walk across street frontage; no clear opening|
|oxgate_mainsouth_d1 · 1 DragparkLot3|(-60,80)×0|-5.5,-15.5|48|blocked · painted walk across street frontage; no clear opening|
|oxgate_mall_a1 · 1 MallparkLot1|(-63,81)×0|5.5,12.5|168|blocked · painted walk across street frontage; no clear opening|
|oxgate_mall_b1 · 1 MallparkLot1|(-62,81)×0|-5.5,12.5|240|blocked · painted walk across street frontage; no clear opening|
|oxgate_mall_c1 · 1 MallparkLot2|(-61,81)×0|5.5,12.5|168|blocked · painted walk across street frontage; no clear opening|
|oxgate_mall_d1 · 1 MallparkLot2|(-60,81)×0|-5.5,12.5|240|blocked · painted walk across street frontage; no clear opening|
|oxgate_mall_a2 · 1 MallparkLot1|(-63,82)×0|5.5,-43|0|blocked · fence across frontage; no clear alternative|
|oxgate_mall_b2 · 1 MallparkLot1|(-62,82)×0|-5.5,-43|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_mall_c2 · 1 MallparkLot2|(-61,82)×0|5.5,-43|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_mall_d2 · 1 MallparkLot2|(-60,82)×0|-5.5,-43|0|blocked · fence across frontage; no clear alternative|
|oxgate_mall_a3 · 1 MallparkLot3|(-63,83)×0|5.5,38|48|blocked · fence across frontage; no clear alternative|
|oxgate_mall_b3 · 1 MallparkLot3|(-62,83)×0|0,38|72|blocked · no street on this square; no paved route through neighbor|
|oxgate_mall_c3 · 1 MallparkLot3|(-61,83)×0|0,38|48|blocked · no street on this square; no paved route through neighbor|
|oxgate_mall_d3 · 1 MallparkLot3|(-60,83)×0|-5.5,38|60|blocked · painted walk across street frontage; no clear opening|
|oxgate_mall_a4 · 1 MallparkLot3|(-63,84)×0|5.5,-25|108|blocked · painted walk across street frontage; no clear opening|
|oxgate_mall_b4 · 1 MallparkLot3|(-62,84)×0|0,-25|120|blocked · painted walk across street frontage; no clear opening|
|oxgate_mall_c4 · 1 MallparkLot3|(-61,84)×0|0,-25|120|blocked · painted walk across street frontage; no clear opening|
|oxgate_mall_d4 · 1 MallparkLot3|(-60,84)×0|-5.5,-25|108|blocked · painted walk across street frontage; no clear opening|
|oxgate_edge_e4 · 1 Lot|(-59,79)×0|-14,26|0|connected · paved link to row_5_1|
|oxgate_highway_66_55 · 1 Lot|(-66,55)×0|43.5,37|10|connected · via adjacent square (-66, 56), (-65, 55)|
|oxgate_highway_66_56 · 1 Lot|(-66,56)×0|43.5,-46.8|0|connected · via adjacent square (-65, 56)|
|oxgate_highway_65_55 · 1 Lot|(-65,55)×0|-35.5,37|27|connected · via adjacent square (-65, 56)|
|oxgate_highway_65_56 · 1 Lot|(-65,56)×0|-35.5,-46.8|0|connected · paved link to col_-4_2|
|oxgate_highway_65_66 · 1 Lot|(-65,66)×0|10.5,-3|26|connected · paved link to col_-4_2|
|oxgate_highway_65_66 · 2 parked|(-65,66)×0|-12,33.5|0|connected · paved link to col_-4_2|
|oxgate_highway_65_70 · 1 Lot|(-65,70)×0|11.8,-22.5|14|connected · paved link to col_-4_2|
|oxgate_highway_65_71 · 1 Lot|(-65,71)×0|-2,-24.3|26|connected · paved link to col_-4_2|
|oxgate_highway_65_91 · 1 Lot|(-65,91)×0|16.8,35|0|connected · via adjacent square (-65, 92)|
|oxgate_highway_65_92 · 1 Lot|(-65,92)×0|16.8,-35|0|connected · paved link to col_-4_2|
|oxgate_highway_65_92 · 2 parked|(-65,92)×0|-20.4,-22.9|0|connected · paved link to col_-4_2|
|oxgate_highway_64_53 · 1 Lot|(-64,53)×0|32.5,15.5|18|connected · paved link to col_-4_2|
|oxgate_highway_64_60 · 1 parked|(-64,60)×0|-16.9,34.4|0|connected · paved link to col_-4_2|
|oxgate_highway_64_69 · 1 Lot|(-64,69)×0|11.05,-18.75|24|connected · west drive z 1.2 to 8.8, x −47 to −2.5; col_-4_2|
|oxgate_highway_64_72 · 1 Lot|(-64,72)×0|12.3,48|20|connected · via adjacent square (-64, 73)|
|oxgate_highway_64_72 · 2 parked|(-64,72)×0|-20.9,30.7|0|connected · via adjacent square (-64, 73)|
|oxgate_highway_64_72 · 3 parked|(-64,72)×0|-20.9,3.7|0|connected · via adjacent square (-64, 73)|
|oxgate_highway_64_73 · 1 Lot|(-64,73)×0|-14.25,43|8|connected · via adjacent square (-64, 74)|
|oxgate_highway_64_73 · 2 Lot_2|(-64,73)×0|12.3,-39|30|connected · paved link to col_-4_2|
|oxgate_highway_64_74 · 1 Lot|(-64,74)×0|-14.25,-39|4|connected · paved link to col_-4_2|
|oxgate_highway_64_88 · 1 Lot|(-64,88)×0|-2.2,42|0|connected · via adjacent square (-64, 89)|
|oxgate_highway_64_89 · 1 Lot|(-64,89)×0|-2.2,-30|0|connected · paved link to col_-4_2|
|oxgate_highway_64_95 · 1 Lot|(-64,95)×0|-13.9,-24.7|0|connected · paved link to col_-4_2, row_6_1|
|oxgate_highway_63_53 · 1 Lot|(-63,53)×0|-30,15.5|39|connected · via adjacent square (-64, 53)|
|oxgate_highway_62_52 · 1 LorryPark|(-62,52)×0|41.5,1|0|connected · via adjacent square (-63, 52)|
|oxgate_highway_62_53 · 1 LorryPark|(-62,53)×0|41.5,0|0|connected · via adjacent square (-62, 52)|
|oxgate_highway_62_54 · 1 LorryPark|(-62,54)×0|41.5,-16|0|connected · via adjacent square (-63, 54)|
|oxgate_highway_62_62 · 1 StaffLot|(-62,62)×0|-2.5,47.5|14|connected · via adjacent square (-62, 63)|
|oxgate_highway_62_63 · 1 StaffLot|(-62,63)×0|-2.5,-42.5|14|connected · paved link to row_4_1|
|oxgate_highway_61_52 · 1 LorryPark|(-61,52)×0|-26,1|0|connected · via adjacent square (-62, 52)|
|oxgate_highway_61_53 · 1 LorryPark|(-61,53)×0|-26,0|0|connected · via adjacent square (-61, 52)|
|oxgate_highway_61_54 · 1 LorryPark|(-61,54)×0|-26,-16|0|connected · via adjacent square (-62, 54)|
|oxgate_north_73_64 · 1 Drive133|(-73,64)×0|-30.98,-33.12|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_64 · 2 Drive234|(-73,64)×0|12.42,32.4|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_64 · 3 Drive235|(-73,64)×0|27.08,28.6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_72_64 · 1 Drive46|(-72,64)×0|33.2,-8.34|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_72_64 · 2 Drive237|(-72,64)×0|-27.23,31.04|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_71_64 · 1 GrocerLot|(-71,64)×0|18,22|24|connected · south x 1.2 to 7.2, z 36 to 43; 6 m through walk|
|oxgate_north_71_64 · 2 Drive55|(-71,64)×0|-28.55,-25.67|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_70_64 · 1 Drive151|(-70,64)×0|28.4,-26.5|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_70_64 · 2 Drive238|(-70,64)×0|-33.88,32.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_70_64 · 3 Drive240|(-70,64)×0|-4.25,31|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_65 · 1 Drive134|(-73,65)×0|-32.25,10.27|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_65 · 2 Drive224|(-73,65)×0|28.54,-33.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_72_65 · 1 rows|(-72,65)×0|21.4,-0.8|12|connected · open paving to street|
|oxgate_north_72_65 · 2 rows|(-72,65)×0|21.4,26.6|12|connected · open paving to street|
|oxgate_north_72_65 · 3 Drive226|(-72,65)×0|-16.73,-33.55|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_71_65 · 1 TavernLot|(-71,65)×0|13,-20.5|24|connected · open paving to street|
|oxgate_north_71_65 · 2 Drive57|(-71,65)×0|-32.05,10.98|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_70_65 · 1 Drive227|(-70,65)×0|-41.1,-32.1|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_70_65 · 2 Drive228|(-70,65)×0|-13.83,-31.65|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_70_65 · 3 Drive229|(-70,65)×0|3.07,-30.06|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_70_65 · 4 Drive230|(-70,65)×0|16.5,-33.55|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_72_66 · 1 Drive48|(-72,66)×0|30.54,-8.27|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_72_66 · 2 Drive49|(-72,66)×0|28,22.82|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_71_66 · 1 Drive59|(-71,66)×0|-32.75,-35.16|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_71_66 · 2 Drive60|(-71,66)×0|-31.03,5.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_71_66 · 3 Drive61|(-71,66)×0|-33.15,20.48|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_72_67 · 1 Drive50|(-72,67)×0|31.35,-38.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_72_67 · 2 Drive51|(-72,67)×0|32.29,0.27|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_72_67 · 3 Drive52|(-72,67)×0|31.7,25.8|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_71_67 · 1 Drive62|(-71,67)×0|-32.28,-35.73|0|blocked · farm_town_street_ew: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_north_71_67 · 2 Drive63|(-71,67)×0|-33.55,-14.91|0|blocked · farm_town_street_ew: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_north_72_68 · 1 Drive193|(-72,68)×0|-26.69,30.02|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_64 · 1 Drive64|(-79,64)×0|28.76,-32.67|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_64 · 2 Drive65|(-79,64)×0|28.08,7.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_64 · 3 Drive66|(-79,64)×0|33.55,21.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_64 · 4 Drive300|(-79,64)×0|-10.93,-35.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_64 · 1 Drive78|(-78,64)×0|-31.79,4.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_64 · 2 Drive114|(-78,64)×0|32.9,28.66|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_64 · 1 Drive117|(-77,64)×0|-29.32,-24.39|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_64 · 2 Drive118|(-77,64)×0|-32.7,-2.38|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_64 · 3 Drive119|(-77,64)×0|-31.8,11.22|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_64 · 4 Drive302|(-77,64)×0|14.01,-35.9|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_64 · 1 Drive145|(-76,64)×0|33.3,-34.42|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_64 · 2 Drive146|(-76,64)×0|33.55,-10.78|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_64 · 3 Drive147|(-76,64)×0|27.85,9.35|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_64 · 4 Drive148|(-76,64)×0|27.55,30.52|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_64 · 5 Drive233|(-76,64)×0|-22.01,33.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_64 · 6 Drive305|(-76,64)×0|-20.47,-35.8|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_64 · 1 Drive36|(-75,64)×0|31.23,5.97|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_64 · 2 Drive37|(-75,64)×0|30.31,-24.12|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_64 · 3 Drive149|(-75,64)×0|-33.55,-33.57|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_64 · 1 Drive15|(-74,64)×0|-32.55,-14.74|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_64 · 2 Drive124|(-74,64)×0|33.15,-22.79|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_64 · 3 Drive125|(-74,64)×0|31.98,9.57|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_65 · 1 Drive67|(-79,65)×0|33,-37.96|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_65 · 2 Drive68|(-79,65)×0|31.03,-8.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_65 · 3 Drive69|(-79,65)×0|32.65,15.42|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_65 · 1 Drive79|(-78,65)×0|-32.8,-29.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_65 · 2 Drive80|(-78,65)×0|-30.28,-5.13|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_65 · 3 Drive115|(-78,65)×0|32.6,2.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_65 · 1 Drive120|(-77,65)×0|-32,-26.29|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_65 · 2 Drive121|(-77,65)×0|-33.55,-9.83|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_65 · 3 Drive122|(-77,65)×0|-31.9,17.15|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_65 · 4 Drive217|(-77,65)×0|10.31,-32.23|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_65 · 5 Drive218|(-77,65)×0|40.45,-32.5|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_65 · 6 Drive251|(-77,65)×0|4.92,32.1|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_76_65 · 1 Drive219|(-76,65)×0|-16.37,-28.15|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_76_65 · 2 Drive220|(-76,65)×0|26.85,-28.68|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_76_65 · 3 Drive221|(-76,65)×0|35.58,-30.31|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_76_65 · 4 Drive256|(-76,65)×0|31.47,32.25|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_75_65 · 1 Drive33|(-75,65)×0|33.55,28.62|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_65 · 2 Drive34|(-75,65)×0|30.06,10.58|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_65 · 3 Drive258|(-75,65)×0|-31.88,32.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_65 · 1 Drive13|(-74,65)×0|-30.93,36.76|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_65 · 2 Drive14|(-74,65)×0|-32.05,20.92|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_65 · 3 Drive127|(-74,65)×0|30.23,-20.63|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_65 · 4 Drive128|(-74,65)×0|33.15,-3.54|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_65 · 5 Drive222|(-74,65)×0|-33.31,-32.23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_66 · 1 Drive81|(-78,66)×0|-31.19,12.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_66 · 2 Drive245|(-78,66)×0|27.03,-32.3|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_66 · 1 Drive93|(-77,66)×0|32.8,-36.23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_66 · 2 Drive94|(-77,66)×0|32.09,-13.57|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_66 · 1 Drive104|(-76,66)×0|-30.9,-31.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_66 · 2 Drive213|(-76,66)×0|-29.77,31.85|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_66 · 3 Drive214|(-76,66)×0|-21.57,31.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_66 · 4 Drive215|(-76,66)×0|1.93,31.8|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_66 · 5 Drive216|(-76,66)×0|23.58,31.65|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_66 · 6 Drive247|(-76,66)×0|24.38,-32.8|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_66 · 1 ChurchLot|(-75,66)×0|-20.5,9|36|connected · open paving to street|
|oxgate_north_75_66 · 2 Drive32|(-75,66)×0|33.2,-27.37|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_66 · 1 Drive11|(-74,66)×0|-27.43,-23.1|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_66 · 2 Drive12|(-74,66)×0|-32.9,-39.42|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_66 · 3 Drive132|(-74,66)×0|30.28,14.38|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_66 · 1 Drive137|(-73,66)×0|-32.4,3.01|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_66 · 2 Drive139|(-73,66)×0|-32.09,31.68|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_67 · 1 Drive106|(-76,67)×0|-33.55,-34.53|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_67 · 2 Drive108|(-76,67)×0|-32.28,3.63|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_67 · 3 Drive109|(-76,67)×0|-28.28,41.4|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_67 · 4 Drive211|(-76,67)×0|19.15,-31.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_67 · 1 Drive30|(-75,67)×0|32.15,8.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_67 · 1 Drive8|(-74,67)×0|-33.55,26.08|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_67 · 2 Drive9|(-74,67)×0|-32.25,11.42|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_81_64 · 1 Drive306|(-81,64)×0|35.9,-33.86|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_64 · 2 Drive307|(-81,64)×0|34.25,-11.88|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_80_64 · 1 Drive329|(-80,64)×0|-35.95,3.72|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_80_64 · 2 Drive330|(-80,64)×0|-30.47,21.34|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_80_64 · 3 Drive331|(-80,64)×0|-35.95,37.73|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_65 · 1 Drive310|(-81,65)×0|34.85,-26.48|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_65 · 2 Drive311|(-81,65)×0|35.95,-10.93|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_80_65 · 1 Drive249|(-80,65)×0|-32.87,33.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_65 · 2 Drive250|(-80,65)×0|-9.91,33.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_65 · 3 Drive332|(-80,65)×0|-30.2,-42.33|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_81_66 · 1 Drive313|(-81,66)×0|35.05,4.46|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_66 · 2 Drive314|(-81,66)×0|32.12,13.29|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_66 · 3 Drive315|(-81,66)×0|35.25,39.38|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_80_66 · 1 Drive241|(-80,66)×0|-29.4,-31.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_66 · 2 Drive242|(-80,66)×0|4.59,-32.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_66 · 3 Drive243|(-80,66)×0|37.12,-32.14|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_66 · 4 Drive334|(-80,66)×0|-34.95,40.72|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_66 · 1 Drive71|(-79,66)×0|32.3,-35.37|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_66 · 2 Drive73|(-79,66)×0|32.5,5.75|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_66 · 3 Drive74|(-79,66)×0|32.3,40.47|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_81_67 · 1 Drive316|(-81,67)×0|31.22,-39.14|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_67 · 2 Drive317|(-81,67)×0|36.3,-24.37|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_67 · 3 Drive318|(-81,67)×0|35.7,12.66|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_67 · 4 Drive319|(-81,67)×0|33.95,24.83|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_80_67 · 1 Drive202|(-80,67)×0|-32.46,31.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_67 · 2 Drive204|(-80,67)×0|9.94,29.52|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_67 · 3 Drive205|(-80,67)×0|40.23,28.65|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_67 · 4 Drive335|(-80,67)×0|-33.13,-34.74|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_67 · 5 Drive336|(-80,67)×0|-34.05,-20.64|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_67 · 1 Drive76|(-79,67)×0|33.1,-8.33|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_67 · 2 Drive77|(-79,67)×0|31.64,35.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_67 · 3 Drive206|(-79,67)×0|-38.28,32.65|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_67 · 1 Drive85|(-78,67)×0|-28.9,-6.22|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_78_67 · 2 Drive86|(-78,67)×0|-31.53,2.49|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_78_67 · 3 Drive87|(-78,67)×0|-31.65,20.78|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_78_67 · 4 Drive208|(-78,67)×0|31.56,33.25|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_78_67 · 5 Drive209|(-78,67)×0|41.8,32.2|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_67 · 1 Drive95|(-77,67)×0|31.03,-26.73|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_67 · 2 Drive97|(-77,67)×0|32.4,18.42|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_67 · 3 Drive210|(-77,67)×0|-14.48,32.2|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_73_67 · 1 Drive141|(-73,67)×0|-32,34.92|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_81_68 · 1 Drive322|(-81,68)×0|35.6,14.89|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_68 · 2 Drive323|(-81,68)×0|31.56,40.28|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_80_68 · 1 Drive194|(-80,68)×0|-30.82,-32.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_68 · 2 Drive195|(-80,68)×0|-2.92,-32.28|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_68 · 3 Drive196|(-80,68)×0|33.37,-31.65|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_68 · 4 Drive337|(-80,68)×0|-34.4,17.12|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_68 · 1 rows|(-79,68)×0|-5,-20.8|12|connected · open paving to street|
|oxgate_north_79_68 · 2 Drive197|(-79,68)×0|-29.17,-32.8|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_68 · 1 Drive88|(-78,68)×0|-33.4,-20.68|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_68 · 2 Drive89|(-78,68)×0|-30.12,-4.14|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_68 · 3 Drive90|(-78,68)×0|-31.9,12.02|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_68 · 4 Drive189|(-78,68)×0|33.88,32.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_68 · 5 Drive199|(-78,68)×0|9.94,-29.87|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_68 · 1 Drive98|(-77,68)×0|33,-31.75|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_68 · 2 Drive99|(-77,68)×0|28.65,10.83|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_68 · 3 Drive100|(-77,68)×0|33.55,36.06|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_68 · 4 Drive201|(-77,68)×0|-24.15,-27.23|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_76_68 · 1 Drive110|(-76,68)×0|-28.95,-38.97|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_68 · 2 Drive111|(-76,68)×0|-33.55,30.47|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_68 · 1 Drive26|(-75,68)×0|30.59,20.93|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_68 · 2 Drive27|(-75,68)×0|32.1,12.35|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_68 · 3 Drive28|(-75,68)×0|32.1,-23.98|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_68 · 4 Drive192|(-75,68)×0|-34.97,28.75|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_68 · 1 SpindleLot|(-74,68)×0|5.5,-8|24|connected · open paving to street|
|oxgate_north_74_68 · 2 Drive7|(-74,68)×0|-33.55,-23.31|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_68 · 1 rows|(-73,68)×0|18.2,-11.75|48|connected · open paving to street|
|oxgate_north_81_69 · 1 Drive324|(-81,69)×0|31.81,-36.32|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_69 · 2 Drive325|(-81,69)×0|31.37,-15.36|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_69 · 3 Drive326|(-81,69)×0|34.45,6.68|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_81_69 · 4 Drive327|(-81,69)×0|32.36,22.63|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_80_69 · 1 Drive168|(-80,69)×0|-8.02,29|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_69 · 2 Drive169|(-80,69)×0|0.58,31.88|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_69 · 3 Drive170|(-80,69)×0|31.51,32.23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_69 · 1 BeamerLot|(-79,69)×0|12,-5|24|connected · open paving to street|
|oxgate_north_78_69 · 1 Drive92|(-78,69)×0|-32.15,-9.52|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_69 · 2 Drive172|(-78,69)×0|-0.62,33.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_69 · 3 Drive174|(-78,69)×0|34.13,32.44|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_69 · 4 Drive180|(-78,69)×0|39.9,-32.75|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_69 · 1 Drive101|(-77,69)×0|32.7,-5.57|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_69 · 2 Drive102|(-77,69)×0|33.55,21.23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_69 · 3 Drive175|(-77,69)×0|-41.26,31.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_69 · 4 Drive176|(-77,69)×0|-24.52,30.16|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_69 · 1 Drive112|(-76,69)×0|-33.55,-34.71|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_76_69 · 2 Drive181|(-76,69)×0|5.39,-29.77|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_76_69 · 3 Drive182|(-76,69)×0|32.42,-30.26|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_75_69 · 1 OldSchoolLot|(-75,69)×0|-11.5,0.5|24|connected · open paving to street|
|oxgate_north_75_69 · 2 Drive178|(-75,69)×0|-29.27,33.3|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_74_69 · 1 HousingLot|(-74,69)×0|-19.5,1|24|connected · open paving to street|
|oxgate_north_74_69 · 2 Drive185|(-74,69)×0|12.3,-33.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_69 · 1 WeftLot|(-73,69)×0|-4,-11|24|connected · open paving to street|
|oxgate_north_72_69 · 1 Drive187|(-72,69)×0|-27.04,-32.05|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_72_69 · 2 Drive188|(-72,69)×0|-10.07,-31.33|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_70 · 1 Drive152|(-80,70)×0|-24.02,-29.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_70 · 2 Drive153|(-80,70)×0|-8.2,-31.3|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_80_70 · 3 Drive154|(-80,70)×0|35.76,-32.23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_70 · 1 Drive155|(-79,70)×0|-37.13,-31.64|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_79_70 · 2 Drive158|(-79,70)×0|40.18,-30.43|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_78_70 · 1 Drive160|(-78,70)×0|6.98,-32.85|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_77_70 · 1 Drive163|(-77,70)×0|-26.52,-28.4|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_77_70 · 2 Drive164|(-77,70)×0|9.82,-31.89|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_76_70 · 1 OldMillLot|(-76,70)×0|4,6.5|48|connected · open paving to street|
|oxgate_north_75_70 · 1 Drive24|(-75,70)×0|32.45,11.68|0|blocked · mill_street_north: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_north_75_70 · 2 Drive25|(-75,70)×0|32.55,-7.18|0|blocked · mill_street_north: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_north_75_70 · 3 Drive166|(-75,70)×0|-1.35,-32.6|0|blocked · mill_street_north: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_north_74_70 · 1 Drive1|(-74,70)×0|-33.25,26.92|0|blocked · mill_street_north: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_north_74_70 · 2 Drive3|(-74,70)×0|-33.1,-9.53|0|blocked · mill_street_north: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_north_74_70 · 3 Drive4|(-74,70)×0|-33.15,-36.71|0|blocked · mill_street_north: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_north_74_60 · 1 Drive276|(-74,60)×0|-37.23,29.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_60 · 2 Drive277|(-74,60)×0|2.27,31.85|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_60 · 3 Drive278|(-74,60)×0|13.68,29.81|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_60 · 4 Drive279|(-74,60)×0|36.82,33.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_60 · 1 Drive281|(-73,60)×0|-8.63,33.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_60 · 2 Drive282|(-73,60)×0|7.01,30.88|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_72_60 · 1 Drive285|(-72,60)×0|-8.02,27.85|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_72_60 · 2 Drive286|(-72,60)×0|7.84,29.77|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_71_60 · 1 Drive288|(-71,60)×0|-28.97,28.7|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_71_60 · 2 Drive289|(-71,60)×0|-14.11,30.17|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_75_61 · 1 Drive44|(-75,61)×0|29.77,26.64|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_61 · 2 Drive45|(-75,61)×0|32.85,-5.75|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_61 · 1 Drive22|(-74,61)×0|-31.28,-5.01|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_61 · 2 Drive23|(-74,61)×0|-32.1,-27.82|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_61 · 3 Drive260|(-74,61)×0|31.23,-33.1|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_61 · 4 Drive261|(-74,61)×0|42.19,-29.82|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_73_61 · 1 Drive263|(-73,61)×0|18.33,-33.1|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_73_61 · 2 Drive264|(-73,61)×0|38.9,-27.08|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_72_61 · 1 Drive266|(-72,61)×0|-0.45,-27.45|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_72_61 · 2 Drive267|(-72,61)×0|32.97,-32.44|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_71_61 · 1 Drive269|(-71,61)×0|-27.2,-29.13|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_71_61 · 2 Drive270|(-71,61)×0|-2.03,-28.76|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_71_61 · 3 Drive271|(-71,61)×0|19.82,-28.81|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_71_61 · 4 Drive272|(-71,61)×0|29.67,33.91|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_70_61 · 1 Drive291|(-70,61)×0|-32.23,14.91|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_70_61 · 2 Drive292|(-70,61)×0|-32.6,36.82|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_62 · 1 Drive42|(-75,62)×0|31.53,26.76|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_62 · 1 Drive18|(-74,62)×0|-28.25,25.67|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_74_62 · 2 Drive19|(-74,62)×0|-33.55,-19.97|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_74_62 · 3 Drive20|(-74,62)×0|-28.25,-35.78|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_71_62 · 1 Drive275|(-71,62)×0|33.55,-11.98|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_70_62 · 1 Drive294|(-70,62)×0|-33.35,-36.35|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_70_62 · 2 Drive295|(-70,62)×0|-33.35,4.83|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_70_62 · 3 Drive296|(-70,62)×0|-33.05,32.25|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_75_63 · 1 Drive38|(-75,63)×0|30.02,30.81|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_63 · 2 Drive39|(-75,63)×0|32,7.22|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_75_63 · 3 Drive40|(-75,63)×0|33.35,-5.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_north_74_63 · 1 Drive17|(-74,63)×0|-32.6,-34.75|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_73_63 · 1 ParkLot|(-73,63)×0|-3,-2|24|blocked · grass or interrupted paving between lane and lot|
|oxgate_north_71_63 · 1 SchoolLot|(-71,63)×0|-6,-2|48|connected · paved link to row_4_1|
|oxgate_north_70_63 · 1 Drive297|(-70,63)×0|-29.2,-33.17|0|blocked · fence across frontage; no clear alternative|
|oxgate_north_70_63 · 2 Drive298|(-70,63)×0|-33.55,27.32|0|blocked · fence across frontage; no clear alternative|
|oxgate_main_1n · 1 Parking|(-66,79)×0|0,-1.98|20|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_1n · 2 parked|(-66,79)×0|21.6,10.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_1s · 1 Parking|(-66,80)×0|0,8.6|20|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_1s · 2 parked|(-66,80)×0|-30.6,-10|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_2n · 1 Parking|(-67,79)×0|0,-1.98|20|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_2s · 1 Parking|(-67,80)×0|0,-10.95|20|blocked · painted LotIn clipped at 39 m; walk to 43 m|
|oxgate_main_2s · 2 Lot|(-67,80)×0|0,20.6|92|blocked · painted LotIn clipped at 39 m; walk to 43 m|
|oxgate_main_3n · 1 parked|(-68,79)×0|-27.6,-1.6|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_3n · 2 parked|(-68,79)×0|13.6,-1.9|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_3n · 3 parked|(-68,79)×0|-24,10.4|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_3s · 1 parked|(-68,80)×0|-26.8,-10.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_3s · 2 parked|(-68,80)×0|35.4,-10.3|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_3s · 3 parked|(-68,80)×0|30.4,2.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_4n · 1 Parking|(-69,79)×0|0,-1.98|20|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_4n · 2 parked|(-69,79)×0|6,10.4|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_4s · 1 Parking|(-69,80)×0|0,-10.95|20|blocked · painted LotIn clipped at 39 m; walk to 43 m|
|oxgate_main_4s · 2 Lot|(-69,80)×0|0,20.6|92|blocked · painted LotIn clipped at 39 m; walk to 43 m|
|oxgate_main_5n · 1 parked|(-70,79)×0|-23.6,-1.8|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_5n · 2 parked|(-70,79)×0|21.4,-2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_5n · 3 parked|(-70,79)×0|24.6,10.3|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_5s · 1 parked|(-70,80)×0|-24.6,-10|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_5s · 2 parked|(-70,80)×0|24.4,-9.9|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_5s · 3 parked|(-70,80)×0|29,2.1|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_6n · 1 Parking|(-71,79)×0|0,-4.1|20|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_6s · 1 parked|(-71,80)×0|-20.4,-10.1|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_6s · 2 parked|(-71,80)×0|-12.6,1.9|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_6s · 3 parked|(-71,80)×0|16.4,2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_7n · 1 Parking|(-72,79)×0|0,-1.98|20|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_7n · 2 parked|(-72,79)×0|3.2,10.5|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_7s · 1 parked|(-72,80)×0|-18.4,-10.2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_7s · 2 parked|(-72,80)×0|-22,2.1|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_7s · 3 parked|(-72,80)×0|20.4,2|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_8s · 1 parked|(-73,80)×0|-22,-11.45|0|blocked · row_5_1: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_main_9n · 1 Lot|(-74,79)×0|-2.75,-20.6|92|blocked · row_5_1: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_main_9s · 1 Lot|(-74,80)×0|-20.75,20.6|44|blocked · row_5_1: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_main_9s · 2 parked|(-74,80)×0|-18.8,-11.45|0|blocked · row_5_1: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_main_10n · 1 parked|(-75,79)×0|20,11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_10s · 1 parked|(-75,80)×0|19.3,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_10s · 2 parked|(-75,80)×0|-2.2,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_11n · 1 Lot|(-76,79)×0|0,-18.25|68|blocked · painted LotIn clipped at 39 m; walk to 43 m|
|oxgate_main_12n · 1 parked|(-77,79)×0|-35.2,11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_12n · 2 parked|(-77,79)×0|-18.2,11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_12s · 1 parked|(-77,80)×0|0.7,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_12s · 2 parked|(-77,80)×0|19.5,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_12s · 3 parked|(-77,80)×0|-23,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_13n · 1 parked|(-78,79)×0|21,11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_13n · 2 parked|(-78,79)×0|6,11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_13s · 1 parked|(-78,80)×0|-13.2,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_13s · 2 parked|(-78,80)×0|7.6,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_14n · 1 Lot|(-79,79)×0|0,-20.6|92|blocked · painted LotIn clipped at 39 m; walk to 43 m|
|oxgate_main_14s · 1 Lot|(-79,80)×0|0,20.6|92|blocked · painted LotIn clipped at 39 m; walk to 43 m|
|oxgate_main_15n · 1 parked|(-80,79)×0|17.4,11.45|0|unknown · way or adjoining surface overlaps ring; check grade|
|oxgate_main_15n · 2 parked|(-80,79)×0|20,-3.8|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_15s · 1 parked|(-80,80)×0|-8.8,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_15s · 2 parked|(-80,80)×0|34.3,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_main_15s · 3 parked|(-80,80)×0|9.8,-11.45|0|blocked · uncut 39–43 m walk; no driveway|
|oxgate_college_d4 · 1 Lot1|(-30,79)×0|45.5,-23.7|6|unknown · mesh paths or clipped paint; check on site|
|oxgate_college_e4 · 1 Lot1|(-29,79)×0|-25,-23.7|34|unknown · mesh paths or clipped paint; check on site|
|oxgate_college_d1 · 1 Lot1|(-30,76)×0|-6,15.3|37|unknown · mesh paths or clipped paint; check on site|
|oxgate_college_f3 · 1 Lot1|(-28,78)×0|28,-23.7|32|unknown · mesh paths or clipped paint; check on site|
|oxgate_college_f3 · 2 Lot2|(-28,78)×0|28,1.3|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_college_f3 · 3 Lot3|(-28,78)×0|28,27.3|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_college_g3 · 1 Lot1|(-27,78)×0|-21.5,-23.7|35|unknown · mesh paths or clipped paint; check on site|
|oxgate_college_g3 · 2 Lot2|(-27,78)×0|-8.5,1.3|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_college_g3 · 3 Lot3|(-27,78)×0|-30.5,27.3|0|unknown · mesh paths or clipped paint; check on site|
|oxgate_college_a4 · 1 Lot1|(-33,79)×0|-6,-15.7|20|unknown · mesh paths or clipped paint; check on site|
|oxgate_east_grocery · 1 Lot|(-49,79)×0|-14,20.75|48|connected · paved link to col_-3_2, row_5_1|
|oxgate_east_bank · 1 Lot|(-48,79)×0|26,3.25|36|connected · paved link to col_-3_2, row_5_1|
|oxgate_east_station · 1 Forecourt|(-49,80)×0|-19,-14.75|0|connected · paved link to col_-3_2, row_5_1|
|oxgate_east_station · 2 Bays|(-49,80)×0|16,-8.5|12|connected · paved link to col_-3_2, row_5_1|
|oxgate_east_station · 3 parked|(-49,80)×0|-35.4,18|0|connected · paved link to col_-3_2, row_5_1|
|oxgate_east_station · 4 parked|(-49,80)×0|-8,26|0|connected · paved link to col_-3_2, row_5_1|
|oxgate_east_shops · 1 Lot|(-57,79)×0|-6.75,-19.25|36|connected · paved link to row_5_1|
|oxgate_east_wash · 1 Lot|(-54,79)×0|4.75,11|36|connected · paved link to row_5_1|
|oxgate_east_church · 1 Lot|(-51,80)×0|-1.75,28|48|connected · paved link to oxgate_lane_tern_street, row_5_1|
|oxgate_east_garden · 1 Lot|(-41,80)×0|26.25,-14.5|48|blocked · grass or interrupted paving between lane and lot|
|oxgate_east_garden · 2 parked|(-41,80)×0|-20,14|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_east_school · 1 Lot|(-48,89)×0|39,10.9|0|connected · paved link to col_-3_2, oxgate_school_lane|
|oxgate_east_schoolyard · 1 Lot|(-47,89)×0|-24,10.9|36|connected · via adjacent square (-48, 89)|
|oxgate_east_schoolyard · 2 Court|(-47,89)×0|-3,-26|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_east_fieldlot · 1 Lot|(-49,88)×0|-16.5,10.1|24|connected · paved link to col_-3_2|
|oxgate_east_clinic · 1 Lot|(-55,77)×0|13.75,-4.5|36|connected · via adjacent square (-55, 76)|
|oxgate_east_pondlot · 1 Lot|(-43,76)×0|0,-1.7|48|unknown · east apron continues 65 m across (-42,76); check Pond Lane join|
|oxgate_east_pondschool · 1 Court|(-43,75)×0|-21,-36|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_east_pondschool · 2 parked|(-43,75)×0|-4,13.6|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_st_33_80 · 1 Drive451_2|(-33,80)×0|-35.31,-28.92|0|connected · paved link to col_-2_2, main_street_east, row_5_1|
|oxgate_st_33_80 · 2 Drive452_4|(-33,80)×0|-13.56,-34.24|0|connected · paved link to col_-2_2, main_street_east, row_5_1|
|oxgate_st_34_79 · 1 Drive390_4|(-34,79)×0|-30.51,32.72|0|connected · paved link to row_5_1|
|oxgate_st_34_80 · 1 Drive447_4|(-34,80)×0|-40.24,-30.35|0|connected · paved link to row_5_1|
|oxgate_st_34_80 · 2 Drive448_6|(-34,80)×0|-5.55,-30.46|0|connected · paved link to row_5_1|
|oxgate_st_34_80 · 3 parked|(-34,80)×0|7.12,-5.21|0|connected · paved link to row_5_1|
|oxgate_st_35_79 · 1 Drive387_3|(-35,79)×0|2.02,35.22|0|connected · paved link to row_5_1|
|oxgate_st_35_79 · 2 Drive388_5|(-35,79)×0|25.48,28.4|0|connected · paved link to row_5_1|
|oxgate_st_35_80 · 1 Drive443_5|(-35,80)×0|-24.9,-33.24|0|connected · paved link to row_5_1|
|oxgate_st_35_80 · 2 Drive445_10|(-35,80)×0|10.23,-33.96|0|connected · paved link to row_5_1|
|oxgate_st_35_80 · 3 Drive446_12|(-35,80)×0|34.3,-31.23|0|connected · paved link to row_5_1|
|oxgate_st_36_79 · 1 Drive386_2|(-36,79)×0|-29.25,30|0|connected · paved link to row_5_1|
|oxgate_st_36_80 · 1 Drive439_5|(-36,80)×0|-32.46,-28.93|0|connected · paved link to row_5_1|
|oxgate_st_36_80 · 2 Drive440_7|(-36,80)×0|-13.19,-35.48|0|connected · paved link to row_5_1|
|oxgate_st_36_80 · 3 parked|(-36,80)×0|12.48,-5.81|0|connected · paved link to row_5_1|
|oxgate_st_37_79 · 1 Drive383_4|(-37,79)×0|-26.26,29.07|0|connected · paved link to row_5_1|
|oxgate_st_37_79 · 2 Drive384_6|(-37,79)×0|17.37,34.03|0|connected · paved link to row_5_1|
|oxgate_st_37_80 · 1 Drive436_3|(-37,80)×0|-35.36,-28.84|0|connected · paved link to row_5_1|
|oxgate_st_37_80 · 2 Drive438_7|(-37,80)×0|33.98,-33.91|0|connected · paved link to row_5_1|
|oxgate_st_38_74 · 1 Drive701_9|(-38,74)×0|-40.64,-11.29|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_st_38_74 · 2 Drive702_21|(-38,74)×0|-29.97,32.19|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_st_38_75 · 1 Drive703_12|(-38,75)×0|-28.34,-15.09|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_38_75 · 2 Drive704_20|(-38,75)×0|-17.13,34.54|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_38_76 · 1 Drive705_7|(-38,76)×0|-17.98,-17.95|0|connected · paved link to oxgate_lane_pond_lane|
|oxgate_st_38_76 · 2 Drive708_10|(-38,76)×0|-16.95,7.35|0|connected · paved link to oxgate_lane_pond_lane|
|oxgate_st_38_76 · 3 Drive709_15|(-38,76)×0|-17.46,40.81|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_38_77 · 1 Drive710_10|(-38,77)×0|-29.27,-18.34|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_38_77 · 2 Drive711_17|(-38,77)×0|-35.38,33.45|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_38_79 · 1 Drive706_8|(-38,79)×0|-43.53,2.09|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_38_79 · 2 Drive707_12|(-38,79)×0|-33.3,-27.9|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_38_80 · 1 Drive433_4|(-38,80)×0|-29.59,-29.87|0|connected · paved link to oxgate_lane_pond_lane, row_5_1|
|oxgate_st_38_80 · 2 Drive435_8|(-38,80)×0|23.97,-34.71|0|connected · paved link to oxgate_lane_pond_lane, row_5_1|
|oxgate_st_39_74 · 1 Drive718_29|(-39,74)×0|-1.2,32.28|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_39_75 · 1 Drive719_9|(-39,75)×0|12.09,22.05|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_39_76 · 1 Drive722_8|(-39,76)×0|16.67,26.79|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_39_77 · 1 Drive724_16|(-39,77)×0|3.95,4.34|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_39_78 · 1 Drive721_3|(-39,78)×0|12.86,0.29|0|connected · paved link to oxgate_lane_pond_lane|
|oxgate_st_39_78 · 2 Drive723_7|(-39,78)×0|3.36,-37.49|0|connected · paved link to oxgate_lane_pond_lane|
|oxgate_st_39_79 · 1 Drive381_5|(-39,79)×0|-14.1,28.6|0|connected · paved link to oxgate_lane_pond_lane, row_5_1|
|oxgate_st_39_79 · 2 Drive720_14|(-39,79)×0|7.8,5.58|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_39_80 · 1 Drive431_5|(-39,80)×0|-17.84,-31.95|0|connected · paved link to oxgate_lane_pond_lane, row_5_1|
|oxgate_st_40_79 · 1 Drive379_9|(-40,79)×0|-2.2,34.63|0|connected · paved link to row_5_1|
|oxgate_st_40_79 · 2 parked|(-40,79)×0|33.31,4.5|0|connected · paved link to row_5_1|
|oxgate_st_40_80 · 1 Drive428_3|(-40,80)×0|-1.89,-27.75|0|connected · paved link to row_5_1|
|oxgate_st_40_80 · 2 Drive429_5|(-40,80)×0|32.7,-30.51|0|connected · paved link to row_5_1|
|oxgate_st_41_73 · 1 Drive699_13|(-41,73)×0|13.49,-21.19|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_41_73 · 2 Drive716_24|(-41,73)×0|-17.52,31.64|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_41_76 · 1 Drive714_6|(-41,76)×0|-41.24,-16.52|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_st_41_79 · 1 Drive374_4|(-41,79)×0|-32.74,33.98|0|connected · paved link to row_5_1|
|oxgate_st_42_74 · 1 Drive697_6|(-42,74)×0|-25.47,15.56|0|connected · paved link to oxgate_lane_pond_lane|
|oxgate_st_42_75 · 1 Drive715_8|(-42,75)×0|33.88,21.46|0|connected · paved link to oxgate_lane_pond_lane|
|oxgate_st_42_79 · 1 Drive373_1|(-42,79)×0|-24.15,31.75|0|connected · paved link to row_5_1|
|oxgate_st_42_80 · 1 Drive425_4|(-42,80)×0|14.73,-34.36|0|connected · paved link to row_5_1|
|oxgate_st_42_80 · 2 Drive426_6|(-42,80)×0|26.43,-28.83|0|connected · paved link to row_5_1|
|oxgate_st_43_80 · 1 Drive423_2|(-43,80)×0|-27.7,-29.63|0|connected · paved link to oxgate_lane_pond_lane, row_5_1|
|oxgate_st_44_80 · 1 Drive421_2|(-44,80)×0|-35.82,-28.46|0|connected · paved link to row_5_1|
|oxgate_st_44_80 · 2 Drive422_4|(-44,80)×0|-16.56,-34.07|0|connected · paved link to row_5_1|
|oxgate_st_45_80 · 1 Drive418_3|(-45,80)×0|-36.38,-32.54|0|connected · paved link to row_5_1|
|oxgate_st_45_80 · 2 parked|(-45,80)×0|8.14,-5.58|0|connected · paved link to row_5_1|
|oxgate_st_45_80 · 3 parked|(-45,80)×0|16.24,-5.58|0|connected · paved link to row_5_1|
|oxgate_st_46_80 · 1 Drive413_6|(-46,80)×0|-27.42,-29.39|0|connected · paved link to row_5_1|
|oxgate_st_46_80 · 2 Drive415_10|(-46,80)×0|6.01,-28.51|0|connected · paved link to row_5_1|
|oxgate_st_46_80 · 3 Drive416_12|(-46,80)×0|29.69,-29.55|0|connected · paved link to row_5_1|
|oxgate_st_48_80 · 1 Drive412_1|(-48,80)×0|-36.5,-34.95|0|blocked · row_5_1: 0.15 m kerb and 3.7 m walk; no cut|
|oxgate_st_49_76 · 1 Drive693_9|(-49,76)×0|-28.46,12.26|0|connected · paved link to col_-3_2, oxgate_lane_station_street_east|
|oxgate_st_49_76 · 2 Drive694_10|(-49,76)×0|-3.71,14.32|0|connected · paved link to col_-3_2, oxgate_lane_station_street_east|
|oxgate_st_49_76 · 3 Drive695_11|(-49,76)×0|28.93,15.75|0|connected · paved link to col_-3_2, oxgate_lane_station_street_east|
|oxgate_st_49_83 · 1 Drive656_15|(-49,83)×0|-23.71,-15.19|0|connected · paved link to col_-3_2, oxgate_lane_rye_street|
|oxgate_st_50_76 · 1 Drive676_7|(-50,76)×0|-9.55,-19.93|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_50_76 · 2 Drive678_9|(-50,76)×0|21.05,-19.56|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_50_80 · 1 Drive409_6|(-50,80)×0|-6.88,-34.73|0|connected · paved link to row_5_1|
|oxgate_st_50_80 · 2 Drive410_9|(-50,80)×0|11.95,-29.42|0|connected · paved link to row_5_1|
|oxgate_st_50_82 · 1 Drive635_4|(-50,82)×0|-42.5,35.52|0|connected · via adjacent square (-50, 83)|
|oxgate_st_50_83 · 1 Drive652_11|(-50,83)×0|-34.12,-14.94|0|connected · paved link to oxgate_lane_rye_street|
|oxgate_st_50_83 · 2 Drive653_13|(-50,83)×0|-3.25,-20.54|0|connected · paved link to oxgate_lane_rye_street|
|oxgate_st_50_83 · 3 Drive654_15|(-50,83)×0|15.33,-19.49|0|connected · paved link to oxgate_lane_rye_street|
|oxgate_st_51_76 · 1 Drive674_11|(-51,76)×0|-31.75,-11.91|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_51_76 · 2 Drive688_16|(-51,76)×0|-27.33,23.6|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_51_79 · 1 Drive371_3|(-51,79)×0|-42.56,32.72|0|connected · paved link to oxgate_lane_tern_street, row_5_1|
|oxgate_st_51_79 · 2 Drive372_6|(-51,79)×0|-15.29,30.03|0|connected · paved link to oxgate_lane_tern_street, row_5_1|
|oxgate_st_51_81 · 1 Drive610_3|(-51,81)×0|-36.58,-13.64|0|connected · paved link to oxgate_lane_tern_street|
|oxgate_st_51_81 · 2 Drive611_5|(-51,81)×0|-35.51,16.64|0|connected · paved link to oxgate_lane_tern_street|
|oxgate_st_51_81 · 3 Drive612_7|(-51,81)×0|-31.8,33.35|0|connected · paved link to oxgate_lane_tern_street|
|oxgate_st_51_82 · 1 Drive633_8|(-51,82)×0|6.9,38.74|0|connected · via adjacent square (-51, 83)|
|oxgate_st_51_82 · 2 Drive634_9|(-51,82)×0|31.41,43.63|0|connected · via adjacent square (-51, 83)|
|oxgate_st_51_83 · 1 Drive647_11|(-51,83)×0|-39.77,-29.96|0|connected · paved link to oxgate_lane_rye_street, oxgate_lane_tern_street|
|oxgate_st_51_83 · 2 Drive649_13|(-51,83)×0|-13.99,-24.42|0|connected · paved link to oxgate_lane_rye_street, oxgate_lane_tern_street|
|oxgate_st_51_83 · 3 parked|(-51,83)×0|7.88,-0.2|0|connected · paved link to oxgate_lane_rye_street, oxgate_lane_tern_street|
|oxgate_st_52_76 · 1 Drive672_15|(-52,76)×0|13.38,-7.7|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_52_76 · 2 Drive684_21|(-52,76)×0|-36.42,24.48|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_52_76 · 3 Drive687_26|(-52,76)×0|35.91,23.14|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_52_79 · 1 Drive366_5|(-52,79)×0|-33.9,30.93|0|connected · paved link to oxgate_lane_tern_street, row_5_1|
|oxgate_st_52_79 · 2 Drive367_7|(-52,79)×0|-23.9,27.92|0|connected · paved link to oxgate_lane_tern_street, row_5_1|
|oxgate_st_52_79 · 3 Drive368_9|(-52,79)×0|12.51,28.88|0|connected · paved link to oxgate_lane_tern_street, row_5_1|
|oxgate_st_52_80 · 1 Drive614_2|(-52,80)×0|32.35,12.84|0|connected · paved link to oxgate_lane_tern_street, row_5_1|
|oxgate_st_52_81 · 1 Drive615_4|(-52,81)×0|36.56,-15.65|0|connected · paved link to oxgate_lane_tern_street|
|oxgate_st_52_81 · 2 Drive617_8|(-52,81)×0|36.5,22.14|0|connected · paved link to oxgate_lane_tern_street|
|oxgate_st_52_82 · 1 Drive620_7|(-52,82)×0|33.84,-8.49|0|connected · paved link to oxgate_lane_tern_street|
|oxgate_st_52_82 · 2 Drive631_9|(-52,82)×0|-5.45,43.75|0|connected · via adjacent square (-52, 83)|
|oxgate_st_52_83 · 1 Drive645_8|(-52,83)×0|-40.9,-17.03|0|connected · paved link to oxgate_lane_rye_street, oxgate_lane_tern_street|
|oxgate_st_52_83 · 2 parked|(-52,83)×0|32.59,2.94|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_53_76 · 1 Drive665_11|(-53,76)×0|-36.26,4.55|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_53_76 · 2 Drive666_15|(-53,76)×0|-17.62,1.09|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_53_76 · 3 Drive667_18|(-53,76)×0|3.29,2.78|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_53_76 · 4 Drive668_21|(-53,76)×0|31.18,-3.28|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_53_79 · 1 parked|(-53,79)×0|23.22,7.11|0|connected · paved link to row_5_1|
|oxgate_st_53_79 · 2 parked|(-53,79)×0|31.32,7.11|0|connected · paved link to row_5_1|
|oxgate_st_53_80 · 1 Drive403_5|(-53,80)×0|-34.81,-33.44|0|connected · paved link to row_5_1|
|oxgate_st_53_80 · 2 Drive405_10|(-53,80)×0|-1.75,-29.58|0|connected · paved link to row_5_1|
|oxgate_st_53_80 · 3 parked|(-53,80)×0|19.05,-4.29|0|connected · paved link to row_5_1|
|oxgate_st_53_82 · 1 parked|(-53,82)×0|34.09,21.99|0|blocked · no street on this square; no paved route through neighbor|
|oxgate_st_53_83 · 1 Drive642_33|(-53,83)×0|-32.83,-1.05|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_53_83 · 2 Drive644_38|(-53,83)×0|31.85,-19.24|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_54_76 · 1 Drive662_21|(-54,76)×0|-19.38,8.3|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_54_76 · 2 Drive663_25|(-54,76)×0|1.46,6.29|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_54_76 · 3 Drive664_29|(-54,76)×0|27.49,9.88|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_54_80 · 1 Drive400_7|(-54,80)×0|-14.42,-35.31|0|connected · paved link to row_5_1|
|oxgate_st_54_80 · 2 parked|(-54,80)×0|9.26,-4.56|0|connected · paved link to row_5_1|
|oxgate_st_54_80 · 3 parked|(-54,80)×0|17.36,-4.56|0|connected · paved link to row_5_1|
|oxgate_st_54_83 · 1 Drive621_14|(-54,83)×0|23.72,-1.4|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_54_83 · 2 Drive622_24|(-54,83)×0|32.68,-12.81|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_54_83 · 3 Drive623_35|(-54,83)×0|6.42,38.83|0|blocked · grass or interrupted paving between lane and lot|
|oxgate_st_54_84 · 1 parked|(-54,84)×0|-21.3,-39.72|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_54_84 · 2 Drive625_17|(-54,84)×0|2.71,8.58|0|connected · paved link to oxgate_lane_rye_street|
|oxgate_st_54_85 · 1 Drive628_4|(-54,85)×0|-3.45,-32.8|0|connected · paved link to oxgate_lane_rye_street|
|oxgate_st_54_85 · 2 Drive643_6|(-54,85)×0|36.55,-2.2|0|connected · paved link to oxgate_lane_rye_street|
|oxgate_st_55_70 · 1 Drive224_8|(-55,70)×0|-39.79,29.33|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_70 · 2 Drive226_12|(-55,70)×0|4.76,30.92|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_70 · 3 parked|(-55,70)×0|14.94,6.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_70 · 4 parked|(-55,70)×0|23.04,6.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_71 · 1 parked|(-55,71)×0|-12.84,-10.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_76 · 1 Drive658_9|(-55,76)×0|-33.93,23.56|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_55_80 · 1 Drive398_5|(-55,80)×0|24.04,-29.05|0|connected · paved link to row_5_1|
|oxgate_st_55_82 · 1 Drive519_6|(-55,82)×0|-30.28,-13.68|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_82 · 2 Drive520_8|(-55,82)×0|-34.76,36.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_83 · 1 Drive521_6|(-55,83)×0|-31.2,-3.26|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_83 · 2 Drive523_10|(-55,83)×0|-32.98,28.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_83 · 3 Drive524_12|(-55,83)×0|-29.78,37.8|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_84 · 1 Drive526_9|(-55,84)×0|-29.98,-4.63|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_84 · 2 Drive527_11|(-55,84)×0|-30.62,10.19|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_84 · 3 Drive528_13|(-55,84)×0|-31.21,35.03|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_85 · 1 Drive531_9|(-55,85)×0|-32.98,3.25|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_86 · 1 Drive533_4|(-55,86)×0|-30.95,-24.9|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_55_86 · 2 Drive534_6|(-55,86)×0|-31.96,-5.11|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_55_87 · 1 parked|(-55,87)×0|-2.82,-29.31|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_87 · 2 parked|(-55,87)×0|-9.06,35.8|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_88 · 1 parked|(-55,88)×0|-8.43,-38.9|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_88 · 2 Drive539_7|(-55,88)×0|-29.86,-8.32|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_88 · 3 Drive540_9|(-55,88)×0|-32.81,26.02|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_89 · 1 parked|(-55,89)×0|-10.77,6.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_89 · 2 Drive542_7|(-55,89)×0|-29.49,25.54|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_90 · 1 Drive544_9|(-55,90)×0|-35.2,-16.23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_90 · 2 Drive546_13|(-55,90)×0|-30.39,8.43|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_91 · 1 Drive549_7|(-55,91)×0|-34.05,10.82|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_55_91 · 2 Drive550_9|(-55,91)×0|-31.96,36.24|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_65 · 1 Drive248_6|(-56,65)×0|-35.2,-37.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_65 · 2 Drive249_8|(-56,65)×0|-31.71,-14.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_65 · 3 Drive250_10|(-56,65)×0|-31.96,-6.43|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_65 · 4 Drive251_12|(-56,65)×0|-34.79,28.46|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_66 · 1 Drive252_3|(-56,66)×0|-30.03,-17.26|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_66 · 2 Drive253_5|(-56,66)×0|-34.19,11.58|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_67 · 1 Drive255_9|(-56,67)×0|-30.22,-16.64|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_67 · 2 Drive256_11|(-56,67)×0|-33.71,3.48|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_67 · 3 Drive257_13|(-56,67)×0|-29.7,27.34|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_68 · 1 Drive260_6|(-56,68)×0|-29.58,-13.74|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_69 · 1 Drive261_5|(-56,69)×0|-35.17,-38.75|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_69 · 2 Drive262_7|(-56,69)×0|-33.13,-11.1|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_69 · 3 Drive263_10|(-56,69)×0|-31.21,16.19|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_70 · 1 Drive221_10|(-56,70)×0|10.71,33.75|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_70 · 2 Drive222_12|(-56,70)×0|31.68,32.33|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_70 · 3 Drive265_20|(-56,70)×0|-29.76,-31.02|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_70 · 4 Drive266_22|(-56,70)×0|-35.2,-17.58|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_71 · 1 Drive234_13|(-56,71)×0|41.16,-29.1|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_71 · 2 Drive269_16|(-56,71)×0|-30.23,-25.26|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_71 · 3 Drive271_20|(-56,71)×0|-30.56,5.49|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_72 · 1 parked|(-56,72)×0|-10.77,-42|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_56_72 · 2 Drive274_9|(-56,72)×0|-29.61,-22.34|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_56_73 · 1 Drive278_4|(-56,73)×0|-32.98,-33.83|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_73 · 2 Drive279_6|(-56,73)×0|-35.2,-10.85|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_73 · 3 Drive280_8|(-56,73)×0|-31.96,6.53|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_74 · 1 Drive281_4|(-56,74)×0|-35.06,6.5|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_74 · 2 Drive282_6|(-56,74)×0|-30.26,37.43|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_75 · 1 Drive283_6|(-56,75)×0|-33.75,-35.35|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_75 · 2 Drive285_10|(-56,75)×0|-31.92,0.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_75 · 3 Drive286_13|(-56,75)×0|-34.28,10.3|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_76 · 1 Drive288_15|(-56,76)×0|-30.56,-30.69|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_76 · 2 Drive289_17|(-56,76)×0|-35.2,-0.08|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_76 · 3 Drive290_19|(-56,76)×0|-33.08,18.61|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_77 · 1 Drive292_7|(-56,77)×0|-30.56,-26.21|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_77 · 2 Drive293_9|(-56,77)×0|-31.13,15.7|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_78 · 1 Drive296_7|(-56,78)×0|-34.14,-27.72|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_78 · 2 Drive297_10|(-56,78)×0|-29.87,-13.61|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_78 · 3 Drive298_12|(-56,78)×0|-32.98,21.83|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_79 · 1 parked|(-56,79)×0|-20.62,2.81|0|connected · paved link to row_5_1|
|oxgate_st_56_79 · 2 parked|(-56,79)×0|-28.72,2.81|0|connected · paved link to row_5_1|
|oxgate_st_56_79 · 3 Drive362_10|(-56,79)×0|26.53,30.73|0|connected · paved link to row_5_1|
|oxgate_st_56_80 · 1 Drive393_4|(-56,80)×0|-38.44,-29.81|0|connected · paved link to row_5_1|
|oxgate_st_56_80 · 2 Drive395_8|(-56,80)×0|19.06,-32.19|0|connected · paved link to row_5_1|
|oxgate_st_56_81 · 1 Drive504_7|(-56,81)×0|22.3,35.02|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_82 · 1 parked|(-56,82)×0|-1.76,-9.22|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_56_82 · 2 parked|(-56,82)×0|-9.86,-9.22|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_56_83 · 1 Drive555_5|(-56,83)×0|31.11,-42.13|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_83 · 2 Drive556_7|(-56,83)×0|30.89,-15.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_83 · 3 Drive557_9|(-56,83)×0|34.56,8.43|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_84 · 1 Drive558_5|(-56,84)×0|31.95,-34.04|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_84 · 2 Drive559_8|(-56,84)×0|32.98,-25.98|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_85 · 1 parked|(-56,85)×0|10.77,-38.3|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_56_85 · 2 Drive562_7|(-56,85)×0|33.75,6.48|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_56_86 · 1 Drive564_5|(-56,86)×0|33.84,-32.89|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_86 · 2 Drive565_7|(-56,86)×0|30.43,-6.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_86 · 3 Drive566_9|(-56,86)×0|34.65,14.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_87 · 1 Drive568_5|(-56,87)×0|29.37,-22.48|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_88 · 1 Drive569_6|(-56,88)×0|29.23,-21.28|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_88 · 2 Drive571_10|(-56,88)×0|33.6,22.82|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_89 · 1 parked|(-56,89)×0|9.04,-40.86|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_56_89 · 2 parked|(-56,89)×0|10.77,12.56|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_56_90 · 1 Drive576_5|(-56,90)×0|31.98,-34.42|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_90 · 2 Drive577_7|(-56,90)×0|31.49,-4.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_91 · 1 Drive579_4|(-56,91)×0|31.96,-14.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_56_91 · 2 Drive580_6|(-56,91)×0|30.56,32.24|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_65 · 1 parked|(-57,65)×0|9.62,-7|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_65 · 2 parked|(-57,65)×0|-2.21,20.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_66 · 1 Drive301_4|(-57,66)×0|30.92,-27.32|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_66 · 2 Drive302_6|(-57,66)×0|31.99,25.84|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_67 · 1 parked|(-57,67)×0|-41.61,11.07|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_68 · 1 Drive202_10|(-57,68)×0|-38.32,-35.03|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_68 · 2 Drive203_12|(-57,68)×0|-3.38,-35.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_68 · 3 Drive307_14|(-57,68)×0|34.11,-27.66|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_69 · 1 Drive311_7|(-57,69)×0|30.69,-33.05|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_69 · 2 Drive312_9|(-57,69)×0|34.19,-20.06|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_69 · 3 Drive313_11|(-57,69)×0|30.07,14.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_69 · 4 Drive314_13|(-57,69)×0|34.26,31.13|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_70 · 1 Drive220_6|(-57,70)×0|-25.32,30.11|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_70 · 2 Drive316_8|(-57,70)×0|30.92,4.56|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_71 · 1 Drive231_12|(-57,71)×0|-22.82,-35.02|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_71 · 2 Drive232_14|(-57,71)×0|-5.58,-32.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_71 · 3 parked|(-57,71)×0|9.58,-23|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_72 · 1 Drive322_9|(-57,72)×0|35.2,-21.02|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_72 · 2 Drive323_12|(-57,72)×0|33.9,9.08|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_72 · 3 parked|(-57,72)×0|-34.53,10.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_73 · 1 Drive325_7|(-57,73)×0|35.2,-31.26|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_73 · 2 Drive326_9|(-57,73)×0|32.98,-13.03|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_73 · 3 Drive327_11|(-57,73)×0|30.56,6.91|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_73 · 4 Drive358_13|(-57,73)×0|-35.36,-35.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_74 · 1 parked|(-57,74)×0|10.77,15.66|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_75 · 1 Drive329_13|(-57,75)×0|35.2,-33.54|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_75 · 2 Drive331_17|(-57,75)×0|35.2,30.54|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_76 · 1 Drive333_11|(-57,76)×0|31.56,-30.59|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_76 · 2 Drive334_13|(-57,76)×0|30.15,10.34|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_77 · 1 Drive335_9|(-57,77)×0|35.2,-33.4|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_77 · 2 Drive336_11|(-57,77)×0|31.06,15.55|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_77 · 3 Drive337_13|(-57,77)×0|34.69,32.46|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_77 · 4 parked|(-57,77)×0|-10.77,-18.56|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_78 · 1 Drive338_9|(-57,78)×0|35.2,-24.4|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_78 · 2 Drive339_12|(-57,78)×0|30.48,25.39|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_78 · 3 Drive594_14|(-57,78)×0|-35.2,-21.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_78 · 4 Drive595_16|(-57,78)×0|-29.95,1.33|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_80 · 1 Drive453_4|(-57,80)×0|-35.2,-6.08|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_80 · 2 Drive454_6|(-57,80)×0|-35.01,22.02|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_80 · 3 Drive455_9|(-57,80)×0|-34.43,41.29|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_81 · 1 Drive456_8|(-57,81)×0|-34.48,-11.19|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_81 · 2 Drive457_10|(-57,81)×0|-35.12,8.01|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_81 · 3 parked|(-57,81)×0|18.83,10.77|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_82 · 1 Drive459_9|(-57,82)×0|-34.8,-18.11|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_82 · 2 parked|(-57,82)×0|-10.77,3.5|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_82 · 3 Drive461_15|(-57,82)×0|-34.43,31.99|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_83 · 1 parked|(-57,83)×0|-11.6,-41.14|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_83 · 2 parked|(-57,83)×0|-11.6,34.75|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_57_84 · 1 parked|(-57,84)×0|-10.77,-24.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_84 · 2 Drive467_9|(-57,84)×0|-34.36,1.93|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_84 · 3 Drive468_12|(-57,84)×0|-30.17,12.48|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_85 · 1 Drive469_4|(-57,85)×0|-34.38,-22.65|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_85 · 2 Drive470_6|(-57,85)×0|-34.54,-14.42|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_85 · 3 parked|(-57,85)×0|-10.44,21.69|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_86 · 1 Drive472_4|(-57,86)×0|-35.2,-21.53|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_86 · 2 parked|(-57,86)×0|-10.16,6.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_87 · 1 Drive475_4|(-57,87)×0|-34.96,-3.93|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_87 · 2 Drive476_7|(-57,87)×0|-34.8,9.87|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_87 · 3 Drive477_9|(-57,87)×0|-34.1,35.97|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_88 · 1 parked|(-57,88)×0|-11.6,15.89|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_88 · 2 parked|(-57,88)×0|-11.6,7.79|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_57_88 · 3 parked|(-57,88)×0|-10.77,38.73|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_64 · 1 Drive124_3|(-58,64)×0|-29.15,-13.42|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_64 · 2 Drive125_5|(-58,64)×0|-32.86,42.97|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_65 · 1 Drive126_5|(-58,65)×0|-33.53,-27.05|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_65 · 2 Drive127_7|(-58,65)×0|-30.74,0.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_65 · 3 Drive128_9|(-58,65)×0|-34.9,23.42|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_66 · 1 Drive129_5|(-58,66)×0|-29.52,-25|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_66 · 2 Drive132_12|(-58,66)×0|-34.54,35.26|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_67 · 1 Drive133_8|(-58,67)×0|-30.08,-38.26|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_67 · 2 Drive134_10|(-58,67)×0|-34.81,-19.07|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_67 · 3 Drive136_15|(-58,67)×0|-30.71,34.6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_67 · 4 Drive191_17|(-58,67)×0|5.42,35.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_68 · 1 Drive137_9|(-58,68)×0|-31.06,-35.74|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_68 · 2 Drive138_11|(-58,68)×0|-31.95,-0.15|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_68 · 3 Drive139_14|(-58,68)×0|-34.64,25.83|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_68 · 4 Drive140_16|(-58,68)×0|-30.92,39.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_69 · 1 parked|(-58,69)×0|-10.52,-41.32|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_58_70 · 1 Drive146_7|(-58,70)×0|-34.46,-26.53|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_70 · 2 parked|(-58,70)×0|-10.77,-2.01|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_71 · 1 Drive149_8|(-58,71)×0|-29.19,-27.1|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_71 · 2 Drive150_10|(-58,71)×0|-34.76,-8.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_71 · 3 Drive152_15|(-58,71)×0|-32.8,20.85|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_72 · 1 parked|(-58,72)×0|-11.6,-18.94|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_72 · 2 parked|(-58,72)×0|-11.6,-10.84|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_73 · 1 Drive355_7|(-58,73)×0|-18.63,-32.62|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_73 · 2 Drive356_10|(-58,73)×0|-3,-34.96|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_73 · 3 Drive357_13|(-58,73)×0|21.67,-33.03|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_75 · 1 Drive597_6|(-58,75)×0|35.2,-42.89|0|connected · open paving to street|
|oxgate_st_58_75 · 2 Drive598_9|(-58,75)×0|30.92,-5.11|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_75 · 3 Drive599_11|(-58,75)×0|35.2,23.78|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_75 · 4 Drive600_13|(-58,75)×0|35.2,32.88|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_76 · 1 Drive601_6|(-58,76)×0|34.55,-37.76|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_76 · 2 Drive602_8|(-58,76)×0|35.2,-13|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_76 · 3 Drive670_10|(-58,76)×0|-1.54,36.42|0|connected · paved link to oxgate_lane_station_street_east|
|oxgate_st_58_77 · 1 Drive603_6|(-58,77)×0|35.13,-29.14|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_77 · 2 Drive604_8|(-58,77)×0|35.2,-5.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_77 · 3 Drive605_10|(-58,77)×0|35.2,13.3|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_77 · 4 Drive606_12|(-58,77)×0|35.2,40.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_78 · 1 Drive607_4|(-58,78)×0|35.2,-39.29|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_78 · 2 Drive608_6|(-58,78)×0|35.2,-28.1|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_78 · 3 Drive609_8|(-58,78)×0|35.2,27.33|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_81 · 1 parked|(-58,81)×0|10.77,-25.8|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_58_81 · 2 Drive481_8|(-58,81)×0|35.2,10.85|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_58_82 · 1 Drive482_8|(-58,82)×0|34.91,-36.22|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_82 · 2 Drive483_11|(-58,82)×0|35.2,-8.08|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_82 · 3 parked|(-58,82)×0|10,28.82|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_83 · 1 parked|(-58,83)×0|10.77,16.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_83 · 2 Drive486_12|(-58,83)×0|35.2,31.32|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_83 · 3 Drive515_14|(-58,83)×0|-29.34,-29.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_84 · 1 Drive487_6|(-58,84)×0|30.87,-34.79|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_84 · 2 Drive488_8|(-58,84)×0|35.2,-17.61|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_84 · 3 parked|(-58,84)×0|10.77,2.87|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_85 · 1 parked|(-58,85)×0|11.6,-39.92|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_58_85 · 2 parked|(-58,85)×0|9.29,-0.54|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_58_86 · 1 parked|(-58,86)×0|11.54,-2.56|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_86 · 2 parked|(-58,86)×0|11.54,-10.66|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_87 · 1 Drive495_3|(-58,87)×0|35.2,-31.81|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_87 · 2 parked|(-58,87)×0|10.77,4.28|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_58_88 · 1 Drive497_5|(-58,88)×0|35.02,-36.11|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_58_88 · 2 Drive498_7|(-58,88)×0|35.2,-5.27|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_58_88 · 3 parked|(-58,88)×0|11.6,8.02|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_59_64 · 1 Drive158_5|(-59,64)×0|32.08,33.25|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_65 · 1 parked|(-59,65)×0|9.42,-21.67|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_65 · 2 parked|(-59,65)×0|9.42,-29.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_65 · 3 Drive160_9|(-59,65)×0|33.03,-12.01|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_66 · 1 Drive164_7|(-59,66)×0|30.33,-9.97|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_67 · 1 parked|(-59,67)×0|10.62,-41.82|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_59_67 · 2 parked|(-59,67)×0|9.29,-7.88|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_59_68 · 1 Drive168_7|(-59,68)×0|32.67,-15.87|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_68 · 2 parked|(-59,68)×0|8.65,27.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_68 · 3 Drive199_13|(-59,68)×0|-28.89,-35.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_69 · 1 parked|(-59,69)×0|7.51,-42.75|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_59_69 · 2 Drive171_9|(-59,69)×0|29.87,-18.33|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_59_70 · 1 Drive173_11|(-59,70)×0|34.2,-37.01|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_70 · 2 Drive174_13|(-59,70)×0|29.6,-8.02|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_70 · 3 Drive175_15|(-59,70)×0|29.77,13.21|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_70 · 4 Drive176_17|(-59,70)×0|35.2,25.4|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_71 · 1 parked|(-59,71)×0|8.53,-20.35|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_71 · 2 parked|(-59,71)×0|8.53,-28.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_71 · 3 parked|(-59,71)×0|7.79,-10.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_72 · 1 Drive179_9|(-59,72)×0|31.37,-33.6|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_72 · 2 Drive181_15|(-59,72)×0|33.72,-13.31|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_72 · 3 Drive183_19|(-59,72)×0|32.17,35.48|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_73 · 1 parked|(-59,73)×0|-5.29,-10.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_73 · 2 Drive353_7|(-59,73)×0|31.74,-30.83|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_59_83 · 1 Drive512_4|(-59,83)×0|-1.67,-30.92|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_59_83 · 2 Drive513_6|(-59,83)×0|6.35,-35.2|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_59_83 · 3 parked|(-59,83)×0|30.17,-10.77|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_60_66 · 1 Drive48_9|(-60,66)×0|-35.2,12|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_66 · 2 Drive49_11|(-60,66)×0|-30.92,26.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_67 · 1 parked|(-60,67)×0|-10.77,-17.34|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_60_67 · 2 parked|(-60,67)×0|-10.77,-25.44|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_60_67 · 3 parked|(-60,67)×0|-10.77,-7.33|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_60_68 · 1 Drive54_9|(-60,68)×0|-35.2,-33.81|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_68 · 2 Drive55_11|(-60,68)×0|-33.19,-4.1|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_68 · 3 Drive56_14|(-60,68)×0|-35.01,22.61|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_68 · 4 Drive196_16|(-60,68)×0|2.31,-34.71|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_69 · 1 parked|(-60,69)×0|-10.77,-28.8|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_60_69 · 2 parked|(-60,69)×0|-10.77,-36.9|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_60_69 · 3 Drive58_11|(-60,69)×0|-29.95,-15.79|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_60_70 · 1 parked|(-60,70)×0|-10.57,-22.13|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_60_70 · 2 parked|(-60,70)×0|-10.77,-6.24|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_60_71 · 1 Drive64_6|(-60,71)×0|-35.2,-23.13|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_71 · 2 Drive65_9|(-60,71)×0|-29.95,26.7|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_71 · 3 parked|(-60,71)×0|17.48,-8.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_72 · 1 parked|(-60,72)×0|-10.49,9.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_72 · 2 Drive340_8|(-60,72)×0|6.89,29.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_72 · 3 Drive341_10|(-60,72)×0|26.46,35.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_73 · 1 Drive67_7|(-60,73)×0|-35.08,-9.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_73 · 2 Drive68_9|(-60,73)×0|-35.13,16.37|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_73 · 3 Drive69_12|(-60,73)×0|-30.92,37.35|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_73 · 4 parked|(-60,73)×0|21.97,-10.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_60_74 · 1 Drive71_5|(-60,74)×0|-29.54,-22.22|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_66 · 1 parked|(-61,66)×0|11.6,-15.43|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_61_66 · 2 parked|(-61,66)×0|11.6,-26.23|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_61_67 · 1 parked|(-61,67)×0|10.77,-13.47|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_61_67 · 2 parked|(-61,67)×0|10.77,-21.57|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_61_68 · 1 Drive78_9|(-61,68)×0|33.2,-23.21|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_68 · 2 parked|(-61,68)×0|9.98,-0.44|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_69 · 1 parked|(-61,69)×0|10.77,-27.99|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_69 · 2 parked|(-61,69)×0|10.77,-19.89|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_69 · 3 Drive82_12|(-61,69)×0|35.2,13.57|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_70 · 1 parked|(-61,70)×0|10.77,-19.71|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_70 · 2 parked|(-61,70)×0|10.77,-27.81|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_70 · 3 Drive84_14|(-61,70)×0|30.92,-0.41|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_71 · 1 Drive86_9|(-61,71)×0|30.92,-27.4|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_61_71 · 2 parked|(-61,71)×0|10.77,4.42|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_61_71 · 3 parked|(-61,71)×0|10.77,-3.68|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_61_72 · 1 Drive89_10|(-61,72)×0|35.2,-23.09|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_72 · 2 Drive90_13|(-61,72)×0|34.82,8.98|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_72 · 3 Drive91_15|(-61,72)×0|35.2,35.25|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_72 · 4 Drive109_18|(-61,72)×0|-35.2,-9.95|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_73 · 1 parked|(-61,73)×0|11.6,-3.72|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_61_73 · 2 parked|(-61,73)×0|11.6,-11.82|0|blocked · fence across frontage; no clear alternative|
|oxgate_st_61_74 · 1 Drive96_6|(-61,74)×0|35.2,-25.56|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_61_75 · 1 Drive98_5|(-61,75)×0|29.95,6.69|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_67 · 1 Drive0_8|(-62,67)×0|-33.16,-33.35|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_67 · 2 Drive1_11|(-62,67)×0|-35.2,-19.42|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_67 · 3 Drive2_13|(-62,67)×0|-32.25,28.53|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_67 · 4 Drive184_16|(-62,67)×0|12.81,35.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_68 · 1 parked|(-62,68)×0|-10.77,-32.76|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_68 · 2 parked|(-62,68)×0|-10.77,-24.66|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_68 · 3 parked|(-62,68)×0|-10.64,13|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_69 · 1 Drive7_14|(-62,69)×0|-32.82,-31.19|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_69 · 2 Drive8_17|(-62,69)×0|-34.21,18.11|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_69 · 3 Drive112_21|(-62,69)×0|32.39,-32.17|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_70 · 1 Drive10_11|(-62,70)×0|-34.44,-11.8|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_70 · 2 Drive11_13|(-62,70)×0|-35.2,19.99|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_70 · 3 Drive116_18|(-62,70)×0|31.06,-25.12|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_71 · 1 Drive13_9|(-62,71)×0|-35.05,-42.21|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_71 · 2 parked|(-62,71)×0|-10.77,8.34|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_71 · 3 parked|(-62,71)×0|-10.77,0.24|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_72 · 1 Drive17_9|(-62,72)×0|-35.2,-36.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_72 · 2 parked|(-62,72)×0|-10.77,-11.19|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_72 · 3 parked|(-62,72)×0|-10.77,20.41|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_73 · 1 Drive20_6|(-62,73)×0|-34.74,-11.08|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_73 · 2 parked|(-62,73)×0|-11.6,36.58|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_62_73 · 3 parked|(-62,73)×0|-11.6,28.48|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_67 · 1 Drive23_10|(-63,67)×0|33.8,-28.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_67 · 2 Drive24_13|(-63,67)×0|30.42,-1.41|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_67 · 3 parked|(-63,67)×0|10.77,31.91|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_68 · 1 parked|(-63,68)×0|10.77,-38.11|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_68 · 2 parked|(-63,68)×0|10.77,-11.78|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_69 · 1 Drive32_12|(-63,69)×0|31.06,17.61|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_70 · 1 Drive33_8|(-63,70)×0|35.2,-21.55|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_70 · 2 Drive34_11|(-63,70)×0|30.92,-3.05|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_70 · 3 Drive35_13|(-63,70)×0|35.2,8.81|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_70 · 4 Drive36_15|(-63,70)×0|30.42,25.46|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_71 · 1 Drive38_9|(-63,71)×0|35.2,-37|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_71 · 2 parked|(-63,71)×0|10.33,-9.64|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_71 · 3 parked|(-63,71)×0|10.33,-1.54|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_72 · 1 parked|(-63,72)×0|10.73,-1.7|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_72 · 2 parked|(-63,72)×0|10.73,-12.5|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_72 · 3 Drive42_14|(-63,72)×0|34.69,18.45|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_73 · 1 Drive44_6|(-63,73)×0|32.87,-27.77|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_73 · 2 parked|(-63,73)×0|10.77,-9.99|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_63_73 · 3 Drive46_12|(-63,73)×0|35.2,15.86|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_64_71 · 1 Drive239_5|(-64,71)×0|-25.42,30.92|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_64_71 · 2 Drive240_7|(-64,71)×0|-7.49,35.2|0|blocked · painted walk across street frontage; no clear opening|
|oxgate_st_64_71 · 3 Drive242_12|(-64,71)×0|37.9,35.2|0|blocked · painted walk across street frontage; no clear opening|

### North Side

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|bungalows · 1 parked|(-7,-31)×3 (-6,-31)×2 (1,-31)×2 (2,-31)×3 (-7,-30)×1 (2,-30)×1 (-4,-29)×0 (-1,-29)×1 (-5,-28)×1 (-4,-28)×2 (-1,-28)×1 (0,-28)×0 (-7,-27)×3 (-4,-27)×0 (-1,-27)×2 (2,-27)×3 (-6,-25)×0 (1,-25)×0 (-7,-24)×1 (-6,-24)×0 (1,-24)×0 (2,-24)×3 (-4,-23)×2 (-1,-23)×3 (-5,-22)×1 (-4,-22)×1 (-1,-22)×2 (0,-22)×1 (-7,-20)×3 (-4,-20)×2 (-1,-20)×3 (2,-20)×2 (-5,-19)×1 (-4,-19)×2 (-1,-19)×0 (0,-19)×0 (-4,-17)×1 (-1,-17)×3 (-7,-16)×0 (2,-16)×2 (-5,-15)×0 (0,-15)×3|see results|0|(-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3 (-17,0) · blocked, uncut 39–43 m walk; no driveway<br>(-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2 (0,17) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1 (17,0) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0 (0,-17) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 2 parked|(-7,-31)×3 (-6,-31)×2 (1,-31)×2 (2,-31)×3 (-7,-30)×1 (2,-30)×1 (-4,-29)×0 (-1,-29)×1 (-5,-28)×1 (-4,-28)×2 (-1,-28)×1 (0,-28)×0 (-7,-27)×3 (-4,-27)×0 (-1,-27)×2 (2,-27)×3 (-6,-25)×0 (1,-25)×0 (-7,-24)×1 (-6,-24)×0 (1,-24)×0 (2,-24)×3 (-4,-23)×2 (-1,-23)×3 (-5,-22)×1 (-4,-22)×1 (-1,-22)×2 (0,-22)×1 (-7,-20)×3 (-4,-20)×2 (-1,-20)×3 (2,-20)×2 (-5,-19)×1 (-4,-19)×2 (-1,-19)×0 (0,-19)×0 (-4,-17)×1 (-1,-17)×3 (-7,-16)×0 (2,-16)×2 (-5,-15)×0 (0,-15)×3|see results|0|(-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3 (2.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2 (9.5,-2.8) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1 (-2.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0 (-9.5,2.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 3 parked|(-7,-31)×3 (-6,-31)×2 (1,-31)×2 (2,-31)×3 (-7,-30)×1 (2,-30)×1 (-4,-29)×0 (-1,-29)×1 (-5,-28)×1 (-4,-28)×2 (-1,-28)×1 (0,-28)×0 (-7,-27)×3 (-4,-27)×0 (-1,-27)×2 (2,-27)×3 (-6,-25)×0 (1,-25)×0 (-7,-24)×1 (-6,-24)×0 (1,-24)×0 (2,-24)×3 (-4,-23)×2 (-1,-23)×3 (-5,-22)×1 (-4,-22)×1 (-1,-22)×2 (0,-22)×1 (-7,-20)×3 (-4,-20)×2 (-1,-20)×3 (2,-20)×2 (-5,-19)×1 (-4,-19)×2 (-1,-19)×0 (0,-19)×0 (-4,-17)×1 (-1,-17)×3 (-7,-16)×0 (2,-16)×2 (-5,-15)×0 (0,-15)×3|see results|0|(-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3 (21.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2 (9.5,-21.8) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1 (-21.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0 (-9.5,21.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 4 parked|(-7,-31)×3 (-6,-31)×2 (1,-31)×2 (2,-31)×3 (-7,-30)×1 (2,-30)×1 (-4,-29)×0 (-1,-29)×1 (-5,-28)×1 (-4,-28)×2 (-1,-28)×1 (0,-28)×0 (-7,-27)×3 (-4,-27)×0 (-1,-27)×2 (2,-27)×3 (-6,-25)×0 (1,-25)×0 (-7,-24)×1 (-6,-24)×0 (1,-24)×0 (2,-24)×3 (-4,-23)×2 (-1,-23)×3 (-5,-22)×1 (-4,-22)×1 (-1,-22)×2 (0,-22)×1 (-7,-20)×3 (-4,-20)×2 (-1,-20)×3 (2,-20)×2 (-5,-19)×1 (-4,-19)×2 (-1,-19)×0 (0,-19)×0 (-4,-17)×1 (-1,-17)×3 (-7,-16)×0 (2,-16)×2 (-5,-15)×0 (0,-15)×3|see results|0|(-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3 (-16.2,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2 (-9.5,16.2) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1 (16.2,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0 (9.5,-16.2) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 5 parked|(-7,-31)×3 (-6,-31)×2 (1,-31)×2 (2,-31)×3 (-7,-30)×1 (2,-30)×1 (-4,-29)×0 (-1,-29)×1 (-5,-28)×1 (-4,-28)×2 (-1,-28)×1 (0,-28)×0 (-7,-27)×3 (-4,-27)×0 (-1,-27)×2 (2,-27)×3 (-6,-25)×0 (1,-25)×0 (-7,-24)×1 (-6,-24)×0 (1,-24)×0 (2,-24)×3 (-4,-23)×2 (-1,-23)×3 (-5,-22)×1 (-4,-22)×1 (-1,-22)×2 (0,-22)×1 (-7,-20)×3 (-4,-20)×2 (-1,-20)×3 (2,-20)×2 (-5,-19)×1 (-4,-19)×2 (-1,-19)×0 (0,-19)×0 (-4,-17)×1 (-1,-17)×3 (-7,-16)×0 (2,-16)×2 (-5,-15)×0 (0,-15)×3|see results|0|(-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3 (2.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2 (-9.5,-2.8) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1 (-2.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0 (9.5,2.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 6 parked|(-7,-31)×3 (-6,-31)×2 (1,-31)×2 (2,-31)×3 (-7,-30)×1 (2,-30)×1 (-4,-29)×0 (-1,-29)×1 (-5,-28)×1 (-4,-28)×2 (-1,-28)×1 (0,-28)×0 (-7,-27)×3 (-4,-27)×0 (-1,-27)×2 (2,-27)×3 (-6,-25)×0 (1,-25)×0 (-7,-24)×1 (-6,-24)×0 (1,-24)×0 (2,-24)×3 (-4,-23)×2 (-1,-23)×3 (-5,-22)×1 (-4,-22)×1 (-1,-22)×2 (0,-22)×1 (-7,-20)×3 (-4,-20)×2 (-1,-20)×3 (2,-20)×2 (-5,-19)×1 (-4,-19)×2 (-1,-19)×0 (0,-19)×0 (-4,-17)×1 (-1,-17)×3 (-7,-16)×0 (2,-16)×2 (-5,-15)×0 (0,-15)×3|see results|0|(-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3 (21.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2 (-9.5,-21.8) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1 (-21.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0 (9.5,21.8) · blocked, uncut 39–43 m walk; no driveway|
|houses · 1 parked|(-5,-31)×2 (-4,-31)×1 (-1,-31)×2 (0,-31)×3 (-5,-30)×1 (-4,-30)×3 (-1,-30)×2 (0,-30)×1 (-7,-29)×0 (-5,-29)×3 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (2,-29)×3 (-7,-28)×0 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-6,-26)×0 (-4,-26)×1 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (1,-26)×0 (2,-26)×3 (-7,-25)×3 (-4,-25)×1 (-1,-25)×3 (2,-25)×1 (-5,-24)×2 (-4,-24)×0 (-1,-24)×3 (0,-24)×2 (-5,-23)×2 (0,-23)×1 (-7,-22)×2 (-6,-22)×1 (1,-22)×1 (2,-22)×0 (-7,-21)×0 (-6,-21)×1 (-4,-21)×2 (-1,-21)×2 (1,-21)×0 (2,-21)×1 (-6,-20)×3 (-5,-20)×2 (0,-20)×2 (1,-20)×0 (-7,-19)×2 (-6,-19)×3 (1,-19)×1 (2,-19)×2 (-7,-18)×3 (-5,-18)×1 (-4,-18)×1 (-1,-18)×0 (0,-18)×2 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (0,-17)×1 (2,-17)×1 (-6,-16)×0 (-5,-16)×0 (-4,-16)×3 (-1,-16)×0 (0,-16)×2 (1,-16)×1 (-7,-15)×2 (-6,-15)×3 (-3,-15)×3 (-2,-15)×1 (1,-15)×2 (2,-15)×2 (-5,-14)×1 (-4,-14)×0 (-1,-14)×1 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-1,-13)×0 (0,-13)×2|see results|0|(-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2 (4,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1 (30.5,-4) · blocked, uncut 39–43 m walk; no driveway<br>(0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-30.5,4) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0 (-4,-30.5) · blocked, uncut 39–43 m walk; no driveway|
|houses · 2 parked|(-5,-31)×2 (-4,-31)×1 (-1,-31)×2 (0,-31)×3 (-5,-30)×1 (-4,-30)×3 (-1,-30)×2 (0,-30)×1 (-7,-29)×0 (-5,-29)×3 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (2,-29)×3 (-7,-28)×0 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-6,-26)×0 (-4,-26)×1 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (1,-26)×0 (2,-26)×3 (-7,-25)×3 (-4,-25)×1 (-1,-25)×3 (2,-25)×1 (-5,-24)×2 (-4,-24)×0 (-1,-24)×3 (0,-24)×2 (-5,-23)×2 (0,-23)×1 (-7,-22)×2 (-6,-22)×1 (1,-22)×1 (2,-22)×0 (-7,-21)×0 (-6,-21)×1 (-4,-21)×2 (-1,-21)×2 (1,-21)×0 (2,-21)×1 (-6,-20)×3 (-5,-20)×2 (0,-20)×2 (1,-20)×0 (-7,-19)×2 (-6,-19)×3 (1,-19)×1 (2,-19)×2 (-7,-18)×3 (-5,-18)×1 (-4,-18)×1 (-1,-18)×0 (0,-18)×2 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (0,-17)×1 (2,-17)×1 (-6,-16)×0 (-5,-16)×0 (-4,-16)×3 (-1,-16)×0 (0,-16)×2 (1,-16)×1 (-7,-15)×2 (-6,-15)×3 (-3,-15)×3 (-2,-15)×1 (1,-15)×2 (2,-15)×2 (-5,-14)×1 (-4,-14)×0 (-1,-14)×1 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-1,-13)×0 (0,-13)×2|see results|0|(-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2 (-15,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1 (30.5,15) · blocked, uncut 39–43 m walk; no driveway<br>(0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-30.5,-15) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0 (15,-30.5) · blocked, uncut 39–43 m walk; no driveway|
|houses · 3 parked|(-5,-31)×2 (-4,-31)×1 (-1,-31)×2 (0,-31)×3 (-5,-30)×1 (-4,-30)×3 (-1,-30)×2 (0,-30)×1 (-7,-29)×0 (-5,-29)×3 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (2,-29)×3 (-7,-28)×0 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-6,-26)×0 (-4,-26)×1 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (1,-26)×0 (2,-26)×3 (-7,-25)×3 (-4,-25)×1 (-1,-25)×3 (2,-25)×1 (-5,-24)×2 (-4,-24)×0 (-1,-24)×3 (0,-24)×2 (-5,-23)×2 (0,-23)×1 (-7,-22)×2 (-6,-22)×1 (1,-22)×1 (2,-22)×0 (-7,-21)×0 (-6,-21)×1 (-4,-21)×2 (-1,-21)×2 (1,-21)×0 (2,-21)×1 (-6,-20)×3 (-5,-20)×2 (0,-20)×2 (1,-20)×0 (-7,-19)×2 (-6,-19)×3 (1,-19)×1 (2,-19)×2 (-7,-18)×3 (-5,-18)×1 (-4,-18)×1 (-1,-18)×0 (0,-18)×2 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (0,-17)×1 (2,-17)×1 (-6,-16)×0 (-5,-16)×0 (-4,-16)×3 (-1,-16)×0 (0,-16)×2 (1,-16)×1 (-7,-15)×2 (-6,-15)×3 (-3,-15)×3 (-2,-15)×1 (1,-15)×2 (2,-15)×2 (-5,-14)×1 (-4,-14)×0 (-1,-14)×1 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-1,-13)×0 (0,-13)×2|see results|0|(-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2 (-34,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1 (30.5,34) · blocked, uncut 39–43 m walk; no driveway<br>(0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-30.5,-34) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0 (34,-30.5) · blocked, uncut 39–43 m walk; no driveway|
|houses · 4 parked|(-5,-31)×2 (-4,-31)×1 (-1,-31)×2 (0,-31)×3 (-5,-30)×1 (-4,-30)×3 (-1,-30)×2 (0,-30)×1 (-7,-29)×0 (-5,-29)×3 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (2,-29)×3 (-7,-28)×0 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-6,-26)×0 (-4,-26)×1 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (1,-26)×0 (2,-26)×3 (-7,-25)×3 (-4,-25)×1 (-1,-25)×3 (2,-25)×1 (-5,-24)×2 (-4,-24)×0 (-1,-24)×3 (0,-24)×2 (-5,-23)×2 (0,-23)×1 (-7,-22)×2 (-6,-22)×1 (1,-22)×1 (2,-22)×0 (-7,-21)×0 (-6,-21)×1 (-4,-21)×2 (-1,-21)×2 (1,-21)×0 (2,-21)×1 (-6,-20)×3 (-5,-20)×2 (0,-20)×2 (1,-20)×0 (-7,-19)×2 (-6,-19)×3 (1,-19)×1 (2,-19)×2 (-7,-18)×3 (-5,-18)×1 (-4,-18)×1 (-1,-18)×0 (0,-18)×2 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (0,-17)×1 (2,-17)×1 (-6,-16)×0 (-5,-16)×0 (-4,-16)×3 (-1,-16)×0 (0,-16)×2 (1,-16)×1 (-7,-15)×2 (-6,-15)×3 (-3,-15)×3 (-2,-15)×1 (1,-15)×2 (2,-15)×2 (-5,-14)×1 (-4,-14)×0 (-1,-14)×1 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-1,-13)×0 (0,-13)×2|see results|0|(-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2 (23,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1 (-30.5,-23) · blocked, uncut 39–43 m walk; no driveway<br>(0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (30.5,23) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0 (-23,30.5) · blocked, uncut 39–43 m walk; no driveway|
|houses · 5 parked|(-5,-31)×2 (-4,-31)×1 (-1,-31)×2 (0,-31)×3 (-5,-30)×1 (-4,-30)×3 (-1,-30)×2 (0,-30)×1 (-7,-29)×0 (-5,-29)×3 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (2,-29)×3 (-7,-28)×0 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-6,-26)×0 (-4,-26)×1 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (1,-26)×0 (2,-26)×3 (-7,-25)×3 (-4,-25)×1 (-1,-25)×3 (2,-25)×1 (-5,-24)×2 (-4,-24)×0 (-1,-24)×3 (0,-24)×2 (-5,-23)×2 (0,-23)×1 (-7,-22)×2 (-6,-22)×1 (1,-22)×1 (2,-22)×0 (-7,-21)×0 (-6,-21)×1 (-4,-21)×2 (-1,-21)×2 (1,-21)×0 (2,-21)×1 (-6,-20)×3 (-5,-20)×2 (0,-20)×2 (1,-20)×0 (-7,-19)×2 (-6,-19)×3 (1,-19)×1 (2,-19)×2 (-7,-18)×3 (-5,-18)×1 (-4,-18)×1 (-1,-18)×0 (0,-18)×2 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (0,-17)×1 (2,-17)×1 (-6,-16)×0 (-5,-16)×0 (-4,-16)×3 (-1,-16)×0 (0,-16)×2 (1,-16)×1 (-7,-15)×2 (-6,-15)×3 (-3,-15)×3 (-2,-15)×1 (1,-15)×2 (2,-15)×2 (-5,-14)×1 (-4,-14)×0 (-1,-14)×1 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-1,-13)×0 (0,-13)×2|see results|0|(-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2 (4,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1 (-30.5,-4) · blocked, uncut 39–43 m walk; no driveway<br>(0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (30.5,4) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0 (-4,30.5) · blocked, uncut 39–43 m walk; no driveway|
|houses · 6 parked|(-5,-31)×2 (-4,-31)×1 (-1,-31)×2 (0,-31)×3 (-5,-30)×1 (-4,-30)×3 (-1,-30)×2 (0,-30)×1 (-7,-29)×0 (-5,-29)×3 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (2,-29)×3 (-7,-28)×0 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-6,-26)×0 (-4,-26)×1 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (1,-26)×0 (2,-26)×3 (-7,-25)×3 (-4,-25)×1 (-1,-25)×3 (2,-25)×1 (-5,-24)×2 (-4,-24)×0 (-1,-24)×3 (0,-24)×2 (-5,-23)×2 (0,-23)×1 (-7,-22)×2 (-6,-22)×1 (1,-22)×1 (2,-22)×0 (-7,-21)×0 (-6,-21)×1 (-4,-21)×2 (-1,-21)×2 (1,-21)×0 (2,-21)×1 (-6,-20)×3 (-5,-20)×2 (0,-20)×2 (1,-20)×0 (-7,-19)×2 (-6,-19)×3 (1,-19)×1 (2,-19)×2 (-7,-18)×3 (-5,-18)×1 (-4,-18)×1 (-1,-18)×0 (0,-18)×2 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (0,-17)×1 (2,-17)×1 (-6,-16)×0 (-5,-16)×0 (-4,-16)×3 (-1,-16)×0 (0,-16)×2 (1,-16)×1 (-7,-15)×2 (-6,-15)×3 (-3,-15)×3 (-2,-15)×1 (1,-15)×2 (2,-15)×2 (-5,-14)×1 (-4,-14)×0 (-1,-14)×1 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-1,-13)×0 (0,-13)×2|see results|0|(-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2 (-15,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1 (-30.5,15) · blocked, uncut 39–43 m walk; no driveway<br>(0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (30.5,-15) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0 (15,30.5) · blocked, uncut 39–43 m walk; no driveway|
|houses · 7 parked|(-5,-31)×2 (-4,-31)×1 (-1,-31)×2 (0,-31)×3 (-5,-30)×1 (-4,-30)×3 (-1,-30)×2 (0,-30)×1 (-7,-29)×0 (-5,-29)×3 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (2,-29)×3 (-7,-28)×0 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-6,-26)×0 (-4,-26)×1 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (1,-26)×0 (2,-26)×3 (-7,-25)×3 (-4,-25)×1 (-1,-25)×3 (2,-25)×1 (-5,-24)×2 (-4,-24)×0 (-1,-24)×3 (0,-24)×2 (-5,-23)×2 (0,-23)×1 (-7,-22)×2 (-6,-22)×1 (1,-22)×1 (2,-22)×0 (-7,-21)×0 (-6,-21)×1 (-4,-21)×2 (-1,-21)×2 (1,-21)×0 (2,-21)×1 (-6,-20)×3 (-5,-20)×2 (0,-20)×2 (1,-20)×0 (-7,-19)×2 (-6,-19)×3 (1,-19)×1 (2,-19)×2 (-7,-18)×3 (-5,-18)×1 (-4,-18)×1 (-1,-18)×0 (0,-18)×2 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (0,-17)×1 (2,-17)×1 (-6,-16)×0 (-5,-16)×0 (-4,-16)×3 (-1,-16)×0 (0,-16)×2 (1,-16)×1 (-7,-15)×2 (-6,-15)×3 (-3,-15)×3 (-2,-15)×1 (1,-15)×2 (2,-15)×2 (-5,-14)×1 (-4,-14)×0 (-1,-14)×1 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (-1,-13)×0 (0,-13)×2|see results|0|(-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2 (-34,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1 (-30.5,34) · blocked, uncut 39–43 m walk; no driveway<br>(0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3 (30.5,-34) · blocked, uncut 39–43 m walk; no driveway<br>(-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0 (34,30.5) · blocked, uncut 39–43 m walk; no driveway|
|estate · 1 rows|(-6,-30)×0 (1,-30)×0 (-6,-29)×2 (1,-29)×3 (-5,-26)×2 (0,-26)×1 (-5,-25)×0 (0,-25)×1 (-7,-23)×2 (-6,-23)×1 (1,-23)×1 (2,-23)×3 (-5,-21)×0 (0,-21)×2 (-6,-18)×1 (1,-18)×0 (-6,-17)×0 (1,-17)×0 (-4,-15)×1 (-1,-15)×0|see results|10|(-6,-30)×0 (1,-30)×0 (-5,-25)×0 (-5,-21)×0 (1,-18)×0 (-6,-17)×0 (1,-17)×0 (-1,-15)×0 (20,31) · blocked, uncut 39–43 m walk; no driveway<br>(-6,-29)×2 (-5,-26)×2 (-7,-23)×2 (0,-21)×2 (-20,-31) · blocked, uncut 39–43 m walk; no driveway<br>(1,-29)×3 (2,-23)×3 (31,-20) · blocked, uncut 39–43 m walk; no driveway<br>(0,-26)×1 (0,-25)×1 (-6,-23)×1 (1,-23)×1 (-6,-18)×1 (-4,-15)×1 (-31,20) · blocked, uncut 39–43 m walk; no driveway|
|sports_ground · 1 parked|(-3,-28)×1 (-2,-28)×0 (-3,-16)×1 (-2,-16)×3|see results|0|(-3,-28)×1 (-3,-16)×1 (-34,10) · blocked, uncut 39–43 m walk; no driveway<br>(-2,-28)×0 (10,34) · blocked, uncut 39–43 m walk; no driveway<br>(-2,-16)×3 (34,-10) · blocked, uncut 39–43 m walk; no driveway|
|sports_ground · 2 parked|(-3,-28)×1 (-2,-28)×0 (-3,-16)×1 (-2,-16)×3|see results|0|(-3,-28)×1 (-3,-16)×1 (-34,30) · blocked, uncut 39–43 m walk; no driveway<br>(-2,-28)×0 (30,34) · blocked, uncut 39–43 m walk; no driveway<br>(-2,-16)×3 (34,-30) · blocked, uncut 39–43 m walk; no driveway|
|school · 1 parked|(-3,-27)×3 (-2,-27)×1 (-3,-19)×3 (-2,-19)×1|see results|0|(-3,-27)×3 (-3,-19)×3 (39.5,2) · blocked, uncut 39–43 m walk; no driveway<br>(-2,-27)×1 (-2,-19)×1 (-39.5,-2) · blocked, uncut 39–43 m walk; no driveway|
|shops · 1 rows|(-3,-25)×3 (-3,-24)×3 (-2,-24)×2 (-3,-21)×1 (-2,-21)×0 (-3,-20)×3 (-3,-14)×2 (-2,-14)×2 (-6,-13)×1 (-3,-13)×3 (-2,-13)×1 (1,-13)×3 (-5,-12)×1 (-3,-12)×2 (-2,-12)×2 (0,-12)×1 (-7,-11)×1 (-4,-11)×1 (-1,-11)×1 (2,-11)×0 (-6,-10)×3 (-4,-10)×3 (-3,-10)×0 (-2,-10)×0 (-1,-10)×2 (1,-10)×0|0,0|24|blocked · uncut 39–43 m walk; no driveway|
|filling_station · 1 rows|(-2,-25)×1|-19.5,26|12|blocked · uncut 39–43 m walk; no driveway|
|village_green · 1 parked|(-3,-23)×3 (-2,-23)×3 (-3,-22)×0 (-2,-22)×2|see results|0|(-3,-23)×3 (-2,-23)×3 (-14,-31.5) · blocked, uncut 39–43 m walk; no driveway<br>(-3,-22)×0 (31.5,-14) · blocked, uncut 39–43 m walk; no driveway<br>(-2,-22)×2 (-31.5,14) · blocked, uncut 39–43 m walk; no driveway|
|retail · 1 rows|(-2,-20)×1 (-3,-11)×3 (-2,-11)×3|see results|27|(-2,-20)×1 (-23,-4.5) · blocked, uncut 39–43 m walk; no driveway<br>(-3,-11)×3 (-2,-11)×3 (23,4.5) · blocked, uncut 39–43 m walk; no driveway|
|terrace · 1 parked|(-7,-14)×0 (-6,-14)×2 (1,-14)×2 (2,-14)×1 (-7,-13)×0 (2,-13)×1 (-7,-12)×2 (-6,-12)×0 (-4,-12)×0 (-1,-12)×2 (1,-12)×3 (2,-12)×2 (-6,-11)×1 (-5,-11)×2 (0,-11)×3 (1,-11)×3 (-7,-10)×1 (-5,-10)×3 (0,-10)×2 (2,-10)×2|see results|0|(-7,-14)×0 (-7,-13)×0 (-6,-12)×0 (-4,-12)×0 (-22,9) · blocked, uncut 39–43 m walk; no driveway<br>(-6,-14)×2 (1,-14)×2 (-7,-12)×2 (-1,-12)×2 (2,-12)×2 (-5,-11)×2 (0,-10)×2 (2,-10)×2 (22,-9) · blocked, uncut 39–43 m walk; no driveway<br>(2,-14)×1 (2,-13)×1 (-6,-11)×1 (-7,-10)×1 (-9,-22) · blocked, uncut 39–43 m walk; no driveway<br>(1,-12)×3 (0,-11)×3 (1,-11)×3 (-5,-10)×3 (9,22) · blocked, uncut 39–43 m walk; no driveway|
|terrace · 2 parked|(-7,-14)×0 (-6,-14)×2 (1,-14)×2 (2,-14)×1 (-7,-13)×0 (2,-13)×1 (-7,-12)×2 (-6,-12)×0 (-4,-12)×0 (-1,-12)×2 (1,-12)×3 (2,-12)×2 (-6,-11)×1 (-5,-11)×2 (0,-11)×3 (1,-11)×3 (-7,-10)×1 (-5,-10)×3 (0,-10)×2 (2,-10)×2|see results|0|(-7,-14)×0 (-7,-13)×0 (-6,-12)×0 (-4,-12)×0 (22,-9) · blocked, uncut 39–43 m walk; no driveway<br>(-6,-14)×2 (1,-14)×2 (-7,-12)×2 (-1,-12)×2 (2,-12)×2 (-5,-11)×2 (0,-10)×2 (2,-10)×2 (-22,9) · blocked, uncut 39–43 m walk; no driveway<br>(2,-14)×1 (2,-13)×1 (-6,-11)×1 (-7,-10)×1 (9,22) · blocked, uncut 39–43 m walk; no driveway<br>(1,-12)×3 (0,-11)×3 (1,-11)×3 (-5,-10)×3 (-9,-22) · blocked, uncut 39–43 m walk; no driveway|

### North East

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|bungalows · 1 parked|(7,-31)×2 (8,-31)×3 (7,-30)×3 (10,-29)×2 (8,-28)×2 (9,-28)×2 (9,-27)×1 (10,-27)×0 (8,-26)×0 (8,-25)×2 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (10,-23)×1 (17,-23)×3 (8,-22)×0 (18,-22)×0 (8,-21)×0 (13,-21)×1 (18,-21)×0 (10,-20)×3 (13,-20)×3 (10,-19)×1 (17,-19)×0 (9,-18)×0 (18,-18)×3 (9,-17)×3 (11,-17)×2 (18,-17)×3 (8,-16)×3 (10,-16)×2 (8,-15)×3 (10,-15)×3 (13,-15)×2 (18,-15)×3 (9,-14)×1 (10,-14)×0 (9,-13)×1 (10,-13)×0 (16,-13)×1 (11,-12)×1 (17,-12)×1 (18,-11)×2 (18,-10)×3|see results|0|(7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2 (0,17) · blocked, uncut 39–43 m walk; no driveway<br>(8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3 (-17,0) · blocked, uncut 39–43 m walk; no driveway<br>(9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1 (17,0) · blocked, uncut 39–43 m walk; no driveway<br>(10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0 (0,-17) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 2 parked|(7,-31)×2 (8,-31)×3 (7,-30)×3 (10,-29)×2 (8,-28)×2 (9,-28)×2 (9,-27)×1 (10,-27)×0 (8,-26)×0 (8,-25)×2 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (10,-23)×1 (17,-23)×3 (8,-22)×0 (18,-22)×0 (8,-21)×0 (13,-21)×1 (18,-21)×0 (10,-20)×3 (13,-20)×3 (10,-19)×1 (17,-19)×0 (9,-18)×0 (18,-18)×3 (9,-17)×3 (11,-17)×2 (18,-17)×3 (8,-16)×3 (10,-16)×2 (8,-15)×3 (10,-15)×3 (13,-15)×2 (18,-15)×3 (9,-14)×1 (10,-14)×0 (9,-13)×1 (10,-13)×0 (16,-13)×1 (11,-12)×1 (17,-12)×1 (18,-11)×2 (18,-10)×3|see results|0|(7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2 (9.5,-2.8) · blocked, uncut 39–43 m walk; no driveway<br>(8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3 (2.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1 (-2.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0 (-9.5,2.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 3 parked|(7,-31)×2 (8,-31)×3 (7,-30)×3 (10,-29)×2 (8,-28)×2 (9,-28)×2 (9,-27)×1 (10,-27)×0 (8,-26)×0 (8,-25)×2 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (10,-23)×1 (17,-23)×3 (8,-22)×0 (18,-22)×0 (8,-21)×0 (13,-21)×1 (18,-21)×0 (10,-20)×3 (13,-20)×3 (10,-19)×1 (17,-19)×0 (9,-18)×0 (18,-18)×3 (9,-17)×3 (11,-17)×2 (18,-17)×3 (8,-16)×3 (10,-16)×2 (8,-15)×3 (10,-15)×3 (13,-15)×2 (18,-15)×3 (9,-14)×1 (10,-14)×0 (9,-13)×1 (10,-13)×0 (16,-13)×1 (11,-12)×1 (17,-12)×1 (18,-11)×2 (18,-10)×3|see results|0|(7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2 (9.5,-21.8) · blocked, uncut 39–43 m walk; no driveway<br>(8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3 (21.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1 (-21.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0 (-9.5,21.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 4 parked|(7,-31)×2 (8,-31)×3 (7,-30)×3 (10,-29)×2 (8,-28)×2 (9,-28)×2 (9,-27)×1 (10,-27)×0 (8,-26)×0 (8,-25)×2 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (10,-23)×1 (17,-23)×3 (8,-22)×0 (18,-22)×0 (8,-21)×0 (13,-21)×1 (18,-21)×0 (10,-20)×3 (13,-20)×3 (10,-19)×1 (17,-19)×0 (9,-18)×0 (18,-18)×3 (9,-17)×3 (11,-17)×2 (18,-17)×3 (8,-16)×3 (10,-16)×2 (8,-15)×3 (10,-15)×3 (13,-15)×2 (18,-15)×3 (9,-14)×1 (10,-14)×0 (9,-13)×1 (10,-13)×0 (16,-13)×1 (11,-12)×1 (17,-12)×1 (18,-11)×2 (18,-10)×3|see results|0|(7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2 (-9.5,16.2) · blocked, uncut 39–43 m walk; no driveway<br>(8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3 (-16.2,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1 (16.2,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0 (9.5,-16.2) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 5 parked|(7,-31)×2 (8,-31)×3 (7,-30)×3 (10,-29)×2 (8,-28)×2 (9,-28)×2 (9,-27)×1 (10,-27)×0 (8,-26)×0 (8,-25)×2 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (10,-23)×1 (17,-23)×3 (8,-22)×0 (18,-22)×0 (8,-21)×0 (13,-21)×1 (18,-21)×0 (10,-20)×3 (13,-20)×3 (10,-19)×1 (17,-19)×0 (9,-18)×0 (18,-18)×3 (9,-17)×3 (11,-17)×2 (18,-17)×3 (8,-16)×3 (10,-16)×2 (8,-15)×3 (10,-15)×3 (13,-15)×2 (18,-15)×3 (9,-14)×1 (10,-14)×0 (9,-13)×1 (10,-13)×0 (16,-13)×1 (11,-12)×1 (17,-12)×1 (18,-11)×2 (18,-10)×3|see results|0|(7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2 (-9.5,-2.8) · blocked, uncut 39–43 m walk; no driveway<br>(8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3 (2.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1 (-2.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0 (9.5,2.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 6 parked|(7,-31)×2 (8,-31)×3 (7,-30)×3 (10,-29)×2 (8,-28)×2 (9,-28)×2 (9,-27)×1 (10,-27)×0 (8,-26)×0 (8,-25)×2 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (10,-23)×1 (17,-23)×3 (8,-22)×0 (18,-22)×0 (8,-21)×0 (13,-21)×1 (18,-21)×0 (10,-20)×3 (13,-20)×3 (10,-19)×1 (17,-19)×0 (9,-18)×0 (18,-18)×3 (9,-17)×3 (11,-17)×2 (18,-17)×3 (8,-16)×3 (10,-16)×2 (8,-15)×3 (10,-15)×3 (13,-15)×2 (18,-15)×3 (9,-14)×1 (10,-14)×0 (9,-13)×1 (10,-13)×0 (16,-13)×1 (11,-12)×1 (17,-12)×1 (18,-11)×2 (18,-10)×3|see results|0|(7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2 (-9.5,-21.8) · blocked, uncut 39–43 m walk; no driveway<br>(8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3 (21.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1 (-21.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0 (9.5,21.8) · blocked, uncut 39–43 m walk; no driveway|
|estate · 1 rows|(8,-30)×2 (9,-30)×3 (10,-30)×1 (8,-29)×0 (9,-29)×3 (13,-29)×1 (14,-29)×1 (14,-28)×2 (17,-27)×2 (18,-27)×2 (17,-26)×2 (18,-26)×0 (18,-25)×0 (9,-24)×0 (18,-24)×0 (9,-23)×1 (18,-23)×2 (10,-22)×2 (10,-21)×1 (8,-20)×1 (9,-20)×2 (8,-19)×0 (9,-19)×0 (12,-17)×3 (13,-17)×1 (11,-16)×0 (12,-16)×0 (12,-15)×0 (11,-14)×2 (11,-13)×0|see results|10|(8,-30)×2 (14,-28)×2 (17,-27)×2 (18,-27)×2 (17,-26)×2 (18,-23)×2 (10,-22)×2 (9,-20)×2 (11,-14)×2 (-20,-31) · blocked, uncut 39–43 m walk; no driveway<br>(9,-30)×3 (9,-29)×3 (12,-17)×3 (31,-20) · blocked, uncut 39–43 m walk; no driveway<br>(10,-30)×1 (13,-29)×1 (14,-29)×1 (9,-23)×1 (10,-21)×1 (8,-20)×1 (13,-17)×1 (-31,20) · blocked, uncut 39–43 m walk; no driveway<br>(8,-29)×0 (18,-26)×0 (18,-25)×0 (9,-24)×0 (18,-24)×0 (8,-19)×0 (9,-19)×0 (11,-16)×0 (12,-16)×0 (12,-15)×0 (11,-13)×0 (20,31) · blocked, uncut 39–43 m walk; no driveway|
|warehouses · 1 rows|(7,-29)×3 (7,-28)×0 (7,-27)×2 (7,-26)×3 (7,-23)×3 (7,-22)×3 (7,-21)×0 (7,-18)×0 (7,-17)×3 (7,-16)×0 (7,-13)×1 (7,-12)×0 (8,-12)×3 (7,-11)×3 (8,-11)×2 (7,-10)×2|see results|12|(7,-29)×3 (7,-26)×3 (7,-23)×3 (7,-22)×3 (7,-17)×3 (8,-12)×3 (7,-11)×3 (4.5,0) · blocked, uncut 39–43 m walk; no driveway<br>(7,-28)×0 (7,-21)×0 (7,-18)×0 (7,-16)×0 (7,-12)×0 (0,4.5) · blocked, uncut 39–43 m walk; no driveway<br>(7,-27)×2 (8,-11)×2 (7,-10)×2 (0,-4.5) · blocked, uncut 39–43 m walk; no driveway<br>(7,-13)×1 (-4.5,0) · blocked, uncut 39–43 m walk; no driveway|
|houses · 1 parked|(10,-28)×2 (11,-28)×1 (8,-27)×0 (9,-26)×2 (10,-26)×3 (9,-25)×1 (8,-24)×3 (8,-23)×0 (9,-22)×1 (17,-22)×3 (9,-21)×3 (11,-21)×2 (12,-21)×1 (17,-21)×1 (11,-20)×3 (12,-20)×0 (17,-20)×3 (18,-20)×2 (18,-19)×3 (8,-18)×2 (10,-18)×3 (8,-17)×1 (10,-17)×1 (9,-16)×2 (13,-16)×2 (18,-16)×3 (9,-15)×1 (11,-15)×0 (8,-14)×2 (12,-14)×3 (18,-14)×1 (8,-13)×3 (12,-13)×1 (17,-13)×0 (18,-13)×2 (9,-12)×0 (10,-12)×1 (16,-12)×0 (18,-12)×3 (17,-11)×0|see results|0|(10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2 (4,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1 (30.5,-4) · blocked, uncut 39–43 m walk; no driveway<br>(8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0 (-4,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3 (-30.5,4) · blocked, uncut 39–43 m walk; no driveway|
|houses · 2 parked|(10,-28)×2 (11,-28)×1 (8,-27)×0 (9,-26)×2 (10,-26)×3 (9,-25)×1 (8,-24)×3 (8,-23)×0 (9,-22)×1 (17,-22)×3 (9,-21)×3 (11,-21)×2 (12,-21)×1 (17,-21)×1 (11,-20)×3 (12,-20)×0 (17,-20)×3 (18,-20)×2 (18,-19)×3 (8,-18)×2 (10,-18)×3 (8,-17)×1 (10,-17)×1 (9,-16)×2 (13,-16)×2 (18,-16)×3 (9,-15)×1 (11,-15)×0 (8,-14)×2 (12,-14)×3 (18,-14)×1 (8,-13)×3 (12,-13)×1 (17,-13)×0 (18,-13)×2 (9,-12)×0 (10,-12)×1 (16,-12)×0 (18,-12)×3 (17,-11)×0|see results|0|(10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2 (-15,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1 (30.5,15) · blocked, uncut 39–43 m walk; no driveway<br>(8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0 (15,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3 (-30.5,-15) · blocked, uncut 39–43 m walk; no driveway|
|houses · 3 parked|(10,-28)×2 (11,-28)×1 (8,-27)×0 (9,-26)×2 (10,-26)×3 (9,-25)×1 (8,-24)×3 (8,-23)×0 (9,-22)×1 (17,-22)×3 (9,-21)×3 (11,-21)×2 (12,-21)×1 (17,-21)×1 (11,-20)×3 (12,-20)×0 (17,-20)×3 (18,-20)×2 (18,-19)×3 (8,-18)×2 (10,-18)×3 (8,-17)×1 (10,-17)×1 (9,-16)×2 (13,-16)×2 (18,-16)×3 (9,-15)×1 (11,-15)×0 (8,-14)×2 (12,-14)×3 (18,-14)×1 (8,-13)×3 (12,-13)×1 (17,-13)×0 (18,-13)×2 (9,-12)×0 (10,-12)×1 (16,-12)×0 (18,-12)×3 (17,-11)×0|see results|0|(10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2 (-34,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1 (30.5,34) · blocked, uncut 39–43 m walk; no driveway<br>(8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0 (34,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3 (-30.5,-34) · blocked, uncut 39–43 m walk; no driveway|
|houses · 4 parked|(10,-28)×2 (11,-28)×1 (8,-27)×0 (9,-26)×2 (10,-26)×3 (9,-25)×1 (8,-24)×3 (8,-23)×0 (9,-22)×1 (17,-22)×3 (9,-21)×3 (11,-21)×2 (12,-21)×1 (17,-21)×1 (11,-20)×3 (12,-20)×0 (17,-20)×3 (18,-20)×2 (18,-19)×3 (8,-18)×2 (10,-18)×3 (8,-17)×1 (10,-17)×1 (9,-16)×2 (13,-16)×2 (18,-16)×3 (9,-15)×1 (11,-15)×0 (8,-14)×2 (12,-14)×3 (18,-14)×1 (8,-13)×3 (12,-13)×1 (17,-13)×0 (18,-13)×2 (9,-12)×0 (10,-12)×1 (16,-12)×0 (18,-12)×3 (17,-11)×0|see results|0|(10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2 (23,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1 (-30.5,-23) · blocked, uncut 39–43 m walk; no driveway<br>(8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0 (-23,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3 (30.5,23) · blocked, uncut 39–43 m walk; no driveway|
|houses · 5 parked|(10,-28)×2 (11,-28)×1 (8,-27)×0 (9,-26)×2 (10,-26)×3 (9,-25)×1 (8,-24)×3 (8,-23)×0 (9,-22)×1 (17,-22)×3 (9,-21)×3 (11,-21)×2 (12,-21)×1 (17,-21)×1 (11,-20)×3 (12,-20)×0 (17,-20)×3 (18,-20)×2 (18,-19)×3 (8,-18)×2 (10,-18)×3 (8,-17)×1 (10,-17)×1 (9,-16)×2 (13,-16)×2 (18,-16)×3 (9,-15)×1 (11,-15)×0 (8,-14)×2 (12,-14)×3 (18,-14)×1 (8,-13)×3 (12,-13)×1 (17,-13)×0 (18,-13)×2 (9,-12)×0 (10,-12)×1 (16,-12)×0 (18,-12)×3 (17,-11)×0|see results|0|(10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2 (4,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1 (-30.5,-4) · blocked, uncut 39–43 m walk; no driveway<br>(8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0 (-4,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3 (30.5,4) · blocked, uncut 39–43 m walk; no driveway|
|houses · 6 parked|(10,-28)×2 (11,-28)×1 (8,-27)×0 (9,-26)×2 (10,-26)×3 (9,-25)×1 (8,-24)×3 (8,-23)×0 (9,-22)×1 (17,-22)×3 (9,-21)×3 (11,-21)×2 (12,-21)×1 (17,-21)×1 (11,-20)×3 (12,-20)×0 (17,-20)×3 (18,-20)×2 (18,-19)×3 (8,-18)×2 (10,-18)×3 (8,-17)×1 (10,-17)×1 (9,-16)×2 (13,-16)×2 (18,-16)×3 (9,-15)×1 (11,-15)×0 (8,-14)×2 (12,-14)×3 (18,-14)×1 (8,-13)×3 (12,-13)×1 (17,-13)×0 (18,-13)×2 (9,-12)×0 (10,-12)×1 (16,-12)×0 (18,-12)×3 (17,-11)×0|see results|0|(10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2 (-15,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1 (-30.5,15) · blocked, uncut 39–43 m walk; no driveway<br>(8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0 (15,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3 (30.5,-15) · blocked, uncut 39–43 m walk; no driveway|
|houses · 7 parked|(10,-28)×2 (11,-28)×1 (8,-27)×0 (9,-26)×2 (10,-26)×3 (9,-25)×1 (8,-24)×3 (8,-23)×0 (9,-22)×1 (17,-22)×3 (9,-21)×3 (11,-21)×2 (12,-21)×1 (17,-21)×1 (11,-20)×3 (12,-20)×0 (17,-20)×3 (18,-20)×2 (18,-19)×3 (8,-18)×2 (10,-18)×3 (8,-17)×1 (10,-17)×1 (9,-16)×2 (13,-16)×2 (18,-16)×3 (9,-15)×1 (11,-15)×0 (8,-14)×2 (12,-14)×3 (18,-14)×1 (8,-13)×3 (12,-13)×1 (17,-13)×0 (18,-13)×2 (9,-12)×0 (10,-12)×1 (16,-12)×0 (18,-12)×3 (17,-11)×0|see results|0|(10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2 (-34,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1 (-30.5,34) · blocked, uncut 39–43 m walk; no driveway<br>(8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0 (34,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3 (30.5,-34) · blocked, uncut 39–43 m walk; no driveway|
|retail · 1 rows|(15,-28)×0 (16,-28)×1 (15,-27)×1 (16,-27)×2 (15,-26)×2 (16,-26)×0 (13,-25)×2 (13,-24)×3 (16,-23)×0 (14,-22)×1 (16,-22)×0 (14,-21)×0 (16,-21)×1 (14,-19)×0 (16,-19)×1 (12,-18)×1 (13,-18)×3 (14,-18)×1 (15,-15)×0 (15,-14)×2 (14,-13)×2 (15,-13)×3 (15,-12)×2 (13,-11)×1 (14,-11)×0 (13,-10)×1 (14,-10)×0|see results|27|(15,-28)×0 (16,-26)×0 (16,-23)×0 (16,-22)×0 (14,-21)×0 (14,-19)×0 (15,-15)×0 (14,-11)×0 (14,-10)×0 (-4.5,23) · blocked, uncut 39–43 m walk; no driveway<br>(16,-28)×1 (15,-27)×1 (14,-22)×1 (16,-21)×1 (16,-19)×1 (12,-18)×1 (14,-18)×1 (13,-11)×1 (13,-10)×1 (-23,-4.5) · blocked, uncut 39–43 m walk; no driveway<br>(16,-27)×2 (15,-26)×2 (13,-25)×2 (15,-14)×2 (14,-13)×2 (15,-12)×2 (4.5,-23) · blocked, uncut 39–43 m walk; no driveway<br>(13,-24)×3 (13,-18)×3 (15,-13)×3 (23,4.5) · blocked, uncut 39–43 m walk; no driveway|
|sports_ground · 1 parked|(11,-27)×3 (12,-27)×3 (11,-26)×3 (12,-26)×1 (16,-18)×1 (17,-18)×1 (16,-17)×3 (17,-17)×1|see results|0|(11,-27)×3 (12,-27)×3 (11,-26)×3 (16,-17)×3 (34,-10) · blocked, uncut 39–43 m walk; no driveway<br>(12,-26)×1 (16,-18)×1 (17,-18)×1 (17,-17)×1 (-34,10) · blocked, uncut 39–43 m walk; no driveway|
|sports_ground · 2 parked|(11,-27)×3 (12,-27)×3 (11,-26)×3 (12,-26)×1 (16,-18)×1 (17,-18)×1 (16,-17)×3 (17,-17)×1|see results|0|(11,-27)×3 (12,-27)×3 (11,-26)×3 (16,-17)×3 (34,-30) · blocked, uncut 39–43 m walk; no driveway<br>(12,-26)×1 (16,-18)×1 (17,-18)×1 (17,-17)×1 (-34,30) · blocked, uncut 39–43 m walk; no driveway|
|filling_station · 1 rows|(14,-27)×1 (14,-20)×3 (14,-12)×1|see results|12|(14,-27)×1 (14,-12)×1 (-19.5,26) · blocked, uncut 39–43 m walk; no driveway<br>(14,-20)×3 (19.5,-26) · blocked, uncut 39–43 m walk; no driveway|
|works · 1 rows|(7,-25)×0 (7,-24)×1 (7,-20)×0 (7,-19)×0 (7,-15)×1 (7,-14)×0 (8,-10)×0|see results|6|(7,-25)×0 (7,-20)×0 (7,-19)×0 (7,-14)×0 (8,-10)×0 (24,30) · blocked, uncut 39–43 m walk; no driveway<br>(7,-24)×1 (7,-15)×1 (-30,24) · blocked, uncut 39–43 m walk; no driveway|
|school · 1 parked|(11,-25)×1 (12,-25)×2 (11,-24)×3 (12,-24)×0 (16,-16)×3 (17,-16)×1|see results|0|(11,-25)×1 (17,-16)×1 (-39.5,-2) · blocked, uncut 39–43 m walk; no driveway<br>(12,-25)×2 (2,-39.5) · blocked, uncut 39–43 m walk; no driveway<br>(11,-24)×3 (16,-16)×3 (39.5,2) · blocked, uncut 39–43 m walk; no driveway<br>(12,-24)×0 (-2,39.5) · blocked, uncut 39–43 m walk; no driveway|
|shops · 1 rows|(15,-25)×2 (16,-25)×3 (16,-24)×0 (16,-20)×3 (11,-19)×3 (12,-19)×2 (13,-19)×3 (11,-18)×3 (9,-11)×1 (10,-11)×3 (15,-11)×1 (16,-11)×0 (9,-10)×1 (10,-10)×0 (15,-10)×1 (16,-10)×2|0,0|24|blocked · uncut 39–43 m walk; no driveway|
|village_green · 1 parked|(16,-15)×3 (17,-15)×0 (16,-14)×3 (17,-14)×0|see results|0|(16,-15)×3 (16,-14)×3 (-14,-31.5) · blocked, uncut 39–43 m walk; no driveway<br>(17,-15)×0 (17,-14)×0 (31.5,-14) · blocked, uncut 39–43 m walk; no driveway|
|terrace · 1 parked|(17,-10)×1|-9,-22|0|blocked · uncut 39–43 m walk; no driveway|
|terrace · 2 parked|(17,-10)×1|9,22|0|blocked · uncut 39–43 m walk; no driveway|

### Industry

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|terrace · 1 parked|(-22,-12)×1 (-21,-12)×0 (-22,-11)×0 (-21,-11)×1 (-21,-10)×2 (-20,-10)×2 (-21,-9)×2 (-21,-8)×3 (-20,-7)×0 (-20,-6)×3 (-20,-5)×3 (-20,-4)×2 (-20,-3)×0 (-19,-3)×3 (-19,-2)×0 (-19,-1)×3 (-18,-1)×1 (-19,0)×2 (-18,0)×0|see results|0|(-22,-12)×1 (-21,-11)×1 (-18,-1)×1 (-9,-22) · blocked, uncut 39–43 m walk; no driveway<br>(-21,-12)×0 (-22,-11)×0 (-20,-7)×0 (-20,-3)×0 (-19,-2)×0 (-18,0)×0 (-22,9) · blocked, uncut 39–43 m walk; no driveway<br>(-21,-10)×2 (-20,-10)×2 (-21,-9)×2 (-20,-4)×2 (-19,0)×2 (22,-9) · blocked, uncut 39–43 m walk; no driveway<br>(-21,-8)×3 (-20,-6)×3 (-20,-5)×3 (-19,-3)×3 (-19,-1)×3 (9,22) · blocked, uncut 39–43 m walk; no driveway|
|terrace · 2 parked|(-22,-12)×1 (-21,-12)×0 (-22,-11)×0 (-21,-11)×1 (-21,-10)×2 (-20,-10)×2 (-21,-9)×2 (-21,-8)×3 (-20,-7)×0 (-20,-6)×3 (-20,-5)×3 (-20,-4)×2 (-20,-3)×0 (-19,-3)×3 (-19,-2)×0 (-19,-1)×3 (-18,-1)×1 (-19,0)×2 (-18,0)×0|see results|0|(-22,-12)×1 (-21,-11)×1 (-18,-1)×1 (9,22) · blocked, uncut 39–43 m walk; no driveway<br>(-21,-12)×0 (-22,-11)×0 (-20,-7)×0 (-20,-3)×0 (-19,-2)×0 (-18,0)×0 (22,-9) · blocked, uncut 39–43 m walk; no driveway<br>(-21,-10)×2 (-20,-10)×2 (-21,-9)×2 (-20,-4)×2 (-19,0)×2 (-22,9) · blocked, uncut 39–43 m walk; no driveway<br>(-21,-8)×3 (-20,-6)×3 (-20,-5)×3 (-19,-3)×3 (-19,-1)×3 (-9,-22) · blocked, uncut 39–43 m walk; no driveway|
|houses · 1 parked|(-20,-12)×0 (-20,-11)×2 (-22,-10)×3 (-22,-9)×1 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-21,-6)×2 (-21,-5)×2 (-21,-4)×1 (-21,-3)×1 (-21,-2)×0 (-20,-2)×3 (-21,-1)×3 (-20,-1)×0 (-21,0)×3 (-20,0)×3|see results|0|(-20,-12)×0 (-21,-2)×0 (-20,-1)×0 (-4,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-20,-11)×2 (-21,-6)×2 (-21,-5)×2 (4,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3 (-30.5,4) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-9)×1 (-21,-4)×1 (-21,-3)×1 (30.5,-4) · blocked, uncut 39–43 m walk; no driveway|
|houses · 2 parked|(-20,-12)×0 (-20,-11)×2 (-22,-10)×3 (-22,-9)×1 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-21,-6)×2 (-21,-5)×2 (-21,-4)×1 (-21,-3)×1 (-21,-2)×0 (-20,-2)×3 (-21,-1)×3 (-20,-1)×0 (-21,0)×3 (-20,0)×3|see results|0|(-20,-12)×0 (-21,-2)×0 (-20,-1)×0 (15,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-20,-11)×2 (-21,-6)×2 (-21,-5)×2 (-15,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3 (-30.5,-15) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-9)×1 (-21,-4)×1 (-21,-3)×1 (30.5,15) · blocked, uncut 39–43 m walk; no driveway|
|houses · 3 parked|(-20,-12)×0 (-20,-11)×2 (-22,-10)×3 (-22,-9)×1 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-21,-6)×2 (-21,-5)×2 (-21,-4)×1 (-21,-3)×1 (-21,-2)×0 (-20,-2)×3 (-21,-1)×3 (-20,-1)×0 (-21,0)×3 (-20,0)×3|see results|0|(-20,-12)×0 (-21,-2)×0 (-20,-1)×0 (34,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-20,-11)×2 (-21,-6)×2 (-21,-5)×2 (-34,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3 (-30.5,-34) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-9)×1 (-21,-4)×1 (-21,-3)×1 (30.5,34) · blocked, uncut 39–43 m walk; no driveway|
|houses · 4 parked|(-20,-12)×0 (-20,-11)×2 (-22,-10)×3 (-22,-9)×1 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-21,-6)×2 (-21,-5)×2 (-21,-4)×1 (-21,-3)×1 (-21,-2)×0 (-20,-2)×3 (-21,-1)×3 (-20,-1)×0 (-21,0)×3 (-20,0)×3|see results|0|(-20,-12)×0 (-21,-2)×0 (-20,-1)×0 (-23,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-20,-11)×2 (-21,-6)×2 (-21,-5)×2 (23,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3 (30.5,23) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-9)×1 (-21,-4)×1 (-21,-3)×1 (-30.5,-23) · blocked, uncut 39–43 m walk; no driveway|
|houses · 5 parked|(-20,-12)×0 (-20,-11)×2 (-22,-10)×3 (-22,-9)×1 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-21,-6)×2 (-21,-5)×2 (-21,-4)×1 (-21,-3)×1 (-21,-2)×0 (-20,-2)×3 (-21,-1)×3 (-20,-1)×0 (-21,0)×3 (-20,0)×3|see results|0|(-20,-12)×0 (-21,-2)×0 (-20,-1)×0 (-4,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-20,-11)×2 (-21,-6)×2 (-21,-5)×2 (4,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3 (30.5,4) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-9)×1 (-21,-4)×1 (-21,-3)×1 (-30.5,-4) · blocked, uncut 39–43 m walk; no driveway|
|houses · 6 parked|(-20,-12)×0 (-20,-11)×2 (-22,-10)×3 (-22,-9)×1 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-21,-6)×2 (-21,-5)×2 (-21,-4)×1 (-21,-3)×1 (-21,-2)×0 (-20,-2)×3 (-21,-1)×3 (-20,-1)×0 (-21,0)×3 (-20,0)×3|see results|0|(-20,-12)×0 (-21,-2)×0 (-20,-1)×0 (15,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-20,-11)×2 (-21,-6)×2 (-21,-5)×2 (-15,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3 (30.5,-15) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-9)×1 (-21,-4)×1 (-21,-3)×1 (-30.5,15) · blocked, uncut 39–43 m walk; no driveway|
|houses · 7 parked|(-20,-12)×0 (-20,-11)×2 (-22,-10)×3 (-22,-9)×1 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-21,-6)×2 (-21,-5)×2 (-21,-4)×1 (-21,-3)×1 (-21,-2)×0 (-20,-2)×3 (-21,-1)×3 (-20,-1)×0 (-21,0)×3 (-20,0)×3|see results|0|(-20,-12)×0 (-21,-2)×0 (-20,-1)×0 (34,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-20,-11)×2 (-21,-6)×2 (-21,-5)×2 (-34,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3 (30.5,-34) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-9)×1 (-21,-4)×1 (-21,-3)×1 (-30.5,34) · blocked, uncut 39–43 m walk; no driveway|
|warehouses · 1 rows|(-19,-12)×1 (-18,-12)×1 (-19,-11)×1 (-19,-10)×3 (-17,-10)×2 (-19,-9)×1 (-17,-9)×3 (-18,-8)×3 (-16,-8)×3 (-18,-7)×0 (-16,-7)×1 (-17,-6)×0 (-15,-6)×0 (-17,-5)×2 (-16,-5)×0 (-15,-5)×1 (-16,-4)×3 (-15,-4)×0 (-14,-4)×2 (-16,-3)×0 (-14,-3)×0 (-16,-2)×3 (-14,-2)×3 (-16,-1)×2 (-15,-1)×0 (-13,-1)×0 (-16,0)×3 (-14,0)×0 (-13,0)×3|see results|12|(-19,-12)×1 (-18,-12)×1 (-19,-11)×1 (-19,-9)×1 (-16,-7)×1 (-15,-5)×1 (-4.5,0) · blocked, uncut 39–43 m walk; no driveway<br>(-19,-10)×3 (-17,-9)×3 (-18,-8)×3 (-16,-8)×3 (-16,-4)×3 (-16,-2)×3 (-14,-2)×3 (-16,0)×3 (-13,0)×3 (4.5,0) · blocked, uncut 39–43 m walk; no driveway<br>(-17,-10)×2 (-17,-5)×2 (-14,-4)×2 (-16,-1)×2 (0,-4.5) · blocked, uncut 39–43 m walk; no driveway<br>(-18,-7)×0 (-17,-6)×0 (-15,-6)×0 (-16,-5)×0 (-15,-4)×0 (-16,-3)×0 (-14,-3)×0 (-15,-1)×0 (-13,-1)×0 (-14,0)×0 (0,4.5) · blocked, uncut 39–43 m walk; no driveway|
|docks · 1 parked|(-17,-12)×3 (-17,-11)×3 (-16,-10)×3 (-16,-9)×3 (-15,-8)×3 (-15,-7)×3 (-14,-6)×3 (-14,-5)×3 (-13,-3)×3 (-13,-2)×3|-6,-30|0|blocked · uncut 39–43 m walk; no driveway|
|works · 1 rows|(-18,-11)×0 (-18,-10)×2 (-18,-9)×2 (-17,-8)×2 (-16,-6)×3 (-15,-3)×2 (-15,-2)×3 (-14,-1)×0 (-15,0)×2|see results|6|(-18,-11)×0 (-14,-1)×0 (24,30) · blocked, uncut 39–43 m walk; no driveway<br>(-18,-10)×2 (-18,-9)×2 (-17,-8)×2 (-15,-3)×2 (-15,0)×2 (-24,-30) · blocked, uncut 39–43 m walk; no driveway<br>(-16,-6)×3 (-15,-2)×3 (30,-24) · blocked, uncut 39–43 m walk; no driveway|
|shops · 1 rows|(-20,-9)×2 (-20,-8)×3 (-19,-8)×0 (-19,-7)×3 (-19,-6)×1 (-18,-6)×0 (-19,-5)×1 (-18,-5)×1 (-19,-4)×3 (-17,-4)×2 (-18,-3)×3 (-17,-3)×3 (-18,-2)×2 (-17,-2)×1 (-17,-1)×3 (-17,0)×2|0,0|24|blocked · uncut 39–43 m walk; no driveway|
|depot · 1 rows|(-17,-7)×1|-21,6|6|blocked · uncut 39–43 m walk; no driveway|
|bungalows · 1 parked|(-22,-6)×0 (-22,-5)×3 (-22,-4)×2 (-22,-3)×3 (-22,0)×2|see results|0|(-22,-6)×0 (0,-17) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-5)×3 (-22,-3)×3 (-17,0) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-4)×2 (-22,0)×2 (0,17) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 2 parked|(-22,-6)×0 (-22,-5)×3 (-22,-4)×2 (-22,-3)×3 (-22,0)×2|see results|0|(-22,-6)×0 (-9.5,2.8) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-5)×3 (-22,-3)×3 (2.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-4)×2 (-22,0)×2 (9.5,-2.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 3 parked|(-22,-6)×0 (-22,-5)×3 (-22,-4)×2 (-22,-3)×3 (-22,0)×2|see results|0|(-22,-6)×0 (-9.5,21.8) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-5)×3 (-22,-3)×3 (21.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-4)×2 (-22,0)×2 (9.5,-21.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 4 parked|(-22,-6)×0 (-22,-5)×3 (-22,-4)×2 (-22,-3)×3 (-22,0)×2|see results|0|(-22,-6)×0 (9.5,-16.2) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-5)×3 (-22,-3)×3 (-16.2,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-4)×2 (-22,0)×2 (-9.5,16.2) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 5 parked|(-22,-6)×0 (-22,-5)×3 (-22,-4)×2 (-22,-3)×3 (-22,0)×2|see results|0|(-22,-6)×0 (9.5,2.8) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-5)×3 (-22,-3)×3 (2.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-4)×2 (-22,0)×2 (-9.5,-2.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 6 parked|(-22,-6)×0 (-22,-5)×3 (-22,-4)×2 (-22,-3)×3 (-22,0)×2|see results|0|(-22,-6)×0 (9.5,21.8) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-5)×3 (-22,-3)×3 (21.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-22,-4)×2 (-22,0)×2 (-9.5,-21.8) · blocked, uncut 39–43 m walk; no driveway|
|school · 1 parked|(-18,-4)×2|2,-39.5|0|blocked · uncut 39–43 m walk; no driveway|

### East Side

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|warehouses · 1 rows|(7,-9)×2 (8,-9)×2 (7,-8)×0 (7,-3)×1 (7,-2)×3 (8,-2)×3 (9,-1)×2 (10,-1)×1|see results|12|(7,-9)×2 (8,-9)×2 (9,-1)×2 (0,-4.5) · blocked, uncut 39–43 m walk; no driveway<br>(7,-8)×0 (0,4.5) · blocked, uncut 39–43 m walk; no driveway<br>(7,-3)×1 (10,-1)×1 (-4.5,0) · blocked, uncut 39–43 m walk; no driveway<br>(7,-2)×3 (8,-2)×3 (4.5,0) · blocked, uncut 39–43 m walk; no driveway|
|works · 1 rows|(9,-9)×1 (8,-8)×1 (9,-8)×2 (9,-2)×3 (7,-1)×3 (8,-1)×3|see results|6|(9,-9)×1 (8,-8)×1 (-30,24) · blocked, uncut 39–43 m walk; no driveway<br>(9,-8)×2 (-24,-30) · blocked, uncut 39–43 m walk; no driveway<br>(9,-2)×3 (7,-1)×3 (8,-1)×3 (30,-24) · blocked, uncut 39–43 m walk; no driveway|
|terrace · 1 parked|(10,-9)×1 (11,-9)×1 (11,-8)×3 (11,-7)×3 (12,-7)×1 (12,-6)×2 (13,-5)×2 (13,-4)×2 (13,-3)×1 (11,-2)×3 (12,-2)×0 (11,-1)×3 (12,-1)×2|see results|0|(10,-9)×1 (11,-9)×1 (12,-7)×1 (13,-3)×1 (-9,-22) · blocked, uncut 39–43 m walk; no driveway<br>(11,-8)×3 (11,-7)×3 (11,-2)×3 (11,-1)×3 (9,22) · blocked, uncut 39–43 m walk; no driveway<br>(12,-6)×2 (13,-5)×2 (13,-4)×2 (12,-1)×2 (22,-9) · blocked, uncut 39–43 m walk; no driveway<br>(12,-2)×0 (-22,9) · blocked, uncut 39–43 m walk; no driveway|
|terrace · 2 parked|(10,-9)×1 (11,-9)×1 (11,-8)×3 (11,-7)×3 (12,-7)×1 (12,-6)×2 (13,-5)×2 (13,-4)×2 (13,-3)×1 (11,-2)×3 (12,-2)×0 (11,-1)×3 (12,-1)×2|see results|0|(10,-9)×1 (11,-9)×1 (12,-7)×1 (13,-3)×1 (9,22) · blocked, uncut 39–43 m walk; no driveway<br>(11,-8)×3 (11,-7)×3 (11,-2)×3 (11,-1)×3 (-9,-22) · blocked, uncut 39–43 m walk; no driveway<br>(12,-6)×2 (13,-5)×2 (13,-4)×2 (12,-1)×2 (-22,9) · blocked, uncut 39–43 m walk; no driveway<br>(12,-2)×0 (22,-9) · blocked, uncut 39–43 m walk; no driveway|
|houses · 1 parked|(12,-9)×1 (13,-9)×1 (12,-8)×1 (13,-8)×0 (13,-7)×2 (14,-7)×2 (13,-6)×0 (14,-5)×1 (14,-4)×3 (13,-2)×1 (13,-1)×2 (14,-1)×1|see results|0|(12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1 (30.5,-4) · blocked, uncut 39–43 m walk; no driveway<br>(13,-8)×0 (13,-6)×0 (-4,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(13,-7)×2 (14,-7)×2 (13,-1)×2 (4,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-4)×3 (-30.5,4) · blocked, uncut 39–43 m walk; no driveway|
|houses · 2 parked|(12,-9)×1 (13,-9)×1 (12,-8)×1 (13,-8)×0 (13,-7)×2 (14,-7)×2 (13,-6)×0 (14,-5)×1 (14,-4)×3 (13,-2)×1 (13,-1)×2 (14,-1)×1|see results|0|(12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1 (30.5,15) · blocked, uncut 39–43 m walk; no driveway<br>(13,-8)×0 (13,-6)×0 (15,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(13,-7)×2 (14,-7)×2 (13,-1)×2 (-15,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-4)×3 (-30.5,-15) · blocked, uncut 39–43 m walk; no driveway|
|houses · 3 parked|(12,-9)×1 (13,-9)×1 (12,-8)×1 (13,-8)×0 (13,-7)×2 (14,-7)×2 (13,-6)×0 (14,-5)×1 (14,-4)×3 (13,-2)×1 (13,-1)×2 (14,-1)×1|see results|0|(12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1 (30.5,34) · blocked, uncut 39–43 m walk; no driveway<br>(13,-8)×0 (13,-6)×0 (34,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(13,-7)×2 (14,-7)×2 (13,-1)×2 (-34,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-4)×3 (-30.5,-34) · blocked, uncut 39–43 m walk; no driveway|
|houses · 4 parked|(12,-9)×1 (13,-9)×1 (12,-8)×1 (13,-8)×0 (13,-7)×2 (14,-7)×2 (13,-6)×0 (14,-5)×1 (14,-4)×3 (13,-2)×1 (13,-1)×2 (14,-1)×1|see results|0|(12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1 (-30.5,-23) · blocked, uncut 39–43 m walk; no driveway<br>(13,-8)×0 (13,-6)×0 (-23,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(13,-7)×2 (14,-7)×2 (13,-1)×2 (23,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-4)×3 (30.5,23) · blocked, uncut 39–43 m walk; no driveway|
|houses · 5 parked|(12,-9)×1 (13,-9)×1 (12,-8)×1 (13,-8)×0 (13,-7)×2 (14,-7)×2 (13,-6)×0 (14,-5)×1 (14,-4)×3 (13,-2)×1 (13,-1)×2 (14,-1)×1|see results|0|(12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1 (-30.5,-4) · blocked, uncut 39–43 m walk; no driveway<br>(13,-8)×0 (13,-6)×0 (-4,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(13,-7)×2 (14,-7)×2 (13,-1)×2 (4,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-4)×3 (30.5,4) · blocked, uncut 39–43 m walk; no driveway|
|houses · 6 parked|(12,-9)×1 (13,-9)×1 (12,-8)×1 (13,-8)×0 (13,-7)×2 (14,-7)×2 (13,-6)×0 (14,-5)×1 (14,-4)×3 (13,-2)×1 (13,-1)×2 (14,-1)×1|see results|0|(12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1 (-30.5,15) · blocked, uncut 39–43 m walk; no driveway<br>(13,-8)×0 (13,-6)×0 (15,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(13,-7)×2 (14,-7)×2 (13,-1)×2 (-15,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-4)×3 (30.5,-15) · blocked, uncut 39–43 m walk; no driveway|
|houses · 7 parked|(12,-9)×1 (13,-9)×1 (12,-8)×1 (13,-8)×0 (13,-7)×2 (14,-7)×2 (13,-6)×0 (14,-5)×1 (14,-4)×3 (13,-2)×1 (13,-1)×2 (14,-1)×1|see results|0|(12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1 (-30.5,34) · blocked, uncut 39–43 m walk; no driveway<br>(13,-8)×0 (13,-6)×0 (34,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(13,-7)×2 (14,-7)×2 (13,-1)×2 (-34,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-4)×3 (30.5,-34) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 1 parked|(14,-9)×1 (14,-8)×2 (14,-6)×2 (14,-3)×0 (14,-2)×1|see results|0|(14,-9)×1 (14,-2)×1 (17,0) · blocked, uncut 39–43 m walk; no driveway<br>(14,-8)×2 (14,-6)×2 (0,17) · blocked, uncut 39–43 m walk; no driveway<br>(14,-3)×0 (0,-17) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 2 parked|(14,-9)×1 (14,-8)×2 (14,-6)×2 (14,-3)×0 (14,-2)×1|see results|0|(14,-9)×1 (14,-2)×1 (-2.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-8)×2 (14,-6)×2 (9.5,-2.8) · blocked, uncut 39–43 m walk; no driveway<br>(14,-3)×0 (-9.5,2.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 3 parked|(14,-9)×1 (14,-8)×2 (14,-6)×2 (14,-3)×0 (14,-2)×1|see results|0|(14,-9)×1 (14,-2)×1 (-21.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-8)×2 (14,-6)×2 (9.5,-21.8) · blocked, uncut 39–43 m walk; no driveway<br>(14,-3)×0 (-9.5,21.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 4 parked|(14,-9)×1 (14,-8)×2 (14,-6)×2 (14,-3)×0 (14,-2)×1|see results|0|(14,-9)×1 (14,-2)×1 (16.2,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-8)×2 (14,-6)×2 (-9.5,16.2) · blocked, uncut 39–43 m walk; no driveway<br>(14,-3)×0 (9.5,-16.2) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 5 parked|(14,-9)×1 (14,-8)×2 (14,-6)×2 (14,-3)×0 (14,-2)×1|see results|0|(14,-9)×1 (14,-2)×1 (-2.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-8)×2 (14,-6)×2 (-9.5,-2.8) · blocked, uncut 39–43 m walk; no driveway<br>(14,-3)×0 (9.5,2.8) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 6 parked|(14,-9)×1 (14,-8)×2 (14,-6)×2 (14,-3)×0 (14,-2)×1|see results|0|(14,-9)×1 (14,-2)×1 (-21.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(14,-8)×2 (14,-6)×2 (-9.5,-21.8) · blocked, uncut 39–43 m walk; no driveway<br>(14,-3)×0 (9.5,21.8) · blocked, uncut 39–43 m walk; no driveway|
|shops · 1 rows|(10,-8)×0 (9,-7)×2 (10,-7)×3 (9,-6)×3 (9,-5)×1 (12,-5)×1 (9,-4)×2 (10,-4)×2 (12,-4)×2 (12,-3)×2 (10,-2)×0|0,0|24|blocked · uncut 39–43 m walk; no driveway|
|retail · 1 rows|(7,-7)×1 (8,-7)×0|see results|27|(7,-7)×1 (-23,-4.5) · blocked, uncut 39–43 m walk; no driveway<br>(8,-7)×0 (-4.5,23) · blocked, uncut 39–43 m walk; no driveway|
|offices · 1 rows|(7,-6)×1 (8,-6)×3 (8,-5)×3 (7,-4)×1 (8,-4)×2 (10,-3)×1 (11,-3)×1|0,0|18|blocked · uncut 39–43 m walk; no driveway|
|filling_station · 1 rows|(7,-5)×0|26,19.5|12|blocked · uncut 39–43 m walk; no driveway|
|school · 1 parked|(11,-4)×2|2,-39.5|0|blocked · uncut 39–43 m walk; no driveway|
|mega_mart · 1 rows|(8,-3)×1|-15.7,-0.7|72|connected · store road from east lights; south 8 m cut at x −13|
|eastfield_row · 1 Court|(9,-3)×0|0,5|14|blocked · WayInNorth and WayInSouth clipped at 39 m|

### South Side

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|terrace · 1 parked|(-5,5)×1 (-4,5)×2 (-1,5)×0 (0,5)×3 (-5,6)×3 (0,6)×2 (0,7)×0 (1,8)×0 (2,8)×2 (2,9)×2|see results|0|(-5,5)×1 (-9,-22) · blocked, uncut 39–43 m walk; no driveway<br>(-4,5)×2 (0,6)×2 (2,8)×2 (2,9)×2 (22,-9) · blocked, uncut 39–43 m walk; no driveway<br>(-1,5)×0 (0,7)×0 (1,8)×0 (-22,9) · blocked, uncut 39–43 m walk; no driveway<br>(0,5)×3 (-5,6)×3 (9,22) · blocked, uncut 39–43 m walk; no driveway|
|terrace · 2 parked|(-5,5)×1 (-4,5)×2 (-1,5)×0 (0,5)×3 (-5,6)×3 (0,6)×2 (0,7)×0 (1,8)×0 (2,8)×2 (2,9)×2|see results|0|(-5,5)×1 (9,22) · blocked, uncut 39–43 m walk; no driveway<br>(-4,5)×2 (0,6)×2 (2,8)×2 (2,9)×2 (-22,9) · blocked, uncut 39–43 m walk; no driveway<br>(-1,5)×0 (0,7)×0 (1,8)×0 (22,-9) · blocked, uncut 39–43 m walk; no driveway<br>(0,5)×3 (-5,6)×3 (-9,-22) · blocked, uncut 39–43 m walk; no driveway|
|shops · 1 rows|(-3,5)×2 (-2,5)×2 (-3,6)×2 (-2,6)×1 (-3,7)×1 (-3,8)×3|0,0|24|blocked · uncut 39–43 m walk; no driveway|
|warehouses · 1 rows|(1,5)×2 (2,5)×3 (1,6)×2|see results|12|(1,5)×2 (1,6)×2 (0,-4.5) · blocked, uncut 39–43 m walk; no driveway<br>(2,5)×3 (4.5,0) · blocked, uncut 39–43 m walk; no driveway|
|houses · 1 parked|(-4,6)×0 (-1,6)×2 (-5,7)×1 (-4,7)×2 (-1,7)×0 (-5,8)×2 (0,8)×0 (-5,9)×0 (-2,9)×2 (0,9)×1 (1,9)×3|see results|0|(-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0 (-4,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2 (4,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-5,7)×1 (0,9)×1 (30.5,-4) · blocked, uncut 39–43 m walk; no driveway<br>(1,9)×3 (-30.5,4) · blocked, uncut 39–43 m walk; no driveway|
|houses · 2 parked|(-4,6)×0 (-1,6)×2 (-5,7)×1 (-4,7)×2 (-1,7)×0 (-5,8)×2 (0,8)×0 (-5,9)×0 (-2,9)×2 (0,9)×1 (1,9)×3|see results|0|(-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0 (15,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2 (-15,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-5,7)×1 (0,9)×1 (30.5,15) · blocked, uncut 39–43 m walk; no driveway<br>(1,9)×3 (-30.5,-15) · blocked, uncut 39–43 m walk; no driveway|
|houses · 3 parked|(-4,6)×0 (-1,6)×2 (-5,7)×1 (-4,7)×2 (-1,7)×0 (-5,8)×2 (0,8)×0 (-5,9)×0 (-2,9)×2 (0,9)×1 (1,9)×3|see results|0|(-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0 (34,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2 (-34,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-5,7)×1 (0,9)×1 (30.5,34) · blocked, uncut 39–43 m walk; no driveway<br>(1,9)×3 (-30.5,-34) · blocked, uncut 39–43 m walk; no driveway|
|houses · 4 parked|(-4,6)×0 (-1,6)×2 (-5,7)×1 (-4,7)×2 (-1,7)×0 (-5,8)×2 (0,8)×0 (-5,9)×0 (-2,9)×2 (0,9)×1 (1,9)×3|see results|0|(-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0 (-23,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2 (23,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-5,7)×1 (0,9)×1 (-30.5,-23) · blocked, uncut 39–43 m walk; no driveway<br>(1,9)×3 (30.5,23) · blocked, uncut 39–43 m walk; no driveway|
|houses · 5 parked|(-4,6)×0 (-1,6)×2 (-5,7)×1 (-4,7)×2 (-1,7)×0 (-5,8)×2 (0,8)×0 (-5,9)×0 (-2,9)×2 (0,9)×1 (1,9)×3|see results|0|(-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0 (-4,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2 (4,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-5,7)×1 (0,9)×1 (-30.5,-4) · blocked, uncut 39–43 m walk; no driveway<br>(1,9)×3 (30.5,4) · blocked, uncut 39–43 m walk; no driveway|
|houses · 6 parked|(-4,6)×0 (-1,6)×2 (-5,7)×1 (-4,7)×2 (-1,7)×0 (-5,8)×2 (0,8)×0 (-5,9)×0 (-2,9)×2 (0,9)×1 (1,9)×3|see results|0|(-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0 (15,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2 (-15,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-5,7)×1 (0,9)×1 (-30.5,15) · blocked, uncut 39–43 m walk; no driveway<br>(1,9)×3 (30.5,-15) · blocked, uncut 39–43 m walk; no driveway|
|houses · 7 parked|(-4,6)×0 (-1,6)×2 (-5,7)×1 (-4,7)×2 (-1,7)×0 (-5,8)×2 (0,8)×0 (-5,9)×0 (-2,9)×2 (0,9)×1 (1,9)×3|see results|0|(-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0 (34,30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2 (-34,-30.5) · blocked, uncut 39–43 m walk; no driveway<br>(-5,7)×1 (0,9)×1 (-30.5,34) · blocked, uncut 39–43 m walk; no driveway<br>(1,9)×3 (30.5,-34) · blocked, uncut 39–43 m walk; no driveway|
|works · 1 rows|(2,6)×2 (1,7)×2 (2,7)×0|see results|6|(2,6)×2 (1,7)×2 (-24,-30) · blocked, uncut 39–43 m walk; no driveway<br>(2,7)×0 (24,30) · blocked, uncut 39–43 m walk; no driveway|
|retail · 1 rows|(-2,7)×0|-4.5,23|27|blocked · uncut 39–43 m walk; no driveway|
|bungalows · 1 parked|(-4,8)×1 (-1,8)×3 (-4,9)×3 (-3,9)×1 (-1,9)×3|see results|0|(-4,8)×1 (-3,9)×1 (17,0) · blocked, uncut 39–43 m walk; no driveway<br>(-1,8)×3 (-4,9)×3 (-1,9)×3 (-17,0) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 2 parked|(-4,8)×1 (-1,8)×3 (-4,9)×3 (-3,9)×1 (-1,9)×3|see results|0|(-4,8)×1 (-3,9)×1 (-2.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,8)×3 (-4,9)×3 (-1,9)×3 (2.8,9.5) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 3 parked|(-4,8)×1 (-1,8)×3 (-4,9)×3 (-3,9)×1 (-1,9)×3|see results|0|(-4,8)×1 (-3,9)×1 (-21.8,-9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,8)×3 (-4,9)×3 (-1,9)×3 (21.8,9.5) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 4 parked|(-4,8)×1 (-1,8)×3 (-4,9)×3 (-3,9)×1 (-1,9)×3|see results|0|(-4,8)×1 (-3,9)×1 (16.2,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,8)×3 (-4,9)×3 (-1,9)×3 (-16.2,-9.5) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 5 parked|(-4,8)×1 (-1,8)×3 (-4,9)×3 (-3,9)×1 (-1,9)×3|see results|0|(-4,8)×1 (-3,9)×1 (-2.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,8)×3 (-4,9)×3 (-1,9)×3 (2.8,-9.5) · blocked, uncut 39–43 m walk; no driveway|
|bungalows · 6 parked|(-4,8)×1 (-1,8)×3 (-4,9)×3 (-3,9)×1 (-1,9)×3|see results|0|(-4,8)×1 (-3,9)×1 (-21.8,9.5) · blocked, uncut 39–43 m walk; no driveway<br>(-1,8)×3 (-4,9)×3 (-1,9)×3 (21.8,-9.5) · blocked, uncut 39–43 m walk; no driveway|
|school · 1 parked|(-2,8)×1|-39.5,-2|0|blocked · uncut 39–43 m walk; no driveway|
|village_green · 1 parked|(-6,9)×1|14,31.5|0|blocked · uncut 39–43 m walk; no driveway|

### Downtown

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|terrace · 1 parked|(-6,-9)×3 (-5,-9)×3 (-3,-9)×1 (0,-9)×1 (-5,-8)×2 (0,-8)×3 (1,-7)×0 (2,-7)×3 (1,-6)×0 (2,-5)×2 (2,-4)×0 (2,-3)×3 (-7,-2)×3 (-6,-2)×0 (2,-2)×2 (-5,-1)×3 (0,-1)×0 (-4,0)×1 (-2,0)×3|see results|0|(-6,-9)×3 (-5,-9)×3 (0,-8)×3 (2,-7)×3 (2,-3)×3 (-7,-2)×3 (-5,-1)×3 (-2,0)×3 (9,22) · blocked, uncut 39–43 m walk; no driveway<br>(-3,-9)×1 (0,-9)×1 (-4,0)×1 (-9,-22) · blocked, uncut 39–43 m walk; no driveway<br>(-5,-8)×2 (2,-5)×2 (2,-2)×2 (22,-9) · blocked, uncut 39–43 m walk; no driveway<br>(1,-7)×0 (1,-6)×0 (2,-4)×0 (-6,-2)×0 (0,-1)×0 (-22,9) · blocked, uncut 39–43 m walk; no driveway|
|terrace · 2 parked|(-6,-9)×3 (-5,-9)×3 (-3,-9)×1 (0,-9)×1 (-5,-8)×2 (0,-8)×3 (1,-7)×0 (2,-7)×3 (1,-6)×0 (2,-5)×2 (2,-4)×0 (2,-3)×3 (-7,-2)×3 (-6,-2)×0 (2,-2)×2 (-5,-1)×3 (0,-1)×0 (-4,0)×1 (-2,0)×3|see results|0|(-6,-9)×3 (-5,-9)×3 (0,-8)×3 (2,-7)×3 (2,-3)×3 (-7,-2)×3 (-5,-1)×3 (-2,0)×3 (-9,-22) · blocked, uncut 39–43 m walk; no driveway<br>(-3,-9)×1 (0,-9)×1 (-4,0)×1 (9,22) · blocked, uncut 39–43 m walk; no driveway<br>(-5,-8)×2 (2,-5)×2 (2,-2)×2 (-22,9) · blocked, uncut 39–43 m walk; no driveway<br>(1,-7)×0 (1,-6)×0 (2,-4)×0 (-6,-2)×0 (0,-1)×0 (22,-9) · blocked, uncut 39–43 m walk; no driveway|
|shops · 1 rows|(-4,-9)×3 (-4,-8)×1 (-1,-8)×3 (-7,-6)×2 (2,-6)×0 (1,-5)×1 (1,-4)×3 (-4,-1)×0 (-1,-1)×0|0,0|24|blocked · uncut 39–43 m walk; no driveway|
|offices · 1 rows|(-3,-8)×0 (-2,-8)×0 (-3,-7)×0 (-2,-7)×1 (0,-5)×2 (0,-4)×2 (-3,-2)×2 (-2,-2)×2|0,0|18|blocked · uncut 39–43 m walk; no driveway|
|filling_station · 1 rows|(2,-8)×3|19.5,-26|12|blocked · uncut 39–43 m walk; no driveway|
|police_station · 1 rows|(-6,-7)×3|22,-20|5|blocked · uncut 39–43 m walk; no driveway|
|megacorp_tower · 1 parked|(-4,-5)×0|30,-36|0|blocked · uncut 39–43 m walk; no driveway|
|megacorp_tower · 2 parked|(-4,-5)×0|14,10|0|blocked · uncut 39–43 m walk; no driveway|
|depot · 1 rows|(-7,-3)×0|6,21|6|blocked · uncut 39–43 m walk; no driveway|
|hospital · 1 rows|(1,-3)×1|-26.25,-22|16|blocked · uncut 39–43 m walk; no driveway|
|block_one · 1 parked|(-1,-2)×0|8,4|0|blocked · uncut 39–43 m walk; no driveway|
|fire_station · 1 parked|(1,-2)×0|-17,14|0|blocked · uncut 39–43 m walk; no driveway|
|fire_station · 2 parked|(1,-2)×0|-6,14|0|blocked · uncut 39–43 m walk; no driveway|
|fire_station · 3 parked|(1,-2)×0|5,14|0|blocked · uncut 39–43 m walk; no driveway|
|warehouses · 1 rows|(-7,-1)×0 (-6,0)×3 (-1,0)×1 (1,0)×3|see results|12|(-7,-1)×0 (0,4.5) · blocked, uncut 39–43 m walk; no driveway<br>(-6,0)×3 (1,0)×3 (4.5,0) · blocked, uncut 39–43 m walk; no driveway<br>(-1,0)×1 (-4.5,0) · blocked, uncut 39–43 m walk; no driveway|
|works · 1 rows|(2,-1)×0 (-5,0)×3 (0,0)×1|see results|6|(2,-1)×0 (24,30) · blocked, uncut 39–43 m walk; no driveway<br>(-5,0)×3 (30,-24) · blocked, uncut 39–43 m walk; no driveway<br>(0,0)×1 (-30,24) · blocked, uncut 39–43 m walk; no driveway|
|school · 1 parked|(-3,0)×2|2,-39.5|0|blocked · uncut 39–43 m walk; no driveway|

### Unfinished Park

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_t_50_16 · 1 Lot|(-50,16)×0|23.5,-16|0|blocked · grass or interrupted paving between lane and lot|
|sw_t_50_16 · 2 LotUnpaved|(-50,16)×0|23.5,20|0|blocked · grass or interrupted paving between lane and lot|
|sw_t_50_26 · 1 parked|(-50,26)×0|28,0|0|blocked · no street on this square; no paved route through neighbor|
|sw_t_50_27 · 1 parked|(-50,27)×0|-34,4|0|blocked · no street on this square; no paved route through neighbor|
|sw_t_49_26 · 1 parked|(-49,26)×0|8,6|0|blocked · no street on this square; no paved route through neighbor|

### Old Wyrlstone

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_r_79_0 · 1 parked|(-79,0)×0|10,14|0|blocked · grass or interrupted paving between lane and lot|
|sw_r_77_0 · 1 parked|(-77,0)×0|-28,-20|0|blocked · grass or interrupted paving between lane and lot|
|sw_r_77_0 · 2 parked|(-77,0)×0|30,-8|0|blocked · grass or interrupted paving between lane and lot|

### Co-op Corner

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_r_33_55 · 1 parked|(-33,55)×0|18,16|0|blocked · grass or interrupted paving between lane and lot|
|sw_r_32_55 · 1 parked|(-32,55)×0|-18,23|0|blocked · grass or interrupted paving between lane and lot|

### Courts

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_h_34_14 · 1 Court1|(-34,14)×0|-18,-12|0|blocked · uncut 39–43 m walk; no driveway|
|sw_h_34_14 · 2 Court2|(-34,14)×0|-18,10|0|blocked · uncut 39–43 m walk; no driveway|

### Front Gate Bus Loop

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_h_33_14 · 1 parked|(-33,14)×0|-29,14|0|blocked · uncut 39–43 m walk; no driveway|
|sw_h_33_14 · 2 Apron|(-33,14)×0|22,11|0|blocked · uncut 39–43 m walk; no driveway|

### Park Road Crossing

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_r_49_15 · 1 Apron|(-49,15)×0|16,16|0|blocked · grass or interrupted paving between lane and lot|
|sw_r_49_16 · 1 parked|(-49,16)×0|-18,-24|0|blocked · grass or interrupted paving between lane and lot|

### Capitol

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|town_hall · 1 rows|(-6,-3)×3|-31,0|12|blocked · uncut 39–43 m walk; no driveway|

### Food Pantry

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_h_32_14 · 1 Lot|(-32,14)×0|0,20|12|blocked · uncut 39–43 m walk; no driveway|

### Social Services and Job Center

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_h_32_12 · 1 Lot|(-32,12)×0|-1,27|36|blocked · uncut 39–43 m walk; no driveway|

### South Wend Boat Launch

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_l_11_38 · 1 Lot|(-11,38)×0|-22.5,-5|0|blocked · no street on this square; no paved route through neighbor|
|sw_l_16_75 · 1 Lot|(-16,75)×0|-28.5,-1|0|unknown · uncertain grade, deck or water|

### South Wing

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|sw_h_35_14 · 1 Lot|(-35,14)×0|-2,22.5|36|blocked · uncut 39–43 m walk; no driveway|

### MRMC

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|mrmc_g1 · 1 CarPark|(-68,0)×0|0,0|256|unknown · fenced frontage; site gate and internal road need tracing|
|mrmc_h1 · 1 CarPark|(-67,0)×0|0,0|256|unknown · fenced frontage; site gate and internal road need tracing|
|mrmc_i1 · 1 CarPark|(-66,0)×0|0,0|256|unknown · fenced frontage; site gate and internal road need tracing|
|mrmc_i2 · 1 CarPark|(-66,1)×0|-29,0|128|unknown · fenced frontage; site gate and internal road need tracing|
|mrmc_i4 · 1 CarPark|(-66,3)×0|0,0|256|unknown · fenced frontage; site gate and internal road need tracing|

### Omni Mart, the Quarry Road

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|omni_mart_quarry_road · 1 Model|(22,16)×0|34.7,-27.57|0|connected · paved link to omni_mart_access, quarry_road|

### The Branches

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|branches_e1 · 1 P1|(67,-53)×0|10.37,86.14|154|unknown · stacked garage; check 17.5 m public ramp and internal climb to 21 m|
|branches_e1 · 2 P2|(67,-53)×0|10.37,86.14|156|unknown · stacked garage; check 17.5 m public ramp and internal climb to 21 m|

### Walaby's Road Stop

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|walabys_parking · 1 rows|(6,52)×0 (10,52)×0 (6,53)×0 (10,53)×0 (6,54)×0 (10,54)×0 (6,55)×0 (10,55)×0|see results|34|(6,52)×0 (-1.5,-20) · connected, via adjacent square (7, 52)<br>(10,52)×0 (-1.5,-20) · connected, via adjacent square (9, 52)<br>(6,53)×0 (-1.5,-20) · connected, via adjacent square (7, 53)<br>(10,53)×0 (-1.5,-20) · connected, via adjacent square (9, 53)<br>(6,54)×0 (-1.5,-20) · connected, via adjacent square (7, 54)<br>(10,54)×0 (-1.5,-20) · connected, via adjacent square (9, 54)<br>(6,55)×0 (-1.5,-20) · connected, via adjacent square (6, 54)<br>(10,55)×0 (-1.5,-20) · connected, via adjacent square (10, 56)|
|walabys_parking · 2 rows|(6,52)×0 (10,52)×0 (6,53)×0 (10,53)×0 (6,54)×0 (10,54)×0 (6,55)×0 (10,55)×0|see results|34|(6,52)×0 (-1.5,20) · connected, via adjacent square (7, 52)<br>(10,52)×0 (-1.5,20) · connected, via adjacent square (9, 52)<br>(6,53)×0 (-1.5,20) · connected, via adjacent square (7, 53)<br>(10,53)×0 (-1.5,20) · connected, via adjacent square (9, 53)<br>(6,54)×0 (-1.5,20) · connected, via adjacent square (7, 54)<br>(10,54)×0 (-1.5,20) · connected, via adjacent square (9, 54)<br>(6,55)×0 (-1.5,20) · connected, via adjacent square (6, 54)<br>(10,55)×0 (-1.5,20) · connected, via adjacent square (10, 56)|
|walabys_crossing · 1 rows|(8,54)×0|0,42|8|connected · paved link to walabys_entry|

### Wendwater Laboratories

|Block · lot|Squares × turn|Middle x,z|Bays|Access and reason|
|---|---|---|---:|---|
|wendwater_b1 · 1 CarPark|(-10,-81)×0|0,-2|256|unknown · fenced frontage; site gate and internal road need tracing|
|wendwater_c1 · 1 CarPark|(-9,-81)×0|0,-2|256|unknown · fenced frontage; site gate and internal road need tracing|
|wendwater_d1 · 1 CarPark|(-8,-81)×0|0,-24|128|unknown · fenced frontage; site gate and internal road need tracing|
|wendwater_f1 · 1 CarPark|(-6,-81)×0|0,-2|256|unknown · fenced frontage; site gate and internal road need tracing|
|wendwater_g1 · 1 CarPark|(-5,-81)×0|0,-2|256|unknown · fenced frontage; site gate and internal road need tracing|

## Driveway proposals by maker

Each mouth is a candidate in rotated square metres. The 6 m throat and 2 m flares keep at least 15 m from the corner. Check doors and street furniture in the maker. Where a street, clear opening or paved approach is missing the proposal names the prerequisite.

### hand-written blocks/block_one.json

- block_one · 1 parked · (-1,-2)×0. east 6 m at (43, 4), cut walk and kerb; clear ring lamp.

### hand-written blocks/depot.json

- depot · 1 rows · (-17,-7)×1. south 6 m at (-21, 43), cut walk and kerb.
- depot · 1 rows · (-7,-3)×0. east 6 m at (43, 21), cut walk and kerb.

### hand-written blocks/terrace.json

- terrace · 1 parked · (-7,-14)×0 (-7,-13)×0 (-6,-12)×0 (-4,-12)×0. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 1 parked · (-6,-14)×2 (1,-14)×2 (-7,-12)×2 (-1,-12)×2 (2,-12)×2 (-5,-11)×2 (0,-10)×2 (2,-10)×2. east 6 m at (43, -9), cut walk and kerb.
- terrace · 1 parked · (2,-14)×1 (2,-13)×1 (-6,-11)×1 (-7,-10)×1. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 1 parked · (1,-12)×3 (0,-11)×3 (1,-11)×3 (-5,-10)×3. south 6 m at (9, 43), cut walk and kerb.
- terrace · 2 parked · (-7,-14)×0 (-7,-13)×0 (-6,-12)×0 (-4,-12)×0. east 6 m at (43, -9), cut walk and kerb.
- terrace · 2 parked · (-6,-14)×2 (1,-14)×2 (-7,-12)×2 (-1,-12)×2 (2,-12)×2 (-5,-11)×2 (0,-10)×2 (2,-10)×2. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 2 parked · (2,-14)×1 (2,-13)×1 (-6,-11)×1 (-7,-10)×1. south 6 m at (9, 43), cut walk and kerb.
- terrace · 2 parked · (1,-12)×3 (0,-11)×3 (1,-11)×3 (-5,-10)×3. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 1 parked · (-22,-12)×1 (-21,-11)×1 (-18,-1)×1. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 1 parked · (-21,-12)×0 (-22,-11)×0 (-20,-7)×0 (-20,-3)×0 (-19,-2)×0 (-18,0)×0. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 1 parked · (-21,-10)×2 (-20,-10)×2 (-21,-9)×2 (-20,-4)×2 (-19,0)×2. east 6 m at (43, -9), cut walk and kerb.
- terrace · 1 parked · (-21,-8)×3 (-20,-6)×3 (-20,-5)×3 (-19,-3)×3 (-19,-1)×3. south 6 m at (9, 43), cut walk and kerb.
- terrace · 2 parked · (-22,-12)×1 (-21,-11)×1 (-18,-1)×1. south 6 m at (9, 43), cut walk and kerb.
- terrace · 2 parked · (-21,-12)×0 (-22,-11)×0 (-20,-7)×0 (-20,-3)×0 (-19,-2)×0 (-18,0)×0. east 6 m at (43, -9), cut walk and kerb.
- terrace · 2 parked · (-21,-10)×2 (-20,-10)×2 (-21,-9)×2 (-20,-4)×2 (-19,0)×2. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 2 parked · (-21,-8)×3 (-20,-6)×3 (-20,-5)×3 (-19,-3)×3 (-19,-1)×3. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 1 parked · (17,-10)×1. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 2 parked · (17,-10)×1. south 6 m at (9, 43), cut walk and kerb.
- terrace · 1 parked · (-6,-9)×3 (-5,-9)×3 (0,-8)×3 (2,-7)×3 (2,-3)×3 (-7,-2)×3 (-5,-1)×3 (-2,0)×3. south 6 m at (9, 43), cut walk and kerb.
- terrace · 1 parked · (-3,-9)×1 (0,-9)×1 (-4,0)×1. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 1 parked · (-5,-8)×2 (2,-5)×2 (2,-2)×2. east 6 m at (43, -9), cut walk and kerb.
- terrace · 1 parked · (1,-7)×0 (1,-6)×0 (2,-4)×0 (-6,-2)×0 (0,-1)×0. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 2 parked · (-6,-9)×3 (-5,-9)×3 (0,-8)×3 (2,-7)×3 (2,-3)×3 (-7,-2)×3 (-5,-1)×3 (-2,0)×3. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 2 parked · (-3,-9)×1 (0,-9)×1 (-4,0)×1. south 6 m at (9, 43), cut walk and kerb.
- terrace · 2 parked · (-5,-8)×2 (2,-5)×2 (2,-2)×2. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 2 parked · (1,-7)×0 (1,-6)×0 (2,-4)×0 (-6,-2)×0 (0,-1)×0. east 6 m at (43, -9), cut walk and kerb.
- terrace · 1 parked · (10,-9)×1 (11,-9)×1 (12,-7)×1 (13,-3)×1. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 1 parked · (11,-8)×3 (11,-7)×3 (11,-2)×3 (11,-1)×3. south 6 m at (9, 43), cut walk and kerb.
- terrace · 1 parked · (12,-6)×2 (13,-5)×2 (13,-4)×2 (12,-1)×2. east 6 m at (43, -9), cut walk and kerb.
- terrace · 1 parked · (12,-2)×0. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 2 parked · (10,-9)×1 (11,-9)×1 (12,-7)×1 (13,-3)×1. south 6 m at (9, 43), cut walk and kerb.
- terrace · 2 parked · (11,-8)×3 (11,-7)×3 (11,-2)×3 (11,-1)×3. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 2 parked · (12,-6)×2 (13,-5)×2 (13,-4)×2 (12,-1)×2. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 2 parked · (12,-2)×0. east 6 m at (43, -9), cut walk and kerb.
- terrace · 1 parked · (-5,5)×1. north 6 m at (-9, -43), cut walk and kerb.
- terrace · 1 parked · (-4,5)×2 (0,6)×2 (2,8)×2 (2,9)×2. east 6 m at (43, -9), cut walk and kerb.
- terrace · 1 parked · (-1,5)×0 (0,7)×0 (1,8)×0. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 1 parked · (0,5)×3 (-5,6)×3. south 6 m at (9, 43), cut walk and kerb.
- terrace · 2 parked · (-5,5)×1. south 6 m at (9, 43), cut walk and kerb.
- terrace · 2 parked · (-4,5)×2 (0,6)×2 (2,8)×2 (2,9)×2. west 6 m at (-43, 9), cut walk and kerb.
- terrace · 2 parked · (-1,5)×0 (0,7)×0 (1,8)×0. east 6 m at (43, -9), cut walk and kerb.
- terrace · 2 parked · (0,5)×3 (-5,6)×3. north 6 m at (-9, -43), cut walk and kerb.

### tools/make_blocks.py

- houses · 1 parked · (-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1. east 6 m at (43, -28), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0. north 6 m at (-28, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1. east 6 m at (43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0. north 6 m at (20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2. west 6 m at (-43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1. south 6 m at (30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0. east 6 m at (43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-5,-31)×2 (-1,-31)×2 (-1,-30)×2 (0,-27)×2 (1,-27)×2 (-7,-26)×2 (-3,-26)×2 (-2,-26)×2 (-1,-26)×2 (-5,-24)×2 (0,-24)×2 (-5,-23)×2 (-7,-22)×2 (-4,-21)×2 (-1,-21)×2 (-5,-20)×2 (0,-20)×2 (-7,-19)×2 (2,-19)×2 (0,-18)×2 (0,-16)×2 (-7,-15)×2 (1,-15)×2 (2,-15)×2 (0,-13)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-4,-31)×1 (-5,-30)×1 (0,-30)×1 (-4,-26)×1 (-4,-25)×1 (2,-25)×1 (0,-23)×1 (-6,-22)×1 (1,-22)×1 (-6,-21)×1 (2,-21)×1 (1,-19)×1 (-5,-18)×1 (-4,-18)×1 (0,-17)×1 (2,-17)×1 (1,-16)×1 (-2,-15)×1 (-5,-14)×1 (-1,-14)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (0,-31)×3 (-4,-30)×3 (-5,-29)×3 (2,-29)×3 (-6,-28)×3 (1,-28)×3 (2,-28)×3 (-6,-27)×3 (-5,-27)×3 (2,-26)×3 (-7,-25)×3 (-1,-25)×3 (-1,-24)×3 (-6,-20)×3 (-6,-19)×3 (-7,-18)×3 (2,-18)×3 (-7,-17)×3 (-5,-17)×3 (-4,-16)×3 (-6,-15)×3 (-3,-15)×3 (0,-14)×3 (-5,-13)×3 (-4,-13)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-7,-29)×0 (-3,-29)×0 (-2,-29)×0 (0,-29)×0 (-7,-28)×0 (-6,-26)×0 (1,-26)×0 (-4,-24)×0 (2,-22)×0 (-7,-21)×0 (1,-21)×0 (1,-20)×0 (-1,-18)×0 (-6,-16)×0 (-5,-16)×0 (-1,-16)×0 (-4,-14)×0 (-1,-13)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1. east 6 m at (43, -28), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0. north 6 m at (-28, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1. east 6 m at (43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0. north 6 m at (20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2. west 6 m at (-43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1. south 6 m at (30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0. east 6 m at (43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (10,-28)×2 (9,-26)×2 (11,-21)×2 (18,-20)×2 (8,-18)×2 (9,-16)×2 (13,-16)×2 (8,-14)×2 (18,-13)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (11,-28)×1 (9,-25)×1 (9,-22)×1 (12,-21)×1 (17,-21)×1 (8,-17)×1 (10,-17)×1 (9,-15)×1 (18,-14)×1 (12,-13)×1 (10,-12)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (8,-27)×0 (8,-23)×0 (12,-20)×0 (11,-15)×0 (17,-13)×0 (9,-12)×0 (16,-12)×0 (17,-11)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (10,-26)×3 (8,-24)×3 (17,-22)×3 (9,-21)×3 (11,-20)×3 (17,-20)×3 (18,-19)×3 (10,-18)×3 (18,-16)×3 (12,-14)×3 (8,-13)×3 (18,-12)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- shops · 1 rows · (-3,-25)×3 (-3,-24)×3 (-3,-21)×1 (-3,-20)×3 (-6,-13)×1 (-3,-13)×3 (-2,-13)×1 (1,-13)×3 (-5,-12)×1 (0,-12)×1 (-7,-11)×1 (-4,-11)×1 (-1,-11)×1 (-6,-10)×3 (-4,-10)×3. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (-2,-24)×2 (-2,-21)×0 (-3,-14)×2 (-2,-14)×2 (-3,-12)×2 (-2,-12)×2 (2,-11)×0 (-3,-10)×0 (-2,-10)×0 (-1,-10)×2 (1,-10)×0. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (15,-25)×2 (16,-24)×0 (12,-19)×2 (16,-11)×0 (10,-10)×0 (16,-10)×2. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (16,-25)×3 (16,-20)×3 (11,-19)×3 (13,-19)×3 (11,-18)×3 (9,-11)×1 (10,-11)×3 (15,-11)×1 (9,-10)×1 (15,-10)×1. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- houses · 1 parked · (-20,-12)×0 (-21,-2)×0 (-20,-1)×0. north 6 m at (-28, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (-20,-11)×2 (-21,-6)×2 (-21,-5)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (-22,-9)×1 (-21,-4)×1 (-21,-3)×1. east 6 m at (43, -28), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-20,-12)×0 (-21,-2)×0 (-20,-1)×0. north 6 m at (20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-20,-11)×2 (-21,-6)×2 (-21,-5)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-22,-9)×1 (-21,-4)×1 (-21,-3)×1. east 6 m at (43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-20,-12)×0 (-21,-2)×0 (-20,-1)×0. east 6 m at (43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-20,-11)×2 (-21,-6)×2 (-21,-5)×2. west 6 m at (-43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-22,-9)×1 (-21,-4)×1 (-21,-3)×1. south 6 m at (30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-20,-12)×0 (-21,-2)×0 (-20,-1)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-20,-11)×2 (-21,-6)×2 (-21,-5)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-22,-9)×1 (-21,-4)×1 (-21,-3)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-20,-12)×0 (-21,-2)×0 (-20,-1)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-20,-11)×2 (-21,-6)×2 (-21,-5)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-22,-9)×1 (-21,-4)×1 (-21,-3)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-20,-12)×0 (-21,-2)×0 (-20,-1)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-20,-11)×2 (-21,-6)×2 (-21,-5)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-22,-9)×1 (-21,-4)×1 (-21,-3)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-20,-12)×0 (-21,-2)×0 (-20,-1)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-20,-11)×2 (-21,-6)×2 (-21,-5)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-22,-10)×3 (-22,-8)×3 (-22,-7)×3 (-21,-7)×3 (-20,-2)×3 (-21,-1)×3 (-21,0)×3 (-20,0)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-22,-9)×1 (-21,-4)×1 (-21,-3)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- docks · 1 parked · (-17,-12)×3 (-17,-11)×3 (-16,-10)×3 (-16,-9)×3 (-15,-8)×3 (-15,-7)×3 (-14,-6)×3 (-14,-5)×3 (-13,-3)×3 (-13,-2)×3. north 6 m at (-6, -43), cut walk and kerb.
- shops · 1 rows · (-20,-9)×2 (-19,-8)×0 (-18,-6)×0 (-17,-4)×2 (-18,-2)×2 (-17,0)×2. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (-20,-8)×3 (-19,-7)×3 (-19,-6)×1 (-19,-5)×1 (-18,-5)×1 (-19,-4)×3 (-18,-3)×3 (-17,-3)×3 (-17,-2)×1 (-17,-1)×3. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (-4,-9)×3 (-4,-8)×1 (-1,-8)×3 (1,-5)×1 (1,-4)×3. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (-7,-6)×2 (2,-6)×0 (-4,-1)×0 (-1,-1)×0. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- houses · 1 parked · (12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1. east 6 m at (43, -28), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (13,-8)×0 (13,-6)×0. north 6 m at (-28, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (13,-7)×2 (14,-7)×2 (13,-1)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (14,-4)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1. east 6 m at (43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (13,-8)×0 (13,-6)×0. north 6 m at (20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (13,-7)×2 (14,-7)×2 (13,-1)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (14,-4)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1. south 6 m at (30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (13,-8)×0 (13,-6)×0. east 6 m at (43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (13,-7)×2 (14,-7)×2 (13,-1)×2. west 6 m at (-43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (14,-4)×3. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (13,-8)×0 (13,-6)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (13,-7)×2 (14,-7)×2 (13,-1)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (14,-4)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (13,-8)×0 (13,-6)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (13,-7)×2 (14,-7)×2 (13,-1)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (14,-4)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (13,-8)×0 (13,-6)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (13,-7)×2 (14,-7)×2 (13,-1)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (14,-4)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (12,-9)×1 (13,-9)×1 (12,-8)×1 (14,-5)×1 (13,-2)×1 (14,-1)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (13,-8)×0 (13,-6)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (13,-7)×2 (14,-7)×2 (13,-1)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (14,-4)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- offices · 1 rows · (-3,-8)×0 (-2,-8)×0 (-3,-7)×0. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- offices · 1 rows · (-2,-7)×1. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- offices · 1 rows · (0,-5)×2 (0,-4)×2 (-3,-2)×2 (-2,-2)×2. south 6 m at (0, 43), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (10,-8)×0 (9,-7)×2 (9,-4)×2 (10,-4)×2 (12,-4)×2 (12,-3)×2 (10,-2)×0. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (10,-7)×3 (9,-6)×3 (9,-5)×1 (12,-5)×1. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- offices · 1 rows · (7,-6)×1 (7,-4)×1 (10,-3)×1 (11,-3)×1. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- offices · 1 rows · (8,-6)×3 (8,-5)×3. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- offices · 1 rows · (8,-4)×2. south 6 m at (0, 43), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (-3,5)×2 (-2,5)×2 (-3,6)×2. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- shops · 1 rows · (-2,6)×1 (-3,7)×1 (-3,8)×3. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- houses · 1 parked · (-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0. north 6 m at (-28, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (-5,7)×1 (0,9)×1. east 6 m at (43, -28), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 1 parked · (1,9)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0. north 6 m at (20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (-5,7)×1 (0,9)×1. east 6 m at (43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 2 parked · (1,9)×3. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0. east 6 m at (43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2. west 6 m at (-43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (-5,7)×1 (0,9)×1. south 6 m at (30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 3 parked · (1,9)×3. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (-5,7)×1 (0,9)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 4 parked · (1,9)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0. west 6 m at (-43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (-5,7)×1 (0,9)×1. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 5 parked · (1,9)×3. south 6 m at (23, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (-5,7)×1 (0,9)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 6 parked · (1,9)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-4,6)×0 (-1,7)×0 (0,8)×0 (-5,9)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-1,6)×2 (-4,7)×2 (-5,8)×2 (-2,9)×2. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (-5,7)×1 (0,9)×1. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- houses · 7 parked · (1,9)×3. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.

### tools/make_civic.py

- school · 1 parked · (-3,-27)×3 (-3,-19)×3. east 6 m at (43, 13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- school · 1 parked · (-2,-27)×1 (-2,-19)×1. west 6 m at (-43, -13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- school · 1 parked · (11,-25)×1 (17,-16)×1. west 6 m at (-43, -13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- school · 1 parked · (12,-25)×2. north 6 m at (13, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- school · 1 parked · (11,-24)×3 (16,-16)×3. east 6 m at (43, 13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- school · 1 parked · (12,-24)×0. south 6 m at (-13, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- police_station · 1 rows · (-6,-7)×3. east 6 m at (43, -20), cut walk and kerb.
- school · 1 parked · (-18,-4)×2. north 6 m at (13, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- school · 1 parked · (11,-4)×2. north 6 m at (13, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- town_hall · 1 rows · (-6,-3)×3. west 6 m at (-43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- hospital · 1 rows · (1,-3)×1. west 6 m at (-43, -22), cut walk and kerb.
- fire_station · 1 parked · (1,-2)×0. west 6 m at (-43, 14), cut walk and kerb.
- fire_station · 2 parked · (1,-2)×0. south 6 m at (-6, 43), cut walk and kerb.
- fire_station · 3 parked · (1,-2)×0. south 6 m at (5, 43), cut walk and kerb; clear ring lamp.
- school · 1 parked · (-3,0)×2. north 6 m at (13, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- school · 1 parked · (-2,8)×1. west 6 m at (-43, -13), cut walk and kerb; extend paved approach to the lot, check obstacles.

### tools/make_districts.py

- bungalows · 1 parked · (-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3. east 6 m at (43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2. north 6 m at (0, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1. west 6 m at (-43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0. south 6 m at (0, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3. east 6 m at (43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0. south 6 m at (-2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3. east 6 m at (43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0. south 6 m at (-2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (-7,-31)×3 (2,-31)×3 (-7,-27)×3 (2,-27)×3 (2,-24)×3 (-1,-23)×3 (-7,-20)×3 (-1,-20)×3 (-1,-17)×3 (0,-15)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (-6,-31)×2 (1,-31)×2 (-4,-28)×2 (-1,-27)×2 (-4,-23)×2 (-1,-22)×2 (-4,-20)×2 (2,-20)×2 (-4,-19)×2 (2,-16)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (-7,-30)×1 (2,-30)×1 (-1,-29)×1 (-5,-28)×1 (-1,-28)×1 (-7,-24)×1 (-5,-22)×1 (-4,-22)×1 (0,-22)×1 (-5,-19)×1 (-4,-17)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (-4,-29)×0 (0,-28)×0 (-4,-27)×0 (-6,-25)×0 (1,-25)×0 (-6,-24)×0 (1,-24)×0 (-1,-19)×0 (0,-19)×0 (-7,-16)×0 (-5,-15)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2. north 6 m at (0, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3. east 6 m at (43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1. west 6 m at (-43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0. south 6 m at (0, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3. east 6 m at (43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0. south 6 m at (-2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3. east 6 m at (43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0. south 6 m at (-2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (7,-31)×2 (10,-29)×2 (8,-28)×2 (9,-28)×2 (8,-25)×2 (11,-17)×2 (10,-16)×2 (13,-15)×2 (18,-11)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (8,-31)×3 (7,-30)×3 (10,-25)×3 (17,-25)×3 (10,-24)×3 (17,-24)×3 (17,-23)×3 (10,-20)×3 (13,-20)×3 (18,-18)×3 (9,-17)×3 (18,-17)×3 (8,-16)×3 (8,-15)×3 (10,-15)×3 (18,-15)×3 (18,-10)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (9,-27)×1 (10,-23)×1 (13,-21)×1 (10,-19)×1 (9,-14)×1 (9,-13)×1 (16,-13)×1 (11,-12)×1 (17,-12)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (10,-27)×0 (8,-26)×0 (8,-22)×0 (18,-22)×0 (8,-21)×0 (18,-21)×0 (17,-19)×0 (9,-18)×0 (10,-14)×0 (10,-13)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- estate · 1 rows · (-6,-30)×0 (1,-30)×0 (-5,-25)×0 (-5,-21)×0 (1,-18)×0 (-6,-17)×0 (1,-17)×0 (-1,-15)×0. south 6 m at (20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- estate · 1 rows · (-6,-29)×2 (-5,-26)×2 (-7,-23)×2 (0,-21)×2. north 6 m at (-20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- estate · 1 rows · (1,-29)×3 (2,-23)×3. east 6 m at (43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- estate · 1 rows · (0,-26)×1 (0,-25)×1 (-6,-23)×1 (1,-23)×1 (-6,-18)×1 (-4,-15)×1. west 6 m at (-43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- estate · 1 rows · (8,-30)×2 (14,-28)×2 (17,-27)×2 (18,-27)×2 (17,-26)×2 (18,-23)×2 (10,-22)×2 (9,-20)×2 (11,-14)×2. north 6 m at (-20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- estate · 1 rows · (9,-30)×3 (9,-29)×3 (12,-17)×3. east 6 m at (43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- estate · 1 rows · (10,-30)×1 (13,-29)×1 (14,-29)×1 (9,-23)×1 (10,-21)×1 (8,-20)×1 (13,-17)×1. west 6 m at (-43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- estate · 1 rows · (8,-29)×0 (18,-26)×0 (18,-25)×0 (9,-24)×0 (18,-24)×0 (8,-19)×0 (9,-19)×0 (11,-16)×0 (12,-16)×0 (12,-15)×0 (11,-13)×0. south 6 m at (20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- warehouses · 1 rows · (7,-29)×3 (7,-27)×2 (7,-26)×3 (7,-23)×3 (7,-22)×3 (7,-17)×3 (8,-12)×3 (7,-11)×3 (8,-11)×2 (7,-10)×2. east 6 m at (43, -5), cut walk and kerb; clear ring lamp.
- warehouses · 1 rows · (7,-28)×0 (7,-21)×0 (7,-18)×0 (7,-16)×0 (7,-12)×0. west 6 m at (-43, 4), cut walk and kerb; clear ring lamp.
- warehouses · 1 rows · (7,-13)×1. west 6 m at (-43, -5), cut walk and kerb; clear ring lamp.
- sports_ground · 1 parked · (-3,-28)×1 (-3,-16)×1. east 6 m at (43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sports_ground · 1 parked · (-2,-28)×0. north 6 m at (10, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sports_ground · 1 parked · (-2,-16)×3. west 6 m at (-43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sports_ground · 2 parked · (-3,-28)×1 (-3,-16)×1. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sports_ground · 2 parked · (-2,-28)×0. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sports_ground · 2 parked · (-2,-16)×3. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- retail · 1 rows · (15,-28)×0 (16,-26)×0 (16,-23)×0 (16,-22)×0 (14,-21)×0 (14,-19)×0 (15,-15)×0 (14,-11)×0 (14,-10)×0. south 6 m at (-5, 43), cut walk and kerb; clear ring lamp.
- retail · 1 rows · (16,-28)×1 (15,-27)×1 (14,-22)×1 (16,-21)×1 (16,-19)×1 (12,-18)×1 (14,-18)×1 (13,-11)×1 (13,-10)×1. west 6 m at (-43, -5), cut walk and kerb; clear ring lamp.
- retail · 1 rows · (16,-27)×2 (15,-26)×2 (13,-25)×2 (15,-14)×2 (14,-13)×2 (15,-12)×2. north 6 m at (4, -43), cut walk and kerb; clear ring lamp.
- retail · 1 rows · (13,-24)×3 (13,-18)×3 (15,-13)×3. east 6 m at (43, 4), cut walk and kerb; clear ring lamp.
- sports_ground · 1 parked · (11,-27)×3 (12,-27)×3 (11,-26)×3 (16,-17)×3. west 6 m at (-43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sports_ground · 1 parked · (12,-26)×1 (16,-18)×1 (17,-18)×1 (17,-17)×1. east 6 m at (43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sports_ground · 2 parked · (11,-27)×3 (12,-27)×3 (11,-26)×3 (16,-17)×3. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sports_ground · 2 parked · (12,-26)×1 (16,-18)×1 (17,-18)×1 (17,-17)×1. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- filling_station · 1 rows · (14,-27)×1 (14,-12)×1. south 6 m at (-20, 43), cut walk and kerb.
- filling_station · 1 rows · (14,-20)×3. north 6 m at (19, -43), cut walk and kerb.
- filling_station · 1 rows · (-2,-25)×1. south 6 m at (-20, 43), cut walk and kerb.
- works · 1 rows · (7,-25)×0 (7,-20)×0 (7,-19)×0 (7,-14)×0 (8,-10)×0. east 6 m at (43, 30), cut walk and kerb.
- works · 1 rows · (7,-24)×1 (7,-15)×1. south 6 m at (-30, 43), cut walk and kerb.
- village_green · 1 parked · (-3,-23)×3 (-2,-23)×3. north 6 m at (-14, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- village_green · 1 parked · (-3,-22)×0. east 6 m at (43, -14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- village_green · 1 parked · (-2,-22)×2. west 6 m at (-43, 14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- retail · 1 rows · (-2,-20)×1. west 6 m at (-43, -5), cut walk and kerb; clear ring lamp.
- retail · 1 rows · (-3,-11)×3 (-2,-11)×3. east 6 m at (43, 4), cut walk and kerb; clear ring lamp.
- village_green · 1 parked · (16,-15)×3 (16,-14)×3. north 6 m at (-14, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- village_green · 1 parked · (17,-15)×0 (17,-14)×0. east 6 m at (43, -14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- warehouses · 1 rows · (-19,-12)×1 (-18,-12)×1 (-19,-11)×1 (-19,-9)×1 (-16,-7)×1 (-15,-5)×1. west 6 m at (-43, -5), cut walk and kerb; clear ring lamp.
- warehouses · 1 rows · (-19,-10)×3 (-17,-10)×2 (-17,-9)×3 (-18,-8)×3 (-16,-8)×3 (-17,-5)×2 (-16,-4)×3 (-14,-4)×2 (-16,-2)×3 (-14,-2)×3 (-16,-1)×2 (-16,0)×3 (-13,0)×3. east 6 m at (43, -5), cut walk and kerb; clear ring lamp.
- warehouses · 1 rows · (-18,-7)×0 (-17,-6)×0 (-15,-6)×0 (-16,-5)×0 (-15,-4)×0 (-16,-3)×0 (-14,-3)×0 (-15,-1)×0 (-13,-1)×0 (-14,0)×0. west 6 m at (-43, 4), cut walk and kerb; clear ring lamp.
- works · 1 rows · (-18,-11)×0 (-14,-1)×0. east 6 m at (43, 30), cut walk and kerb.
- works · 1 rows · (-18,-10)×2 (-18,-9)×2 (-17,-8)×2 (-15,-3)×2 (-15,0)×2. west 6 m at (-43, -30), cut walk and kerb.
- works · 1 rows · (-16,-6)×3 (-15,-2)×3. north 6 m at (30, -43), cut walk and kerb.
- warehouses · 1 rows · (7,-9)×2 (8,-9)×2 (7,-2)×3 (8,-2)×3 (9,-1)×2. east 6 m at (43, -5), cut walk and kerb; clear ring lamp.
- warehouses · 1 rows · (7,-8)×0. west 6 m at (-43, 4), cut walk and kerb; clear ring lamp.
- warehouses · 1 rows · (7,-3)×1 (10,-1)×1. west 6 m at (-43, -5), cut walk and kerb; clear ring lamp.
- works · 1 rows · (9,-9)×1 (8,-8)×1. south 6 m at (-30, 43), cut walk and kerb.
- works · 1 rows · (9,-8)×2. west 6 m at (-43, -30), cut walk and kerb.
- works · 1 rows · (9,-2)×3 (7,-1)×3 (8,-1)×3. north 6 m at (30, -43), cut walk and kerb.
- bungalows · 1 parked · (14,-9)×1 (14,-2)×1. west 6 m at (-43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (14,-8)×2 (14,-6)×2. north 6 m at (0, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (14,-3)×0. south 6 m at (0, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (14,-9)×1 (14,-2)×1. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (14,-8)×2 (14,-6)×2. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (14,-3)×0. south 6 m at (-2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (14,-9)×1 (14,-2)×1. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (14,-8)×2 (14,-6)×2. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (14,-3)×0. south 6 m at (-2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (14,-9)×1 (14,-2)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (14,-8)×2 (14,-6)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (14,-3)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (14,-9)×1 (14,-2)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (14,-8)×2 (14,-6)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (14,-3)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (14,-9)×1 (14,-2)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (14,-8)×2 (14,-6)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (14,-3)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- filling_station · 1 rows · (2,-8)×3. north 6 m at (19, -43), cut walk and kerb.
- retail · 1 rows · (7,-7)×1. west 6 m at (-43, -5), cut walk and kerb; clear ring lamp.
- retail · 1 rows · (8,-7)×0. south 6 m at (-5, 43), cut walk and kerb; clear ring lamp.
- bungalows · 1 parked · (-22,-6)×0. south 6 m at (0, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (-22,-5)×3 (-22,-3)×3. east 6 m at (43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (-22,-4)×2 (-22,0)×2. north 6 m at (0, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (-22,-6)×0. south 6 m at (-2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (-22,-5)×3 (-22,-3)×3. east 6 m at (43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (-22,-4)×2 (-22,0)×2. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (-22,-6)×0. south 6 m at (-2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (-22,-5)×3 (-22,-3)×3. east 6 m at (43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (-22,-4)×2 (-22,0)×2. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (-22,-6)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (-22,-5)×3 (-22,-3)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (-22,-4)×2 (-22,0)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (-22,-6)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (-22,-5)×3 (-22,-3)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (-22,-4)×2 (-22,0)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (-22,-6)×0. south 6 m at (2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (-22,-5)×3 (-22,-3)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (-22,-4)×2 (-22,0)×2. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- filling_station · 1 rows · (7,-5)×0. east 6 m at (43, 19), cut walk and kerb.
- warehouses · 1 rows · (-7,-1)×0. west 6 m at (-43, 4), cut walk and kerb; clear ring lamp.
- warehouses · 1 rows · (-6,0)×3 (1,0)×3. east 6 m at (43, -5), cut walk and kerb; clear ring lamp.
- warehouses · 1 rows · (-1,0)×1. west 6 m at (-43, -5), cut walk and kerb; clear ring lamp.
- works · 1 rows · (2,-1)×0. east 6 m at (43, 30), cut walk and kerb.
- works · 1 rows · (-5,0)×3. north 6 m at (30, -43), cut walk and kerb.
- works · 1 rows · (0,0)×1. south 6 m at (-30, 43), cut walk and kerb.
- warehouses · 1 rows · (1,5)×2 (2,5)×3 (1,6)×2. east 6 m at (43, -5), cut walk and kerb; clear ring lamp.
- works · 1 rows · (2,6)×2 (1,7)×2. west 6 m at (-43, -30), cut walk and kerb.
- works · 1 rows · (2,7)×0. east 6 m at (43, 30), cut walk and kerb.
- retail · 1 rows · (-2,7)×0. south 6 m at (-5, 43), cut walk and kerb; clear ring lamp.
- bungalows · 1 parked · (-4,8)×1 (-3,9)×1. west 6 m at (-43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 1 parked · (-1,8)×3 (-4,9)×3 (-1,9)×3. east 6 m at (43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (-4,8)×1 (-3,9)×1. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 2 parked · (-1,8)×3 (-4,9)×3 (-1,9)×3. east 6 m at (43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (-4,8)×1 (-3,9)×1. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 3 parked · (-1,8)×3 (-4,9)×3 (-1,9)×3. east 6 m at (43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (-4,8)×1 (-3,9)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 4 parked · (-1,8)×3 (-4,9)×3 (-1,9)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (-4,8)×1 (-3,9)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 5 parked · (-1,8)×3 (-4,9)×3 (-1,9)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (-4,8)×1 (-3,9)×1. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- bungalows · 6 parked · (-1,8)×3 (-4,9)×3 (-1,9)×3. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- village_green · 1 parked · (-6,9)×1. south 6 m at (14, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.

### tools/make_eastfield_row.py

- eastfield_row · 1 Court · (9,-3)×0. east 6 m at (43, 6), cut walk and kerb.

### tools/make_megacorp.py

- megacorp_tower · 1 parked · (-4,-5)×0. north 6 m at (23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- megacorp_tower · 2 parked · (-4,-5)×0. east 6 m at (43, 10), cut walk and kerb.

### tools/make_oxgate.py

- oxgate_row_c · 1 parked · (-69,66)×1. east 6 m at (43, 24), cut walk and kerb.
- oxgate_row_c · 1 parked · (-67,67)×2. south 6 m at (-24, 43), cut walk and kerb.
- oxgate_row_c · 1 parked · (-69,68)×0. east 6 m at (43, -24), cut walk and kerb.
- oxgate_row_a · 1 parked · (-68,66)×3. west 6 m at (-43, -24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_row_a · 1 parked · (-70,68)×0. north 6 m at (12, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_row_a · 1 parked · (-68,68)×0. west 6 m at (-43, -24), cut walk and kerb.
- oxgate_row_b · 1 parked · (-70,67)×2. south 6 m at (-24, 43), cut walk and kerb.
- oxgate_row_b · 1 parked · (-68,67)×2. west 6 m at (-43, 24), cut walk and kerb.
- oxgate_row_b · 1 parked · (-67,68)×0. north 6 m at (12, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_row_b · 1 parked · (-69,69)×1. east 6 m at (43, 12), cut walk and kerb.
- oxgate_steves · 1 parked · (-69,67)×2. east 6 m at (43, 17), cut walk and kerb.

### tools/make_oxgate_campus.py

- oxgate_campus_67_78 · 1 parked · (-67,78)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_campus_67_78 · 2 parked · (-67,78)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_campus_67_78 · 3 parked · (-67,78)×0. east 6 m at (43, -3), cut walk and kerb; clear ring lamp.
- oxgate_campus_67_78 · 4 parked · (-67,78)×0. south 6 m at (-20, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.

### tools/make_oxgate_cereal.py

- oxgate_mill_77_73 · 1 EastCourt · (-77,73)×0. south 6 m at (20, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_boilers_74_72 · 1 StaffLot · (-74,72)×0. west 6 m at (-43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_boilers_74_72 · 2 TriangleLot · (-74,72)×0. west 6 m at (-43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_boilers_73_72 · 1 StaffLot · (-73,72)×0. west 6 m at (-43, 30), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_boilers_73_72 · 2 TriangleLot · (-73,72)×0. west 6 m at (-43, 2), cut walk and kerb; requires a street connection first.
- oxgate_boilers_74_73 · 1 CarLot · (-74,73)×0. west 6 m at (-43, 29), cut walk and kerb.
- oxgate_boilers_74_73 · 2 StaffLot · (-74,73)×0. west 6 m at (-43, -4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_boilers_73_73 · 1 StaffLot · (-73,73)×0. west 6 m at (-43, -4), cut walk and kerb; requires a street connection first.
- oxgate_boilers_74_74 · 1 CarLot · (-74,74)×0. west 6 m at (-43, -28), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_boilers_73_74 · 1 rows · (-73,74)×0. north 6 m at (-16, -43), cut walk and kerb; requires a street connection first.

### tools/make_oxgate_county.py

- oxgate_county_75_81 · 1 Visitors · (-75,81)×0. north 6 m at (18, -43), cut walk and kerb.
- oxgate_county_75_81 · 2 Impound · (-75,81)×0. north 6 m at (0, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_county_75_81 · 3 ImpoundIn · (-75,81)×0. north 6 m at (-1, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_county_75_81 · 4 rows · (-75,81)×0. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_county_75_81 · 5 parked · (-75,81)×0. north 6 m at (-1, -43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_county_76_81 · 1 Lot · (-76,81)×0. east 6 m at (43, 11.7), cut walk and kerb.
- oxgate_county_76_82 · 1 Bays · (-76,82)×0. west 6 m at (-43, -3.8), cut walk and kerb; clear ring lamp.
- oxgate_county_77_81 · 1 Bays · (-77,81)×0. west 6 m at (-43, -3.8), cut walk and kerb; clear ring lamp.
- oxgate_county_77_81 · 2 parked · (-77,81)×0. east 6 m at (43, -3), cut walk and kerb; clear ring lamp.
- oxgate_county_77_81 · 3 parked · (-77,81)×0. east 6 m at (43, -3), cut walk and kerb; clear ring lamp.
- oxgate_county_77_81 · 4 parked · (-77,81)×0. south 6 m at (28, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_county_77_82 · 1 Pad · (-77,82)×0. west 6 m at (-43, -3.8), cut walk and kerb; clear ring lamp.
- oxgate_county_77_82 · 2 parked · (-77,82)×0. west 6 m at (-43, -6), cut walk and kerb.

### tools/make_oxgate_crossroads.py

- oxgate_strip_1w · 1 Pad · (-65,76)×0. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_1e · 1 Pad · (-64,76)×0. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- oxgate_strip_2w · 1 Pad · (-65,77)×0. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- oxgate_strip_2e · 1 Pad · (-64,77)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_3w · 1 Pad · (-65,78)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_3e · 1 Pad · (-64,78)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_4w · 1 Pad · (-65,79)×0. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_4e · 1 Pad · (-64,79)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_5w · 1 Pad · (-65,80)×0. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_5e · 1 Pad · (-64,80)×0. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- oxgate_strip_6w · 1 Pad · (-65,81)×0. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_6e · 1 Pad · (-64,81)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_7w · 1 Pad · (-65,82)×0. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_7e · 1 Pad · (-64,82)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_8w · 1 Pad · (-65,83)×0. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- oxgate_strip_8e · 1 Pad · (-64,83)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_9w · 1 Pad · (-65,84)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- oxgate_strip_9e · 1 Pad · (-64,84)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.

### tools/make_oxgate_downtown.py

- oxgate_big_70_81 · 1 Pad2 · (-70,81)×0. west 6 m at (-43, -2), cut walk and kerb; clear ring lamp.
- oxgate_big_70_81 · 2 Pad6 · (-70,81)×0. west 6 m at (-43, 5), cut walk and kerb; clear ring lamp.
- oxgate_big_70_81 · 3 Pad7 · (-70,81)×0. east 6 m at (43, -3), cut walk and kerb; clear ring lamp.
- oxgate_big_70_81 · 4 parked · (-70,81)×0. east 6 m at (43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_big_70_82 · 1 Pad8 · (-70,82)×0. east 6 m at (43, -3), cut walk and kerb; clear ring lamp.
- oxgate_big_70_82 · 2 parked · (-70,82)×0. east 6 m at (43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_big_70_82 · 3 parked · (-70,82)×0. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_big_70_83 · 1 Pad2 · (-70,83)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_big_70_83 · 2 Pad6 · (-70,83)×0. west 6 m at (-43, 1), cut walk and kerb; clear ring lamp.
- oxgate_big_70_83 · 3 parked · (-70,83)×0. east 6 m at (43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_big_71_81 · 1 Pad3 · (-71,81)×0. east 6 m at (43, 2), cut walk and kerb; clear ring lamp.
- oxgate_big_71_81 · 2 Pad5 · (-71,81)×0. west 6 m at (-43, 1), cut walk and kerb; clear ring lamp.
- oxgate_big_71_81 · 3 parked · (-71,81)×0. east 6 m at (43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_big_71_83 · 1 Pad3 · (-71,83)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_big_71_83 · 2 Pad5 · (-71,83)×0. west 6 m at (-43, 0), cut walk and kerb; clear ring lamp.
- oxgate_big_71_83 · 3 parked · (-71,83)×0. east 6 m at (43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_big_72_81 · 1 Pad1 · (-72,81)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_big_72_81 · 2 Pad5 · (-72,81)×0. west 6 m at (-43, 1), cut walk and kerb; clear ring lamp.
- oxgate_big_72_81 · 3 Pad7 · (-72,81)×0. east 6 m at (43, -3), cut walk and kerb; clear ring lamp.
- oxgate_big_72_81 · 4 parked · (-72,81)×0. west 6 m at (-43, -3.8), cut walk and kerb; clear ring lamp.
- oxgate_big_72_81 · 5 parked · (-72,81)×0. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_big_72_82 · 1 Pad2 · (-72,82)×0. west 6 m at (-43, -2), cut walk and kerb; clear ring lamp.
- oxgate_big_72_82 · 2 Pad4 · (-72,82)×0. east 6 m at (43, 2), cut walk and kerb; clear ring lamp.
- oxgate_big_72_82 · 3 parked · (-72,82)×0. west 6 m at (-43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_big_72_83 · 1 Pad2 · (-72,83)×0. west 6 m at (-43, -2), cut walk and kerb; clear ring lamp.
- oxgate_big_72_83 · 2 Pad6 · (-72,83)×0. west 6 m at (-43, 5), cut walk and kerb; clear ring lamp.
- oxgate_big_72_83 · 3 parked · (-72,83)×0. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_court_78_81 · 1 Bays · (-78,81)×0. east 6 m at (43, -5), cut walk and kerb; clear ring lamp.
- oxgate_court_78_81 · 2 parked · (-78,81)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_court_78_82 · 1 LotNorth · (-78,82)×0. east 6 m at (43, -20.9), cut walk and kerb.
- oxgate_court_78_82 · 2 LotSouth · (-78,82)×0. east 6 m at (43, 11.7), cut walk and kerb.
- oxgate_court_79_81 · 1 LotNorth · (-79,81)×0. east 6 m at (43, -11.7), cut walk and kerb.
- oxgate_court_79_81 · 2 LotSouth · (-79,81)×0. east 6 m at (43, 20.9), cut walk and kerb.
- oxgate_court_79_82 · 1 Bays · (-79,82)×0. east 6 m at (43, 5), cut walk and kerb; clear ring lamp.
- oxgate_court_79_82 · 2 parked · (-79,82)×0. west 6 m at (-43, 6), cut walk and kerb.
- oxgate_court_80_81 · 1 Bays · (-80,81)×0. west 6 m at (-43, 5), cut walk and kerb; clear ring lamp.
- oxgate_court_80_81 · 2 parked · (-80,81)×0. east 6 m at (43, 6), cut walk and kerb.
- oxgate_court_80_82 · 1 Bays · (-80,82)×0. west 6 m at (-43, -5), cut walk and kerb; clear ring lamp.
- oxgate_court_80_82 · 2 parked · (-80,82)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_hall_75_77 · 1 Bays · (-75,77)×0. east 6 m at (43, 5), cut walk and kerb; clear ring lamp.
- oxgate_hall_75_78 · 1 DriveDock · (-75,78)×0. north 6 m at (3.8, -43), cut walk and kerb; clear ring lamp.
- oxgate_hall_75_78 · 2 DriveDock · (-75,78)×0. north 6 m at (3.8, -43), cut walk and kerb; clear ring lamp.
- oxgate_hall_76_77 · 1 LotNorth · (-76,77)×0. east 6 m at (43, -20.9), cut walk and kerb.
- oxgate_hall_76_77 · 2 LotSouth · (-76,77)×0. east 6 m at (43, 11.7), cut walk and kerb.
- oxgate_hall_76_78 · 1 Bays · (-76,78)×0. east 6 m at (43, 5), cut walk and kerb; clear ring lamp.
- oxgate_hall_77_77 · 1 Bays · (-77,77)×0. east 6 m at (43, -5), cut walk and kerb; clear ring lamp.
- oxgate_porch_70_84 · 1 Pad6 · (-70,84)×0. east 6 m at (43, -3.8), cut walk and kerb; clear ring lamp.
- oxgate_porch_70_84 · 2 Pad11 · (-70,84)×0. east 6 m at (43, -3), cut walk and kerb; clear ring lamp.
- oxgate_porch_70_84 · 3 parked · (-70,84)×0. east 6 m at (43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_porch_70_85 · 1 Pad3 · (-70,85)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_porch_70_85 · 2 parked · (-70,85)×0. west 6 m at (-43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_porch_70_86 · 1 Pad3 · (-70,86)×0. west 6 m at (-43, -1), cut walk and kerb; clear ring lamp.
- oxgate_porch_70_86 · 2 Pad8 · (-70,86)×0. west 6 m at (-43, 5), cut walk and kerb; clear ring lamp.
- oxgate_porch_70_86 · 3 parked · (-70,86)×0. west 6 m at (-43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_porch_71_84 · 1 Pad4 · (-71,84)×0. east 6 m at (43, 2), cut walk and kerb; clear ring lamp.
- oxgate_porch_71_84 · 2 Pad7 · (-71,84)×0. west 6 m at (-43, 1), cut walk and kerb; clear ring lamp.
- oxgate_porch_71_85 · 1 Pad9 · (-71,85)×0. west 6 m at (-43, 5), cut walk and kerb; clear ring lamp.
- oxgate_porch_71_86 · 1 Pad3 · (-71,86)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_porch_71_86 · 2 parked · (-71,86)×0. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_porch_72_84 · 1 Pad4 · (-72,84)×0. east 6 m at (43, 2), cut walk and kerb; clear ring lamp.
- oxgate_porch_72_84 · 2 Pad10 · (-72,84)×0. east 6 m at (43, 4), cut walk and kerb; clear ring lamp.
- oxgate_porch_72_84 · 3 parked · (-72,84)×0. east 6 m at (43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_porch_72_85 · 1 Pad4 · (-72,85)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_porch_72_85 · 2 parked · (-72,85)×0. west 6 m at (-43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_porch_72_86 · 1 Pad8 · (-72,86)×0. west 6 m at (-43, 1), cut walk and kerb; clear ring lamp.

### tools/make_oxgate_east.py

- oxgate_east_garden · 1 Lot · (-41,80)×0. north 6 m at (11, -46.2), cut walk and kerb.
- oxgate_east_garden · 2 parked · (-41,80)×0. north 6 m at (7, -46.2), cut walk and kerb.
- oxgate_east_schoolyard · 2 Court · (-47,89)×0. north 6 m at (-3, -43), cut walk and kerb; requires a street connection first.
- oxgate_east_pondschool · 1 Court · (-43,75)×0. north 6 m at (-21, -43), cut walk and kerb; requires a street connection first.
- oxgate_east_pondschool · 2 parked · (-43,75)×0. west 6 m at (-43, 14), cut walk and kerb; requires a street connection first.

### tools/make_oxgate_flats.py

- oxgate_flats_bottle_1 · 1 CarPark · (-79,95)×0. east 6 m at (43, 21), cut walk and kerb.
- oxgate_flats_viaduct_2 · 1 parked · (-78,88)×0. west 6 m at (-43, 1), cut walk and kerb.
- oxgate_flats_viaduct_2 · 2 parked · (-78,88)×0. west 6 m at (-43, 1), cut walk and kerb.
- oxgate_flats_viaduct_3 · 1 parked · (-77,88)×0. west 6 m at (-43, 1), cut walk and kerb; requires a street connection first.
- oxgate_flats_viaduct_3 · 2 parked · (-77,88)×0. west 6 m at (-43, 1), cut walk and kerb; requires a street connection first.
- oxgate_flats_viaduct_3 · 3 parked · (-77,88)×0. west 6 m at (-43, 1), cut walk and kerb; requires a street connection first.
- oxgate_flats_kiln_2 · 1 parked · (-78,89)×0. east 6 m at (43, 0), cut walk and kerb; clear ring lamp.
- oxgate_flats_kiln_2 · 2 parked · (-78,89)×0. east 6 m at (43, 1), cut walk and kerb; clear ring lamp.
- oxgate_flats_kiln_2 · 3 parked · (-78,89)×0. east 6 m at (43, 1), cut walk and kerb; clear ring lamp.
- oxgate_flats_kiln_3 · 1 parked · (-77,89)×0. west 6 m at (-43, -1), cut walk and kerb.
- oxgate_flats_sand_2 · 1 parked · (-78,90)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_flats_sand_2 · 2 parked · (-78,90)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_flats_flint_2 · 1 parked · (-78,91)×0. west 6 m at (-43, -2), cut walk and kerb; clear ring lamp.
- oxgate_flats_flint_2 · 2 parked · (-78,91)×0. east 6 m at (43, -2), cut walk and kerb; clear ring lamp.
- oxgate_flats_flint_2 · 3 parked · (-78,91)×0. east 6 m at (43, -2), cut walk and kerb; clear ring lamp.
- oxgate_flats_flint_2 · 4 Drive14 · (-78,91)×0. south 6 m at (27, 43), cut walk and kerb.
- oxgate_flats_lime_2 · 1 parked · (-78,92)×0. west 6 m at (-43, -2), cut walk and kerb; clear ring lamp.
- oxgate_flats_lime_2 · 2 parked · (-78,92)×0. east 6 m at (43, -1), cut walk and kerb; clear ring lamp.
- oxgate_flats_lime_2 · 3 Drive6 · (-78,92)×0. north 6 m at (27, -43), cut walk and kerb.
- oxgate_flats_lime_2 · 4 parked · (-78,92)×0. east 6 m at (43, -1), cut walk and kerb; clear ring lamp.
- oxgate_flats_ash_2 · 1 parked · (-78,93)×0. west 6 m at (-43, -1), cut walk and kerb.
- oxgate_flats_ash_2 · 2 parked · (-78,93)×0. west 6 m at (-43, -1), cut walk and kerb.
- oxgate_flats_ash_2 · 3 parked · (-78,93)×0. west 6 m at (-43, -1), cut walk and kerb.
- oxgate_flats_cullet_2 · 1 parked · (-78,94)×0. west 6 m at (-43, -18), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_flats_cullet_2 · 2 parked · (-78,94)×0. west 6 m at (-43, -18), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_flats_bottle_2 · 1 parked · (-78,95)×0. west 6 m at (-43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_flats_bottle_2 · 2 parked · (-78,95)×0. west 6 m at (-43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_flats_bottle_2 · 3 parked · (-78,95)×0. west 6 m at (-43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_flats_bottom_2 · 1 parked · (-78,96)×0. west 6 m at (-43, -1), cut walk and kerb.
- oxgate_flats_bottom_2 · 2 parked · (-78,96)×0. west 6 m at (-43, -1), cut walk and kerb.

### tools/make_oxgate_hospital.py

- oxgate_hospital_a2 · 1 VisitorsLot · (-63,78)×0. west 6 m at (-43, 3), cut walk and kerb; clear ring lamp.
- oxgate_hospital_b2 · 1 VisitorsLot · (-62,78)×0. Via oxgate_hospital_a2 (-63, 78), west 6 m at (-43, 3), cut walk and kerb; clear ring lamp.
- oxgate_hospital_c2 · 1 StaffLot · (-61,78)×0. east 6 m at (43, 3), cut walk and kerb; clear ring lamp.
- oxgate_medical_a1 · 1 MedparkLot · (-63,76)×0. north 6 m at (9, -43), cut walk and kerb.
- oxgate_medical_b1 · 1 MedparkLot · (-62,76)×0. north 6 m at (-3, -43), cut walk and kerb; clear ring lamp.
- oxgate_medical_c1 · 1 MedparkLot · (-61,76)×0. north 6 m at (-10, -43), cut walk and kerb.
- oxgate_clinic_a1 · 1 ClinicparkLot · (-60,77)×0. west 6 m at (-43, 28), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_clinic_a2 · 1 ClinicparkLot · (-60,78)×0. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_mainnorth_a1 · 1 DragparkLot1 · (-63,79)×0. south 6 m at (9, 43), cut walk and kerb.
- oxgate_mainnorth_b1 · 1 DragparkLot1 · (-62,79)×0. south 6 m at (-6, 43), cut walk and kerb.
- oxgate_mainnorth_c1 · 1 DragparkLot1 · (-61,79)×0. south 6 m at (-2, 43), cut walk and kerb; clear ring lamp.
- oxgate_dealer_a1 · 1 DragparkLot2 · (-60,79)×0. south 6 m at (-3, 43), cut walk and kerb; clear ring lamp.
- oxgate_mainsouth_a1 · 1 DragparkLot3 · (-63,80)×0. north 6 m at (5, -43), cut walk and kerb; clear ring lamp.
- oxgate_mainsouth_b1 · 1 DragparkLot3 · (-62,80)×0. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- oxgate_mainsouth_c1 · 1 DragparkLot3 · (-61,80)×0. north 6 m at (0, -43), cut walk and kerb; clear ring lamp.
- oxgate_mainsouth_d1 · 1 DragparkLot3 · (-60,80)×0. north 6 m at (-6, -43), cut walk and kerb.
- oxgate_mall_a1 · 1 MallparkLot1 · (-63,81)×0. west 6 m at (-43, 12), cut walk and kerb.
- oxgate_mall_b1 · 1 MallparkLot1 · (-62,81)×0. Via oxgate_mall_a1 (-63, 81), west 6 m at (-43, 12), cut walk and kerb.
- oxgate_mall_c1 · 1 MallparkLot2 · (-61,81)×0. Via oxgate_mall_d1 (-60, 81), east 6 m at (43, 12), cut walk and kerb.
- oxgate_mall_d1 · 1 MallparkLot2 · (-60,81)×0. east 6 m at (43, 12), cut walk and kerb.
- oxgate_mall_a2 · 1 MallparkLot1 · (-63,82)×0. Via oxgate_mall_a1 (-63, 81), west 6 m at (-43, 12), cut walk and kerb.
- oxgate_mall_b2 · 1 MallparkLot1 · (-62,82)×0. Via oxgate_mall_b1 (-62, 81), Via oxgate_mall_a1 (-63, 81), west 6 m at (-43, 12), cut walk and kerb.
- oxgate_mall_c2 · 1 MallparkLot2 · (-61,82)×0. Via oxgate_mall_c1 (-61, 81), Via oxgate_mall_d1 (-60, 81), east 6 m at (43, 12), cut walk and kerb.
- oxgate_mall_d2 · 1 MallparkLot2 · (-60,82)×0. Via oxgate_mall_d1 (-60, 81), east 6 m at (43, 12), cut walk and kerb.
- oxgate_mall_a3 · 1 MallparkLot3 · (-63,83)×0. west 6 m at (-43, 30), cut walk and kerb.
- oxgate_mall_b3 · 1 MallparkLot3 · (-62,83)×0. Via oxgate_mall_a3 (-63, 83), west 6 m at (-43, 30), cut walk and kerb.
- oxgate_mall_c3 · 1 MallparkLot3 · (-61,83)×0. Via oxgate_mall_d3 (-60, 83), east 6 m at (43, 30), cut walk and kerb.
- oxgate_mall_d3 · 1 MallparkLot3 · (-60,83)×0. east 6 m at (43, 30), cut walk and kerb.
- oxgate_mall_a4 · 1 MallparkLot3 · (-63,84)×0. west 6 m at (-43, -25), cut walk and kerb.
- oxgate_mall_b4 · 1 MallparkLot3 · (-62,84)×0. Via oxgate_mall_b3 (-62, 83), Via oxgate_mall_a3 (-63, 83), west 6 m at (-43, 30), cut walk and kerb.
- oxgate_mall_c4 · 1 MallparkLot3 · (-61,84)×0. Via oxgate_mall_c3 (-61, 83), Via oxgate_mall_d3 (-60, 83), east 6 m at (43, 30), cut walk and kerb.
- oxgate_mall_d4 · 1 MallparkLot3 · (-60,84)×0. east 6 m at (43, -25), cut walk and kerb.

### tools/make_oxgate_main.py

- oxgate_main_1n · 1 Parking · (-66,79)×0. west 6 m at (-43, 3.8), cut walk and kerb; clear ring lamp.
- oxgate_main_1n · 2 parked · (-66,79)×0. east 6 m at (43, 6), cut walk and kerb.
- oxgate_main_1s · 1 Parking · (-66,80)×0. west 6 m at (-43, -3.8), cut walk and kerb; clear ring lamp.
- oxgate_main_1s · 2 parked · (-66,80)×0. west 6 m at (-43, -10), cut walk and kerb.
- oxgate_main_2n · 1 Parking · (-67,79)×0. west 6 m at (-43, 3.8), cut walk and kerb; clear ring lamp.
- oxgate_main_2s · 1 Parking · (-67,80)×0. west 6 m at (-43, -3.8), cut walk and kerb; clear ring lamp.
- oxgate_main_2s · 2 Lot · (-67,80)×0. east 6 m at (43, 11.7), cut walk and kerb.
- oxgate_main_3n · 1 parked · (-68,79)×0. west 6 m at (-43, 1), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_3n · 2 parked · (-68,79)×0. east 6 m at (43, 3), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_3n · 3 parked · (-68,79)×0. west 6 m at (-43, 10), cut walk and kerb.
- oxgate_main_3s · 1 parked · (-68,80)×0. west 6 m at (-43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_main_3s · 2 parked · (-68,80)×0. east 6 m at (43, -5), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_3s · 3 parked · (-68,80)×0. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_4n · 1 Parking · (-69,79)×0. west 6 m at (-43, 3.8), cut walk and kerb; clear ring lamp.
- oxgate_main_4n · 2 parked · (-69,79)×0. east 6 m at (43, 6), cut walk and kerb.
- oxgate_main_4s · 1 Parking · (-69,80)×0. west 6 m at (-43, -3.8), cut walk and kerb; clear ring lamp.
- oxgate_main_4s · 2 Lot · (-69,80)×0. east 6 m at (43, 11.7), cut walk and kerb.
- oxgate_main_5n · 1 parked · (-70,79)×0. west 6 m at (-43, 1), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_5n · 2 parked · (-70,79)×0. east 6 m at (43, 1), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_5n · 3 parked · (-70,79)×0. east 6 m at (43, 10), cut walk and kerb.
- oxgate_main_5s · 1 parked · (-70,80)×0. west 6 m at (-43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_main_5s · 2 parked · (-70,80)×0. east 6 m at (43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_main_5s · 3 parked · (-70,80)×0. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_6n · 1 Parking · (-71,79)×0. west 6 m at (-43, 3.8), cut walk and kerb; clear ring lamp.
- oxgate_main_6s · 1 parked · (-71,80)×0. west 6 m at (-43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_main_6s · 2 parked · (-71,80)×0. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_6s · 3 parked · (-71,80)×0. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_7n · 1 Parking · (-72,79)×0. west 6 m at (-43, 3.8), cut walk and kerb; clear ring lamp.
- oxgate_main_7n · 2 parked · (-72,79)×0. east 6 m at (43, 6), cut walk and kerb.
- oxgate_main_7s · 1 parked · (-72,80)×0. west 6 m at (-43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_main_7s · 2 parked · (-72,80)×0. west 6 m at (-43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_7s · 3 parked · (-72,80)×0. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_8s · 1 parked · (-73,80)×0. east 6 m at (43, -8), cut walk and kerb.
- oxgate_main_9n · 1 Lot · (-74,79)×0. west 6 m at (-43, -11.7), cut walk and kerb.
- oxgate_main_9s · 1 Lot · (-74,80)×0. west 6 m at (-43, 11.7), cut walk and kerb.
- oxgate_main_9s · 2 parked · (-74,80)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_main_10n · 1 parked · (-75,79)×0. east 6 m at (43, 6), cut walk and kerb.
- oxgate_main_10s · 1 parked · (-75,80)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_main_10s · 2 parked · (-75,80)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_main_11n · 1 Lot · (-76,79)×0. east 6 m at (43, -20.9), cut walk and kerb.
- oxgate_main_12n · 1 parked · (-77,79)×0. west 6 m at (-43, 7), cut walk and kerb.
- oxgate_main_12n · 2 parked · (-77,79)×0. west 6 m at (-43, 7), cut walk and kerb.
- oxgate_main_12s · 1 parked · (-77,80)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_main_12s · 2 parked · (-77,80)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_main_12s · 3 parked · (-77,80)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_main_13n · 1 parked · (-78,79)×0. east 6 m at (43, 6), cut walk and kerb.
- oxgate_main_13n · 2 parked · (-78,79)×0. east 6 m at (43, 6), cut walk and kerb.
- oxgate_main_13s · 1 parked · (-78,80)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_main_13s · 2 parked · (-78,80)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_main_14n · 1 Lot · (-79,79)×0. east 6 m at (43, -11.7), cut walk and kerb.
- oxgate_main_14s · 1 Lot · (-79,80)×0. east 6 m at (43, 11.7), cut walk and kerb.
- oxgate_main_15n · 2 parked · (-80,79)×0. east 6 m at (43, 1), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- oxgate_main_15s · 1 parked · (-80,80)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_main_15s · 2 parked · (-80,80)×0. east 6 m at (43, -11), cut walk and kerb.
- oxgate_main_15s · 3 parked · (-80,80)×0. east 6 m at (43, -11), cut walk and kerb.

### tools/make_oxgate_market.py

- oxgate_market_78_77 · 1 parked · (-78,77)×0. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_market_78_77 · 2 parked · (-78,77)×0. west 6 m at (-43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_market_78_78 · 1 LotNorth · (-78,78)×0. east 6 m at (43, -11.7), cut walk and kerb.
- oxgate_market_79_77 · 1 Bays · (-79,77)×0. west 6 m at (-43, -3.8), cut walk and kerb; clear ring lamp.
- oxgate_market_79_78 · 1 parked · (-79,78)×0. east 6 m at (43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_market_80_77 · 1 Bays · (-80,77)×0. east 6 m at (43, 3.8), cut walk and kerb; clear ring lamp.
- oxgate_market_80_77 · 2 parked · (-80,77)×0. west 6 m at (-43, -5), cut walk and kerb; clear ring lamp.
- oxgate_market_80_78 · 1 Bays · (-80,78)×0. east 6 m at (43, -3.8), cut walk and kerb; clear ring lamp.

### tools/make_oxgate_north.py

- oxgate_north_73_64 · 1 Drive133 · (-73,64)×0. south 6 m at (12, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_73_64 · 2 Drive234 · (-73,64)×0. south 6 m at (12, 43), cut walk and kerb.
- oxgate_north_73_64 · 3 Drive235 · (-73,64)×0. south 6 m at (27, 43), cut walk and kerb.
- oxgate_north_72_64 · 1 Drive46 · (-72,64)×0. east 6 m at (43, -8), cut walk and kerb.
- oxgate_north_72_64 · 2 Drive237 · (-72,64)×0. south 6 m at (-27, 43), cut walk and kerb.
- oxgate_north_71_64 · 2 Drive55 · (-71,64)×0. west 6 m at (-43, -26), cut walk and kerb.
- oxgate_north_70_64 · 1 Drive151 · (-70,64)×0. east 6 m at (43, -27), cut walk and kerb.
- oxgate_north_70_64 · 2 Drive238 · (-70,64)×0. south 6 m at (-17, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_70_64 · 3 Drive240 · (-70,64)×0. south 6 m at (-4, 43), cut walk and kerb.
- oxgate_north_73_65 · 1 Drive134 · (-73,65)×0. west 6 m at (-43, 10), cut walk and kerb.
- oxgate_north_73_65 · 2 Drive224 · (-73,65)×0. north 6 m at (28, -43), cut walk and kerb.
- oxgate_north_72_65 · 3 Drive226 · (-72,65)×0. north 6 m at (-17, -43), cut walk and kerb.
- oxgate_north_71_65 · 2 Drive57 · (-71,65)×0. west 6 m at (-43, 11), cut walk and kerb.
- oxgate_north_70_65 · 1 Drive227 · (-70,65)×0. north 6 m at (-15, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_70_65 · 2 Drive228 · (-70,65)×0. north 6 m at (-14, -43), cut walk and kerb.
- oxgate_north_70_65 · 3 Drive229 · (-70,65)×0. north 6 m at (15, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_70_65 · 4 Drive230 · (-70,65)×0. north 6 m at (16, -43), cut walk and kerb.
- oxgate_north_72_66 · 1 Drive48 · (-72,66)×0. east 6 m at (43, -8), cut walk and kerb.
- oxgate_north_72_66 · 2 Drive49 · (-72,66)×0. east 6 m at (43, 23), cut walk and kerb.
- oxgate_north_71_66 · 1 Drive59 · (-71,66)×0. west 6 m at (-43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_71_66 · 2 Drive60 · (-71,66)×0. west 6 m at (-43, 5.17), cut walk and kerb.
- oxgate_north_71_66 · 3 Drive61 · (-71,66)×0. west 6 m at (-43, 20), cut walk and kerb.
- oxgate_north_72_67 · 1 Drive50 · (-72,67)×0. east 6 m at (43, -1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_72_67 · 2 Drive51 · (-72,67)×0. east 6 m at (43, 0), cut walk and kerb.
- oxgate_north_72_67 · 3 Drive52 · (-72,67)×0. east 6 m at (43, 26), cut walk and kerb.
- oxgate_north_71_67 · 1 Drive62 · (-71,67)×0. west 6 m at (-43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_71_67 · 2 Drive63 · (-71,67)×0. west 6 m at (-43, -15), cut walk and kerb.
- oxgate_north_72_68 · 1 Drive193 · (-72,68)×0. south 6 m at (-27, 43), cut walk and kerb.
- oxgate_north_79_64 · 1 Drive64 · (-79,64)×0. east 6 m at (43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_64 · 2 Drive65 · (-79,64)×0. east 6 m at (43, 7), cut walk and kerb.
- oxgate_north_79_64 · 3 Drive66 · (-79,64)×0. east 6 m at (43, 22), cut walk and kerb.
- oxgate_north_79_64 · 4 Drive300 · (-79,64)×0. east 6 m at (43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_78_64 · 1 Drive78 · (-78,64)×0. west 6 m at (-43, 5), cut walk and kerb.
- oxgate_north_78_64 · 2 Drive114 · (-78,64)×0. east 6 m at (43, 29), cut walk and kerb.
- oxgate_north_77_64 · 1 Drive117 · (-77,64)×0. west 6 m at (-43, -25), cut walk and kerb.
- oxgate_north_77_64 · 2 Drive118 · (-77,64)×0. west 6 m at (-43, -3), cut walk and kerb.
- oxgate_north_77_64 · 3 Drive119 · (-77,64)×0. west 6 m at (-43, 11), cut walk and kerb.
- oxgate_north_77_64 · 4 Drive302 · (-77,64)×0. west 6 m at (-43, -26), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_64 · 1 Drive145 · (-76,64)×0. east 6 m at (43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_64 · 2 Drive146 · (-76,64)×0. east 6 m at (43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_64 · 3 Drive147 · (-76,64)×0. east 6 m at (43, 9), cut walk and kerb.
- oxgate_north_76_64 · 4 Drive148 · (-76,64)×0. east 6 m at (43, 30), cut walk and kerb.
- oxgate_north_76_64 · 5 Drive233 · (-76,64)×0. south 6 m at (-22, 43), cut walk and kerb.
- oxgate_north_76_64 · 6 Drive305 · (-76,64)×0. south 6 m at (-21, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_75_64 · 1 Drive36 · (-75,64)×0. east 6 m at (43, 5.97), cut walk and kerb.
- oxgate_north_75_64 · 2 Drive37 · (-75,64)×0. east 6 m at (43, -24.12), cut walk and kerb.
- oxgate_north_75_64 · 3 Drive149 · (-75,64)×0. west 6 m at (-43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_64 · 1 Drive15 · (-74,64)×0. west 6 m at (-43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_64 · 2 Drive124 · (-74,64)×0. east 6 m at (43, -23), cut walk and kerb.
- oxgate_north_74_64 · 3 Drive125 · (-74,64)×0. east 6 m at (43, 9.57), cut walk and kerb.
- oxgate_north_79_65 · 1 Drive67 · (-79,65)×0. east 6 m at (43, -8), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_65 · 2 Drive68 · (-79,65)×0. east 6 m at (43, -8), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_65 · 3 Drive69 · (-79,65)×0. east 6 m at (43, 15), cut walk and kerb.
- oxgate_north_78_65 · 1 Drive79 · (-78,65)×0. west 6 m at (-43, -29), cut walk and kerb.
- oxgate_north_78_65 · 2 Drive80 · (-78,65)×0. west 6 m at (-43, -5.13), cut walk and kerb.
- oxgate_north_78_65 · 3 Drive115 · (-78,65)×0. east 6 m at (43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_65 · 1 Drive120 · (-77,65)×0. west 6 m at (-43, -27), cut walk and kerb.
- oxgate_north_77_65 · 2 Drive121 · (-77,65)×0. west 6 m at (-43, -10), cut walk and kerb.
- oxgate_north_77_65 · 3 Drive122 · (-77,65)×0. west 6 m at (-43, 17), cut walk and kerb.
- oxgate_north_77_65 · 4 Drive217 · (-77,65)×0. north 6 m at (10, -43), cut walk and kerb.
- oxgate_north_77_65 · 5 Drive218 · (-77,65)×0. north 6 m at (11, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_65 · 6 Drive251 · (-77,65)×0. south 6 m at (5, 43), cut walk and kerb.
- oxgate_north_76_65 · 1 Drive219 · (-76,65)×0. north 6 m at (-17, -43), cut walk and kerb.
- oxgate_north_76_65 · 2 Drive220 · (-76,65)×0. north 6 m at (27, -43), cut walk and kerb.
- oxgate_north_76_65 · 3 Drive221 · (-76,65)×0. north 6 m at (28, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_65 · 4 Drive256 · (-76,65)×0. south 6 m at (30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_75_65 · 1 Drive33 · (-75,65)×0. east 6 m at (43, 28), cut walk and kerb.
- oxgate_north_75_65 · 2 Drive34 · (-75,65)×0. east 6 m at (43, 10.58), cut walk and kerb.
- oxgate_north_75_65 · 3 Drive258 · (-75,65)×0. south 6 m at (-25, 43), cut walk and kerb.
- oxgate_north_74_65 · 1 Drive13 · (-74,65)×0. west 6 m at (-43, 22), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_65 · 2 Drive14 · (-74,65)×0. west 6 m at (-43, 21), cut walk and kerb.
- oxgate_north_74_65 · 3 Drive127 · (-74,65)×0. east 6 m at (43, -5), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_65 · 4 Drive128 · (-74,65)×0. east 6 m at (43, -4), cut walk and kerb.
- oxgate_north_74_65 · 5 Drive222 · (-74,65)×0. north 6 m at (-14, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_78_66 · 1 Drive81 · (-78,66)×0. west 6 m at (-43, 13), cut walk and kerb.
- oxgate_north_78_66 · 2 Drive245 · (-78,66)×0. north 6 m at (27, -43), cut walk and kerb.
- oxgate_north_77_66 · 1 Drive93 · (-77,66)×0. north 6 m at (27, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_66 · 2 Drive94 · (-77,66)×0. east 6 m at (43, -14), cut walk and kerb.
- oxgate_north_76_66 · 1 Drive104 · (-76,66)×0. north 6 m at (23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_66 · 2 Drive213 · (-76,66)×0. south 6 m at (-30, 43), cut walk and kerb.
- oxgate_north_76_66 · 3 Drive214 · (-76,66)×0. south 6 m at (-22, 43), cut walk and kerb.
- oxgate_north_76_66 · 4 Drive215 · (-76,66)×0. south 6 m at (2, 43), cut walk and kerb.
- oxgate_north_76_66 · 5 Drive216 · (-76,66)×0. south 6 m at (23, 43), cut walk and kerb.
- oxgate_north_76_66 · 6 Drive247 · (-76,66)×0. north 6 m at (24, -43), cut walk and kerb.
- oxgate_north_75_66 · 2 Drive32 · (-75,66)×0. east 6 m at (43, -28), cut walk and kerb.
- oxgate_north_74_66 · 1 Drive11 · (-74,66)×0. west 6 m at (-43, -23), cut walk and kerb.
- oxgate_north_74_66 · 2 Drive12 · (-74,66)×0. west 6 m at (-43, -24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_66 · 3 Drive132 · (-74,66)×0. east 6 m at (43, 14.38), cut walk and kerb.
- oxgate_north_73_66 · 1 Drive137 · (-73,66)×0. west 6 m at (-43, 19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_73_66 · 2 Drive139 · (-73,66)×0. west 6 m at (-43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_67 · 1 Drive106 · (-76,67)×0. west 6 m at (-43, 3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_67 · 2 Drive108 · (-76,67)×0. west 6 m at (-43, 3.63), cut walk and kerb.
- oxgate_north_76_67 · 3 Drive109 · (-76,67)×0. west 6 m at (-43, 3.63), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_67 · 4 Drive211 · (-76,67)×0. north 6 m at (19, -43), cut walk and kerb.
- oxgate_north_75_67 · 1 Drive30 · (-75,67)×0. east 6 m at (43, 7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_67 · 1 Drive8 · (-74,67)×0. west 6 m at (-43, 26), cut walk and kerb.
- oxgate_north_74_67 · 2 Drive9 · (-74,67)×0. west 6 m at (-43, 12), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_81_64 · 1 Drive306 · (-81,64)×0. north 6 m at (30, -46.2), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_64 · 2 Drive307 · (-81,64)×0. north 6 m at (30, -46.2), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_80_64 · 1 Drive329 · (-80,64)×0. north 6 m at (-30, -46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_64 · 2 Drive330 · (-80,64)×0. north 6 m at (-30, -46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_64 · 3 Drive331 · (-80,64)×0. north 6 m at (-30, -46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_81_65 · 1 Drive310 · (-81,65)×0. north 6 m at (12, -43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_65 · 2 Drive311 · (-81,65)×0. north 6 m at (12, -43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_80_65 · 1 Drive249 · (-80,65)×0. south 6 m at (-11, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_65 · 2 Drive250 · (-80,65)×0. south 6 m at (-10, 43), cut walk and kerb.
- oxgate_north_80_65 · 3 Drive332 · (-80,65)×0. south 6 m at (-11, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_81_66 · 1 Drive313 · (-81,66)×0. south 6 m at (25, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_66 · 2 Drive314 · (-81,66)×0. south 6 m at (25, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_66 · 3 Drive315 · (-81,66)×0. south 6 m at (25, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_80_66 · 1 Drive241 · (-80,66)×0. north 6 m at (-30, -43), cut walk and kerb.
- oxgate_north_80_66 · 2 Drive242 · (-80,66)×0. north 6 m at (4, -43), cut walk and kerb.
- oxgate_north_80_66 · 3 Drive243 · (-80,66)×0. north 6 m at (5, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_66 · 4 Drive334 · (-80,66)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_66 · 1 Drive71 · (-79,66)×0. east 6 m at (43, -18), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_66 · 2 Drive73 · (-79,66)×0. east 6 m at (43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_66 · 3 Drive74 · (-79,66)×0. east 6 m at (43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_81_67 · 1 Drive316 · (-81,67)×0. north 6 m at (6, -43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_67 · 2 Drive317 · (-81,67)×0. north 6 m at (6, -43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_67 · 3 Drive318 · (-81,67)×0. south 6 m at (30, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_67 · 4 Drive319 · (-81,67)×0. south 6 m at (30, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_80_67 · 1 Drive202 · (-80,67)×0. south 6 m at (-7, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_67 · 2 Drive204 · (-80,67)×0. south 6 m at (10, 43), cut walk and kerb.
- oxgate_north_80_67 · 3 Drive205 · (-80,67)×0. south 6 m at (11, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_67 · 4 Drive335 · (-80,67)×0. south 6 m at (-7, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_67 · 5 Drive336 · (-80,67)×0. south 6 m at (-7, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_67 · 1 Drive76 · (-79,67)×0. east 6 m at (43, -8), cut walk and kerb.
- oxgate_north_79_67 · 2 Drive77 · (-79,67)×0. east 6 m at (43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_67 · 3 Drive206 · (-79,67)×0. east 6 m at (43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_78_67 · 1 Drive85 · (-78,67)×0. west 6 m at (-43, -6), cut walk and kerb.
- oxgate_north_78_67 · 2 Drive86 · (-78,67)×0. west 6 m at (-43, 1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_78_67 · 3 Drive87 · (-78,67)×0. west 6 m at (-43, 21), cut walk and kerb.
- oxgate_north_78_67 · 4 Drive208 · (-78,67)×0. south 6 m at (30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_78_67 · 5 Drive209 · (-78,67)×0. south 6 m at (30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_67 · 1 Drive95 · (-77,67)×0. east 6 m at (43, -26.73), cut walk and kerb.
- oxgate_north_77_67 · 2 Drive97 · (-77,67)×0. east 6 m at (43, 18), cut walk and kerb.
- oxgate_north_77_67 · 3 Drive210 · (-77,67)×0. south 6 m at (-15, 43), cut walk and kerb.
- oxgate_north_73_67 · 1 Drive141 · (-73,67)×0. west 6 m at (-43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_81_68 · 1 Drive322 · (-81,68)×0. south 6 m at (5, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_68 · 2 Drive323 · (-81,68)×0. south 6 m at (5, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_80_68 · 1 Drive194 · (-80,68)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_68 · 2 Drive195 · (-80,68)×0. north 6 m at (-2.92, -43), cut walk and kerb.
- oxgate_north_80_68 · 3 Drive196 · (-80,68)×0. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_68 · 4 Drive337 · (-80,68)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_68 · 2 Drive197 · (-79,68)×0. north 6 m at (-29, -43), cut walk and kerb.
- oxgate_north_78_68 · 1 Drive88 · (-78,68)×0. west 6 m at (-43, -21), cut walk and kerb.
- oxgate_north_78_68 · 2 Drive89 · (-78,68)×0. west 6 m at (-43, -4), cut walk and kerb.
- oxgate_north_78_68 · 3 Drive90 · (-78,68)×0. west 6 m at (-43, 18), cut walk and kerb.
- oxgate_north_78_68 · 4 Drive189 · (-78,68)×0. west 6 m at (-43, 19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_78_68 · 5 Drive199 · (-78,68)×0. north 6 m at (10, -43), cut walk and kerb.
- oxgate_north_77_68 · 1 Drive98 · (-77,68)×0. east 6 m at (43, 9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_68 · 2 Drive99 · (-77,68)×0. east 6 m at (43, 9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_68 · 3 Drive100 · (-77,68)×0. east 6 m at (43, 9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_68 · 4 Drive201 · (-77,68)×0. north 6 m at (-24, -43), cut walk and kerb.
- oxgate_north_76_68 · 1 Drive110 · (-76,68)×0. west 6 m at (-43, 29), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_68 · 2 Drive111 · (-76,68)×0. west 6 m at (-43, 30), cut walk and kerb.
- oxgate_north_75_68 · 1 Drive26 · (-75,68)×0. east 6 m at (43, 22), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_75_68 · 2 Drive27 · (-75,68)×0. east 6 m at (43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_75_68 · 3 Drive28 · (-75,68)×0. east 6 m at (43, -24), cut walk and kerb.
- oxgate_north_75_68 · 4 Drive192 · (-75,68)×0. east 6 m at (43, 22), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_68 · 2 Drive7 · (-74,68)×0. west 6 m at (-43, -23), cut walk and kerb.
- oxgate_north_81_69 · 1 Drive324 · (-81,69)×0. north 6 m at (27, -43), cut walk and kerb; requires a street connection first.
- oxgate_north_81_69 · 2 Drive325 · (-81,69)×0. north 6 m at (27, -43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_69 · 3 Drive326 · (-81,69)×0. north 6 m at (27, -43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_81_69 · 4 Drive327 · (-81,69)×0. north 6 m at (27, -43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_north_80_69 · 1 Drive168 · (-80,69)×0. south 6 m at (-8, 43), cut walk and kerb.
- oxgate_north_80_69 · 2 Drive169 · (-80,69)×0. south 6 m at (-7, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_69 · 3 Drive170 · (-80,69)×0. south 6 m at (30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_78_69 · 1 Drive92 · (-78,69)×0. west 6 m at (-43, -10), cut walk and kerb.
- oxgate_north_78_69 · 2 Drive172 · (-78,69)×0. south 6 m at (-1, 43), cut walk and kerb.
- oxgate_north_78_69 · 3 Drive174 · (-78,69)×0. south 6 m at (21, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_78_69 · 4 Drive180 · (-78,69)×0. north 6 m at (14, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_69 · 1 Drive101 · (-77,69)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_north_77_69 · 2 Drive102 · (-77,69)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_69 · 3 Drive175 · (-77,69)×0. south 6 m at (-26, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_69 · 4 Drive176 · (-77,69)×0. south 6 m at (-24.52, 43), cut walk and kerb.
- oxgate_north_76_69 · 1 Drive112 · (-76,69)×0. north 6 m at (4, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_76_69 · 2 Drive181 · (-76,69)×0. north 6 m at (5, -43), cut walk and kerb.
- oxgate_north_76_69 · 3 Drive182 · (-76,69)×0. north 6 m at (6, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_75_69 · 2 Drive178 · (-75,69)×0. south 6 m at (-29, 43), cut walk and kerb.
- oxgate_north_74_69 · 2 Drive185 · (-74,69)×0. north 6 m at (12, -43), cut walk and kerb.
- oxgate_north_72_69 · 1 Drive187 · (-72,69)×0. north 6 m at (-27, -43), cut walk and kerb.
- oxgate_north_72_69 · 2 Drive188 · (-72,69)×0. north 6 m at (-10.07, -43), cut walk and kerb.
- oxgate_north_80_70 · 1 Drive152 · (-80,70)×0. north 6 m at (-10, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_80_70 · 2 Drive153 · (-80,70)×0. north 6 m at (-8, -43), cut walk and kerb.
- oxgate_north_80_70 · 3 Drive154 · (-80,70)×0. north 6 m at (-7, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_70 · 1 Drive155 · (-79,70)×0. north 6 m at (-22, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_79_70 · 2 Drive158 · (-79,70)×0. north 6 m at (-20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_78_70 · 1 Drive160 · (-78,70)×0. north 6 m at (28, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_77_70 · 1 Drive163 · (-77,70)×0. north 6 m at (-27, -43), cut walk and kerb.
- oxgate_north_77_70 · 2 Drive164 · (-77,70)×0. north 6 m at (10, -43), cut walk and kerb.
- oxgate_north_75_70 · 1 Drive24 · (-75,70)×0. east 6 m at (43, -6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_75_70 · 2 Drive25 · (-75,70)×0. east 6 m at (43, -7), cut walk and kerb.
- oxgate_north_75_70 · 3 Drive166 · (-75,70)×0. north 6 m at (-1, -43), cut walk and kerb.
- oxgate_north_74_70 · 1 Drive1 · (-74,70)×0. west 6 m at (-43, 27), cut walk and kerb.
- oxgate_north_74_70 · 2 Drive3 · (-74,70)×0. west 6 m at (-43, 1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_70 · 3 Drive4 · (-74,70)×0. west 6 m at (-43, 1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_60 · 1 Drive276 · (-74,60)×0. south 6 m at (1, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_60 · 2 Drive277 · (-74,60)×0. south 6 m at (2, 43), cut walk and kerb.
- oxgate_north_74_60 · 3 Drive278 · (-74,60)×0. south 6 m at (14, 43), cut walk and kerb.
- oxgate_north_74_60 · 4 Drive279 · (-74,60)×0. south 6 m at (15, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_73_60 · 1 Drive281 · (-73,60)×0. south 6 m at (-9, 43), cut walk and kerb.
- oxgate_north_73_60 · 2 Drive282 · (-73,60)×0. south 6 m at (22, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_72_60 · 1 Drive285 · (-72,60)×0. south 6 m at (-8, 43), cut walk and kerb.
- oxgate_north_72_60 · 2 Drive286 · (-72,60)×0. south 6 m at (8, 43), cut walk and kerb.
- oxgate_north_71_60 · 1 Drive288 · (-71,60)×0. south 6 m at (-29, 43), cut walk and kerb.
- oxgate_north_71_60 · 2 Drive289 · (-71,60)×0. south 6 m at (-14, 43), cut walk and kerb.
- oxgate_north_75_61 · 1 Drive44 · (-75,61)×0. east 6 m at (43, 26), cut walk and kerb.
- oxgate_north_75_61 · 2 Drive45 · (-75,61)×0. east 6 m at (43, -6), cut walk and kerb.
- oxgate_north_74_61 · 1 Drive22 · (-74,61)×0. west 6 m at (-43, -5), cut walk and kerb.
- oxgate_north_74_61 · 2 Drive23 · (-74,61)×0. west 6 m at (-43, -28), cut walk and kerb.
- oxgate_north_74_61 · 3 Drive260 · (-74,61)×0. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_74_61 · 4 Drive261 · (-74,61)×0. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_73_61 · 1 Drive263 · (-73,61)×0. north 6 m at (18, -43), cut walk and kerb.
- oxgate_north_73_61 · 2 Drive264 · (-73,61)×0. north 6 m at (19, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_72_61 · 1 Drive266 · (-72,61)×0. north 6 m at (-3, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_72_61 · 2 Drive267 · (-72,61)×0. north 6 m at (14, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_71_61 · 1 Drive269 · (-71,61)×0. north 6 m at (-27, -43), cut walk and kerb.
- oxgate_north_71_61 · 2 Drive270 · (-71,61)×0. north 6 m at (18, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_71_61 · 3 Drive271 · (-71,61)×0. north 6 m at (19.82, -43), cut walk and kerb.
- oxgate_north_71_61 · 4 Drive272 · (-71,61)×0. north 6 m at (21, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_70_61 · 1 Drive291 · (-70,61)×0. west 6 m at (-43, 13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_70_61 · 2 Drive292 · (-70,61)×0. west 6 m at (-43, 13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_75_62 · 1 Drive42 · (-75,62)×0. east 6 m at (43, 27), cut walk and kerb.
- oxgate_north_74_62 · 1 Drive18 · (-74,62)×0. west 6 m at (-43, 26), cut walk and kerb.
- oxgate_north_74_62 · 2 Drive19 · (-74,62)×0. west 6 m at (-43, -20), cut walk and kerb.
- oxgate_north_74_62 · 3 Drive20 · (-74,62)×0. west 6 m at (-43, -21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_71_62 · 1 Drive275 · (-71,62)×0. east 6 m at (43, -12), cut walk and kerb.
- oxgate_north_70_62 · 1 Drive294 · (-70,62)×0. west 6 m at (-43, 3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_70_62 · 2 Drive295 · (-70,62)×0. west 6 m at (-43, 5), cut walk and kerb.
- oxgate_north_70_62 · 3 Drive296 · (-70,62)×0. west 6 m at (-43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_75_63 · 1 Drive38 · (-75,63)×0. east 6 m at (43, 30), cut walk and kerb.
- oxgate_north_75_63 · 2 Drive39 · (-75,63)×0. east 6 m at (43, 7), cut walk and kerb.
- oxgate_north_75_63 · 3 Drive40 · (-75,63)×0. east 6 m at (43, -5), cut walk and kerb.
- oxgate_north_74_63 · 1 Drive17 · (-74,63)×0. west 6 m at (-43, 14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_73_63 · 1 ParkLot · (-73,63)×0. south 6 m at (-19, 46.2), cut walk and kerb.
- oxgate_north_70_63 · 1 Drive297 · (-70,63)×0. west 6 m at (-43, 27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_north_70_63 · 2 Drive298 · (-70,63)×0. west 6 m at (-43, 27), cut walk and kerb.

### tools/make_oxgate_south.py

- oxgate_south_69_95 · 2 Drive1 · (-69,95)×0. south 6 m at (-21, 46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_95 · 3 Drive2 · (-69,95)×0. south 6 m at (-21, 46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_63_97 · 1 parked · (-63,97)×0. east 6 m at (43, -18), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_south_62_97 · 1 parked · (-62,97)×0. west 6 m at (-43, -27), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_south_58_98 · 1 parked · (-58,98)×0. west 6 m at (-43, -27), cut walk and kerb; requires a street connection first.
- oxgate_south_67_87 · 1 Drive2 · (-67,87)×0. south 6 m at (15, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_87 · 2 Drive1 · (-67,87)×0. south 6 m at (15, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_87 · 3 Drive3 · (-67,87)×0. south 6 m at (16.25, 43), cut walk and kerb.
- oxgate_south_66_87 · 1 Drive2 · (-66,87)×0. south 6 m at (-13, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_88 · 1 LotSide · (-68,88)×0. east 6 m at (43, 2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_88 · 2 Drive4 · (-68,88)×0. east 6 m at (43, 24.3), cut walk and kerb.
- oxgate_south_68_88 · 3 Drive2 · (-68,88)×0. east 6 m at (43, 3.55), cut walk and kerb.
- oxgate_south_67_88 · 1 Drive3 · (-67,88)×0. west 6 m at (-43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_88 · 2 Drive2 · (-67,88)×0. west 6 m at (-43, 0.12), cut walk and kerb.
- oxgate_south_67_88 · 3 Drive9 · (-67,88)×0. west 6 m at (-43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_88 · 1 Drive2 · (-66,88)×0. north 6 m at (20.56, -43), cut walk and kerb.
- oxgate_south_66_88 · 2 Drive1 · (-66,88)×0. north 6 m at (19, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_88 · 3 Drive8 · (-66,88)×0. south 6 m at (-0.06, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_88 · 4 Drive9 · (-66,88)×0. south 6 m at (-0.06, 43), cut walk and kerb.
- oxgate_south_68_89 · 1 Drive2 · (-68,89)×0. east 6 m at (43, -13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_89 · 1 Drive1 · (-67,89)×0. north 6 m at (0, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_89 · 2 Drive2 · (-67,89)×0. north 6 m at (0, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_89 · 1 Drive2 · (-66,89)×0. north 6 m at (14, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_89 · 2 Drive3 · (-66,89)×0. north 6 m at (14.99, -43), cut walk and kerb.
- oxgate_south_66_89 · 3 Drive1 · (-66,89)×0. north 6 m at (14, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_90 · 1 Lot · (-68,90)×0. south 6 m at (-21, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_90 · 2 Drive4 · (-68,90)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_90 · 1 Drive3 · (-67,90)×0. west 6 m at (-43, -11.54), cut walk and kerb.
- oxgate_south_67_90 · 2 Drive6 · (-67,90)×0. south 6 m at (8, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_90 · 3 Drive1 · (-67,90)×0. west 6 m at (-43, -18), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_90 · 1 Drive2 · (-66,90)×0. south 6 m at (-16, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_90 · 2 Drive3 · (-66,90)×0. south 6 m at (-16, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_70_91 · 1 Drive4 · (-70,91)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_70_91 · 2 Drive2 · (-70,91)×0. east 6 m at (43, 28.6), cut walk and kerb.
- oxgate_south_70_91 · 3 Drive1 · (-70,91)×0. east 6 m at (43, 27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_70_91 · 4 Drive5 · (-70,91)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_91 · 1 Drive4 · (-69,91)×0. north 6 m at (21.48, -43), cut walk and kerb.
- oxgate_south_69_91 · 2 Drive5 · (-69,91)×0. north 6 m at (22, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_91 · 1 Drive1 · (-68,91)×0. north 6 m at (25, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_91 · 2 Drive2 · (-68,91)×0. east 6 m at (43, 9.68), cut walk and kerb.
- oxgate_south_68_91 · 3 Drive3 · (-68,91)×0. north 6 m at (25, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_91 · 1 Drive3 · (-67,91)×0. west 6 m at (-43, 15.19), cut walk and kerb.
- oxgate_south_67_91 · 2 Drive4 · (-67,91)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_91 · 3 Drive6 · (-67,91)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_91 · 1 Drive1 · (-66,91)×0. north 6 m at (-30, -43), cut walk and kerb.
- oxgate_south_66_91 · 2 Drive4 · (-66,91)×0. north 6 m at (-27, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_70_92 · 1 Lot_71_92 · (-70,92)×0. north 6 m at (-26, -43), cut walk and kerb.
- oxgate_south_70_92 · 2 Drive4 · (-70,92)×0. east 6 m at (43, -1.22), cut walk and kerb.
- oxgate_south_70_92 · 3 Drive8 · (-70,92)×0. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_70_92 · 4 Drive2 · (-70,92)×0. east 6 m at (43, -8), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_92 · 1 Drive1 · (-69,92)×0. south 6 m at (22, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_92 · 2 Drive2 · (-69,92)×0. south 6 m at (22.82, 43), cut walk and kerb.
- oxgate_south_68_92 · 1 Drive1 · (-68,92)×0. east 6 m at (43, -3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_92 · 2 Drive2 · (-68,92)×0. east 6 m at (43, -2.01), cut walk and kerb.
- oxgate_south_68_92 · 3 Drive3 · (-68,92)×0. east 6 m at (43, 6.79), cut walk and kerb.
- oxgate_south_67_92 · 1 Drive8 · (-67,92)×0. east 6 m at (43, 21.74), cut walk and kerb.
- oxgate_south_67_92 · 2 Drive7 · (-67,92)×0. east 6 m at (43, -18), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_92 · 3 Drive5 · (-67,92)×0. east 6 m at (43, -19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_92 · 1 Drive3 · (-66,92)×0. west 6 m at (-43, 14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_70_93 · 1 Drive3 · (-70,93)×0. east 6 m at (43, -19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_70_93 · 2 Drive1 · (-70,93)×0. east 6 m at (43, -20), cut walk and kerb.
- oxgate_south_69_93 · 1 Drive6 · (-69,93)×0. south 6 m at (26.06, 43), cut walk and kerb.
- oxgate_south_69_93 · 2 Drive4 · (-69,93)×0. north 6 m at (5, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_93 · 3 Drive2 · (-69,93)×0. west 6 m at (-43, 4.25), cut walk and kerb.
- oxgate_south_68_93 · 1 Drive3 · (-68,93)×0. north 6 m at (0, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_93 · 2 Drive8 · (-68,93)×0. south 6 m at (-9, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_93 · 3 Drive2 · (-68,93)×0. north 6 m at (-0.67, -43), cut walk and kerb.
- oxgate_south_68_93 · 4 Drive5 · (-68,93)×0. south 6 m at (-9, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_93 · 1 Drive3 · (-67,93)×0. south 6 m at (-29.26, 43), cut walk and kerb.
- oxgate_south_67_93 · 2 Drive4 · (-67,93)×0. south 6 m at (-10.25, 43), cut walk and kerb.
- oxgate_south_67_93 · 3 Drive2 · (-67,93)×0. south 6 m at (28, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_93 · 1 Drive4 · (-66,93)×0. west 6 m at (-43, -14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_93 · 2 Drive3 · (-66,93)×0. west 6 m at (-43, -14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_93 · 3 Drive1 · (-66,93)×0. west 6 m at (-43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_65_93 · 1 Drive4 · (-65,93)×0. south 6 m at (3.93, 43), cut walk and kerb.
- oxgate_south_65_93 · 3 Drive2 · (-65,93)×0. south 6 m at (-17.19, 43), cut walk and kerb.
- oxgate_south_70_94 · 1 Drive1 · (-70,94)×0. east 6 m at (43, -22), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_70_94 · 2 Drive2 · (-70,94)×0. east 6 m at (43, 3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_94 · 1 Drive4 · (-69,94)×0. west 6 m at (-43, 27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_94 · 2 Drive1 · (-69,94)×0. west 6 m at (-43, 27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_94 · 1 Drive2 · (-68,94)×0. north 6 m at (13.02, -43), cut walk and kerb.
- oxgate_south_68_94 · 2 Drive1 · (-68,94)×0. north 6 m at (12, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_94 · 1 Drive3 · (-67,94)×0. north 6 m at (9, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_94 · 2 Drive4 · (-67,94)×0. north 6 m at (9, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_67_94 · 3 Drive1 · (-67,94)×0. north 6 m at (10.21, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_94 · 1 Drive3 · (-66,94)×0. west 6 m at (-43, 14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_66_94 · 2 Drive2 · (-66,94)×0. west 6 m at (-43, 13.23), cut walk and kerb.
- oxgate_south_66_94 · 3 Drive1 · (-66,94)×0. west 6 m at (-43, -20.39), cut walk and kerb.
- oxgate_south_65_94 · 1 Drive3 · (-65,94)×0. north 6 m at (-20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_65_94 · 2 Drive2 · (-65,94)×0. north 6 m at (-20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_87 · 1 Drive2 · (-69,87)×0. south 6 m at (19, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_87 · 2 Drive8 · (-69,87)×0. south 6 m at (19.94, 43), cut walk and kerb.
- oxgate_south_69_87 · 3 Drive7 · (-69,87)×0. south 6 m at (19, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_68_87 · 1 Drive2 · (-68,87)×0. south 6 m at (-27.47, 43), cut walk and kerb.
- oxgate_south_68_87 · 2 Drive7 · (-68,87)×0. south 6 m at (22.86, 43), cut walk and kerb.
- oxgate_south_73_88 · 1 Drive2 · (-73,88)×0. east 6 m at (43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_88 · 2 Drive4 · (-73,88)×0. east 6 m at (43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_88 · 1 Drive3 · (-72,88)×0. south 6 m at (-30, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_88 · 2 Drive2 · (-72,88)×0. west 6 m at (-43, -12), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_88 · 3 Drive4 · (-72,88)×0. east 6 m at (43, -15), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_88 · 4 Drive1 · (-72,88)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_71_88 · 1 Drive3 · (-71,88)×0. west 6 m at (-43, -19.87), cut walk and kerb.
- oxgate_south_71_88 · 2 Drive9 · (-71,88)×0. north 6 m at (19, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_71_88 · 3 Drive1 · (-71,88)×0. north 6 m at (20.53, -43), cut walk and kerb.
- oxgate_south_70_88 · 1 Drive1 · (-70,88)×0. north 6 m at (6.64, -43), cut walk and kerb.
- oxgate_south_69_88 · 1 LotYard · (-69,88)×0. north 6 m at (24, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_69_88 · 2 Drive4 · (-69,88)×0. north 6 m at (-2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_74_89 · 1 Drive2 · (-74,89)×0. east 6 m at (43, -11.5), cut walk and kerb.
- oxgate_south_74_89 · 2 Drive3 · (-74,89)×0. east 6 m at (43, 22.16), cut walk and kerb.
- oxgate_south_74_89 · 3 Drive6 · (-74,89)×0. north 6 m at (21, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_89 · 1 Drive4 · (-73,89)×0. east 6 m at (43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_89 · 2 Drive3 · (-73,89)×0. east 6 m at (43, -8), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_89 · 3 Drive1 · (-73,89)×0. east 6 m at (43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_89 · 1 Drive1 · (-72,89)×0. north 6 m at (23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_89 · 2 Drive3 · (-72,89)×0. north 6 m at (23, -43), cut walk and kerb.
- oxgate_south_71_89 · 1 Drive1 · (-71,89)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_71_89 · 2 Drive2 · (-71,89)×0. north 6 m at (-21, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_75_90 · 1 Drive3 · (-75,90)×0. south 6 m at (9.92, 43), cut walk and kerb.
- oxgate_south_75_90 · 2 Drive2 · (-75,90)×0. south 6 m at (9, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_74_90 · 1 Drive3 · (-74,90)×0. east 6 m at (43, -11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_74_90 · 2 Drive4 · (-74,90)×0. east 6 m at (43, -13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_90 · 1 Drive7 · (-73,90)×0. west 6 m at (-43, -3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_90 · 1 Drive4 · (-72,90)×0. west 6 m at (-43, -9.31), cut walk and kerb.
- oxgate_south_72_90 · 2 Drive3 · (-72,90)×0. west 6 m at (-43, -26.5), cut walk and kerb.
- oxgate_south_75_91 · 1 Drive2 · (-75,91)×0. north 6 m at (16, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_75_91 · 2 Drive3 · (-75,91)×0. north 6 m at (17.01, -43), cut walk and kerb.
- oxgate_south_75_91 · 3 Drive1 · (-75,91)×0. north 6 m at (16, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_74_91 · 1 Drive8 · (-74,91)×0. east 6 m at (43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_74_91 · 2 Drive1 · (-74,91)×0. north 6 m at (-1, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_91 · 1 Drive2 · (-73,91)×0. east 6 m at (43, 19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_91 · 2 Drive1 · (-73,91)×0. east 6 m at (43, -21.14), cut walk and kerb.
- oxgate_south_73_91 · 3 Drive4 · (-73,91)×0. west 6 m at (-43, 9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_91 · 4 Drive6 · (-73,91)×0. west 6 m at (-43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_91 · 1 Drive3 · (-72,91)×0. north 6 m at (4, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_91 · 2 Drive1 · (-72,91)×0. north 6 m at (5.11, -43), cut walk and kerb.
- oxgate_south_72_91 · 3 Drive10 · (-72,91)×0. north 6 m at (6, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_91 · 4 Drive4 · (-72,91)×0. west 6 m at (-43, 0.3), cut walk and kerb.
- oxgate_south_71_91 · 1 Drive2 · (-71,91)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_71_91 · 2 Drive3 · (-71,91)×0. south 6 m at (-4, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_75_92 · 1 Drive3 · (-75,92)×0. south 6 m at (7, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_75_92 · 2 Drive1 · (-75,92)×0. south 6 m at (6, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_74_92 · 1 Drive2 · (-74,92)×0. east 6 m at (43, -1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_74_92 · 2 Drive3 · (-74,92)×0. east 6 m at (43, -1.32), cut walk and kerb.
- oxgate_south_74_92 · 3 Drive1 · (-74,92)×0. east 6 m at (43, -1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_92 · 1 Drive1 · (-73,92)×0. west 6 m at (-43, -15), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_92 · 2 Drive7 · (-73,92)×0. west 6 m at (-43, 1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_92 · 3 Drive4 · (-73,92)×0. west 6 m at (-43, -15), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_92 · 4 Drive3 · (-73,92)×0. west 6 m at (-43, 1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_92 · 1 Drive2 · (-72,92)×0. south 6 m at (1, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_92 · 2 Drive3 · (-72,92)×0. west 6 m at (-43, -5), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_92 · 3 Drive1 · (-72,92)×0. south 6 m at (-0.36, 43), cut walk and kerb.
- oxgate_south_71_92 · 1 Lot · (-71,92)×0. south 6 m at (-5, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_71_92 · 2 Drive4 · (-71,92)×0. south 6 m at (-5, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_71_92 · 3 Drive1 · (-71,92)×0. south 6 m at (-7, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_75_93 · 1 Drive2 · (-75,93)×0. north 6 m at (-21, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_75_93 · 2 Drive3 · (-75,93)×0. north 6 m at (-23, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_75_93 · 3 Drive1 · (-75,93)×0. north 6 m at (-21.85, -43), cut walk and kerb.
- oxgate_south_74_93 · 1 Drive4 · (-74,93)×0. north 6 m at (-7, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_74_93 · 2 Drive2 · (-74,93)×0. north 6 m at (-7.92, -43), cut walk and kerb.
- oxgate_south_74_93 · 3 Drive3 · (-74,93)×0. north 6 m at (-7, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_93 · 1 Drive1 · (-73,93)×0. west 6 m at (-43, 3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_93 · 2 Drive3 · (-73,93)×0. west 6 m at (-43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_73_93 · 3 Drive2 · (-73,93)×0. west 6 m at (-43, 3.63), cut walk and kerb.
- oxgate_south_72_93 · 1 Drive4 · (-72,93)×0. north 6 m at (18, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_93 · 2 Drive3 · (-72,93)×0. north 6 m at (17.18, -43), cut walk and kerb.
- oxgate_south_72_93 · 3 Drive2 · (-72,93)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_72_93 · 4 Drive1 · (-72,93)×0. north 6 m at (-30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_71_93 · 1 Drive1 · (-71,93)×0. north 6 m at (-20, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_71_93 · 2 Drive3 · (-71,93)×0. north 6 m at (12, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_71_93 · 3 Drive2 · (-71,93)×0. north 6 m at (7, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_76_92 · 2 Drive3 · (-76,92)×0. east 6 m at (43.6, -2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_south_76_92 · 3 Drive2 · (-76,92)×0. east 6 m at (43.6, -1), cut walk and kerb; extend paved approach to the lot, check obstacles.

### tools/make_oxgate_streets.py

- oxgate_st_38_74 · 1 Drive701_9 · (-38,74)×0. west 6 m at (-43, -18), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_38_74 · 2 Drive702_21 · (-38,74)×0. south 6 m at (-30, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_38_75 · 1 Drive703_12 · (-38,75)×0. west 6 m at (-43, -13.73), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_38_75 · 2 Drive704_20 · (-38,75)×0. west 6 m at (-43, -13), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_38_76 · 3 Drive709_15 · (-38,76)×0. south 6 m at (-24.84, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_38_77 · 1 Drive710_10 · (-38,77)×0. west 6 m at (-43, -19.65), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_38_77 · 2 Drive711_17 · (-38,77)×0. west 6 m at (-43, -19), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_38_79 · 1 Drive706_8 · (-38,79)×0. south 6 m at (-30, 46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_38_79 · 2 Drive707_12 · (-38,79)×0. south 6 m at (-30, 46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_39_74 · 1 Drive718_29 · (-39,74)×0. east 6 m at (43, -1), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_39_75 · 1 Drive719_9 · (-39,75)×0. east 6 m at (43, 20), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_39_76 · 1 Drive722_8 · (-39,76)×0. east 6 m at (43, 28), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_39_77 · 1 Drive724_16 · (-39,77)×0. east 6 m at (43, 29), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_39_79 · 2 Drive720_14 · (-39,79)×0. south 6 m at (-13, 46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_41_73 · 1 Drive699_13 · (-41,73)×0. east 6 m at (43, -21), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_41_73 · 2 Drive716_24 · (-41,73)×0. south 6 m at (-21, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_41_76 · 1 Drive714_6 · (-41,76)×0. west 6 m at (-43, -23), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_48_80 · 1 Drive412_1 · (-48,80)×0. west 6 m at (-43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_52_83 · 2 parked · (-52,83)×0. east 6 m at (46.2, 3), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_53_76 · 1 Drive665_11 · (-53,76)×0. west 6 m at (-43, 13), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_53_76 · 4 Drive668_21 · (-53,76)×0. east 6 m at (43, 5), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_53_82 · 1 parked · (-53,82)×0. east 6 m at (43, 18), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_53_83 · 1 Drive642_33 · (-53,83)×0. west 6 m at (-43, -11), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_53_83 · 2 Drive644_38 · (-53,83)×0. north 6 m at (-12, -43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_54_76 · 1 Drive662_21 · (-54,76)×0. west 6 m at (-43, 18), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_54_83 · 1 Drive621_14 · (-54,83)×0. east 6 m at (43, -5), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_54_83 · 2 Drive622_24 · (-54,83)×0. east 6 m at (43, -7), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_54_83 · 3 Drive623_35 · (-54,83)×0. east 6 m at (43, 8), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_54_84 · 1 parked · (-54,84)×0. south 6 m at (-21, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_55_70 · 1 Drive224_8 · (-55,70)×0. south 6 m at (-12, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_70 · 2 Drive226_12 · (-55,70)×0. south 6 m at (-11, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_70 · 3 parked · (-55,70)×0. south 6 m at (-11, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_70 · 4 parked · (-55,70)×0. south 6 m at (-11, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_71 · 1 parked · (-55,71)×0. north 6 m at (-12.89, -43), cut walk and kerb.
- oxgate_st_55_82 · 1 Drive519_6 · (-55,82)×0. west 6 m at (-43, -12), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_82 · 2 Drive520_8 · (-55,82)×0. west 6 m at (-43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_83 · 1 Drive521_6 · (-55,83)×0. west 6 m at (-43, 14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_83 · 2 Drive523_10 · (-55,83)×0. west 6 m at (-43, 28.45), cut walk and kerb.
- oxgate_st_55_83 · 3 Drive524_12 · (-55,83)×0. west 6 m at (-43, 29), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_84 · 1 Drive526_9 · (-55,84)×0. west 6 m at (-43, -4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_84 · 2 Drive527_11 · (-55,84)×0. west 6 m at (-43, -4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_84 · 3 Drive528_13 · (-55,84)×0. west 6 m at (-43, -4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_85 · 1 Drive531_9 · (-55,85)×0. west 6 m at (-43, 3.25), cut walk and kerb.
- oxgate_st_55_86 · 1 Drive533_4 · (-55,86)×0. west 6 m at (-43, -24.9), cut walk and kerb.
- oxgate_st_55_86 · 2 Drive534_6 · (-55,86)×0. west 6 m at (-43, -24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_87 · 1 parked · (-55,87)×0. west 6 m at (-43, -29), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_87 · 2 parked · (-55,87)×0. west 6 m at (-43, -29), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_88 · 1 parked · (-55,88)×0. west 6 m at (-43, 25), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_88 · 2 Drive539_7 · (-55,88)×0. west 6 m at (-43, 25), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_88 · 3 Drive540_9 · (-55,88)×0. west 6 m at (-43, 26.02), cut walk and kerb.
- oxgate_st_55_89 · 1 parked · (-55,89)×0. west 6 m at (-43, 4.21), cut walk and kerb.
- oxgate_st_55_89 · 2 Drive542_7 · (-55,89)×0. west 6 m at (-43, 25.54), cut walk and kerb.
- oxgate_st_55_90 · 1 Drive544_9 · (-55,90)×0. west 6 m at (-43, -16.23), cut walk and kerb.
- oxgate_st_55_90 · 2 Drive546_13 · (-55,90)×0. west 6 m at (-43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_91 · 1 Drive549_7 · (-55,91)×0. west 6 m at (-43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_55_91 · 2 Drive550_9 · (-55,91)×0. west 6 m at (-43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_65 · 1 Drive248_6 · (-56,65)×0. west 6 m at (-43, -15), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_65 · 2 Drive249_8 · (-56,65)×0. west 6 m at (-43, -14.55), cut walk and kerb.
- oxgate_st_56_65 · 3 Drive250_10 · (-56,65)×0. west 6 m at (-43, -6.43), cut walk and kerb.
- oxgate_st_56_65 · 4 Drive251_12 · (-56,65)×0. west 6 m at (-43, -6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_66 · 1 Drive252_3 · (-56,66)×0. west 6 m at (-43, -17.26), cut walk and kerb.
- oxgate_st_56_66 · 2 Drive253_5 · (-56,66)×0. west 6 m at (-43, 11.58), cut walk and kerb.
- oxgate_st_56_67 · 1 Drive255_9 · (-56,67)×0. west 6 m at (-43, 3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_67 · 2 Drive256_11 · (-56,67)×0. west 6 m at (-43, 3.48), cut walk and kerb.
- oxgate_st_56_67 · 3 Drive257_13 · (-56,67)×0. west 6 m at (-43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_68 · 1 Drive260_6 · (-56,68)×0. west 6 m at (-43, -13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_69 · 1 Drive261_5 · (-56,69)×0. west 6 m at (-43, 15), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_69 · 2 Drive262_7 · (-56,69)×0. west 6 m at (-43, 15), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_69 · 3 Drive263_10 · (-56,69)×0. west 6 m at (-43, 16.19), cut walk and kerb.
- oxgate_st_56_70 · 1 Drive221_10 · (-56,70)×0. south 6 m at (10.71, 43), cut walk and kerb.
- oxgate_st_56_70 · 2 Drive222_12 · (-56,70)×0. south 6 m at (11, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_70 · 3 Drive265_20 · (-56,70)×0. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_70 · 4 Drive266_22 · (-56,70)×0. west 6 m at (-43, -17), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_71 · 1 Drive234_13 · (-56,71)×0. north 6 m at (2, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_71 · 2 Drive269_16 · (-56,71)×0. west 6 m at (-43, -21.04), cut walk and kerb.
- oxgate_st_56_71 · 3 Drive271_20 · (-56,71)×0. west 6 m at (-43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_72 · 1 parked · (-56,72)×0. west 6 m at (-43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_72 · 2 Drive274_9 · (-56,72)×0. west 6 m at (-43, -22.34), cut walk and kerb.
- oxgate_st_56_73 · 1 Drive278_4 · (-56,73)×0. west 6 m at (-43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_73 · 2 Drive279_6 · (-56,73)×0. west 6 m at (-43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_73 · 3 Drive280_8 · (-56,73)×0. west 6 m at (-43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_74 · 1 Drive281_4 · (-56,74)×0. west 6 m at (-43, 7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_74 · 2 Drive282_6 · (-56,74)×0. west 6 m at (-43, 7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_75 · 1 Drive283_6 · (-56,75)×0. west 6 m at (-43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_75 · 2 Drive285_10 · (-56,75)×0. west 6 m at (-43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_75 · 3 Drive286_13 · (-56,75)×0. west 6 m at (-43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_76 · 1 Drive288_15 · (-56,76)×0. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_76 · 2 Drive289_17 · (-56,76)×0. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_76 · 3 Drive290_19 · (-56,76)×0. west 6 m at (-43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_77 · 1 Drive292_7 · (-56,77)×0. west 6 m at (-43, -26), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_77 · 2 Drive293_9 · (-56,77)×0. west 6 m at (-43, 15.7), cut walk and kerb.
- oxgate_st_56_78 · 1 Drive296_7 · (-56,78)×0. west 6 m at (-43, -15), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_78 · 2 Drive297_10 · (-56,78)×0. west 6 m at (-43, -13.61), cut walk and kerb.
- oxgate_st_56_78 · 3 Drive298_12 · (-56,78)×0. west 6 m at (-43, 21.83), cut walk and kerb.
- oxgate_st_56_81 · 1 Drive504_7 · (-56,81)×0. south 6 m at (25, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_82 · 1 parked · (-56,82)×0. east 6 m at (43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_82 · 2 parked · (-56,82)×0. east 6 m at (43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_83 · 1 Drive555_5 · (-56,83)×0. east 6 m at (43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_83 · 2 Drive556_7 · (-56,83)×0. east 6 m at (43, -15.2), cut walk and kerb.
- oxgate_st_56_83 · 3 Drive557_9 · (-56,83)×0. east 6 m at (43, 8.43), cut walk and kerb.
- oxgate_st_56_84 · 1 Drive558_5 · (-56,84)×0. east 6 m at (43, -25), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_84 · 2 Drive559_8 · (-56,84)×0. east 6 m at (43, -25), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_85 · 1 parked · (-56,85)×0. east 6 m at (43, 5), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_85 · 2 Drive562_7 · (-56,85)×0. east 6 m at (43, 6.48), cut walk and kerb.
- oxgate_st_56_86 · 1 Drive564_5 · (-56,86)×0. east 6 m at (43, -7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_86 · 2 Drive565_7 · (-56,86)×0. east 6 m at (43, -6.2), cut walk and kerb.
- oxgate_st_56_86 · 3 Drive566_9 · (-56,86)×0. east 6 m at (43, 14.15), cut walk and kerb.
- oxgate_st_56_87 · 1 Drive568_5 · (-56,87)×0. east 6 m at (43, -22.48), cut walk and kerb.
- oxgate_st_56_88 · 1 Drive569_6 · (-56,88)×0. east 6 m at (43, -21.28), cut walk and kerb.
- oxgate_st_56_88 · 2 Drive571_10 · (-56,88)×0. east 6 m at (43, 22.82), cut walk and kerb.
- oxgate_st_56_89 · 1 parked · (-56,89)×0. east 6 m at (43, 17), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_89 · 2 parked · (-56,89)×0. east 6 m at (43, 17.91), cut walk and kerb.
- oxgate_st_56_90 · 1 Drive576_5 · (-56,90)×0. east 6 m at (43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_90 · 2 Drive577_7 · (-56,90)×0. east 6 m at (43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_56_91 · 1 Drive579_4 · (-56,91)×0. east 6 m at (43, -14.77), cut walk and kerb.
- oxgate_st_56_91 · 2 Drive580_6 · (-56,91)×0. east 6 m at (43, -14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_65 · 1 parked · (-57,65)×0. east 6 m at (43, -4.35), cut walk and kerb.
- oxgate_st_57_65 · 2 parked · (-57,65)×0. east 6 m at (43, -4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_66 · 1 Drive301_4 · (-57,66)×0. east 6 m at (43, -24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_66 · 2 Drive302_6 · (-57,66)×0. east 6 m at (43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_67 · 1 parked · (-57,67)×0. east 6 m at (43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_68 · 1 Drive202_10 · (-57,68)×0. north 6 m at (-5, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_68 · 2 Drive203_12 · (-57,68)×0. north 6 m at (-3.38, -43), cut walk and kerb.
- oxgate_st_57_68 · 3 Drive307_14 · (-57,68)×0. east 6 m at (43, -27.66), cut walk and kerb.
- oxgate_st_57_69 · 1 Drive311_7 · (-57,69)×0. east 6 m at (43, 13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_69 · 2 Drive312_9 · (-57,69)×0. east 6 m at (43, 13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_69 · 3 Drive313_11 · (-57,69)×0. east 6 m at (43, 14.17), cut walk and kerb.
- oxgate_st_57_69 · 4 Drive314_13 · (-57,69)×0. east 6 m at (43, 15), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_70 · 1 Drive220_6 · (-57,70)×0. south 6 m at (-25.32, 43), cut walk and kerb.
- oxgate_st_57_70 · 2 Drive316_8 · (-57,70)×0. east 6 m at (43, 4.56), cut walk and kerb.
- oxgate_st_57_71 · 1 Drive231_12 · (-57,71)×0. north 6 m at (-22.82, -43), cut walk and kerb.
- oxgate_st_57_71 · 2 Drive232_14 · (-57,71)×0. north 6 m at (-22, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_71 · 3 parked · (-57,71)×0. north 6 m at (-22, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_72 · 1 Drive322_9 · (-57,72)×0. east 6 m at (43, -21.02), cut walk and kerb.
- oxgate_st_57_72 · 2 Drive323_12 · (-57,72)×0. east 6 m at (43, -21.02), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_72 · 3 parked · (-57,72)×0. east 6 m at (43, -21.02), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_73 · 1 Drive325_7 · (-57,73)×0. east 6 m at (43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_73 · 2 Drive326_9 · (-57,73)×0. east 6 m at (43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_73 · 3 Drive327_11 · (-57,73)×0. east 6 m at (43, 6.91), cut walk and kerb.
- oxgate_st_57_73 · 4 Drive358_13 · (-57,73)×0. north 6 m at (-22.17, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_74 · 1 parked · (-57,74)×0. east 6 m at (43, 15.71), cut walk and kerb.
- oxgate_st_57_75 · 1 Drive329_13 · (-57,75)×0. east 6 m at (43, 29), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_75 · 2 Drive331_17 · (-57,75)×0. east 6 m at (43, 29), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_76 · 1 Drive333_11 · (-57,76)×0. east 6 m at (43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_76 · 2 Drive334_13 · (-57,76)×0. east 6 m at (43, -30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_77 · 1 Drive335_9 · (-57,77)×0. east 6 m at (43, 14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_77 · 2 Drive336_11 · (-57,77)×0. east 6 m at (43, 15), cut walk and kerb.
- oxgate_st_57_77 · 3 Drive337_13 · (-57,77)×0. east 6 m at (43, 15), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_77 · 4 parked · (-57,77)×0. west 6 m at (-43, -16), cut walk and kerb.
- oxgate_st_57_78 · 1 Drive338_9 · (-57,78)×0. east 6 m at (43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_78 · 2 Drive339_12 · (-57,78)×0. east 6 m at (43, 25.39), cut walk and kerb.
- oxgate_st_57_78 · 3 Drive594_14 · (-57,78)×0. west 6 m at (-43, -21.2), cut walk and kerb.
- oxgate_st_57_78 · 4 Drive595_16 · (-57,78)×0. west 6 m at (-43, 13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_80 · 1 Drive453_4 · (-57,80)×0. west 6 m at (-43, 21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_80 · 2 Drive454_6 · (-57,80)×0. west 6 m at (-43, 21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_80 · 3 Drive455_9 · (-57,80)×0. west 6 m at (-43, 21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_81 · 1 Drive456_8 · (-57,81)×0. west 6 m at (-43, 9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_81 · 2 Drive457_10 · (-57,81)×0. west 6 m at (-43, 9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_81 · 3 parked · (-57,81)×0. south 6 m at (29, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_82 · 1 Drive459_9 · (-57,82)×0. west 6 m at (-43, 5), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_82 · 2 parked · (-57,82)×0. west 6 m at (-43, 6), cut walk and kerb.
- oxgate_st_57_82 · 3 Drive461_15 · (-57,82)×0. west 6 m at (-43, 7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_83 · 1 parked · (-57,83)×0. north 6 m at (-4, -43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_57_83 · 2 parked · (-57,83)×0. south 6 m at (-12, 43), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- oxgate_st_57_84 · 1 parked · (-57,84)×0. west 6 m at (-43, -20), cut walk and kerb.
- oxgate_st_57_84 · 2 Drive467_9 · (-57,84)×0. west 6 m at (-43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_84 · 3 Drive468_12 · (-57,84)×0. west 6 m at (-43, 12.48), cut walk and kerb.
- oxgate_st_57_85 · 1 Drive469_4 · (-57,85)×0. west 6 m at (-43, -22), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_85 · 2 Drive470_6 · (-57,85)×0. west 6 m at (-43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_85 · 3 parked · (-57,85)×0. west 6 m at (-43, 21.64), cut walk and kerb.
- oxgate_st_57_86 · 1 Drive472_4 · (-57,86)×0. west 6 m at (-43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_86 · 2 parked · (-57,86)×0. west 6 m at (-43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_87 · 1 Drive475_4 · (-57,87)×0. west 6 m at (-43, 9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_87 · 2 Drive476_7 · (-57,87)×0. west 6 m at (-43, 9.87), cut walk and kerb.
- oxgate_st_57_87 · 3 Drive477_9 · (-57,87)×0. west 6 m at (-43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_88 · 1 parked · (-57,88)×0. west 6 m at (-43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_88 · 2 parked · (-57,88)×0. west 6 m at (-43, 20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_57_88 · 3 parked · (-57,88)×0. west 6 m at (-43, 21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_64 · 1 Drive124_3 · (-58,64)×0. west 6 m at (-43, -5), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_64 · 2 Drive125_5 · (-58,64)×0. west 6 m at (-43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_65 · 1 Drive126_5 · (-58,65)×0. west 6 m at (-43, -26), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_65 · 2 Drive127_7 · (-58,65)×0. west 6 m at (-43, -1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_65 · 3 Drive128_9 · (-58,65)×0. west 6 m at (-43, -1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_66 · 1 Drive129_5 · (-58,66)×0. west 6 m at (-43, -18), cut walk and kerb.
- oxgate_st_58_66 · 2 Drive132_12 · (-58,66)×0. west 6 m at (-43, 13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_67 · 1 Drive133_8 · (-58,67)×0. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_67 · 2 Drive134_10 · (-58,67)×0. west 6 m at (-43, -19.07), cut walk and kerb.
- oxgate_st_58_67 · 3 Drive136_15 · (-58,67)×0. west 6 m at (-43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_67 · 4 Drive191_17 · (-58,67)×0. south 6 m at (5.42, 43), cut walk and kerb.
- oxgate_st_58_68 · 1 Drive137_9 · (-58,68)×0. north 6 m at (27, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_68 · 2 Drive138_11 · (-58,68)×0. north 6 m at (27, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_68 · 3 Drive139_14 · (-58,68)×0. north 6 m at (27, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_68 · 4 Drive140_16 · (-58,68)×0. north 6 m at (27, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_69 · 1 parked · (-58,69)×0. west 6 m at (-43, 0), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_70 · 1 Drive146_7 · (-58,70)×0. west 6 m at (-43, -3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_70 · 2 parked · (-58,70)×0. west 6 m at (-43, -2), cut walk and kerb.
- oxgate_st_58_71 · 1 Drive149_8 · (-58,71)×0. west 6 m at (-43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_71 · 2 Drive150_10 · (-58,71)×0. west 6 m at (-43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_71 · 3 Drive152_15 · (-58,71)×0. west 6 m at (-43, 20.85), cut walk and kerb.
- oxgate_st_58_72 · 1 parked · (-58,72)×0. west 6 m at (-43, -21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_72 · 2 parked · (-58,72)×0. west 6 m at (-43, -21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_73 · 1 Drive355_7 · (-58,73)×0. north 6 m at (-18, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_73 · 2 Drive356_10 · (-58,73)×0. north 6 m at (-18, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_73 · 3 Drive357_13 · (-58,73)×0. north 6 m at (21, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_75 · 2 Drive598_9 · (-58,75)×0. east 6 m at (43, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_75 · 3 Drive599_11 · (-58,75)×0. east 6 m at (43, 23.78), cut walk and kerb.
- oxgate_st_58_75 · 4 Drive600_13 · (-58,75)×0. east 6 m at (43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_76 · 1 Drive601_6 · (-58,76)×0. east 6 m at (43, -14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_76 · 2 Drive602_8 · (-58,76)×0. east 6 m at (43, -14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_77 · 1 Drive603_6 · (-58,77)×0. east 6 m at (43, -29), cut walk and kerb.
- oxgate_st_58_77 · 2 Drive604_8 · (-58,77)×0. east 6 m at (43, -5.17), cut walk and kerb.
- oxgate_st_58_77 · 3 Drive605_10 · (-58,77)×0. east 6 m at (43, 13.3), cut walk and kerb.
- oxgate_st_58_77 · 4 Drive606_12 · (-58,77)×0. east 6 m at (43, 14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_78 · 1 Drive607_4 · (-58,78)×0. east 6 m at (43, -29), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_78 · 2 Drive608_6 · (-58,78)×0. east 6 m at (43, -28.1), cut walk and kerb.
- oxgate_st_58_78 · 3 Drive609_8 · (-58,78)×0. east 6 m at (43, -28.1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_81 · 1 parked · (-58,81)×0. east 6 m at (43, -26), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_81 · 2 Drive481_8 · (-58,81)×0. east 6 m at (43, 9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_82 · 1 Drive482_8 · (-58,82)×0. east 6 m at (43, 28), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_82 · 2 Drive483_11 · (-58,82)×0. east 6 m at (43, 28), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_82 · 3 parked · (-58,82)×0. east 6 m at (43, 28.77), cut walk and kerb.
- oxgate_st_58_83 · 1 parked · (-58,83)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_83 · 2 Drive486_12 · (-58,83)×0. east 6 m at (43, 30), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_83 · 3 Drive515_14 · (-58,83)×0. north 6 m at (-29, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_84 · 1 Drive487_6 · (-58,84)×0. east 6 m at (43, 12), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_84 · 2 Drive488_8 · (-58,84)×0. east 6 m at (43, 12), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_84 · 3 parked · (-58,84)×0. east 6 m at (43, 12), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_85 · 1 parked · (-58,85)×0. east 6 m at (43, -1), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_85 · 2 parked · (-58,85)×0. east 6 m at (43, -0.59), cut walk and kerb.
- oxgate_st_58_86 · 1 parked · (-58,86)×0. east 6 m at (43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_86 · 2 parked · (-58,86)×0. east 6 m at (43, 6), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_87 · 1 Drive495_3 · (-58,87)×0. east 6 m at (43, 3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_87 · 2 parked · (-58,87)×0. east 6 m at (43, 4.33), cut walk and kerb.
- oxgate_st_58_88 · 1 Drive497_5 · (-58,88)×0. east 6 m at (43, -3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_88 · 2 Drive498_7 · (-58,88)×0. east 6 m at (43, -3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_58_88 · 3 parked · (-58,88)×0. east 6 m at (43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_64 · 1 Drive158_5 · (-59,64)×0. east 6 m at (43, -24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_65 · 1 parked · (-59,65)×0. east 6 m at (43, -21.72), cut walk and kerb.
- oxgate_st_59_65 · 2 parked · (-59,65)×0. east 6 m at (43, -22), cut walk and kerb.
- oxgate_st_59_65 · 3 Drive160_9 · (-59,65)×0. east 6 m at (43, -12.01), cut walk and kerb.
- oxgate_st_59_66 · 1 Drive164_7 · (-59,66)×0. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_67 · 1 parked · (-59,67)×0. east 6 m at (43, -9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_67 · 2 parked · (-59,67)×0. east 6 m at (43, -7.83), cut walk and kerb.
- oxgate_st_59_68 · 1 Drive168_7 · (-59,68)×0. east 6 m at (43, 27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_68 · 2 parked · (-59,68)×0. east 6 m at (43, 27.9), cut walk and kerb.
- oxgate_st_59_68 · 3 Drive199_13 · (-59,68)×0. east 6 m at (43, 27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_69 · 1 parked · (-59,69)×0. east 6 m at (43, -19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_69 · 2 Drive171_9 · (-59,69)×0. east 6 m at (43, -19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_70 · 1 Drive173_11 · (-59,70)×0. east 6 m at (43, -9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_70 · 2 Drive174_13 · (-59,70)×0. east 6 m at (43, -8.02), cut walk and kerb.
- oxgate_st_59_70 · 3 Drive175_15 · (-59,70)×0. east 6 m at (43, 13.21), cut walk and kerb.
- oxgate_st_59_70 · 4 Drive176_17 · (-59,70)×0. east 6 m at (43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_71 · 1 parked · (-59,71)×0. east 6 m at (43, -20.4), cut walk and kerb.
- oxgate_st_59_71 · 2 parked · (-59,71)×0. east 6 m at (43, -21), cut walk and kerb.
- oxgate_st_59_71 · 3 parked · (-59,71)×0. east 6 m at (43, -10.15), cut walk and kerb.
- oxgate_st_59_72 · 1 Drive179_9 · (-59,72)×0. east 6 m at (43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_72 · 2 Drive181_15 · (-59,72)×0. east 6 m at (43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_72 · 3 Drive183_19 · (-59,72)×0. east 6 m at (43, 4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_73 · 1 parked · (-59,73)×0. north 6 m at (-5, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_73 · 2 Drive353_7 · (-59,73)×0. north 6 m at (30, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_59_83 · 1 Drive512_4 · (-59,83)×0. north 6 m at (-1.67, -43), cut walk and kerb.
- oxgate_st_59_83 · 2 Drive513_6 · (-59,83)×0. north 6 m at (6.35, -43), cut walk and kerb.
- oxgate_st_59_83 · 3 parked · (-59,83)×0. north 6 m at (6.35, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_66 · 1 Drive48_9 · (-60,66)×0. west 6 m at (-43, 13), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_66 · 2 Drive49_11 · (-60,66)×0. west 6 m at (-43, 26.17), cut walk and kerb.
- oxgate_st_60_67 · 1 parked · (-60,67)×0. west 6 m at (-43, -19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_67 · 2 parked · (-60,67)×0. west 6 m at (-43, -19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_67 · 3 parked · (-60,67)×0. west 6 m at (-43, -7.28), cut walk and kerb.
- oxgate_st_60_68 · 1 Drive54_9 · (-60,68)×0. north 6 m at (1, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_68 · 2 Drive55_11 · (-60,68)×0. west 6 m at (-43, 21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_68 · 3 Drive56_14 · (-60,68)×0. west 6 m at (-43, 22.61), cut walk and kerb.
- oxgate_st_60_68 · 4 Drive196_16 · (-60,68)×0. north 6 m at (2.31, -43), cut walk and kerb.
- oxgate_st_60_69 · 1 parked · (-60,69)×0. west 6 m at (-43, -28.85), cut walk and kerb.
- oxgate_st_60_69 · 2 parked · (-60,69)×0. west 6 m at (-43, -29), cut walk and kerb.
- oxgate_st_60_69 · 3 Drive58_11 · (-60,69)×0. west 6 m at (-43, -4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_70 · 1 parked · (-60,70)×0. west 6 m at (-43, -20), cut walk and kerb.
- oxgate_st_60_70 · 2 parked · (-60,70)×0. west 6 m at (-43, -19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_71 · 1 Drive64_6 · (-60,71)×0. west 6 m at (-43, -22), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_71 · 2 Drive65_9 · (-60,71)×0. west 6 m at (-43, -22), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_71 · 3 parked · (-60,71)×0. north 6 m at (17.43, -43), cut walk and kerb.
- oxgate_st_60_72 · 1 parked · (-60,72)×0. west 6 m at (-43, 4.51), cut walk and kerb.
- oxgate_st_60_72 · 2 Drive340_8 · (-60,72)×0. west 6 m at (-43, 5), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_72 · 3 Drive341_10 · (-60,72)×0. west 6 m at (-43, 5), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_73 · 1 Drive67_7 · (-60,73)×0. west 6 m at (-43, -12), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_73 · 2 Drive68_9 · (-60,73)×0. west 6 m at (-43, 14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_73 · 3 Drive69_12 · (-60,73)×0. west 6 m at (-43, 14), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_73 · 4 parked · (-60,73)×0. north 6 m at (24, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_60_74 · 1 Drive71_5 · (-60,74)×0. west 6 m at (-43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_66 · 1 parked · (-61,66)×0. east 6 m at (43, -15.48), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_66 · 2 parked · (-61,66)×0. east 6 m at (43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_67 · 1 parked · (-61,67)×0. east 6 m at (43, -13.52), cut walk and kerb.
- oxgate_st_61_67 · 2 parked · (-61,67)×0. east 6 m at (43, -14), cut walk and kerb.
- oxgate_st_61_68 · 1 Drive78_9 · (-61,68)×0. east 6 m at (43, -23.21), cut walk and kerb.
- oxgate_st_61_68 · 2 parked · (-61,68)×0. east 6 m at (43, -0.49), cut walk and kerb.
- oxgate_st_61_69 · 1 parked · (-61,69)×0. east 6 m at (43, -28), cut walk and kerb.
- oxgate_st_61_69 · 2 parked · (-61,69)×0. east 6 m at (43, -27.94), cut walk and kerb.
- oxgate_st_61_69 · 3 Drive82_12 · (-61,69)×0. east 6 m at (43, -27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_70 · 1 parked · (-61,70)×0. east 6 m at (43, -19.76), cut walk and kerb.
- oxgate_st_61_70 · 2 parked · (-61,70)×0. east 6 m at (43, -20), cut walk and kerb.
- oxgate_st_61_70 · 3 Drive84_14 · (-61,70)×0. east 6 m at (43, -0.41), cut walk and kerb.
- oxgate_st_61_71 · 1 Drive86_9 · (-61,71)×0. east 6 m at (43, -27.4), cut walk and kerb.
- oxgate_st_61_71 · 2 parked · (-61,71)×0. east 6 m at (43, 4.37), cut walk and kerb.
- oxgate_st_61_71 · 3 parked · (-61,71)×0. east 6 m at (43, 4), cut walk and kerb.
- oxgate_st_61_72 · 1 Drive89_10 · (-61,72)×0. west 6 m at (-43, -11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_72 · 2 Drive90_13 · (-61,72)×0. west 6 m at (-43, -9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_72 · 3 Drive91_15 · (-61,72)×0. west 6 m at (-43, -9), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_72 · 4 Drive109_18 · (-61,72)×0. west 6 m at (-43, -9.95), cut walk and kerb.
- oxgate_st_61_73 · 1 parked · (-61,73)×0. east 6 m at (43, -3.77), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_73 · 2 parked · (-61,73)×0. east 6 m at (43, -5), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_74 · 1 Drive96_6 · (-61,74)×0. east 6 m at (43, -25), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_61_75 · 1 Drive98_5 · (-61,75)×0. east 6 m at (43, 7), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_67 · 1 Drive0_8 · (-62,67)×0. west 6 m at (-43, -21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_67 · 2 Drive1_11 · (-62,67)×0. west 6 m at (-43, -19.42), cut walk and kerb.
- oxgate_st_62_67 · 3 Drive2_13 · (-62,67)×0. west 6 m at (-43, -19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_67 · 4 Drive184_16 · (-62,67)×0. west 6 m at (-43, -19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_68 · 1 parked · (-62,68)×0. north 6 m at (-11, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_68 · 2 parked · (-62,68)×0. north 6 m at (-11, -43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_68 · 3 parked · (-62,68)×0. west 6 m at (-43, 11), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_69 · 1 Drive7_14 · (-62,69)×0. west 6 m at (-43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_69 · 2 Drive8_17 · (-62,69)×0. west 6 m at (-43, 24.83), cut walk and kerb.
- oxgate_st_62_69 · 3 Drive112_21 · (-62,69)×0. east 6 m at (43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_70 · 1 Drive10_11 · (-62,70)×0. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_70 · 2 Drive11_13 · (-62,70)×0. east 6 m at (43, -23), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_70 · 3 Drive116_18 · (-62,70)×0. east 6 m at (43, -25.12), cut walk and kerb.
- oxgate_st_62_71 · 1 Drive13_9 · (-62,71)×0. west 6 m at (-43, -24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_71 · 2 parked · (-62,71)×0. west 6 m at (-43, -22), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_71 · 3 parked · (-62,71)×0. west 6 m at (-43, -22), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_72 · 1 Drive17_9 · (-62,72)×0. west 6 m at (-43, 19), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_72 · 2 parked · (-62,72)×0. east 6 m at (43, -12.62), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_72 · 3 parked · (-62,72)×0. west 6 m at (-43, 20.46), cut walk and kerb.
- oxgate_st_62_73 · 1 Drive20_6 · (-62,73)×0. west 6 m at (-43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_73 · 2 parked · (-62,73)×0. west 6 m at (-43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_62_73 · 3 parked · (-62,73)×0. west 6 m at (-43, -10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_67 · 1 Drive23_10 · (-63,67)×0. east 6 m at (43, -3), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_67 · 2 Drive24_13 · (-63,67)×0. east 6 m at (43, -2), cut walk and kerb.
- oxgate_st_63_67 · 3 parked · (-63,67)×0. east 6 m at (43, -2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_68 · 1 parked · (-63,68)×0. east 6 m at (43, -16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_68 · 2 parked · (-63,68)×0. east 6 m at (43, -14.43), cut walk and kerb.
- oxgate_st_63_69 · 1 Drive32_12 · (-63,69)×0. east 6 m at (43, 17), cut walk and kerb.
- oxgate_st_63_70 · 1 Drive33_8 · (-63,70)×0. east 6 m at (43, -21), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_70 · 2 Drive34_11 · (-63,70)×0. east 6 m at (43, -3.05), cut walk and kerb.
- oxgate_st_63_70 · 3 Drive35_13 · (-63,70)×0. east 6 m at (43, 8.81), cut walk and kerb.
- oxgate_st_63_70 · 4 Drive36_15 · (-63,70)×0. east 6 m at (43, 24), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_71 · 1 Drive38_9 · (-63,71)×0. east 6 m at (43, -20), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_71 · 2 parked · (-63,71)×0. east 6 m at (43, -8), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_71 · 3 parked · (-63,71)×0. east 6 m at (43, -4), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_72 · 1 parked · (-63,72)×0. east 6 m at (43, 17), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_72 · 2 parked · (-63,72)×0. east 6 m at (43, 17), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_72 · 3 Drive42_14 · (-63,72)×0. east 6 m at (43, 18.45), cut walk and kerb.
- oxgate_st_63_73 · 1 Drive44_6 · (-63,73)×0. east 6 m at (43, -27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_73 · 2 parked · (-63,73)×0. east 6 m at (43, -27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_63_73 · 3 Drive46_12 · (-63,73)×0. east 6 m at (43, -27), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_64_71 · 1 Drive239_5 · (-64,71)×0. south 6 m at (-25.42, 43), cut walk and kerb.
- oxgate_st_64_71 · 2 Drive240_7 · (-64,71)×0. south 6 m at (-9, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.
- oxgate_st_64_71 · 3 Drive242_12 · (-64,71)×0. south 6 m at (25.2, 43), cut walk and kerb; extend paved approach to the lot, check obstacles.

### tools/make_sw_launches.py

- sw_l_11_38 · 1 Lot · (-11,38)×0. west 6 m at (-43, -5), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.

### tools/make_sw_rural.py

- sw_r_79_0 · 1 parked · (-79,0)×0. north 6 m at (10, -46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_r_77_0 · 1 parked · (-77,0)×0. north 6 m at (-28, -46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_r_77_0 · 2 parked · (-77,0)×0. north 6 m at (30, -46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_r_49_15 · 1 Apron · (-49,15)×0. east 6 m at (46.2, 16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_r_49_16 · 1 parked · (-49,16)×0. north 6 m at (-18, -46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_r_33_55 · 1 parked · (-33,55)×0. east 6 m at (46.2, 16), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_r_32_55 · 1 parked · (-32,55)×0. west 6 m at (-46.2, 23), cut walk and kerb; extend paved approach to the lot, check obstacles.

### tools/make_sw_site1.py

- sw_h_35_14 · 1 Lot · (-35,14)×0. south 6 m at (-2, 43), cut walk and kerb; clear ring lamp.
- sw_h_34_14 · 1 Court1 · (-34,14)×0. west 6 m at (-43, -12), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_h_34_14 · 2 Court2 · (-34,14)×0. west 6 m at (-43, 10), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_h_32_12 · 1 Lot · (-32,12)×0. south 6 m at (-1, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- sw_h_32_14 · 1 Lot · (-32,14)×0. south 6 m at (0, 43), cut walk and kerb; extend paved approach to the lot, check obstacles; clear ring lamp.
- sw_h_33_14 · 1 parked · (-33,14)×0. west 6 m at (-43, 14), cut walk and kerb.
- sw_h_33_14 · 2 Apron · (-33,14)×0. east 6 m at (43, 11), cut walk and kerb.

### tools/make_sw_site2.py

- sw_t_50_16 · 1 Lot · (-50,16)×0. north 6 m at (23, -46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_t_50_16 · 2 LotUnpaved · (-50,16)×0. north 6 m at (23, -46.2), cut walk and kerb; extend paved approach to the lot, check obstacles.
- sw_t_50_26 · 1 parked · (-50,26)×0. east 6 m at (43, 0), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.
- sw_t_50_27 · 1 parked · (-50,27)×0. west 6 m at (-43, 0), cut walk and kerb; requires a street connection first.
- sw_t_49_26 · 1 parked · (-49,26)×0. east 6 m at (43, 6), cut walk and kerb; requires a street connection first; extend paved approach to the lot, check obstacles.


62 candidates need a street or a link from another square first. These are locations for design review. The other candidates may still need paving or clearing, as noted above.
