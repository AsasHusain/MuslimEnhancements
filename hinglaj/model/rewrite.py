import re; b=open('hg/tmp/body_v1.md').read()
def r(a,c):
    global b; assert b.count(a)==1,(b.count(a),a[:80]); b=b.replace(a,c)
def cut(a,z,c):
    global b; i=b.index(a); j=b.index(z,i+1); b=b[:i]+c+b[j:]
cut('::: abstract','## 1. The Mother','''::: abstract
**The plan.** Put Hinglaj Mata in the hands of a board whose 15 members are all Pakistani Hindus, with its seats fixed by law. Restore the cave, the old rites and the older stops of the pilgrimage. Keep 35,640 acres of hill and river around it as one guarded reserve. Nobody is moved and no village is bought.

**Entry.** Every pilgrim books a day. Pakistani Hindus pay nothing for entry, bus, hall bed or food, and half of every day is theirs. Hindus from abroad come on a seven-day journey, with places shared among countries and drawn by open ballot, as Hajj places are. The price starts at $99. Rich and poor see the Mother in the same line and in the same plain dress.

**The crowd.** About 300,000 people came in April 2026. By our estimate one line through the cave can serve fewer than a third of them in three days. The plan spreads the yatra over nine days and moves sleeping, cooking and washing to a camp 7 km away by road.

**The danger.** The temple stands in the path of a stream that drains 12.9 square km of bare rock. By our estimate the water arrives about an hour after a storm breaks. Five buildings on its edge come down.

**The keepers.** A permanent staff of 420, with a lowest wage of Rs 75,000 a month, a house or room, a school place, health cover and a pension.

**The money.** The plan costs Rs 36.7 billion over 20 years ($133 million). With 60,000 overseas pilgrims a year it earns Rs 2.7 billion a year and pays its own way with Rs 880 million to spare. About 27,000 would cover the running cost. Today's borders would bring about 6,000, and at that number it runs Rs 500 million short each year.

**The condition.** India must let its citizens come, and the coast road must be safe. Britain now advises against all travel to Balochistan. Nothing in this plan can replace those two things.
:::

''')
r('| We found no law that says who keeps the shrine | A board with a Hindu majority, its seats fixed by an act of the Balochistan Assembly |','| We found no law that says who keeps the shrine | A board of 15 Pakistani Hindus, its seats fixed by an act of the Balochistan Assembly |')
r('| Poorer castes have little say | Seats for Meghwar, Bhil and Kolhi. No caste bar on any door, tap, kitchen or job |','| Poorer castes have little say | Five of the 15 seats. No caste bar on any door, tap, kitchen or job |\n| Hindus abroad have almost no way to come | A seven-day journey from $99, by country share and open ballot |\n| Old rites are fading | Twelve of them brought back, with the people who still know them |\n| Jeans, football shirts and selfies at the cave | One temple dress for all, lent free at the gate |')
r('| Villages see traffic and no income | Seats, wages, a clinic, guest camps and grazing payments |','| Villages see traffic and no income | Their own council, wages, a clinic, lodges and grazing payments |')
cut('It has 15 members.','### The quarrel over sacrifice','''It has 15 members. Every one is a Pakistani Hindu:

- five from the scheduled castes: two Meghwar, one Bhil, one Kolhi, and one from the smaller communities in turn
- two who live in Lasbela and Hub districts
- one from the Hinglaj Sheva Mandali, which has [managed the temple since 1986](https://en.wikipedia.org/wiki/Hinglaj_Mata_Temple)
- one from the Hinglaj Mata Welfare Mandli, which ran the free kitchen of 2026
- one from the Charan tradition, whose families have sung to her for centuries
- one from the Nath yogis, for whom [the journey here completes a yogi's training](https://archive.org/details/in.ernet.dli.2015.56747)
- one priest, chosen by the priests of the shrine
- one from the temples of Karachi, where the yatra begins
- one from the Hindus of Punjab and Khyber Pakhtunkhwa
- one walker, chosen each year by those who came on foot

At least seven are women and at least two are under 30. No member serves more than two terms of four years. The board decides everything inside the shrine and the camp: worship, images, priests, dress, calendar, building, money and the number let in.

**Advisers sit beside it without a vote.** They come from the forest department, the culture department, the police, a university and an outside audit firm. Hindus living abroad have an advisory council of their own. They may give and advise. They do not rule, because the shrine belongs to Pakistan's Hindus.

**The valley has its own council.** The Baloch families of Aghor, Bahan and the smaller settlements choose nine members. Nothing that touches their grazing, wells, wages or homes goes ahead without that council's consent. This gives them more power over their land than one or two seats on a temple board would.

The old committees keep their names, their work and their kitchens. They gain a public budget and lose the power to shut others out.

### The sevaks

The shrine needs full-time keepers. The plan gives it 420, with about 250 more hired for the winter season and about 4,000 helpers in the yatra.

**Table 2.** The permanent staff when 60,000 overseas pilgrims come each year.

| Work | People |
|:-------------------------------------------|---:|
| Priests and temple sevaks | 60 |
| Gates, paths and crowd | 70 |
| Cleaning, water and sewage | 90 |
| Wardens of the reserve | 80 |
| Doctors, nurses and rescue | 30 |
| Kitchen | 30 |
| Temple dress store and laundry | 20 |
| Booking, languages, accounts | 25 |
| School and archive | 15 |
| **All** | **420** |

**Pay.** The lowest wage is Rs 75,000 a month. The federal minimum for 2026 to 2027 is [Rs 40,700](https://en.dailypakistan.com.pk/12-Jun-2026/pakistan-raises-minimum-wage-to-rs40700-in-budget-2026-27). A cleaner starts on the same pay as a guard. The highest salary is never more than four times the lowest. Wages rise with prices each year.

**Living.** Sevak Nagar stands at the edge of the camp: 120 family homes of 70 square metres and 180 single rooms, each with its own bath and a fan run from the sun. Staff get a school place for each child, health cover for the family, a pension, 30 days' paid leave and one full day off a week. Nobody works more than 48 hours. Night work is shared in turn.

**Training.** Every sevak trains for three months before facing a pilgrim: the meaning of the place, first aid, crowd safety, flood drill, courtesy to women, children and disabled people, and one foreign language or sign language. They wear a deep red sash over plain cotton so that anyone in trouble can find them.

**Who is hired.** At least half the permanent jobs go to Hindus of Lasbela, Hub and the Thar districts. At least a third go to Baloch families of the valley, who already guard the shrine and the park. A Baloch guard at the gate of the Mother is an old custom here and stays one.

''')
r("Three things are asked of the province:","Four things are asked of the province:"); r('and ordered funds and land for it.','and ordered funds and land for it.\n4. Power for the board to set entry numbers, dress and conduct inside the shrine, the gorge and the camp.')
cut('## 5. Seeing the Mother','### What to wear',"""## 5. Managed entry

Hajj works because everyone books, places are shared among nations by a known rule, and a ballot decides when too many apply. Hinglaj takes those three ideas.

### Pakistani Hindus

**Entry is free for life.** So are the bus from the camp, a bed in the hall and food. Each person gets a Hinglaj card, made with the national identity card at any temple, by phone or by text. With it they choose a day. Priests and volunteers help anyone who cannot read.

**Half of every day is theirs.** In the overseas season the gorge takes 6,000 people a day, and 3,000 of those places are for Pakistanis. An empty place is never sold. The Thar walkers choose their days first.

**They still need a day.** Free entry with no booking is what makes 300,000 people arrive at once. One in five places is kept for those who come without one.

### Hindus from abroad

**How many.** The Hajj rule gives a country [one place for every 1,000 Muslims](https://www.durham.ac.uk/media/durham-university/departments-/school-of-government-amp-int-affairs/Allocating_Gods_Guests_JP_updated_27_April_2021.pdf). Pew counted [1.2 billion Hindus in 2020, all but 65 million of them in India](https://www.pewresearch.org/religion/2025/06/09/hindu-population-change/). The same rule here would fill the valley many times over, and nearly all with Indians. So the board fixes the total first, by what the valley can bear. Then:

- India has six places in ten.
- All other countries share four in ten by their Hindu numbers: Nepal, Bangladesh, Indonesia, Sri Lanka, Mauritius, the Gulf, Britain, the United States, Canada and the rest. Any country that applies gets at least 200.
- Places a country does not fill by 1 August go to the others.

**The ballot.** It is held once a year in Karachi, by computer, in public, and shown live. India fills its [1,000 places for Kailash](https://newsonair.gov.in/eam-dr-s-jaishankar-conducts-draw-for-selection-of-yatris-for-kailash-manasarovar-yatra-2026/) this way. Families and friends apply as one group and travel together. First-time pilgrims come before those who have been. Anyone who loses twice is sure of a place the third time. No agent, party or donor holds places of their own. An agent may fill in the form for a fixed fee of $10.

**The price.** One price for every country, fixed for five years, with nothing extra to pay at the shrine.

**Table 3.** Three ways to make the seven-day journey.

| | Sangat | Kutumb | Atithi |
|:----------------|:------------------|:------------------|:------------------|
| Price | $99 | $320 | $790 |
| In Karachi, three nights | Hall bed at a temple or hostel | Family room | Hotel |
| At Hinglaj, three nights | Season hall, hot water, bunks | Own room in a court of 30 | Lodge owned by a village family |
| Share of places | At least 6 in 10 | 3 in 10 | 1 in 10 |
| The same for all | Darshan, dress, food, coach convoy, guide, health cover, guards | The same | The same |

![**Figure 4.** Where each price goes. The hall price covers its cost and leaves $6 over. Costs are our estimates.](fig/price.png)

The hall place costs about $14 a day. The families who take rooms pay for the shrine, and the poor are not asked to. One pilgrim in 50 is drawn from the hall list to travel free.

**What the price leaves out.** The visa and the fare to Karachi. South Asian visas start at [about $20](https://blog.wego.com/pakistan-evisa/), and Americans and Britons pay about $60. A return flight between Karachi and Kathmandu starts near [Rs 130,000](https://flights.airarabia.com/en-pk/flights-from-karachi-to-kathmandu), about $470, with a change of plane. For a poor Nepali the flight costs almost five times the pilgrimage. The board should charter direct flights from Kathmandu and ask both governments to run the Thar Express again. It linked Jodhpur to Karachi until [August 2019](https://en.wikipedia.org/wiki/Thar_Express), and a train is what makes a pilgrimage cheap.

**The seven days.**

1. Arrive in Karachi. Evening prayer at the Swaminarayan temple, [where the yatra starts](https://en.wikipedia.org/wiki/Shri_Swaminarayan_Mandir,_Karachi).
2. The temples of Karachi. Vows, staff and temple dress. A talk on how to behave in the hills.
3. Daylight convoy to Chandragup. Bread, coconut and prayer. Night at Yatri Nagar.
4. Bath, walk up the gorge, first darshan from the forecourt. Evening aarti.
5. The cave, the five shrines, Gorakhnath's fire. An evening of Charan song.
6. A free morning for prayer, the river or the craft court. Convoy to Karachi.
7. Home.

A visitor who travels alone may also come, on a booked day, for $30. That pays for the token, food and dress.

**When.** The overseas season runs from 1 October to 31 March. [Captain Hart](https://archive.org/details/biostor-280399) found pilgrims on the road in January. In the nine days of the April yatra overseas pilgrims have at most 3,000 places a day, and only after Pakistani booking closes. One day in each week has no groups at all.

### What stands in the way

**India.** Pakistan gave [9,318 pilgrim visas to Indians in 2025](https://mofa.gov.pk/press-releases/transcript-of-the-press-briefing-by-the-spokesperson-on-friday-06th-november-2026). Only 248 went to Hindus. India has kept Kartarpur shut since May 2025. In 2014 India's parliament was told that Hinglaj [is not on the agreed list of shrines](https://eparlib.nic.in/bitstream/123456789/660560/1/1518.pdf), that India asked for it in 2005, and that Pakistan had not answered. We found no later change. Pakistan can add it on its own side at once. That costs nothing and should be the first act of this plan.

**Safety.** Britain [advises against all travel to Balochistan](https://gov.uk/foreign-travel-advice/pakistan/regional-risks). Such advice usually cancels ordinary travel insurance. The first groups will be small and will come from Nepal, the Gulf and families with roots in Sindh. Numbers rise only after safe seasons. Foreigners may also need a permit from the province, and the board obtains it for the whole group.

### Seeing the Mother without the crush

![**Figure 5.** People waiting, hour by hour, in a year when 300,000 come. Speeds through the cave are our assumptions and must be timed at the next yatra.](fig/crowd.png)

Suppose all come in three days and every one of them files past the stone at 1,200 an hour. Only 29 per cent are served in those three days, and the line takes ten days to clear. People push and climb, or go home without seeing her.

**Nine days in place of four.** Each day has 33,333 places for Pakistanis. Communities choose their days together each winter. The longest line is then about 3,900 people, and the wait a little over an hour, in shade.

**Two ways to see her.** Those with a cave token walk or crawl through. The rest sit on five broad steps in the forecourt with the cave open before them, as in a theatre. Each pilgrim gets one cave visit. Elders, pregnant women and disabled people go first and do not queue. There is no paid line for anyone.

**The token** is a cloth wristband with a number, so lost children can be matched to their families.

**In summer** the gorge takes 3,000 people a day.

## 6. Temple dress and conduct

**Everyone past the gate wears the same dress.** The board sets it and lends it free. Street clothes stay in a numbered bag at the camp. In the same cotton a shopkeeper from Mithi and a banker from Toronto look alike, as pilgrims in Mecca do.

- **Men** wear a white cotton dhoti or loose trousers, a long tunic, and a cloth over the shoulder with a red border.
- **Women** wear a sari, or a long tunic and loose trousers, in white or Mata's red, with an odhni over the head.
- **Children** wear the same in small sizes.
- **Visitors of other faiths** wear a plain undyed tunic and wrap. It shows respect and tells sevaks who is here to worship.
- **Yogis, Charans and brides** wear the dress of their own tradition.

Pakistani pilgrims may come in their own clean traditional clothes if they match the rule. Jeans, shorts, tight or sheer clothes, sportswear, slogans, sunglasses on the head and leather are not worn past the gate. Many temples in India have [such a rule](https://www.keralatourism.org/faq/is-there-any-dress-code-for-guruvayur-temple). Few of them hand out the clothes, and a rule without clothes turns away the poor.

**The cloth is Thar's.** Handloom weavers make about 50,000 sets for lending and replace a third each year. Overseas pilgrims keep theirs, which is another 60,000 sets a year. That is steady work worth about Rs 140 million a year for weaving families. A solar laundry at the camp washes each set after use, with soap that the reed beds can clean.

""")
cut('### What to wear','### What the valley will not take','''### How to behave

These rules come from temple custom, and the board may change them.

- Bathe before you walk up. Many come in wet clothes, as their elders did, and that is welcome.
- Cover your head in the cave and the forecourt.
- Leave shoes at the shoe house. Cotton socks are given for the hot stone.
- Carry no tobacco, alcohol, drugs or meat past the gate.
- Take no photograph inside the cave. Ask before you photograph anyone at prayer.
- No drone, no loudspeaker except the bell and the evening bhajan, no advertising, no filming for hire.
- The cave is for those who come to worship. Visitors of every faith are welcome in the valley and the forecourt.

A sevak corrects people quietly and hands them what they lack. Nobody is turned away for being poor, for caste or for clothes. Staff do not ask women about menstruation. That is each woman's own matter.

''')
r('paid back on the way out.\n- **Coconuts.** Every','paid back on the way out.\n- **Coconuts.** Every')
i=b.index('## 6. Yatri Nagar'); b=b[:i]+"""## 7. Rites and festivals brought back

Much can come back, because travellers wrote it down and some families still do it. Figure 6 follows the road as Hart walked it in 1840. The scholar George Briggs recorded the rites of the Nath yogis [in 1938](https://archive.org/details/in.ernet.dli.2015.56747).

**Table 4.** Old rites, what is known of them, and how they return.

| Rite | What the sources say | How it returns |
|:----------------|:----------------------------|:----------------------------|
| The guide | Bands of 40 to 50 left Karachi under an agua, who carried their pass (Briggs) | Every group has a trained agua. Forty people to a guide |
| The staff | Each carried an oleander stick, some tipped with silver | Cut from the nursery. Given at Karachi, planted or returned at the end |
| White beads of Thatta | The thumra, small fossil shells strung in 500 or 1,000. Bought at Thatta, offered to the Mother, then worn | Strung again by a women's workshop at Thatta. Only loose stones are gathered |
| Dharma brother or sister | Each pilgrim chose one. The bond was sealed at Khari Nadi | Strangers from two countries or castes are paired, tie a thread and look after each other |
| Feeding the desert | Hart saw pilgrims, even beggars, share bread with every family that came | Each group cooks one meal for the villages it passes |
| Chandragup | Coconuts were thrown in the mud in 1840. Pilgrims [name their sins aloud](https://www.matahinglaj.in/hinglaj-yatra-the-annual-piligrimage) and a leader reads the bubbles | Night vigil, bread baked on the ground, confession to the Mother or in silence. 300 at a time |
| The fifteen stops | Offerings were made at fifteen places | All fifteen found, marked with a low stone and a story |
| The bath | Before the walk to the cave | In the clean tank at Sangam |
| Gorakhnath's dhuni | A fire of the Nath yogis beside the shrine | Kept by yogis in the fire house, the one hearth of the valley |
| The round of the peaks | A path of five or six miles over the summits | Groups of 12 with a guide, winter only, where no ibex are breeding |
| Passing under the Mother | Pilgrims crept through on all fours | The crawl passage, made safe |
| Thanks on the way home | Yogis stopped at Ashapuri in Thatta and at Koteshwar in Kutch | A halt at Thatta. A joint prayer with Koteshwar when the border opens |

Three old customs stay in the books. Yogis were branded on the arm with a hot iron. Swimmers dived through a flooded passage. The crawl was called a test of a woman's chastity. None of these returns.

![**Figure 6.** The road of the pilgrims from Karachi, drawn from Hart's diary of January and February 1840. Hollow marks are placed by his distances and need checking on the ground.](fig/road.jpg)

### The day at the shrine

A bell before sunrise wakes the valley. The Mother is bathed and dressed, and the first aarti follows. Darshan runs until noon, when the cave rests for an hour. The fire is fed in the afternoon. At dusk every lamp in the forecourt is lit from hers, and the Charans sing. By nine the gorge is dark and belongs to the leopards.

### The year

![**Figure 7.** The sacred year. Dates follow the moon and move from year to year.](fig/year.png)

- **Ashwin Navratri, September or October.** Nine nights of garba and dandiya at the camp, as [Karachi's Hindus already keep it](https://arabnews.pk/node/2174106). Thar's young people bring their Ram Leela. In 2027 it begins on 30 September. It opens the overseas season.
- **Sharad Purnima.** Poets and Charan singers by the river under the full moon.
- **Diwali.** One clay lamp for each pilgrim. No fireworks, because of the animals.
- **Magh Navratri, January or February.** The quiet one. Nath yogis sit by the fire. No drums.
- **Maha Shivratri, February or March.** An all-night vigil at Chandragup, where the mud volcano is honoured as Shiva.
- **Holi and Cheti Chand, March or April.** Colours from flowers only, at the camp. The Sindhi new year and Jhulelal's songs.
- **The Mother's birthday.** Kept in North India [just before Chaitra Navratri](https://www.hindu-blog.com/2011/03/hingalaj-puja-2011-date-goddess-hinglaj.html). Girls of the Pathshala lead the prayer.
- **The April yatra.** Nine days, each with a theme: the walkers arrive, the children's day, the mothers' day, the singers, the makers, the elders, the Nath yogis, the dharma pairs, and the great havan. Malakhra wrestling and camel dances fill the evenings at the camp.
- **Nani's day.** The Zikri and Baloch neighbours who call her Nani hold their own day in the forecourt, in their own way.
- **The rains, July and August.** Each village and temple plants trees.

**Family rites.** First haircuts, naming, the sacred thread, weddings and prayers for the dead are held in the Sabha hall. Fees are printed on the wall, from Rs 1,000. Any Pakistani family that asks has them free. Once a year 51 couples without means are married together, with a bed, a stove and a sewing machine each.

**Who decides.** A council of priests, Charans, Nath yogis and elders checks each rite before it returns. What nobody remembers is described in the museum room and not invented.

"""+b[i:]
r('## 6. Yatri Nagar','## 8. Yatri Nagar'); r('(Figure 5). It has 115','(Figure 8). It has 115'); r('Sixty blocks are built in the first five years.','''Sixty blocks are built in the first five years.

**Winter quarters.** Four blocks get walls, roofs, bunks and hot water for 2,000 overseas pilgrims. Ten courts of 30 rooms stand at the north end for families. Ninety lodge rooms are built in Aghor itself, owned by village families and paid from the journey price, about Rs 160 million a year.''')
r('**Sixty-two buses** run 7 km','**Sixty-two buses** run free for 7 km'); r('Convoys move by day only. If','Convoys move by day only. Night travel on the coast highway [has been banned](https://www.arabnews.pk/node/2595347/pakistan) before. If')
r('![**Figure 5.** The camp.','![**Figure 8.** The camp.'); r('The old order is kept: Chandragup first, then the Mother. At the mud volcano a walker sits through the night, makes bread to offer and asks leave to go on. ','The old order is kept: Chandragup first, then the Mother. ')
r('\nThe oleander staff returns too. Cuttings are grown in the nursery so that no wild bush is stripped.\n','')
r('## 7. The reserve','## 9. The reserve'); r('**Table 3.** The parts','**Table 5.** The parts'); r('Figure 6 shows the land as it should look in about 30 years, and Figure 7 is','Figure 9 shows the land as it should look in about 30 years, and Figure 10 is'); r("Here 60 of the board's 180 people are wardens","Here 80 of the board's 420 people are wardens"); r('![**Figure 6.** The reserve','![**Figure 9.** The reserve'); r('![**Figure 7.** The working','![**Figure 10.** The working')
r('## 8. Knowledge','## 10. Knowledge'); r('## 9. Work of','## 11. Work of'); r('**Table 2.** A flood','**Table 2b.** A flood')
r('**Small loans**','**Three steady orders** keep the looms working all year: temple dress, the quilts and blankets of the camp, and the gift each overseas pilgrim takes home. Those pilgrims are expected to spend about $22 each on crafts, which is Rs 360 million a year in the middle case.\n\n**Small loans**')
r('## 10. Tourism without spoiling it','## 12. Visitors'); cut('**Pilgrims from India and abroad.**','Visitors never share','')
i=b.index('## 11. What it costs'); j=b.index('## 13. The first twenty years'); b=b[:i]+"""## 13. What it costs

**Table 6.** Cost in the middle case, in millions of rupees of late 2026.

@@COST@@

The low case is Rs 18.4 billion, built for 6,000 overseas pilgrims a year. The high case is Rs 89.8 billion, built for 200,000. Every unit price is our own estimate unless the workbook names a source. No builder has quoted. One full year in the middle case costs Rs 1,343 million to run. Staff take Rs 730 million of that, with their housing, fuel and repairs. The nine-day yatra takes Rs 267 million, about Rs 890 a pilgrim.

**Build for the pilgrims who have come, and no further.** Rooms go up one court at a time, each after a season in which the last was full. If the borders stay shut, eight of the ten courts are never built.

**If money is short,** build in this order: sirens and steps, toilets and water, the board and its law, the staff and their homes, 60 camp blocks, then everything else.

## 14. What it earns

![**Figure 11.** Fifteen ways to earn, in year 10, middle case.](fig/income.png)

Overseas pilgrims are the main earner. In the middle case 60,000 of them pay about $14 million a year for their journeys. Once beds, food, coaches, guides and guards are paid for, Rs 1,460 million is left. Their offerings add Rs 240 million, and they buy Rs 360 million of crafts.

**Table 7.** Income in year 10, in millions of rupees a year.

@@INC@@

The three cases are three states of the border:

- **Low, 6,000 a year.** India stays shut. Pilgrims come from Nepal, the Gulf and the diaspora.
- **Middle, 60,000.** India puts Hinglaj on the agreed list and lets groups come. India's share is then 36,000, nearly four times all pilgrim visas given to Indians in 2025.
- **High, 200,000.** An open corridor with no visa. Kartarpur, a short walk from the border, drew [96,555 Indians in 2023](https://www.tribuneindia.com/news/punjab/96555-visited-kartarpur-sahib-in-2023-paid-16-crore-in-fee). The valley could not take many more than 200,000 in a winter at 3,000 a day.

![**Figure 12.** What is left after a year's running cost, by the number of overseas pilgrims. Middle prices.](fig/earn.png)

**About 27,000 overseas pilgrims a year pay the whole running cost.** Every one of the 300,000 Pakistani pilgrims then comes free. Below that number the shrine needs help.

**It needs money first.** Adding up each year, the shrine is Rs 12.3 billion ($45 million) behind by 2035. From 2036 it covers all its spending, renewals included, with about Rs 490 million a year over. Government, Hindu businesses in Karachi and families abroad are asked for that first sum together. It is a gift and not a loan, because a loan would push the board to raise the $99 price.

**The Mother is never for sale.** Overseas pilgrims pay for a journey. Nobody pays to see her, and no gift buys a shorter wait. That goes into the law.

**Every rupee goes back.** The surplus is used in this order:

1. A reserve of two years with no overseas pilgrims, Rs 1.4 billion.
2. Half of the rest to an endowment. At Rs 16.9 billion ($61 million) it would carry the shrine for ever with no pilgrim from abroad.
3. A quarter to other temples, Hindu schools and wells in Thar.
4. A quarter to the villages of the valley and the wild land.

Accounts are read aloud at the yatra and posted at the gate.

**Prasad by post.** Families who cannot come may order a puja in their name and a box with prasad, a strip of the Mother's red cloth and a clay lamp. It needs no visa and no safe road. India stopped post from Pakistan in May 2025, so for now it serves families in other countries.

**What we leave out.** VIP lines, dearer tickets for a closer view, naming a shrine for a donor, hotels in the gorge, a cable car, helicopter rides and sale of the Mother's picture by outsiders. They would pay well and ruin the place. India's Vaishno Devi shows that they are not needed. Its offerings alone came to [231 crore Indian rupees in 2023 to 2024](https://www.tribuneindia.com/news/j-k/mata-vaishno-devi-shrine-records-massive-increase-in-pilgrim-donations-in-5-years).

## 15. Hinglaj in a national scheme

Pakistan holds places that Sikhs, Buddhists, Hindus, Jains and Muslims of many orders dream of seeing. Figure 13 shows nineteen. In July 2026 the government was reported to have [a master plan for religious tourism](https://www.traveldailynews.asia/tourism-policy/pakistan-launches-religious-tourism-master-plan/), built around Buddhist and Sikh places. The reports do not mention Hindu ones. Hinglaj should be the third pillar.

![**Figure 13.** Nineteen pilgrim places for one scheme. The outer line follows open map data and is not a statement on any border.](fig/nation.jpg)

**Table 8.** What the nation shares and what each faith keeps.

| Shared by all | Kept by each faith |
|:-------------------------------------|:-------------------------------------|
| One pilgrim visa, one website, one booking number | Its own board, all of its own people |
| One ballot office with published rules | Its own quotas and calendar |
| One training school for sevaks, one pay scale | Its own priests, granthis, monks and custodians |
| Convoys, police, rescue and health cover | Its own dress and conduct |
| A rule that no pilgrim of that faith from Pakistan pays | Its own price for guests from abroad |
| A fund that takes 5 per cent of each surplus and gives it to poor shrines | The other 95 per cent |

**Roads of pilgrimage.** A place earns more when it is one stop of several.

- **The Mata road, 12 days.** Karachi, Hinglaj, Thatta, Umerkot, Nagarparkar, Sadh Belo.
- **The Shiva road, 10 days.** Umerkot, Sadh Belo, Shadani Darbar, Katas Raj.
- **The Guru road.** Nankana Sahib, Kartarpur, Lahore, Panja Sahib.
- **The Gandhara road.** Taxila, Takht i Bahi, Swat.
- **The road of the saints.** Bhit Shah, Sehwan, Uch, Multan, Pakpattan.

Katas Raj and Umerkot come next after Hinglaj. Both already have living festivals, and both lie far from the trouble on the Makran coast. The state's Evacuee Trust Property Board looks after [about 150 temples and 200 gurdwaras](https://www.dawn.com/news/1698716). Each that has a congregation should pass to a board of that faith.

We give no figure for what the whole scheme would earn. The published ones run from [half a billion dollars a year](https://issra.pk/pub/insight/2024/Religious-Tourism-and-Its-Potential-in-Pakistan/Religious-Tourism-and-Its-Potential-in-Pakistan.html) to [30 billion](https://dailytimes.com.pk/1554583/pakistans-untapped-fortune-heritage-and-faith-based-tourism/), and we could not check how either was worked out. Hinglaj, run openly for five years, would give the first honest number.

"""+b[j:]
r('## 13. The first twenty years','## 16. The first twenty years'); r('**Table 6.** The order of work','**Table 9.** The order of work')
cut('| 2027 | Meetings','**How success','''| 2027 | Meetings in 40 temples and every village in the valley. Pakistan puts Hinglaj on the shrine list. Crowd timed at the April yatra. Survey of cave, land title and flood | First count of ibex. Trap cameras. Rain gauges and sirens |
| 2028 to 2029 | The act passed, board and valley council seated. First 200 sevaks. Temple dress begins. Cars out of the gorge. Nine-day yatra tried. First overseas groups, 300 and then 1,000 | Seven posts. Plastic ban. Nurseries. Grazing talks |
| 2030 to 2031 | 60 camp blocks, bathing tank, two courts of rooms, staff homes, craft court, school. Six of the old rites back. First ballot. 3,000 to 6,000 overseas pilgrims | Mesquite out. First 500 acres planted |
| 2032 to 2036 | Tile removed if the priests agree. Five shrines and the camp complete. Rest houses on the walkers' road. All twelve rites. 12,000 rising to 60,000 from overseas if India agrees | Planting done. Ibex hide and village lodges |
| 2037 to 2046 | Two-year reserve full, endowment growing. School sends out its own teachers. Katas Raj and Umerkot run on the same rules | Ibex doubled. River woods closed over |

''')
r('## 14. What could go wrong','## 17. What could go wrong'); r('The endowment stops paying if the Hindu majority is broken.','Gifts to the endowment return to the givers if any voting seat leaves Hindu hands.')
r('**An attack.**','''**The borders stay shut.** This is likely for some years. The plan then runs as the low case: fewer rooms, 260 staff and a shortage of about Rs 500 million ($1.8 million) a year that the province and donors must meet.

**Money changes the shrine.** A board that lives on visitors may start to serve them first. Half of each day is locked for Pakistanis by law. The $99 price can rise only with the cost of living.

**Travel agents take over.** Hajj has had its scandals over agents and quotas. Here no agent owns a place, every price is printed, and the ballot list is public.

**Spying charges and harassment.** Pilgrims from India have faced suspicion on both sides. Groups travel with a guide, a women's officer and a liaison officer from each country, and they stay on the agreed route.

**An attack.**''')
r('## 15. What this plan does not know','## 18. What this plan does not know'); r('- Crowd counts are newspaper','- How many Hindus abroad would come is a guess. No survey has asked them. The cases of 6,000, 60,000 and 200,000 show what each number would mean.\n- Package costs are estimates. No hotel, coach company or airline was asked.\n- Rites come from a few printed accounts, among them the diary of a British officer and the study of a missionary. Living pilgrims know more.\n- Crowd counts are newspaper')
# number tables in order
t=0
def q(m):
    global t; t+=1; old.append(m[1]); return f'**Table {t}.**'
old=[]; b=re.sub(r'\*\*Table (\w+)\.\*\*',q,b); print(old); print(re.findall(r'Table \d+',b)); print(re.findall(r'^## .*',b,re.M)); print(re.findall(r'\*\*Figure \d+',b)); open('hg/prop/body.md','w').write(b)

# painted figures
b=open('hg/prop/body.md').read()
def rr(x,y):
    global b; assert b.count(x)==1,x; b=b.replace(x,y)
rr(":::\n:::\n",":::\n:::\n\n![The gorge of Hinglaj from high above the Hingol, in late light, about 30 years from now. The hills come from the height model, made a quarter taller, with small crags added by the painter. The cave lies behind the bend of the trees.](fig/front.jpg)\n")
rr("Grey, orange and dashed red outlines are buildings","Pale, orange and dashed red outlines are buildings")
rr("must be timed at the next yatra.]","must be timed at the next yatra. The dabs of colour stand for a crowd and are not a count.]")
rr("No measured survey has been published.]","No measured survey has been published. Lamps, flowers and people are the painter's.]")
open('hg/prop/body.md','w').write(b)
