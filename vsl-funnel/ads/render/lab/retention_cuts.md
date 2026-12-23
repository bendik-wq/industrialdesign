# Five reels: story cuts

Every edge below was checked against the sound (`retention_edges.py`), not the word list. In the old lists 49 of the 79 clips had an edge where he was still speaking. Exact words and times for captions and `at()` are in `retention_words.json`; the clip lists are also in `retention_cuts.json`.

**Order of applying:** paste the lists into `stories.py`, make the one-line change under "Needs from the engine", then each designer runs `python3 ../lab/retention_retime.py NAME`.

**One correction after the first version was applied (3c890b1):** in `google_1000`, `(250.12, 251.24)` must be `(250.12, 253.12)`. The old edge cut "Sally" in half. It adds 1.9 s after second 50; `python3 ../lab/retention_retime.py google_1000 --from 3c890b1 T T T` converts seconds.

## ghosted (62 s -> 64 s)

Cover: **They ghosted me for 3 months**

Post text:

> Ten calls. Three owners. Three times "go away". That is where most people stop.
>
> The deals I've done didn't come off one call or one meeting. It was getting ghosted for three months, and then the phone gets answered.
>
> How many calls did you make this week?

**Would a stranger stop?** Now yes. "So how many calls did you make?" is a reply with no question before it. "It's not working. I'm not getting any clients." is a complaint every business owner has said out loud, and the squeaky wheel is already in the first picture.

**Joins.** It's not working BUT how many calls did you make? Ten BUT you literally just made 10 calls THEREFORE make the calls BECAUSE it takes 7 to 17 times BUT they ghosted me for three months, and then they picked up THEREFORE the squeaky wheel gets the grease. Clean.

**Where I would leave.** 20 to 25 s ("make the calls, send the emails, do the text"): advice everyone has heard. The picture has to be funnier than the words there.

**Last line into first.** "The squeaky wheel gets the grease" into "It's not working": the complaint is the squeak. Best loop of the five.

What changed:
- ADD 435.99-438.26 "It's not working. I'm not getting any clients or whatever.": the hook. It is the line right before the question in the original.
- 442.62 -> 442.24: he was cut into the middle of "okay, so".
- 452.42-454.46 and 455.48-458.20 -> three short pieces: both cuts landed inside a word ("oh", "calls and"). Now "Yeah, I made like 10 calls, spoke to like three owners".
- 467.26-470.90 -> two pieces: 1.1 s of dead air before "you literally just made 10 calls" becomes 0.4 s. Still a beat, no longer a hole.
- 533.28-534.74 + 537.38-542.98 -> adds "Most people don't make the calls anyway" (1.7 s) and stops clipping "You've" and "calls".
- 625.48-632.70 -> two pieces: 1.2 s of nothing removed, and "meeting" is no longer cut off.
- 653.72 -> joined to the clip before: the "I" of "I always turn your calls off" was missing.
- Last clip runs to 413.45: a third of a second of rest after "grease" so it lands before the loop.

For the designer: In `r_ghosted.py`: `at("it's", 0)` now finds the new first line; use `at("it's", 1)`. Shot 1 already starts at -1, so it only gets longer.

```python
ghosted clips=[(435.99, 438.26), (442.24, 444.33), (452.54, 452.96), (453.27, 454.63), (456.655, 458.35), (460.73, 462.44), (462.90, 466.88), (467.35, 467.92), (468.60, 470.94), (533.185, 534.90), (535.08, 536.82), (537.26, 543.06), (600.39, 604.82), (625.42, 627.50), (628.38, 632.98), (636.01, 647.56), (648.10, 659.64), (660.62, 664.28), (410.60, 413.45)]
```

<details><summary>What he says, clip by clip</summary>

- 435.99 to 438.26: It's not working. I'm not getting any clients or whatever.
- 442.24 to 444.33: Okay, so how many calls did you make?
- 452.54 to 452.96: Yeah,
- 453.27 to 454.63: I made like 10 calls,
- 456.65 to 458.35: spoke to like three owners,
- 460.73 to 462.44: the three owners all told me to go away.
- 462.90 to 466.88: And so, yeah, it's fucked, the acquisitions is fucked, I can't find business to buy.
- 467.35 to 467.92: But it's like
- 468.60 to 470.94: you literally just made 10 calls.
- 533.18 to 534.90: You've got to make the fucking calls.
- 535.08 to 536.82: Most people don't make the calls anyway.
- 537.26 to 543.06: Make the calls, send the emails, do the text, do as much as you can. Like more, more, more.
- 600.39 to 604.82: It takes 7 to 17 times for someone to fucking understand something.
- 625.42 to 627.50: The deals that I've done,
- 628.38 to 632.98: it wasn't off one conversation. It wasn't off one phone call, one meeting.
- 636.01 to 647.56: It was getting ghosted for three months and then all of a sudden, well fuck man, you've been spam calling me for the past three months. I might as well just answer and say what the fuck you want.
- 648.10 to 659.64: I have literally had people say that to me, like man you are so resilient, you're so persistent. I, I always turn your calls off. I don't read your emails, but fuck you keep sending it through.
- 660.62 to 664.28: I just need to see, I just need to hear what is this all about.
- 410.60 to 413.45: So the squeaky wheel gets the grease.

</details>

## hope_well (66 s -> 69 s)

Cover: **Stop writing "hope you've been well"**

Post text:

> You don't care how their weekend was. You feel bad for asking, so you pad it.
>
> This is how I start my calls: who I am, what I'm building, one question. "Have you ever thought about selling?"
>
> Which line do you hide behind?

**Would a stranger stop?** Yes. Everyone has written that email. Do not touch the first 14 seconds.

**Joins.** You write it BUT you don't care, you feel bad for asking THEREFORE hi, how are you BUT forget it BECAUSE 90% of the corporate world is afraid to just ask THEREFORE just ask: here is my call. I checked moving "80, 90%" in front of "forget it"; the order you have is better, because "I'm afraid to just ask" now runs straight into "Just ask".

**Where I would leave.** At "I'm afraid to just ask a question to it": the same thought twice, the first time garbled. Then again in the pitch ("I'm in the business of, uh, uh, uh, look").

**Last line into first.** "We're just get gathering information" is a stumble and an anticlimax. "Right, now you have the conversation" is the answer to "hope you've been well". That is the loop.

What changed:
- DROP "I'm afraid to just ask a question to it" (898.86-901.4). `at("I'm afraid")` still works, it is the second one now.
- ADD 778.29-785.02 "It's a trick-f*ck way to get a yes because what business owner hasn't thought about selling their business?": says WHY his one question works. This is the line people send to a friend. An aside: close on his face.
- NEW ENDING 980.08-982.20 "Right, now you have the conversation." instead of 982.68-985.80.
- 945.80 -> 945.2 (one clip with "Just ask"): the cut hit the middle of "just tell, like".
- 958-960.3 out: "I'm in the business of, uh, uh, uh". Starts at his second "Look".
- 954.58 -> 955.44: he says "Yeah, it is" here; the old edge caught the end of "right?" and a second of nothing.
- Clipped words repaired: well, asking, weekend, shit, it, toes, ask, more.

For the designer: Shots 1 to 5 in `r_hope_well.py` keep their words and order. Only the close-up at "I'm afraid" gets 2.4 s shorter.

```python
hope_well clips=[(908.28, 910.94), (911.16, 913.46), (913.86, 923.80), (924.40, 931.40), (931.90, 933.20), (933.80, 934.62), (893.05, 895.52), (895.61, 898.66), (901.46, 903.56), (942.02, 943.86), (944.22, 947.97), (948.70, 954.02), (955.44, 956.30), (956.66, 957.84), (960.335, 969.52), (969.88, 970.98), (778.29, 785.02), (971.58, 973.54), (973.64, 975.76), (976.04, 977.52), (978.02, 979.02), (980.08, 982.20)]
```

<details><summary>What he says, clip by clip</summary>

- 908.28 to 910.94: Most people start the emails off with hope you've been well.
- 911.16 to 913.46: It's like, fuck, why do you care?
- 913.86 to 923.80: It's like you don't. You just feel bad because you're emailing someone because you have a question that needs answered or you need them to do something and you feel bad for fucking asking.
- 924.40 to 931.40: That's why you start off the emails and you start off your conversations with the hi, how are you, how is your weekend,
- 931.90 to 933.20: all that shit, right?
- 933.80 to 934.62: Forget it.
- 893.05 to 895.52: This is 80%, 90% of the corporate world.
- 895.61 to 898.66: Most people in the corporate world don't want to step on people's toes.
- 901.46 to 903.56: I'm afraid to just ask people to do things.
- 942.02 to 943.86: Don't waste your time with that stuff.
- 944.22 to 947.97: Just ask. Just tell, like, this is how I literally start my phone calls.
- 948.70 to 954.02: Hi, this is Josh Li from JC Health Group. Am I speaking with John, Jimmy, Jill, whoever the fuck,
- 955.44 to 956.30: Yeah, it is.
- 956.66 to 957.84: Great, fantastic.
- 960.34 to 969.52: Look, I'm looking to build one of the best health networks across Australia, we're in the business of acquiring profitable, cash-flowing established clinics such as like yours.
- 969.88 to 970.98: Have you ever thought about selling?
- 778.29 to 785.02: It's a trick-fuck way to get a yes because what business owner hasn't thought about selling their business?
- 971.58 to 973.54: If it's a no, see you later, bye.
- 973.64 to 975.76: If it's a yes, oh, tell me more.
- 976.04 to 977.52: How long you've been in business?
- 978.02 to 979.02: How much you want?
- 980.08 to 982.20: Right, now you have the conversation.

</details>

## google_1000 (76 s -> 77 s)

Cover: **1,000 clinics. Found on Google.**

Post text:

> My first thousand clinics came from typing "clinic near me".
>
> Save the number. Find the owner's name. Call and ask for the owner. Yes, it's a grind. Yes, it's annoying. But it's necessary.
>
> Then let AI sort the contacts. Save this for your next call session.

**Would a stranger stop?** Not with the old one: "free options, right, literally Google and LinkedIn" has no subject and nothing at stake. "I found my first thousand clinics, just Google" is a big number and a boring tool in 3.4 seconds.

**Joins.** I found 1,000 on Google BUT how do you find the owners? LinkedIn BUT even then just Google, and with AI ten times faster BUT how do you get the contact details? Call the company BUT it's a grind THEREFORE let me speak to the boss THEREFORE write it down and let AI sort it.

**Where I would leave.** At 49 s in the old cut: "So that's how you get in contact the free way" is a goodbye, with 26 seconds still to go. Gone.

**Last line into first.** "That's some real free game for you right there" into "I found my first thousand clinics, just Google". Works, he sounds like he is about to say it again.

What changed:
- NEW HOOK 115.49-116.48 + 119.155-120.96 + 121.42-122.08. I also cut "my first thousand deals": a stranger hears a thousand closed deals, and that is not what he means.
- ADD 140.50-141.20 "But": the turn was there and we had thrown it away.
- ADD 157.10-161.32 "And now with AI, like f*ck, you could probably find this like 10 times faster" and 171.24-172.98 "How do you get the contact details?": the question that makes the phone call necessary.
- DROP 262.50-264.60 "that's how you get in contact the free way" (false ending) and "you've found the company name".
- ADD 238.54-246.86 "How else are you going to do it? That's how I did it at first."
- The receptionist is now one clean exchange: "Hi, this is Sally or this is Jill, how can I help you? And boom. Let me speak to the boss." The old version had four cuts inside words.
- 701.48-711.60 -> "All you need is their name, their number, their email and a company name, right, and just log this into a sheet." He misspoke ("your name is their name") and said the sheet twice.
- "necessary", "companies", "that's" were cut in half. Repaired.

For the designer: Shot 1 in `r_google_1000.py` has to start with the pin already becoming a thousand: he says "thousand clinics" at 1.8 s, not 7.4 s. `at('Google', 1)` was "just Google"; that is `at('Google', 0)` now.

```python
google_1000 clips=[(115.49, 116.48), (119.155, 120.96), (121.42, 122.08), (122.70, 123.48), (123.94, 125.36), (126.70, 131.84), (132.68, 134.40), (134.71, 136.32), (136.86, 139.60), (140.50, 141.20), (141.50, 144.62), (144.96, 146.46), (147.04, 152.06), (152.88, 155.26), (157.10, 161.32), (171.24, 172.98), (226.22, 228.90), (231.16, 234.56), (235.02, 236.02), (238.54, 240.38), (241.98, 246.86), (247.62, 249.22), (250.12, 253.12), (255.964, 259.13), (702.12, 703.28), (704.93, 710.33), (713.70, 714.44), (715.22, 718.64), (723.43, 730.94), (732.76, 735.62)]
```

<details><summary>What he says, clip by clip</summary>

- 115.49 to 116.48: I found
- 119.16 to 120.96: my first thousand clinics
- 121.42 to 122.08: just Google,
- 122.70 to 123.48: literally Google,
- 123.94 to 125.36: clinic near me
- 126.70 to 131.84: on the go, on the maps, and you just click book, save number, whatever, right?
- 132.68 to 134.40: That's how you find the companies.
- 134.71 to 136.32: Now, how do you find the actual owners?
- 136.86 to 139.60: That's where a platform like LinkedIn comes along.
- 140.50 to 141.20: But
- 141.50 to 144.62: even then, just Google, you go, for example,
- 144.96 to 146.46: Josh Li Clinic,
- 147.04 to 152.06: director, Josh Li Clinic, owner, Josh Li Clinic, founder.
- 152.88 to 155.26: And lo and behold, things will come up.
- 157.10 to 161.32: And now with AI, like fuck, you could probably find this like 10, like 10 times faster.
- 171.24 to 172.98: How do you get the contact details?
- 226.22 to 228.90: Call the company and ask to speak to the owner.
- 231.16 to 234.56: Yes, it's a grind. Yes, it's annoying. But it's
- 235.02 to 236.02: necessary.
- 238.54 to 240.38: How else are you going to do it?
- 241.98 to 246.86: That's how I did it at first. Literally called hundreds of companies directly to their head
- 247.62 to 249.22: office, to their landline.
- 250.12 to 253.12: Hi, this is Sally or this is Jill,
- 255.96 to 259.13: how can I help you? And boom. Let me speak to the boss.
- 702.12 to 703.28: All you need is
- 704.93 to 710.33: their name, their number, their email and a company name, right, and just log this into a sheet.
- 713.70 to 714.44: Use AI.
- 715.22 to 718.64: As you make the calls, like hook AI, hook your Claude up to your phone,
- 723.43 to 730.94: get your calls recorded, as that all happens, boom, just get your AI to like automatically sort of organize and sort these contacts out.
- 732.76 to 735.62: That's game, that's some real free game for you right there.

</details>

## bragging (76 s -> 76 s)

Cover: **$10M for a $500K business?**

Post text:

> A lot of small business owners want a price no one will pay.
>
> I don't fight the price. I change when they get the money. $10 million over 10 years is a million a year, paid out of that business.
>
> They get to say the number. I get the terms. Which one would you pick?

**Would a stranger stop?** Yes. An insult and an absurd number in 6 seconds. Best opening of the five.

**Joins.** They want $10M BUT no one's going to pay it BUT I might, if we change when you get the money THEREFORE $10 million over 10 years THEREFORE bragging rights BUT in their mind they know no one else would pay it THEREFORE the second best offer is mine.

**Where I would leave.** At 62 s in the old cut: "I wouldn't have been able to sell my business at this price" came with nothing in front of it, so it sounded like HE could not sell his business. That bends his meaning.

**Last line into first.** "You've got the second best offer from me" into "a lot of small business owners live in absolute delusion". Fine.

What changed:
- ADD "But in their mind as well, their logical reality brain is saying," (1433.72-1440.28, three pieces, his breath removed): now we know who is thinking the next line.
- 1.0 s holes closed: after "delusion", inside "for a ... $500,000", after "I'll tell you what" (still 0.5 s, it is the turn), before "your business".
- 1490.12 -> 1490.50: "multiple" was cut in half. 1479.06 -> 1478.89: the "I" of "I come in". 1423.90 -> 1424.08: the x of 10x. 1415.50 -> 1415.68: the s of rights.
- 1384.24/26 joined: the caption said "But But".
- Nothing dropped, nothing reordered: all ten shots survive.

For the designer: Seconds in `r_bragging.py` are typed in by hand. `python3 ../lab/retention_retime.py bragging` prints them with their new values; give it extra seconds as arguments for any it misses.

```python
bragging clips=[(1313.65, 1316.92), (1317.52, 1319.62), (1320.31, 1321.90), (1355.437, 1362.76), (1378.57, 1381.42), (1381.95, 1387.32), (1388.10, 1390.20), (1478.89, 1482.46), (1483.66, 1487.96), (1489.32, 1490.50), (1494.06, 1499.96), (1409.30, 1412.64), (1413.90, 1415.68), (1415.95, 1420.16), (1420.54, 1424.08), (1425.04, 1429.98), (1430.90, 1432.54), (1433.72, 1434.89), (1436.02, 1437.20), (1438.02, 1440.28), (1444.86, 1448.96), (1449.44, 1452.62), (1471.36, 1475.32), (1475.93, 1478.41)]
```

<details><summary>What he says, clip by clip</summary>

- 1313.65 to 1316.92: A lot of small business owners live in absolute delusion.
- 1317.52 to 1319.62: They want $10 million for a
- 1320.31 to 1321.90: $500,000 business.
- 1355.44 to 1362.76: I literally tell the sellers: No one's going to pay the price you're after for this piece of shit. Your business is going down the toilet.
- 1378.57 to 1381.42: Ain't no one going to buy it at that price. But I'll tell you what,
- 1381.95 to 1387.32: I might buy it at a price close to it but if we change the structure of the
- 1388.10 to 1390.20: money, when you get the money.
- 1478.89 to 1482.46: I come in and I go, here's $10 million for over 10 years for
- 1483.66 to 1487.96: your business that's only doing one and a half million profit.
- 1489.32 to 1490.50: That's a huge multiple.
- 1494.06 to 1499.96: 10 million over 10 years would be a million dollars out of that business paid to the vendor every year.
- 1409.30 to 1412.64: They've got above market rate for their business.
- 1413.90 to 1415.68: And that's their bragging rights.
- 1415.95 to 1420.16: They don't need to tell anyone, oh, but I need to wait for all my money.
- 1420.54 to 1424.08: They just need to say, I sold my business for fucking 10x.
- 1425.04 to 1429.98: And then all their friends and all the people go, oh my God, that's crazy, wow, wow, wow.
- 1430.90 to 1432.54: So you're giving them bragging rights.
- 1433.72 to 1434.89: But in their mind as well,
- 1436.02 to 1437.20: their logical
- 1438.02 to 1440.28: reality brain is saying,
- 1444.86 to 1448.96: I wouldn't have been able to sell my business at this price to anyone else.
- 1449.44 to 1452.62: No one else would have taken this business at that price.
- 1471.36 to 1475.32: If you're not going to get your dream price from anyone in the market,
- 1475.93 to 1478.41: you've got the second best offer from me.

</details>

## maths (64 s -> 65 s)

Cover: **23,000 clinics. I only need 150.**

Post text:

> My goal is a hundred million dollar healthcare company. I need 100 to 150 clinics. There are over 23,000 in Australia.
>
> So if an owner doesn't want to sell: see you later.
>
> Business is minus and addition. That's it. How many are there in your industry?

**Would a stranger stop?** Not at "I'm in healthcare, there are, there are". Yes at "My goal is to build a hundred million dollar healthcare company".

**Joins.** The old middle was four versions of "there are many" in a row (0 to 33 s) and no BUT until 38 s. Now: $100 million BUT I only need 150 BUT there are 23,000 THEREFORE you're not falling short BECAUSE the owners want to retire BUT you don't need to convince them THEREFORE see you later BECAUSE there are thousands more BUT isn't business complicated? No: plus and minus.

**Where I would leave.** 18 to 26 s of the old cut, "right around the world right now there are millions". Out.

**Last line into first.** "It's minus, it's addition, that's it" into "My goal is to build a hundred million dollar company". The smallest sum into the biggest one. Works.

What changed:
- NEW FIRST LINE 1582.28-1588.66 (the old edge also cut off the word "My"). Then 1576.55-1579.95 "There are over 23,000 clinics in Australia" without the false starts. The pull-back to 23,000 now lands on the punch, with the 150 already lit.
- DROP 999.86-1008.40 (millions of small businesses) and 1590.22-1591.70 (23,000 a second time).
- ADD 877.38-882.86 "If people don't want to sell their business, see you later, call me when you want a paycheck" and 991.19-998.87 "The reason why we don't give a f*ck is because there are thousands, if not millions, of these prospects": attitude, and the numbers get a consequence.
- ADD 1607.34-1610.88 "We step away from the geeky finance, the bullshit.": without it, "the arithmetic f*cked it all up" right after "two plus two equals four" contradicts itself.
- 1273.18 -> 1273.84: 0.8 s of silence before "What are you selling?". 1276.34 -> 1276.17: the next word was sticking in. "retire" was clipped.

For the designer: Only the opening shot exists in `r_maths.py`: move the pull-back from 0 to 6.4 s; the first 6 seconds need one clinic, $100M and 150.

```python
maths clips=[(1582.28, 1588.66), (1576.55, 1579.95), (1592.20, 1596.48), (1009.18, 1015.86), (1016.70, 1018.42), (1018.70, 1022.80), (1023.02, 1024.26), (877.38, 879.18), (880.20, 882.86), (991.19, 998.87), (1268.48, 1272.22), (1273.84, 1276.17), (1290.40, 1294.00), (1607.34, 1610.88), (1611.60, 1616.72), (1617.06, 1618.42), (1618.48, 1624.66)]
```

<details><summary>What he says, clip by clip</summary>

- 1582.28 to 1588.66: My goal is to build a hundred million dollar healthcare company. I only need a hundred or 150 or so of these clinics.
- 1576.55 to 1579.95: There are over 23,000 clinics in Australia, okay,
- 1592.20 to 1596.48: so you're not, you're not falling short no matter what industry you go into.
- 1009.18 to 1015.86: There are so many business out there owned by 50, 60, 70 year olds who are waiting to fucking retire.
- 1016.70 to 1018.42: They just don't have that clear picture yet.
- 1018.70 to 1022.80: So your job as a deal maker, you're painting that picture to them,
- 1023.02 to 1024.26: but you don't need to convince them.
- 877.38 to 879.18: If people don't want to sell their business,
- 880.20 to 882.86: See you later, call me when you want, call me when you want a paycheck.
- 991.19 to 998.87: The reason why we don't give a fuck is because there are thousands, if not millions, of these prospects waiting for you to contact them.
- 1268.48 to 1272.22: Humans can be complex, but business is very simple.
- 1273.84 to 1276.17: What are you selling? How much money you make and what are you spending?
- 1290.40 to 1294.00: And it's numbers, two plus two equals four, one plus one equals two.
- 1607.34 to 1610.88: We step away from the geeky finance, the bullshit.
- 1611.60 to 1616.72: I feel like the arithmetic and the smarts that came into business just
- 1617.06 to 1618.42: fucked it all up.
- 1618.48 to 1624.66: Business is easy and simple. It's minus, it's addition, that's it.

</details>

## Needs from the engine (applied in 3c890b1)

`$LF/words.json` guesses word times: in these cuts it is up to 1.1 s wrong, and it loses words at cut edges ("My goal", "It's not working", "Yeah, it is"). Captions and every `at()` inherit that. In `vert.py`, `load()`, replace `w = json.load(open(LF + '/words.json'))` with:

```python
w = json.load(open(HERE + '/../lab/retention_words.json')).get(name) or json.load(open(LF + '/words.json'))
```

The words there are already spelled right; the existing `fix` entries do no harm.
