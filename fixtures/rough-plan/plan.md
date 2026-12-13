# The tool shed: my plan (rough, sorry, it got long)

This is everything I have written down about the tool library so
far. Some of it is goals, some of it is how I picture the screens,
and a lot of it is just my to-do list. I have not tidied it. Where I
changed my mind I have mostly left the old bit in and written
UPDATE under it, so you can see why.

## 1. Why I'm doing this

We run a lending library for tools out of the old bowls club shed
on Elm Road. People pay a small amount a year and can borrow a
drill, a ladder, a pressure washer, a wallpaper steamer, whatever we
have, for a week at a time. We have about 140 members and a bit over
300 tools. It is all volunteers, open Saturday 10 till 1 and
Wednesday 6 till 8.

Right now everything is kept in a spreadsheet, a paper notebook in
the shed, and the group chat. It mostly works because Bryn and I
remember everything. That is the problem. When Bryn was away for
three weeks in the summer nobody knew who had the tile cutter, two
people turned up for the same carpet cleaner, and we lost track of a
whole box of clamps (they turned up in October, in someone's van).

What I want, in order of how much I care:

1. Anyone on the rota can open the shed and know what is out, who
   has it, and when it is due back, without ringing me.
2. Members can see what we have before they walk down, and whether
   it is in.
3. Late things come back without me chasing people by text one by
   one, which I hate doing and which takes my whole Sunday evening.
4. The committee gets numbers once a quarter without me making them
   by hand.

If it only did number 1 I would be happy. If it did 1 and 2 I would
be very happy.

What I do not want is something that needs me to look after it. I
am not technical. I can use a spreadsheet and I can follow steps,
but I cannot fix a server at 9 on a Saturday morning with a queue
at the door.

## 2. How it works today

### The spreadsheet

There is one spreadsheet with four tabs. I will describe them
because whatever we build has to take all of this in.

**Tools tab.** One row per tool. Columns: number (we write it on the
tool in marker, T001 and so on), name, category, make, where it
lives in the shed, condition, date we got it, who gave it, notes.
Example rows, made up but close:

| No. | Name | Category | Make | Where | Condition | Got | From | Notes |
|---|---|---|---|---|---|---|---|---|
| T001 | Hammer drill | Power | Unknown | Shelf B2 | Good | 2019 | Donated | Needs the side handle, it's in the drawer |
| T014 | Ladder 3.6m | Access | Unknown | Back wall | OK | 2019 | Council grant | Heavy, two people |
| T087 | Wallpaper steamer | Decorating | Unknown | Shelf C1 | Good | 2021 | Bought | Check the hose before lending |
| T203 | Hedge trimmer | Garden | Unknown | Shelf D3 | Broken | 2022 | Donated | Blade bent, waiting for Sunil |
| T301 | Sanding sheets x20 | Consumable | n/a | Drawer 4 | n/a | 2024 | Bought | Members can take, not lend |

The categories are a mess. Some say "Power", some say "Power tools",
some say "Electric". Garden and Gardening. I know.

**Members tab.** Name, phone, email, address, date joined, paid
until, how they paid, ID checked (yes/no), notes. Some members have
no email. A few have no mobile, only a landline. One has neither and
just turns up.

**Loans tab.** Every loan ever, one row each: date out, tool number,
member name, due date, date back, who was on the rota, notes. About
2,600 rows since 2019. The early ones are patchy. Some rows have the
member's first name only. Some have the tool's name instead of its
number.

**Rota tab.** Who is on which Saturday and Wednesday. This one is
actually fine.

### The notebook

On open days the volunteer writes each loan in the notebook because
the shed has no wifi and the spreadsheet is a pain on a phone. Then
someone (me) types the notebook into the spreadsheet on Sunday. I
get it wrong sometimes. The notebook also has the "broken" page
where people write what is wrong with a tool when they bring it
back.

### The group chat

Members ask "have you got a tile cutter" in the chat and whoever
sees it first answers, often wrongly. We also post when a tool is
overdue, which is a bit public and I don't love it.

## 3. Who uses it

- **Members.** Mostly over 50, mostly locals, a lot of them not very
  confident with phones. Some young families. A handful of small
  traders (a decorator, a gardener) who borrow a lot. They want to
  know: do you have it, is it in, can I have it Saturday.
- **Volunteers on the rota.** About a dozen. They open up, lend
  things out, take things back, check them over, and lock up. Mixed
  confidence with phones. They need it to be quick with a queue.
- **Me (coordinator).** I do the joining, the chasing, the
  spreadsheet, the buying, and the reports. I want my Sunday
  evenings back.
- **Bryn (tools lead).** Repairs and safety checks. He wants to know
  what is broken and what is due a check.
- **The committee.** Five people. They meet quarterly. They want
  numbers: members, loans, what is popular, what is never borrowed,
  money in and out.
- **Joy (treasurer).** Money only. See the money section.

## 4. What I want it to do: the big list

This is my brain dump. Not in order. Some of it is clearly later.

- See every tool, search by name, filter by category.
- See if a tool is in or out, and if out, when it is due back.
- Lend a tool to a member in a few taps at the shed.
- Take a tool back in a few taps, and say if it came back broken.
- Remind people the day before it is due, and when it is late.
- Let members put their name down for something that is out.
- Let members book something for a Saturday in advance? Not sure.
  See reservations.
- Join online, then come in once to show ID and sign the rules.
- Know who has paid this year.
- Know which power tools are due their electrical safety check.
- Show Bryn a list of broken things.
- Print a list for the shed wall of what is out, in case the phone
  dies. (Maybe silly. But the shed has bad signal.)
- Reports for the committee.
- Bring in the old spreadsheet, all of it, loans included.
- Photos of the tools so people know what they are getting.
- Instructions for the tricky ones (the steamer, the floor sander).
- A "tool of the month" in the newsletter. (Definitely later.)
- Stickers with a code on each tool so you scan it instead of
  typing T087. Someone said QR codes. Is that hard?
- Let other tool libraries see what we have? There is one in the
  next town. Later later.

TODO: put these in order with Bryn.

UPDATE: Bryn says the order is: lending and returning at the shed,
then what's in for members, then reminders, then everything else. He
also says photos are a lot of work and he is not doing them.

## 5. The catalogue

What a tool record needs, I think:

- its number (T001 etc), which never changes and is never reused,
  even if the tool is thrown away;
- a plain name people would search for ("hedge trimmer", not
  "HT-500 cordless");
- a category from a fixed list (please, a fixed list);
- where it lives in the shed;
- condition: good, OK, needs a look, broken, retired;
- whether it is lendable at all (consumables are not, and some tools
  are shed-only, like the bench saw);
- how long it can go out for: most a week, the big ones (floor
  sander, carpet cleaner) only a weekend because everyone wants them;
- a deposit, for the expensive ones? (see money);
- any safety note that the volunteer must read out ("goggles", "two
  people to carry");
- when it last had its electrical check, for anything with a plug;
- notes.

Categories I want, fixed: Power tools, Hand tools, Garden, Decorating,
Cleaning, Access (ladders and steps), Measuring, Car and bike,
Kitchen and events (we have a tea urn and gazebos, don't ask),
Consumables. Ten. If something does not fit, it goes in Hand tools
and we argue about it later.

Retired tools stay in the list, hidden, so old loans still make
sense.

What I picture when a member looks at a tool: the name big, a photo
if there is one, "In" in green or "Out, back Saturday 14th" in grey,
the safety note, and a button to put their name down if it is out.
That's it. No reviews, no stars, nothing like a shop.

Question: do we show members where it lives in the shed? Probably
not, they don't go in the back. Volunteers yes.

## 6. Members and joining

How joining works now: someone asks in the chat or walks in, fills
in a paper form, shows ID with their address (we only lend to
people who live locally, that is a rule from the grant), pays £15 a
year or £5 if they are on benefits (no proof needed, honour system),
and signs the rules. Then I type them in.

How I want it to work:

1. They fill the form in online, at home, at their own pace.
2. They come to the shed once, show ID, sign, pay. The volunteer
   ticks "ID checked" and "paid" and they are a member from that
   moment and can borrow straight away.
3. Every year, a month before their year ends, they get a reminder
   to pay again. If they don't, they can't borrow, but their account
   stays (they often come back in spring).

What the form asks: name, address, phone, email (optional!), how
they heard of us, and do they want the newsletter. Nothing else. We
do not need date of birth. Someone suggested asking what tools they
own so we can borrow theirs, but that is creepy, no.

Some members will never use the online bit. The volunteer must be
able to do the whole thing for them at the shed, form included, on
the shed phone.

Members should be able to see their own loans and when things are
due. They should not be able to see anyone else's anything.

Under 18s cannot join. One adult per household is usual but not a
rule.

TBD: do we let people join who live just outside the area? Grant
says no. Committee says "use your judgement". So the system should
not refuse, just flag it for the volunteer.

## 7. Borrowing and returning

This is the bit that matters most. If this is good, everything else
can be rough.

### Lending, at the shed

The volunteer has the shed phone (an old Android one we were
given, it's slow) or their own phone. A member walks up with a tool
off the shelf. The volunteer:

1. finds the member (types a few letters of their name, or they say
   their member number, which nobody remembers, so: name);
2. finds the tool (types T087, or scans the sticker, one day);
3. sees any warning: member hasn't paid, member already has 3 things
   out, member has something overdue, tool is "needs a look", tool
   has a safety note to read out;
4. taps "Lend". Due date is set automatically from the tool's loan
   length, landing on the next open day after that. (If it lands on
   a Wednesday that's fine, they can bring it back Wednesday.)

Warnings are warnings, not blocks. The volunteer decides. Except: a
tool marked broken or retired cannot be lent. That's a block.

Limit: three things at once per member. Traders sometimes need more.
Volunteer can override with a reason.

It has to be fast. With six people in the queue on a Saturday,
anything over 30 seconds a loan and people get grumpy.

### Returning

Member brings it back. Volunteer finds the loan (by tool number is
fastest; by member if the number has rubbed off), taps "Back". Then
one question: "Is it OK?" Yes, or "Needs a look" with a note. If
needs a look, it goes to Bryn's list and can't be lent till he
clears it.

If it comes back late, nothing happens automatically. We do not fine
people. Some libraries do. We decided not to (see committee notes).
But we want to see who is late often.

### Renewing

Members ask "can I keep it another week". Yes, if nobody has put
their name down for it. Today they text me. In future they should be
able to tap "keep it longer" themselves, once, and the volunteer can
do it for them too.

### Things that go wrong

- Someone takes a tool without it being written down. It happens.
  The volunteer needs a way to say "this is out, I don't know who
  has it", so it shows as out.
- A tool comes back that the system thinks is in. Just take it back,
  don't argue.
- Lost tools. After 8 weeks overdue and three reminders, I phone
  them. If it's gone, it's gone: mark it lost. We don't charge.
- The phone has no signal. The shed is half underground and the
  signal is one bar on a good day. This is a real problem. Either it
  works with no signal and catches up later, or there's a paper
  backup that someone types in after. I don't know which is
  realistic.

UPDATE: Sunil says we could get a cheap wifi thing for the shed.
The club might let us use theirs. Ask. But I still want it to cope
when the signal drops in the middle of a loan.

## 8. Reminders

Today I text people myself. It is the worst part of the job.

What I want:

- the day before it's due: a friendly reminder, "Your hedge trimmer
  is due back tomorrow (Saturday) at the tool shed, 10 till 1.
  Reply KEEP to keep it another week" (if renewals are allowed);
- the day after it's due: "Your hedge trimmer was due back
  yesterday. No problem, bring it back Wednesday 6 till 8 or
  Saturday 10 till 1";
- a week late: same but a bit firmer;
- after that, it comes to me and I phone.

By text if they have a mobile, else email, else it comes to me to
phone. Nothing in the group chat any more.

Texts cost money. Email is free. How much do texts cost? TODO
find out. If texts are too dear, email first and text only the late
ones.

Tone matters. People are doing us a favour by being members.
Nothing that sounds like a debt collector. No red. No capitals.

Also: the membership renewal reminder, once a year, as above. And
maybe "the thing you put your name down for is back" (see next
section).

People must be able to say "stop texting me" and it stops.

## 9. Reservations and the waiting list

Two different things, I keep mixing them up:

**Waiting list.** A tool is out. A member says "I want it next".
When it comes back, the first person on the list gets a message and
the tool is held for them until the next open day closes. If they
don't come, it goes to the next person. Simple. I want this.

**Booking ahead.** A member says "I need the gazebo on 14 June". The
tool is kept in for that date. This is harder because what if
someone has it out on the 13th and is late? Bryn thinks booking
ahead causes more trouble than it solves. The committee wants it for
the gazebos and the tea urn, because of village events.

UPDATE: Compromise from the October meeting: booking ahead only for
"Kitchen and events" things, everything else waiting list only.
I think. Check the minutes.

## 10. The volunteer rota

The spreadsheet tab works fine but people forget their shift.

Wanted:

- a list of upcoming open days and who is on each (two people per
  session, ideally one experienced);
- volunteers can swap or drop a shift themselves, and if a session
  has only one person, I get told a few days ahead;
- a reminder to the volunteer the day before;
- a way to cancel an open day (snow, Christmas) that tells members
  who have things due that day, and moves due dates to the next
  open day.

The last one matters more than it sounds. Due dates should never
land on a cancelled day.

Nice to have: count of hours each volunteer has done, for thanking
them at the AGM. Not a leaderboard.

## 11. Money (later!)

Joy is very clear: no card payments through the system. Not this
year. Too much risk, too many fees, and we would need to sort the
bank. People pay cash or bank transfer at the shed, and Joy keeps
her own books.

So what the system needs to know about money is small:

- has this member paid for this year, how much, how (cash or
  transfer), and when;
- deposits taken on expensive tools, if we start doing that, and
  whether they were given back;
- donations? No, Joy does those.

The committee keeps talking about deposits for the floor sander and
the carpet cleaner (£20, cash, back when it comes back clean). Not
decided. If it's easy to add later, leave it out for now.

DON'T build anything that takes card details. Ever, unless Joy says
so in writing.

## 12. Repairs and safety checks

Bryn's list. What he wants:

- every tool marked "needs a look" with the note from whoever took
  it back, newest first;
- he can mark it fixed (back to good or OK), still broken, or
  retired, with a note;
- power tools need an electrical safety check every year (we do it
  ourselves, Bryn has the tester and the certificate). He wants a
  list of what is due in the next month, and for an overdue check to
  stop the tool being lent, same as broken.

Also a log of what was done to each tool, so when the steamer breaks
for the fourth time we can see it's the fourth time and stop fixing
it.

Bryn does not want to type a lot. He's in the shed with oily hands.
Big buttons.

## 13. Reports for the committee

Once a quarter, a page or a printout with:

- members: total, new this quarter, lapsed;
- loans this quarter, and the same quarter last year;
- top 10 most borrowed tools;
- tools never borrowed in a year (candidates to sell or give away);
- how many loans came back late, and how late on average;
- tools broken, fixed, retired;
- volunteer sessions run, and cancelled.

Joy wants money in this too (subs received this quarter). That's
easy if the system knows who paid what.

No names of members in the report. The committee doesn't need to
know who is late.

A download for the spreadsheet would be good too, so Joy can do her
own thing with it.

## 14. Moving the old spreadsheet in

All of it has to come in. The tools, the members, and the loans
history. The history matters for the reports (last year's numbers)
and for "how often does this break".

Problems I know about:

- tool numbers in loans that are names instead ("steamer" rather
  than T087);
- members in loans with a first name only (there are three Daves);
- categories spelled six ways;
- some dates written as "Sat 14th" with no month;
- 2019 is very patchy.

What I'd like: it brings in what it can, and makes me a list of the
rows it couldn't match, and I sort them out by hand. Don't guess.
A wrong Dave is worse than no Dave.

After the move, the spreadsheet is frozen. We don't keep both going.
That was a disaster with the old mailing list.

## 15. How it should look and feel

- Big text, big buttons. A lot of our people have reading glasses
  somewhere else.
- It works on the shed's old Android phone and on people's own
  phones. A tablet maybe one day.
- Nothing to install from an app store. Half our members won't, and
  the shed phone is too full.
- Plain English. "Borrow", "Bring back", "Keep it longer". Not
  "checkout", "check-in", "extend loan period".
- Green for in, grey for out. No red anywhere except for broken.
- No adverts, obviously, and no "rate your experience".
- Volunteers should be able to do the main things after five minutes
  of being shown. If it needs a manual, it's wrong.

My nephew made me a mock-up of the lending screen on paper: a big
search box at the top that finds both members and tools, and under
it whatever you've picked so far, member on the left and tool on the
right, then a big Lend button. I like that a lot.

## 16. Privacy and the rules

We hold people's names, addresses and phone numbers. That has to be
looked after properly.

- Only volunteers and I can see members' details. Members see only
  their own.
- Volunteers see a member's phone number only when they need it
  (late things). Addresses only me and the person doing joining.
- When someone leaves and asks, their details go, but their old
  loans stay, without their name, so the numbers still add up.
- Nothing is shared with anyone. Not other libraries, not the
  council, not the grant people (they get the report numbers only).
- Volunteers who stop volunteering lose access.
- Somewhere we write down what we keep and why. The committee says
  we need a privacy notice. TODO: Maria said she'd draft it.

Where is the data kept? In the UK or at least Europe, please. The
grant terms say so, I think. Check.

## 17. Things it must never do

- Take card payments (see money).
- Show one member's details or loans to another member.
- Post anything in the group chat automatically.
- Text people at night. Nothing before 9 or after 8.
- Fine people.
- Lose the loan history.
- Lock us out if the person who set it up moves away. I mean me,
  or my nephew. Someone else on the committee must be able to get
  in.
- Cost more than we can pay (see budget).

## 18. Budget and where it runs

We have about £150 a year we could spend on this, maybe £200 if the
committee agrees. Less is better. One-off costs are easier than
monthly ones because of how the grant works.

My nephew (he does web stuff for a living, but he's in Leeds and has
a baby) says: "do it in Django, put it on a little server, I'll set
it up". I'd rather not depend on him. He also said a website, not an
app, because of the app store thing.

Sunil says: "just use a Google form and a sheet, it's free". But
that's basically what we have and it's what's failing.

Maria saw a library in Bristol that uses some ready-made lending
software that costs £30 a month. Too dear, and I couldn't see how to
make it do our rota.

Somebody in the chat said we should have a WhatsApp bot so people
can just ask "have you got a tile cutter" in the chat and it
answers. Honestly, that might be the thing members would actually
use. I don't know.

I don't mind what it's built with as long as: it's cheap, it keeps
going without me, and somebody else could take it over.

## 19. Open questions I can't answer

- Does it have to work with no signal in the shed, or is a paper
  backup acceptable? (Biggest one.)
- Texts or email or both, and what do texts cost?
- Booking ahead: really only events things?
- Deposits: yes or no?
- Who besides me can get in to everything? (Joy? Bryn?)
- Stickers with codes: worth it for 300 tools?
- Do members need to log in at all, or just see what's in? Logging
  in is a big hurdle for some of them. But then how do they see
  their own loans or put their name down? A link in a text?
- Can the old phone actually run it?

## 20. My to-do list

- [x] Ask committee for budget (they said ~£150, see above)
- [x] Count the tools (312 on 3 Nov, including 14 broken)
- [ ] Find out what texts cost
- [ ] Ask the bowls club about their wifi
- [ ] Get the grant terms out of the folder and check the data
      location thing
- [ ] Maria: privacy notice
- [ ] Sort the categories in the spreadsheet (I keep putting it off)
- [ ] Ask Bryn which tools need safety checks and when they were
      last done
- [ ] Decide deposits (committee, January)
- [ ] Photos: who? Not Bryn.
- [ ] Ask the other tool library what they use
- [ ] Back up the spreadsheet somewhere that isn't my laptop
- [ ] Thank you card for the van man who brought the clamps back

## 21. Someday, maybe

None of this is for now. Writing it down so I stop thinking about
it.

- Stickers with QR codes on every tool, scan to lend.
- A kiosk: an old tablet on the wall of the shed where members
  check things out themselves on quiet days. (Bryn: "over my dead
  body".)
- Sharing our list with the tool library in the next town so members
  can borrow from either.
- Photos and how-to videos for the tricky tools.
- A newsletter with "tool of the month" made from the loan numbers.
- A map of where our members are, for the grant report. (Would need
  care, privacy.)
- Letting members suggest tools we should buy, and vote.
- Repair cafe evenings, booked through the same thing.
- Welsh. My mum's side would like it. Nobody has asked.

## 22. Notes from the committee, October

Present: me, Bryn, Joy, Maria, Sunil. Apologies: none.

- Agreed to look into a proper system. Budget about £150 a year.
- Fines: no. Agreed unanimously. We want people to come back, not
  feel bad. Lost tools are a cost of doing this.
- Deposits: discussed, not decided. Back in January.
- Booking ahead: only for events things (gazebos, urn, trestle
  tables). Everything else waiting list. (Joy disagreed, she thinks
  the floor sander should be bookable too. Left it.)
- Data: Maria to draft a privacy notice. Must say we don't share.
- Card payments: no, not this year. Joy firm on this.
- Volunteers: we need more Wednesday people.
- The person setting the system up must leave the passwords with
  the secretary in a sealed envelope. (Is that how it works now? I
  have no idea.)

UPDATE in November: Joy now says the floor sander can stay on the
waiting list. So booking ahead is events only. Good.

## 23. Notes

Random things I have scribbled and not put anywhere else.

- The urn needs descaling after every event. Put that as a safety
  note? It's more of a "please" note.
- Old Mrs P borrows the same pair of loppers every month. Could we
  just let her keep them? (Joke. Mostly.)
- Most loans are Saturday. Wednesday is quiet, mostly returns.
- Spring and autumn are busy (gardens, decorating). January is dead.
- People bring back things clean if you ask nicely at the time.
- A member offered to donate a welder. We said no (insurance).
  Somewhere we should list what we won't take.
- The shed phone's number is the one on our posters, so texts
  should come from that number if possible, or at least say "Tool
  Shed" so people know who it is.
- Some people call it "the tool library", some "the shed", some
  "Elm Road tools". Pick one for the system. I like "the tool shed".
- Bryn wants a way to say a tool is "in, but not on the shelf" (it's
  being cleaned, it's in his car). Like a status between in and out.

## 23. Notes

Part two, from my phone. I wrote these on the bus and pasted them
in. Sorry.

- what if a member dies and has things out. it's happened. we went
  round with a card. the system shouldn't send them reminders
- need a way to pause reminders for someone in hospital etc
- volunteers want to see "who's coming back today" at the start of
  a session so they can make space
- the steamer hose is the thing that always breaks, buy spares
- someone asked can they borrow for a friend. rule says no, but we
  do it. system shouldn't stop it, just note whose name
- check if the old Android phone can do the camera thing for
  stickers
- the person who does the joining on Saturdays (usually Maria)
  needs to see the address, so it's not just me
- AGM in March, it would be amazing to show something by then even
  if it's only the lending bit
- text messages: some people reply to them. where do the replies go?
- don't let the system send anything when we're closed for christmas
  (22 dec to 3 jan usually)

## 24. A Saturday morning, start to finish

Writing this down because whoever builds it should see what a
session is actually like. This is last Saturday, more or less.

9.45. I get there, unlock, put the kettle on. Phil (volunteer) is
already waiting outside. We open the big doors and put the A-board
out.

9.50. I look in the notebook for what's due back today. It's on
three different pages because the notebook goes by date out, not
date due. I count seven things due back. I write them on a sticky
note so Phil knows to make space on the shelves.

10.00. Open. Three people already. First is a returner with the
pressure washer. Phil checks it over (it's fine, a bit muddy), finds
the line in the notebook, writes "back" and the date. I take the
washer to the back.

10.05. Second person wants a tile cutter. Phil asks me if it's in. I
don't know. We look. It's not on the shelf. The notebook says Dave
has it. Which Dave? We think the Dave on Linden Close. It was due
two weeks ago. I make a note to text him. The member goes off
disappointed, says she'll try Wednesday.

10.10. Third person is new. Wants to join. She filled in the paper
form at home (good). Shows a council tax letter. Pays £15 cash. I
put the cash in the tin and write her name on the "paid" list for
Joy. Phil gives her the rules sheet to sign. She borrows a
wallpaper steamer straight away. Phil reads out the safety bit
about the hose. He writes the loan in the notebook. Due back next
Saturday.

10.15 to 11.30. Steady. About fifteen loans and nine returns. Two
people ask for things we don't have (a cement mixer, a log
splitter). I write them on the "wanted" list on the wall, which
nobody looks at.

10.40. The hedge trimmer comes back with the blade bent again. Phil
writes it on the broken page. I put a "BROKEN" label on it with
masking tape so nobody lends it.

11.00. Someone wants to keep the carpet cleaner another week. I
check the notebook to see if anyone asked for it. I can't tell. The
chat might have someone. I say yes. (Turns out Maria had promised it
to someone on Wednesday. Sorted it out by text later.)

11.45. A member comes back with a ladder he borrowed in August. He
apologises a lot. We say it's fine. It is fine.

12.30. Quiet. I photograph the notebook pages with my phone so I can
type them up at home.

1.00. Close. Lock up. Phil takes the bins out.

Sunday evening. I spend an hour and a half typing the notebook into
the spreadsheet and texting four people with late things. One of
the photos is blurry and I have to guess a tool number.

What would have helped most on that morning: knowing what's due back
at 9.50 in one list; knowing at 10.05 that the tile cutter was out,
with which Dave, and since when; and not doing Sunday evening at
all.

## 25. The rules members sign

This is the sheet as it is now. We might change it once there's a
system. The system should show members the rules when they join
online and they should tick to say they've read them, and then sign
the paper one at the shed anyway because Joy says we need a
signature.

1. You must live in the area and be 18 or over.
2. Membership is for one year from the day you join.
3. You can borrow up to three things at a time.
4. Most things are lent for one week. Some big things are lent for
   a weekend only. The volunteer will tell you.
5. Bring things back clean and in the condition you got them. If
   something breaks while you have it, tell us. You won't be charged
   for normal wear and tear.
6. Read and follow the safety notes. Use the safety gear we lend
   with the tool.
7. Do not lend our tools to anyone else.
8. If you are going to be late, let us know. We will remind you.
9. You use the tools at your own risk. The tool shed is not
   responsible for injury or damage caused by using them.
10. We keep your name, address and phone number to run the library.
    We do not share them. You can ask us to delete them when you
    leave.

Rule 7 everybody breaks (see notes). Rule 10 is Maria's short
version until the privacy notice is done.

## 26. What the other tool library does

I went to see the one in the next town in September. Notes from
that visit, from my notebook:

- They have about 500 tools and 400 members, bigger than us.
- They use ready-made lending software. Monthly fee. Their
  coordinator likes the catalogue part but says the reminders are
  "robotic" and people complain.
- Members reserve online and collect. They don't let people browse
  the shelves at all, it's all behind a counter. We won't do that,
  half the fun is browsing.
- They take a £10 deposit on everything. Their late returns are
  much lower than ours. Hmm. (But I think that's also because they
  have a paid part-time coordinator who phones people.)
- They have stickers with barcodes and a cheap scanner gun plugged
  into a laptop. Works well, she says, but the stickers peel off
  garden tools.
- Their biggest headache: the software can't do volunteers, so
  their rota is still a spreadsheet. Same as us.
- Their second biggest: when the internet goes down they can't lend
  anything at all, and they have to send people away. That is
  exactly what I'm scared of with our shed.
- They'd be up for sharing catalogues one day. They said "if your
  system can export a list, ours can probably import it".

What I took away: don't copy the deposit thing without talking to
the committee; have something that works when the internet doesn't;
make the reminders sound like a person.

## 27. Things we won't take, and things we won't lend

Members keep offering us stuff. Mostly it's lovely. Sometimes it
isn't. The system should let us record donations, and also we need a
written list of what we say no to, so volunteers don't have to make
it up on the spot.

We don't take:

- anything petrol (chainsaws, petrol mowers, strimmers): insurance
  won't cover them;
- welders, angle grinders over 115mm, anything with a bare blade we
  can't guard;
- anything that needs a licence or a ticket to use;
- broken things "you could fix" unless Bryn says yes first;
- kitchen appliances apart from the events stuff (no bread makers,
  we have been offered nine).

We have but don't lend (shed-only, used at repair evenings):

- the bench saw;
- the pillar drill;
- the PAT tester (Bryn's).

When something is donated we'd like to note who gave it, when, and
whether they want to be thanked publicly or not. Some people want
their name on the tool. Some definitely don't. The system shouldn't
assume.
