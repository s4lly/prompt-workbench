window.TRIP = {
"planner": {
  "title": "Kyoto", "localTitle": "京都", "localLang": "ja",
  "summary": "Thu 8 – Sun 11 Apr 2027 · 3 nights at Kamo Guesthouse (to book) · times are Kyoto time. An invented trip: the travellers, flight and guesthouse are made up; the sights are real.",
  "zone": "Asia/Tokyo", "zoneLabel": "Kyoto",
  "clocks": [{"zone": "America/Toronto", "label": "Toronto", "short": "TOR"}],
  "calls": {"zone": "Europe/Lisbon", "label": "Lisbon", "from": "08:00", "to": "22:00"},
  "sleepTarget": 450,
  "accent": "#a8322a",
  "mapApp": "google",
  "links": [{"to": "next", "label": "Osaka"}],
  "notes": [
    "Built from the itinerary doc as read on 22 Dec 2026. Opening hours and fares were checked that day; check them again in March 2027.",
    "Estimates: taxi fares, the Keihan and subway fares, and the April closing time at Kiyomizu-dera. The April 2027 timetables were not out yet, so routes were looked up for the same weekday and time in January. The Haruka departure is an example time. The guesthouse spot, the bamboo grove and the bridge are placed by eye. Train line colours are approximate.",
    "Photos come from Wikimedia Commons under the licences shown. Food photos show typical dishes, not a named restaurant's own."
  ]
},
"lines": {
  "haruka": {"name": "Haruka limited express", "color": "#1d5fa8"},
  "nara": {"name": "JR Nara Line", "color": "#9a5b1e"},
  "sagano": {"name": "JR Sagano Line", "color": "#6d5bb0"},
  "keihan": {"name": "Keihan Main Line", "color": "#1f7a4d"},
  "karasuma": {"name": "Karasuma Line", "color": "#1c8c47"},
  "tozai": {"name": "Tozai Line", "color": "#d9531e"},
  "rapid": {"name": "JR Special Rapid", "color": "#1d5fa8"}
},
"places": {
  "kix": {"name": "Kansai Airport", "local": "関西国際空港", "search": "Kansai International Airport", "ll": [34.4358, 135.2441], "far": true},
  "kyoto-stn": {"name": "Kyoto Station", "local": "京都駅", "search": "Kyoto Station", "ll": [34.98556, 135.75861], "lines": ["haruka", "nara", "sagano", "karasuma", "rapid"]},
  "osaka-stn": {"name": "Osaka Station", "local": "大阪駅", "search": "Osaka Station", "ll": [34.7025, 135.49611], "far": true},
  "guesthouse": {"name": "Kamo Guesthouse", "ll": [34.9902, 135.7625], "approx": true, "price": "¥16,000 a night for a twin",
    "room": [["Bathroom", "Shared. Toilet next door, two showers on the floor"], ["Towels", "Included"], ["Check-in", "Until 21:00"]],
    "facts": [["Check", "Karasuma Business Hotel is the other option: private bathroom, ¥24,000 a night"]]},
  "ramen": {"name": "Kyoto Ramen Koji", "local": "京都拉麺小路", "search": "Kyoto Ramen Koji", "ll": [34.98595, 135.75775], "approx": true, "address": "Kyoto Station building, 10F",
    "hours": "11:00–22:00, last order 21:30", "open": {"from": "11:00", "to": "22:00", "lastEntry": "21:30"}, "price": "about ¥1,200 each", "photos": ["ramen-1"], "notes": "Ramen shops from several regions share one floor. Buy a ticket from the machine at the door. The photo shows a typical bowl."},
  "inari-stn": {"name": "Inari Station", "local": "稲荷駅", "search": "Inari Station Kyoto", "ll": [34.96683, 135.77085], "lines": ["nara"]},
  "fushimi": {"name": "Fushimi Inari Taisha", "local": "伏見稲荷大社", "search": "Fushimi Inari Taisha", "ll": [34.96722, 135.77278], "priority": "high", "photos": ["fushimi-1", "fushimi-2"],
    "hours": "Grounds always open", "price": "Free", "facts": [["Route", "Up to the Yotsutsuji viewpoint and back, about 2 h with stops"], ["Quiet time", "Before 08:30"]]},
  "keihan-fushimi": {"name": "Fushimi-Inari Station", "local": "伏見稲荷駅", "ll": [34.96876, 135.76933], "lines": ["keihan"]},
  "gion-shijo": {"name": "Gion-Shijo Station", "local": "祇園四条駅", "ll": [35.00381, 135.77203], "lines": ["keihan"]},
  "sanjo-keihan": {"name": "Sanjo Keihan Station", "local": "三条京阪駅", "ll": [35.00929, 135.77399], "lines": ["tozai"]},
  "higashiyama": {"name": "Higashiyama Station", "local": "東山駅", "ll": [35.00943, 135.77979], "lines": ["tozai"]},
  "nishiki": {"name": "Nishiki Market", "local": "錦市場", "search": "Nishiki Market", "ll": [35.00505, 135.7647], "photos": ["nishiki-1"],
    "hours": "Most shops about 10:00–18:00; many rest on Wed or Sun", "open": {"from": "10:00", "to": "18:00"}, "price": "about ¥1,500 of snacks each",
    "menu": [["Rolled omelette on a stick", "about ¥300"], ["Tofu doughnuts", "about ¥400"], ["Grilled skewers", "¥300–600"]], "notes": "Eat at the stall you bought from. Walking while eating is frowned on here."},
  "shijo": {"name": "Shijo Station", "local": "四条駅", "ll": [35.0025, 135.75972], "lines": ["karasuma"]},
  "oike": {"name": "Karasuma Oike Station", "local": "烏丸御池駅", "ll": [35.01052, 135.75964], "lines": ["karasuma", "tozai"]},
  "nijojo-mae": {"name": "Nijojo-mae Station", "local": "二条城前駅", "ll": [35.0121, 135.7505], "lines": ["tozai"]},
  "gojo": {"name": "Gojo Station", "local": "五条駅", "ll": [34.99517, 135.75974], "lines": ["karasuma"]},
  "nijo": {"name": "Nijo Castle", "local": "二条城", "search": "Nijo Castle", "ll": [35.01395, 135.7509], "photos": ["nijo-1"],
    "hours": "08:45–17:00, last entry 16:00", "open": {"from": "08:45", "to": "17:00", "lastEntry": "16:00"}, "price": "¥1,300 with Ninomaru Palace; ¥800 grounds only",
    "facts": [["Check", "The palace closes on Tuesdays in Jan, Jul, Aug and Dec. Open on this Friday"]], "notes": "The palace floors chirp when you walk on them. Shoes come off at the door."},
  "pontocho": {"name": "Pontocho Alley", "local": "先斗町", "search": "Pontocho Alley", "ll": [35.0045, 135.771], "photos": ["pontocho-1"], "hours": "Most restaurants from 17:00", "open": {"from": "17:00", "to": "23:00"}, "price": "about ¥3,500 each"},
  "yasaka": {"name": "Yasaka Shrine", "local": "八坂神社", "search": "Yasaka Shrine", "ll": [35.00361, 135.77861], "photos": ["yasaka-1"], "hours": "Grounds always open", "price": "Free", "facts": [["Next door", "Maruyama Park and its big weeping cherry"]]},
  "saga-stn": {"name": "Saga-Arashiyama Station", "local": "嵯峨嵐山駅", "search": "Saga-Arashiyama Station", "ll": [35.01874, 135.68131], "lines": ["sagano"]},
  "bamboo": {"name": "Arashiyama bamboo grove", "local": "竹林の小径", "search": "Arashiyama Bamboo Forest", "ll": [35.017, 135.6718], "approx": true, "photos": ["bamboo-1"], "hours": "Always open", "price": "Free"},
  "tenryuji": {"name": "Tenryu-ji", "local": "天龍寺", "search": "Tenryu-ji", "ll": [35.01596, 135.67377], "photos": ["tenryuji-1"], "hours": "08:30–17:00, last entry 16:50", "open": {"from": "08:30", "to": "17:00", "lastEntry": "16:50"}, "price": "¥500 garden; ¥300 more for the buildings"},
  "togetsukyo": {"name": "Togetsukyo Bridge", "local": "渡月橋", "search": "Togetsukyo Bridge", "ll": [35.0129, 135.6777], "approx": true, "photos": ["togetsukyo-1"], "hours": "Cafes mostly from 10:00", "price": "about ¥1,500 each"},
  "umekoji-stn": {"name": "Umekoji-Kyotonishi Station", "local": "梅小路京都西駅", "ll": [34.98878, 135.74317], "lines": ["sagano"]},
  "railway": {"name": "Kyoto Railway Museum", "local": "京都鉄道博物館", "search": "Kyoto Railway Museum", "ll": [34.98722, 135.7425], "priority": "low", "photos": ["railway-1"],
    "hours": "10:00–17:00, last entry 16:30; closed on Wednesdays", "open": {"from": "10:00", "to": "17:00", "lastEntry": "16:30", "closed": ["Wed"]}, "price": "¥1,500; a guide reports ¥1,900 from 1 Mar 2027", "facts": [["Check", "The new price, on the museum's site"]]},
  "gojozaka": {"name": "Gojozaka taxi drop-off", "local": "五条坂", "ll": [34.99566, 135.78032], "approx": true},
  "kiyomizu": {"name": "Kiyomizu-dera", "local": "清水寺", "search": "Kiyomizu-dera", "ll": [34.995, 135.785], "priority": "high", "photos": ["kiyomizu-1"],
    "hours": "06:00–18:00", "open": {"from": "06:00", "to": "18:00"}, "price": "¥500", "facts": [["Check", "Spring night viewing dates for 2027. In 2026 it ran until 5 Apr"]]},
  "gion": {"name": "Gion", "local": "祇園", "search": "Gion, Kyoto", "ll": [35.0035, 135.77505], "photos": ["gion-1"], "hours": "Most kitchens until 21:00", "price": "about ¥3,000 each"}
},
"days": [
{"date": "2027-04-08", "title": "Arrive and eat ramen", "items": [
  {"kind": "airport", "start": "15:20", "end": "17:10", "title": "Kansai Airport", "sub": "The flight lands at 15:20", "place": "kix", "status": "booked",
    "steps": [["Off the plane and walk to immigration", 20], ["Immigration", 45], ["Bags and customs", 25], ["Collect the train ticket, find the platform", 20]]},
  {"kind": "train", "start": "17:10", "end": "18:35", "title": "Haruka to Kyoto", "sub": "Example time. Reserved seats open about 9 Mar 2027", "status": "to book", "cost": "¥3,590 reserved each; ¥3,060 unreserved",
    "legs": [{"mode": "train", "line": "haruka", "from": "kix", "to": "kyoto-stn", "min": 85}], "alternatives": [["Backup", "The next Haruka, in the unreserved cars"], ["Cheaper", "Ordinary JR trains via Osaka, about 2 h, about ¥1,860"]]},
  {"kind": "travel", "start": "18:35", "end": "18:50", "title": "Walk to the guesthouse", "legs": [{"mode": "walk", "from": "kyoto-stn", "to": "guesthouse", "min": 15, "note": "With bags. Leave by the Karasuma exit"}]},
  {"kind": "stay", "start": "18:50", "end": "19:20", "title": "Check in", "place": "guesthouse", "status": "to book"},
  {"kind": "travel", "start": "19:20", "end": "19:35", "title": "Walk to dinner", "legs": [{"mode": "walk", "from": "guesthouse", "to": "ramen", "min": 15, "note": "The last 3 min are inside the station building"}]},
  {"kind": "food", "start": "19:35", "end": "20:35", "title": "Dinner at Kyoto Ramen Koji", "sub": "Station building, 10th floor", "place": "ramen"},
  {"kind": "travel", "start": "20:35", "end": "20:50", "title": "Walk back", "legs": [{"mode": "walk", "from": "ramen", "to": "guesthouse", "min": 15}]},
  {"kind": "free", "start": "20:50", "end": "22:30", "title": "Unpack and shower", "sub": "A good time to call Lisbon"},
  {"kind": "sleep", "start": "22:30", "end": "30:30", "title": "Sleep", "place": "guesthouse"}
]},
{"date": "2027-04-09", "title": "Red gates, market and castle", "items": [
  {"kind": "free", "start": "06:30", "end": "07:10", "title": "Get ready"},
  {"kind": "travel", "start": "07:10", "end": "07:35", "title": "To Fushimi Inari", "cost": "about ¥150", "legs": [
    {"mode": "walk", "from": "guesthouse", "to": "kyoto-stn", "min": 12}, {"mode": "train", "line": "nara", "from": "kyoto-stn", "to": "inari-stn", "min": 9, "note": "6 min ride plus the wait"}, {"mode": "walk", "from": "inari-stn", "to": "fushimi", "min": 4}]},
  {"kind": "visit", "start": "07:35", "end": "09:50", "title": "Fushimi Inari", "sub": "Early for quiet gates", "place": "fushimi"},
  {"kind": "travel", "start": "09:50", "end": "10:20", "title": "To Nishiki Market", "cost": "about ¥220 (estimate)", "legs": [
    {"mode": "walk", "from": "fushimi", "to": "keihan-fushimi", "min": 6}, {"mode": "train", "line": "keihan", "from": "keihan-fushimi", "to": "gion-shijo", "min": 14, "note": "9 min ride plus the wait. Towards Demachiyanagi"}, {"mode": "walk", "from": "gion-shijo", "to": "nishiki", "min": 10}]},
  {"kind": "food", "start": "10:20", "end": "12:10", "title": "Brunch at Nishiki Market", "place": "nishiki"},
  {"kind": "travel", "start": "12:10", "end": "12:40", "title": "To Nijo Castle", "cost": "about ¥220", "legs": [
    {"mode": "walk", "from": "nishiki", "to": "shijo", "min": 11}, {"mode": "metro", "line": "karasuma", "from": "shijo", "to": "oike", "min": 5}, {"mode": "metro", "line": "tozai", "from": "oike", "to": "nijojo-mae", "min": 7, "note": "Including the change"}, {"mode": "walk", "from": "nijojo-mae", "to": "nijo", "min": 7}]},
  {"kind": "visit", "start": "12:40", "end": "14:40", "title": "Nijo Castle", "sub": "Ninomaru Palace first, then the garden", "place": "nijo"},
  {"kind": "travel", "start": "14:40", "end": "15:10", "title": "Back to the guesthouse", "cost": "about ¥220", "legs": [
    {"mode": "walk", "from": "nijo", "to": "nijojo-mae", "min": 7}, {"mode": "metro", "line": "tozai", "from": "nijojo-mae", "to": "oike", "min": 5}, {"mode": "metro", "line": "karasuma", "from": "oike", "to": "gojo", "min": 8, "note": "Including the change"}, {"mode": "walk", "from": "gojo", "to": "guesthouse", "min": 10}]},
  {"kind": "stay", "start": "15:10", "end": "17:00", "title": "Rest at the guesthouse", "sub": "Lisbon wakes up at 16:00", "place": "guesthouse"},
  {"kind": "travel", "start": "17:00", "end": "17:30", "title": "To Pontocho", "cost": "about ¥220", "legs": [
    {"mode": "walk", "from": "guesthouse", "to": "gojo", "min": 11}, {"mode": "metro", "line": "karasuma", "from": "gojo", "to": "oike", "min": 3}, {"mode": "metro", "line": "tozai", "from": "oike", "to": "sanjo-keihan", "min": 5, "note": "Including the change"}, {"mode": "walk", "from": "sanjo-keihan", "to": "pontocho", "min": 11}]},
  {"kind": "food", "start": "17:30", "end": "19:30", "title": "Dinner in Pontocho", "sub": "Restaurant still to choose", "place": "pontocho", "status": "to book", "note": "Book a table: it is a Friday in blossom season."},
  {"kind": "travel", "start": "19:30", "end": "19:42", "title": "Walk to Yasaka Shrine", "optional": true, "legs": [{"mode": "walk", "from": "pontocho", "to": "yasaka", "min": 12}],
    "skip": {"title": "If you skip the shrine", "sub": "Go straight back from Pontocho and be in by 20:05.", "start": "19:30", "end": "20:05", "cost": "about ¥220", "legs": [
      {"mode": "walk", "from": "pontocho", "to": "sanjo-keihan", "min": 11}, {"mode": "metro", "line": "tozai", "from": "sanjo-keihan", "to": "oike", "min": 6}, {"mode": "metro", "line": "karasuma", "from": "oike", "to": "gojo", "min": 7, "note": "Including the change"}, {"mode": "walk", "from": "gojo", "to": "guesthouse", "min": 11}]}},
  {"kind": "visit", "start": "19:42", "end": "20:25", "title": "Yasaka Shrine by lantern light", "place": "yasaka", "optional": true},
  {"kind": "travel", "start": "20:25", "end": "21:00", "title": "Back to the guesthouse", "optional": true, "cost": "about ¥220", "legs": [
    {"mode": "walk", "from": "yasaka", "to": "higashiyama", "min": 13}, {"mode": "metro", "line": "tozai", "from": "higashiyama", "to": "oike", "min": 5}, {"mode": "metro", "line": "karasuma", "from": "oike", "to": "gojo", "min": 6, "note": "Including the change"}, {"mode": "walk", "from": "gojo", "to": "guesthouse", "min": 11}]},
  {"kind": "free", "start": "21:00", "end": "23:00", "title": "Quiet evening"},
  {"kind": "sleep", "start": "23:00", "end": "30:30", "title": "Sleep", "place": "guesthouse"}
]},
{"date": "2027-04-10", "title": "Arashiyama, trains and a temple at dusk", "items": [
  {"kind": "free", "start": "06:30", "end": "07:20", "title": "Get ready"},
  {"kind": "travel", "start": "07:20", "end": "08:10", "title": "To Arashiyama", "cost": "about ¥240", "legs": [
    {"mode": "walk", "from": "guesthouse", "to": "kyoto-stn", "min": 12}, {"mode": "train", "line": "sagano", "from": "kyoto-stn", "to": "saga-stn", "min": 23, "note": "17 min ride plus the wait"}, {"mode": "walk", "from": "saga-stn", "to": "bamboo", "min": 15}]},
  {"kind": "visit", "start": "08:10", "end": "08:45", "title": "Bamboo grove", "place": "bamboo"},
  {"kind": "travel", "start": "08:45", "end": "08:50", "title": "To Tenryu-ji", "legs": [{"mode": "walk", "from": "bamboo", "to": "tenryuji", "min": 5}]},
  {"kind": "visit", "start": "08:50", "end": "10:20", "title": "Tenryu-ji garden", "place": "tenryuji"},
  {"kind": "travel", "start": "10:20", "end": "10:30", "title": "Walk to the river", "legs": [{"mode": "walk", "from": "tenryuji", "to": "togetsukyo", "min": 10}]},
  {"kind": "food", "start": "10:30", "end": "11:30", "title": "Coffee and soba by the bridge", "place": "togetsukyo"},
  {"kind": "travel", "start": "11:30", "end": "12:10", "title": "To the Railway Museum", "cost": "about ¥200", "legs": [
    {"mode": "walk", "from": "togetsukyo", "to": "saga-stn", "min": 14}, {"mode": "train", "line": "sagano", "from": "saga-stn", "to": "umekoji-stn", "min": 20, "note": "14 min ride plus the wait"}, {"mode": "walk", "from": "umekoji-stn", "to": "railway", "min": 6}]},
  {"kind": "visit", "start": "12:10", "end": "14:10", "title": "Kyoto Railway Museum", "sub": "Drop this if you are tired", "place": "railway"},
  {"kind": "travel", "start": "14:10", "end": "14:40", "title": "Walk to the guesthouse", "legs": [{"mode": "walk", "from": "railway", "to": "guesthouse", "min": 30}]},
  {"kind": "stay", "start": "14:40", "end": "16:00", "title": "Rest at the guesthouse", "place": "guesthouse"},
  {"kind": "travel", "start": "16:00", "end": "16:30", "title": "To Kiyomizu-dera", "cost": "about ¥1,500 by taxi (estimate)", "legs": [
    {"mode": "taxi", "from": "guesthouse", "to": "gojozaka", "min": 20, "note": "Slow on a blossom Saturday"}, {"mode": "walk", "from": "gojozaka", "to": "kiyomizu", "min": 10, "note": "Uphill past the shops"}]},
  {"kind": "visit", "start": "16:30", "end": "18:00", "title": "Kiyomizu-dera at dusk", "place": "kiyomizu"},
  {"kind": "travel", "start": "18:00", "end": "18:25", "title": "Down through Ninenzaka", "legs": [{"mode": "walk", "from": "kiyomizu", "to": "gion", "min": 25}]},
  {"kind": "food", "start": "18:25", "end": "19:50", "title": "Dinner in Gion", "place": "gion"},
  {"kind": "travel", "start": "19:50", "end": "20:25", "title": "Back to the guesthouse", "cost": "about ¥220", "legs": [
    {"mode": "walk", "from": "gion", "to": "sanjo-keihan", "min": 12}, {"mode": "metro", "line": "tozai", "from": "sanjo-keihan", "to": "oike", "min": 5}, {"mode": "metro", "line": "karasuma", "from": "oike", "to": "gojo", "min": 7, "note": "Including the change"}, {"mode": "walk", "from": "gojo", "to": "guesthouse", "min": 11}], "alternatives": [["Taxi", "About 15 min, about ¥1,500 (estimate)"]]},
  {"kind": "free", "start": "20:25", "end": "23:15", "title": "Pack"},
  {"kind": "sleep", "start": "23:15", "end": "30:15", "title": "Sleep", "place": "guesthouse", "options": [{"label": "Pack on Sunday instead", "start": "22:45", "end": "30:15", "note": "leaves less time at breakfast"}]}
]},
{"date": "2027-04-11", "title": "Train to Osaka", "items": [
  {"kind": "free", "start": "06:15", "end": "07:30", "title": "Finish packing"},
  {"kind": "food", "start": "07:30", "end": "08:15", "title": "Breakfast at the guesthouse", "place": "guesthouse"},
  {"kind": "stay", "start": "09:00", "end": "09:30", "title": "Check out", "sub": "By 10:00", "place": "guesthouse"},
  {"kind": "travel", "start": "09:30", "end": "09:45", "title": "Walk to Kyoto Station", "legs": [{"mode": "walk", "from": "guesthouse", "to": "kyoto-stn", "min": 15, "note": "With bags"}]},
  {"kind": "train", "start": "09:45", "end": "10:30", "title": "Special Rapid to Osaka", "sub": "No booking. Take the train marked Special Rapid", "cost": "¥580", "legs": [{"mode": "train", "line": "rapid", "from": "kyoto-stn", "to": "osaka-stn", "min": 45, "note": "15 min on the platform, 29 min ride"}], "alternatives": [["Backup", "The next one, 10 to 15 min later"]]},
  {"kind": "away", "start": "10:30", "end": "24:00", "title": "In Osaka", "sub": "See the Osaka planner"}
]}
]
};
