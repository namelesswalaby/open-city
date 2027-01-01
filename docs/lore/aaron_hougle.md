# Aaron Hougle (NAM-176)

Draft for walaby. The notes stay on this page. Players can read the scraps in any order.

## Who he is

1. Aaron Hougle owns just about all the internet people here can use.
2. His company carries the mail, keeps the pages and rents out the lines.
3. Megacorp is his rival. It bought the college search company in 1994.
4. By 2000 the whole city looked things up through Megacorp.
5. Even Megacorp pays Hougle to get the answers back to the customer.
6. Hougle knows what to charge for a line. He can barely tell which end to plug in.
7. **Open version A.** Hougle came back from a later time with a working switch.
8. He put it in a rented room and got the local offices to pay him by the month.
9. **Open version B.** Someone handed him the switch years before anyone could make one.
10. He was one of the two students. The other sold the company to Megacorp. Hougle kept the switch and rented out the lines.

Both versions are open. The sale is settled. Who the students were and who made the deal are open. Keep both stories out of the copy.

## Three names

**Third Drawer Service** is the working name. A clerk can say “Third Drawer” over the phone. **Back Step Directory** suits a business that started with listings. **Blue Carbon Office** sounds like the place that keeps a copy of every bill.

At `7105611ec`, `git grep -inE "Third Drawer Service|Back Step Directory|Blue Carbon Office" 7105611ec -- .` gave no matches for any of the three. The cast keeper had no Hougle or Aaron. The search covers the written names at that commit. Other branches, lettering in pictures and use outside the project are still open.

## Eight ordinary pieces

### 1. Roadside billboard

> THIRD DRAWER SERVICE  
> STILL ON HOLD?  
> WE CARRY THE CALL.

**Where.** A roadside frame along the Collar. Use a wide poster in `mods/base/ads/`.  
**What it gives away.** The company gets paid for the wait too.

### 2. Shelter poster

> Pay your internet bill while you wait for the bus.  
> Third Drawer Service  
> Checks only. The slot is on the other side.

**Where.** The single trial shelter. Use a tall ad. The frame rotates, so put a new mail slot on the back of that shelter before running this one.  
**What it gives away.** People still pay for the internet with a check.

### 3. Window notice

> We take Third Drawer payments at this window.  
> Please have your bill ready. We know what your house looks like.

**Where.** At the window of the Damhead pay office. Add a sign to `damhead_pay_office`.  
**What it gives away.** Everybody in town pays the same outfit.

### 4. Service sticker

> Third Drawer Service  
> If the line goes dead, call from next door.  
> If you live next door, try across the street.

**Where.** On the service door of the Oxgate phone exchange. Add a sticker to `oxgate_phone_exchange`.  
**What it gives away.** A whole row of houses shares a line.

### 5. Counter card

> Our breakfast hours are wrong on the internet.  
> We told Third Drawer.  
> In the meantime, we quit serving eggs at eleven.

**Where.** By the front door of a roadside diner. Add a card to `kit_roadside_diner`.  
**What it gives away.** The diner can change the sign faster than it can get Third Drawer to change the page.

### 6. Gas station sign

> We can only take cash today.  
> Please quit asking us to call Third Drawer.  
> We sell gas. We called first.

**Where.** In the window of an Omni Mart at a Collar exit. Add a sign to the local `kit_gas_station` front.  
**What it gives away.** Even a gallon of gas can depend on Hougle's line.

### 7. Framed bill

> Third Drawer Service  
> Customer 1. Megacorp.  
> One line from the tower to the street.  
> Line rent. One dollar.  
> Please pay by mail.  
> We can make change for a five if you come down.

**Where.** On the wall behind the counter at the pay office. Use a new framed sheet on the office model.  
**What it gives away.** Hougle's first customer was his rival. The office framed a bill for a dollar.

### 8. Page from the shop manual

> Each switch has its own number. Write it down before you lift the lid.  
> If you find a loose wire, leave it loose.  
> Mr. Hougle had us hook one up once. We had to go back and loosen it.

**Where.** On a new reading stand just inside the exchange door. Give the stand a large, fixed page.  
**What it gives away.** The crew trusts the wiring more than the owner. No two switches have the same number.

## Three things wrong

### 9. Returned envelope

> Third Drawer Service  
> Account 1  
> Line rent for 1994  
> Please send a fresh check. The bank says this one is dated 2030.  
> We can't hold it that long.

**Where.** Under the glass at the pay office, beside the framed bill. Use a new close view of the counter.  
**What it gives away.** The check is dated the year the player lives in. A clerk could have read it wrong.

### 10. Repair tag

> Account 1  
> Old switch out. R-8.  
> New switch in. R-8.  
> Both on the bench now. Please send another tag.

**Where.** Tied to the handle of a cabinet at the exchange. Use `cabinet` with a new tag and a close view.  
**What it gives away.** The manual says each number belongs to one switch. Both are there at once.

### 11. Torn memo

> 1994  
> Aaron, please backpost the dollar to account 1. The bank wants the check back.  
> Leave the line on. They have a lot of people moving upstairs.

**Where.** Pinned beside the basement stairs at Port Accord State College. Add a fixed notice board and a close view.  
**What it gives away.** The clerk uses a word the office says it made up in 2000. The move upstairs fits the sale.

## The receipt

### 12. Copy for the customer

> Third Drawer Service  
> Account 1. Megacorp. Switch R-8.  
> Received in 2030. One dollar.  
> Applied to 1994. You owe nothing.  
> We call this a backpost. We made that word up at the counter in 2000.  
> Keep your copy. Mr. Hougle says he mailed you ours in 1994.

**Where.** In the paid bills folder on the title desktop. The desktop has windows and shortcuts. Add a read-only bill window and a shortcut.  
**What it gives away.** The old check paid the first bill. The same number and the same word turn up on the receipt. Someone could have brought the switch back. Someone could have handed it to Hougle.

The ads can come and go. Keep the other pieces in place. The close views can share one plain page window. A player can read any one without finding the rest.

## What people say

These six records fit a new file in `mods/base/talk/`. The last two are for shopkeepers. The others can come up in ordinary talk.

```json
{
  "lines": [
    { "id": "hougle_1", "text": "I pay Hougle. My boy gets the mail." },
    { "id": "hougle_2", "text": "I went off the internet. They mailed me the bill." },
    { "id": "hougle_3", "text": "My sister works there. She pays full price." },
    { "id": "hougle_4", "text": "Megacorp found it. Hougle charged me to see it." },
    { "id": "hougle_5", "role": "keeper", "text": "I can take your bill. I can't fix your line." },
    { "id": "hougle_6", "role": "keeper", "text": "Aaron came in once. He paid cash." }
  ]
}
```

## Dates

Line numbers refer to `mods/base/lore/city.md` at `7105611ec`.

- **1994** rests on lines 157–159. Megacorp bought the two students' company and gave it the top floors of the tower. The first bill, the move and the memo belong to that year in this draft.
- **2000** rests on lines 159–160. By then the city searched through Megacorp. The counter staff's claim about “backpost” is new.
- **2030** rests on line 3 and `now` in `mods/base/lore/city.json`. The check and receipt use the present year. The check in the old envelope is the deliberate error.
