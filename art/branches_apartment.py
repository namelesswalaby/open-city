"""Study 08 sheet 02. The enclosed centre runs right up to the garden glass."""
from math import pi
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import branches_homes
from branches_flat import Flat, rect


def garden_home():
    s = Flat("GardenFurniture")
    # Bedrooms. Keep the dressing doors clear behind the beds. The second
    # desk changes hands so neither the desk nor its chair covers the slider.
    for a in (0,14):
        bath = 0 if a==0 else 16.9
        s.shower(bath+.697,.708)
        s.wc(bath+1.725,.489)
        s.basin(bath+2.56,.506)
        s.wardrobe(4.55 if a==0 else 15.45,.457,2.706,4)
        s.panel(3+a,4.269,1.206,1.36,"rug" if a else "green")
        s.bed(3+a,5.77,cover="tile" if a==0 else "rust")
        s.carpet(rect(3+a,7.19,3.97,3.68),"flax","rug" if a else "green")
        s.desk(2 if a==0 else 18,10.11,2.55)
        s.plant(5.35 if a==0 else 14.65,11.28,.375,1.471 if a else 1.15)
    s.laundry(13.092,.512)
    s.wc(12.575,2.474)
    s.basin(13.34,2.51,.858)
    # Clear the actual inward leaf as well as the opening in the drawing.
    s.kitchen(7.94,.51,3.36,(7.815,2.584,3.12,3))
    # Bring the table 24 cm towards the sunroom for the turn past the WC.
    s.dining(9.55,5.39,2.64,3)
    # Sunroom. The carpet sits on the raised boards at the garden end.
    s.plant(6.54,9.2,.335,1.68)
    s.plant(13.49,8.3,.308,1.23)
    s.slab(rect(10,12.4,5.74,3.93),.011,.016,"green")
    s.slab(rect(10,12.4,5.61,3.8),.016,.02,"flax")
    s.slab(rect(10,12.4,5.53,3.72),.02,.024,"tile")
    s.couch(10,11.08,4.16,1.04)
    for x,angle in ((7.92,.32),(12.08,-.32)):
        s.couch(x,13.76,1.06,.98,1,pi+angle,"apricot","rust")
    s.pedestal(rect(10,12.6,2,.88))
    s.book(rect(9.46,12.458,.437,.238,-.2),.46)
    s.round(10.69,12.7,[(.46,.097),(.548,.164)],"linen")
    # Split terraces, breakfast to the west on the sheet, bench to the east.
    for x in (.395,19.605):
        s.cabinet(x,13.49,.561,2.701,.484,"green","walnut")
        for i in range(5):
            s.plant(x,12.427+i*.53,.292,1.09+(int(x)+2*i)%5*.152,.482)
    s.round(2.51,13.23,[(.007,.287),(.11,.13),(.682,.092),(.724,.576),(.778,.58)],"oak")
    s.hit(rect(2.51,13.23,.966,.976),.775)
    s.seat(1.54,13.23,.55,.571,-pi/2,"linen")
    s.seat(3.48,13.23,.55,.571,pi/2,"linen")
    s.couch(17.47,13.23,2.32,1.04,3,cloth="flax",body="tile")
    s.save("branches_inside_a","Study 08. Garden apartment with a glazed sunroom and two private terraces.",
           (10,-7.5,1.4),(24,19,7))


if __name__=="__main__":
    garden_home()
