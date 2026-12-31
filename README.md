# Leonida Side Quests

[![Map of Leonida covered in quest pins, next to the title Leonida Side Quests](icons/thumbnail.jpg)](https://jeanclawd.github.io/gtavi-map/)

A personal GTA VI side-quest tracker: where to find the best guns and vehicles in Leonida, and how far along I am.
It is a fork of [LiveBlip](https://github.com/eeebuilds/gtavimap) by eeebuilds. Everything LiveBlip does still works, described below.

**Live:** https://jeanclawd.github.io/gtavi-map/

## What the fork adds

- **Side quests panel** (the checklist button, bottom right): a progress bar plus a to-do list of guns and vehicles
  to go and get. Tap a quest to fly to it on the map.
- Two layers, **Quests: guns** and **Quests: vehicles**, with bigger, ringed markers.
- `data/quests.json` holds the quests. It uses the same schema as `data/points.json`, plus a `done` flag:
  - `"done": true` is logged progress. Everyone who opens the page sees it as done.
  - A tick added in the page stays in that browser only, like LiveBlip's found-tracking.
- `scripts/check_points.py` checks both files.
- **Installable app (PWA)**: `manifest.webmanifest` + `sw.js`, with the GTA VI logo as the app icon (`icons/`, rendered
  from Wikimedia Commons' public-domain SVG; the logo is a Rockstar Games trademark). The app shell, the quest data and
  the zoomed-out tiles are cached on install, so the map opens offline. Tiles you zoom into get cached as you browse
  (up to 700). Quest data is fetched network-first, so pushed progress shows up straight away. The deploy workflow
  (`.github/workflows/pages.yml`) stamps `VERSION` in `sw.js` with the commit ID, so every push is a new app version
  and installed copies reload themselves. To install: Chrome/Android use the *Install app* button in the quests panel;
  iPhone uses Share → Add to Home Screen.

### Quest log

| Quest | Where | Kind | Done |
|---|---|---|---|
| Legendary suppressed sniper (Black Eagle Impo…) | Black Eagle warehouse, near Balsero | gun | ☐ |
| Suppressed AR with a gold wrap (La Polilla Negra VF-…) + $20,000 safe | Hideout, Watson Bay | gun | ☐ |
| Army truck you can register | Same hideout, Watson Bay | vehicle | ☐ |
| Chrome suppressed SMG (Chromium W-10) | Gang house, La Perle | gun | ☐ |
| Gold Lamborghini Urus, no tracker | Same house, La Perle | vehicle | ☐ |
| Legendary suppressed SMG "Little Friend" (Scarface car drives by 12–1 pm) | Hotel, Ocean Beach | gun | ☐ |
| Suppressed SMG with a camo wrap | Iron & Oak Ammu-Nation, Stockyard | gun | ☐ |
| Legendary suppressed pistol (Assassin Nipper .38) | Abandoned boat on an island by Key Lento | gun | ☐ |
| Legendary suppressed SMG (Scrapper VF5C), safe code 6969 | Compound, west side of Port Gellhorn | gun | ☐ |
| Legendary suppressed AR (Cockroach Xtreme 556) + GL40 launcher | Garage, Tequesta | gun | ☐ |
| Legendary sniper (Internal Affairs FF-SR), fully kitted and suppressed (UFO easter egg at midnight) | Crystal Palms skyscraper roof, Washington Island | gun | ☐ |
| Free gold Lamborghini | Outside the same skyscraper | vehicle | ☐ |
| Weapon vault in a yellow container (Duke 556 AR, Gorse 425 shotgun, Boomer Launcher) | Island in Draper Bay, west of Port Gellhorn | gun | ☐ |
| Full-auto pistol (Stoner K17 MCD), safe code 4242 | Motel room 115, Ambrosia | gun | ☐ |
| Bulletproof Hellcat (Gauntlet Hellfire), register $8,500 at the Pay 'n' Spray next door | Gang house, middle of Ambrosia | vehicle | ☐ |
| BNG Ark Royal watch (emerald dial) + gold baseball card | Mansion, west peninsula of Capri | loot | ☐ |
| Pet poodle + 'Ratface' card + champagne gold Porsche (snap gun) | A few houses down, same street, Capri | loot | ☐ |
| $400K gold Rolex, safe code behind a painting | Shipwreck on the island off Bobcat Bight | loot | ☐ |
| Bulletproof 1968 Stallion, garage keypad 120113 | Lone house just west of Ambrosia | vehicle | ☐ |
| Bulletproof gold Windsor convertible (roof up), register $9,500; SAN4SAN K17 pistol in the back | Warehouse next to Electric Fang Tattoo, Stockyard | vehicle | ☐ |
| Supercar with bulletproof wheels + Candy Suxxx bat (key cloner), register $87,400 | Left garage, Peacock Estates | vehicle | ☐ |
| Jason's 1970 Ganado (garage unlocks too) | Garage, south Hamlet | vehicle | ☐ |
| Brian's 1922 Pistol | Back of the same garage, Hamlet | gun | ☐ |
| Arthur Morgan's hat (RDR2) | Garage sale couch, blue house, south Port Gellhorn | loot | ☐ |
| Dirty Drifter Shotgun | Trunk of a buried blue car, hillside at Bonanza | gun | ☐ |
| Legendary shotgun (SAN4SAN Gorse 425) | Room 102 kitchen, western Vice City | gun | ☐ |
| DeLorean, vending machine code 1985 | Abandoned drive-in, Port Gellhorn | vehicle | ☐ |
| Karin Contender truck (snorkel + tow hook, key cloner) | Fenced site, Gloriana Key | vehicle | ☐ |
| Chameleon Nissan Skyline (midnight-2 am, no alarm) | Park parking lot, Vice Beach | vehicle | ☐ |
| Lifted dually truck (snorkel, key cloner) | North tip of Wild Hog Point | vehicle | ☐ |
| Legendary M1 Garand (move the grey crate) | Warehouse east of Grassrivers | gun | ☐ |
| Secret armory behind the "un-openable" door (Lucia switch) | Warehouse east of Grassrivers | gun | ☐ |
| Carter Mining Boathouse compound ($250k with Lucia bag trick) | Jetty north of Bonanza, Lummox County | loot | ☐ |
| Free orange 4x4 pickup (Caracara, winch + snorkel) | Waterfront site by the drive-in, north Port Gellhorn | vehicle | ☐ |
| Radar base: experimental drug (permanent max health), $20k safe, Super 400 shotgun, Boomer Launcher | Junction north of the Watson Bay bridge, below Grassrivers | loot | ☐ |
| Hellspawn legendary shotgun (3 AM satanist garage, hell boss Easter egg) | East Port Gellhorn, towards Kelly County | gun | ☐ |
| Legendary Kalinga .50 pistol (clipboard → target 789987 → computer → safe 031462) | Black Eagle distributor, north of Balsero | gun | ☐ |
| Drift Elegy with built-in nitrous, no tracker | Yellow garage, Gellhorn Dragway, Port Gellhorn | vehicle | ☐ |
| Wrestling champion's trailer (smash 3 bottles, ring fight) | Trailer park east of Boone Speedway, Hamlet | loot | ☐ |
| Paul Walker's Penumbra FF (Fast & Furious) | House garage, Vespucci Island | vehicle | ☐ |
| Scoop container: Anis Pixel LG | Construction zone, bottom of Capri | vehicle | ☐ |
| Scoop container: Declasse Picador (nitrous) | Corner building above Grassrivers | vehicle | ☐ |
| Scoop container: classic Royal Sanchez dirt bike | Corner building above Grassrivers (next container) | vehicle | ☐ |
| Scoop container: Progen Black Widow Emerus | Port Vice City, top right | vehicle | ☐ |
| Scoop container: Western Obsidian Sovereign (motorcycle) | Draper Island, top right | vehicle | ☐ |
| Scoop container: Albany Hermes | Draper Island, left side quay | vehicle | ☐ |
| Scoop container: Muckspreader Bandito | Junkyard, bottom of Hamlet | vehicle | ☐ |
| Scoop container: Western Sandblasted Cliffhanger (motorcycle) | Breakwater Quarry, North Mariana County | vehicle | ☐ |
| Scoop container: Karin Monster Futo | Bottom of Port Gellhorn, above the criminal compound | vehicle | ☐ |
| Scoop container: Nagasaki Smokescreen Carbon RS (motorcycle) | Port Gellhorn, east of the interstate | vehicle | ☐ |
| Scoop container: Nagasaki Chrome Street Blazer (quad) | Port Gellhorn, across from Mitchel Auto Center | vehicle | ☐ |
| Scoop container: 'Bernie' Cypher (BMW M2 style) | Very bottom of Port Gellhorn | vehicle | ☐ |
| Scoop container: Invetero Coquette (restoration car) | Top of Vice City, left of Tyrone's | vehicle | ☐ |
| Scoop container: Bravado Bullion Gauntlet | Millport shipyard | vehicle | ☐ |
| Scoop container: Dinka Flipside Enduro | South-west Lummox County, winding road | vehicle | ☐ |
| Scoop container: AMG-style sedan | Vice Beach baseball field | vehicle | ☐ |
| Scoop container: four-wheeler (west Vice City junkyard) | Junkyard, west Vice City | vehicle | ☐ |
| Bulletproof SWAT truck (Brigade), evening police raid | Grayson | vehicle | ☐ |
| Legendary Carbon RS motorbike hanging in a tree | Between Ambrosia and Belville | vehicle | ☐ |
| Cultivator Sand King in the Industrial Weed Grow | Breakwater Quarry, north of Big Pine | vehicle | ☐ |
| Love Fist van + private jet in a hangar | VCIA | vehicle | ☐ |
| Gold Porsche, no tracker (car park, 2nd floor) | South tip of Vice Beach | vehicle | ☐ |
| Ferrari SF90 with nitrous, no tracker (open garage) | Vespucci Island | vehicle | ☐ |
| BMW with an art livery, no tracker (car park) | Panos Plaza, Vice City | vehicle | ☐ |

Source for the first batch: [luko on TikTok, "best suppressed weapons in GTA 6"](https://www.tiktok.com/@lukogta/video/7714441696712330510)
(2026-12-01). To place the pins, the video's in-game map frames were matched to the official map with the same SIFT
approach as `scripts/mapshots.py`. The Iron & Oak pin lands within 10 px of LiveBlip's own Ammu-Nation marker. The
Watson Bay frame didn't match, so those two quests sit at the area label.

Second batch: [schlayerr on TikTok, "3 legendary suppressed weapons right away"](https://www.tiktok.com/@schlayerr/video/7713700003042135326)
(2026-11-29). Key Lento and Tequesta were pinned from the map frames; the Port Gellhorn frame is in night colours, so that one shows the area.

Third batch: [noviful on TikTok, "FREE Legendary Sniper in GTA 6"](https://www.tiktok.com/@noviful/video/7715901565697150230)
(2026-12-05). The skyscraper was pinned from the map frames showing its destination pin; the Lambo sits next to it.

Fourth batch: [noviful on TikTok, "Legendary Weapons Locations"](https://www.tiktok.com/@noviful/video/7715480550923930902)
(2026-12-04). Ambrosia was pinned from the map frames; the island frame uses the day-time palette and did not match, so that pin was placed by hand from the island's shape.

Fifth batch: [8eetris on TikTok, "How to Get the BULLET PROOF HELLCAT in GTA 6"](https://www.tiktok.com/@8eetris/video/7716392596880362765)
(2026-12-07). Pinned from the flat overview map frames; it lands next to the Ambrosia Pay 'n' Spray, as the video says.

Sixth batch: [nahvwz on TikTok, "best secret loot spots in GTA 6"](https://www.tiktok.com/@nahvwz/video/7715675911202311454)
(2026-12-05). Adds the "Quests: loot" layer. All three map frames are in the night or tilted day palettes, so the pins were
placed by hand from the shapes of the Capri peninsula and the island off Bobcat Bight; the shipwreck pin is rough.

Seventh batch: [swervykillz2 on TikTok, "best free bulletproof car"](https://www.tiktok.com/@swervykillz2/video/7718093048118398221)
(2026-12-11) and [gta6blackout on TikTok, "3 secret bulletproof cars"](https://www.tiktok.com/@gta6blackout/video/7716611216772304159)
(2026-12-07). The Stockyard Windsor was matched automatically; the Stallion and Peacock Estates pins were placed by hand.
gta6blackout's second car is the Ambrosia Hellcat already on the map.

Eighth batch: [jaywayygaming on TikTok, "6 secret legendary item locations"](https://www.tiktok.com/@jaywayygaming/video/7715128724139658527)
(2026-12-03), [uncovergta on TikTok, "secret DeLorean"](https://www.tiktok.com/@uncovergta/video/7717434675882396942) (2026-12-09)
and [gta6_fever1 on TikTok, Karin Contender](https://www.tiktok.com/@gta6_fever1/video/7714890977936297246) (2026-12-03).
All pinned from the map frames. jaywayygaming's Little Friend spot lands within 20 px of the existing Ocean Beach pin.

Ninth batch: [thiz_ohyja on TikTok, Chameleon Nissan Skyline](https://www.tiktok.com/@thiz_ohyja/video/7715040456320568607)
(2026-12-03). Night-palette map, pinned by hand.
[1deflay on TikTok, lifted dually truck](https://www.tiktok.com/@1deflay/video/7715027962223004942) (2026-12-03), pinned by hand,
and [oll_ms on TikTok, "un-openable door" secret room](https://www.tiktok.com/@oll_ms/video/7718161228970888470) (2026-12-11), matched automatically.

Tenth batch: [oll_ms on TikTok, "secret criminal compound hiding $250,000"](https://www.tiktok.com/@oll_ms/video/7718540540341439766)
(2026-12-12). Placed by hand on the Bonanza jetty from the pause-map frames.

Eleventh batch: [1deflay on TikTok, "fastest truck in GTA 6"](https://www.tiktok.com/@1deflay/video/7716375735325297933)
(2026-12-07), matched automatically (offset ~23 px so it does not sit on the DeLorean pin).

Twelfth batch: [gta6clipping2 on TikTok, "permanent max health + $20,000 in one spot"](https://www.tiktok.com/@gta6clipping2/video/7717816924524055821)
(2026-12-10) and [wclipzpbx1 on TikTok, "legendary shotgun locked in hell"](https://www.tiktok.com/@wclipzpbx1/video/7714382821871127828) (2026-12-01), both pinned by hand.

Thirteenth batch: [hazardoushdtv on TikTok, "3 of the Best Hidden Weapons in GTA 6"](https://www.tiktok.com/@hazardoushdtv/video/7718106480557215006)
(2026-12-11): the Kalinga pistol matched from the map frames; its SMG (La Perle) and sniper (Crystal Palms roof) were already pinned and got it as a second source.

Fourteenth batch: [jjfocusgta on TikTok, "5 SECRET Legendary Item Locations in GTA 6"](https://www.tiktok.com/@jjfocusgta/video/7718391676816919810)
(2026-12-12): the dragway Elegy matched from the map frames, the Hamlet trailer and the Vespucci garage placed by hand; its Draper Island container and Stockyard gold Windsor were already pinned and got it as a second source.

Fifteenth batch: [schlayerr on TikTok, "This is EVERY Scoop Container Car in GTA 6!"](https://www.tiktok.com/@schlayerr/video/7718402193748921631)
(2026-12-12): 17 Scoop container vehicles. Fourteen matched automatically from the pause-map frames (with a matcher that masks the map's fog and tries several scales), nine of them on two or more agreeing frames; Draper Island top, Draper Island quay and Lummox County placed by hand.

Sixteenth batch: [mrroflwaffles on TikTok, "ALL *BULLETPROOF* cars in GTA 6"](https://www.tiktok.com/@mrroflwaffles/video/7720644170737601814)
(2026-12-18): the Grayson SWAT truck placed from the night pause map (one frame matched, checked by eye); the Devil's Rope Gauntlet, Stockyard Windsor, Emancipator Stallion (code 120113) and Peacock Estates Zorusso were already pinned and got it as a second source.

Seventeenth batch: [uuser8887757288070 on TikTok, "I Turned a Bulletproof Supercar Into the Batmobile (Maxed Off-Road Zorrusso Build)"](https://www.tiktok.com/@uuser8887757288070/video/7720687930599034125)
(2026-12-18): no new pin. A third source for the Peacock Estates Zorusso, with a build tip; its map frames and the sixteenth batch's matched together, so that pin moved 24 px and is now matched.

Eighteenth batch: [hazardoushdtv on TikTok, "5 Best Legendary Vehicles in GTA 6"](https://www.tiktok.com/@hazardoushdtv/video/7720805368913317150)
(2026-12-19): the tree-hung Carbon RS and the VCIA Love Fist hangar matched automatically, the weed-grow Sand King placed by hand; its Peacock Estates Zorusso was already pinned and got it as a fourth source.

Nineteenth batch: [ytlukeyy on TikTok, "Top 3 No Tracker GTA 6 Cars"](https://www.tiktok.com/@ytlukeyy/video/7718903751217532182)
(2026-12-13): three new no-tracker cars. The Vice Beach Porsche and Panos Plaza BMW matched on one frame each; the Vespucci Island SF90 placed by hand from a tilted map. None repeated an existing pin (the Penumbra FF on Vespucci Island is a different car and house).

---

## Upstream: LiveBlip

An unofficial, interactive map of Leonida in GTA VI, live at https://liveblip.com. Runs in the browser on desktop and mobile.

The site is static: no build step, no server. Serve the repository root with any web server
(`python3 -m http.server`) or publish it as it is.

## What it does

- Zoomable map built on Rockstar's official printable Leonida map.
- Search across place names (`data/places.json`) and layer points (`data/points.json`).
- Grid squares A–M / 1–9 and a scale in miles, both taken from the map's own grid and legend.
- "My position": a marker you set by hand. Stored in your own browser only.
- Layers for hidden missions, money, easter eggs, trivia, collectibles and shops, with a spoiler switch.
- Shops and services (gun stores, Pay 'n' Spray, mod shops, garages so far) with exact positions. They appear once the map is zoomed in
  and each layer can be switched off.
- Found-tracking per point, a "Hide found" filter and a shareable link per point (`#point-id`).
- Link devices: the position marker is shared between a computer and a phone through a six-character code.
  It runs peer-to-peer over WebRTC (PeerJS and its public signalling server); nothing is stored on a server.

Not built yet: live position (reading the in-game minimap) and platform choice.

## Rule: no point without a source

Every point in `data/points.json` must trace back to a published source. The site does not show
points without one, and `python3 scripts/check_points.py` rejects them.

```json
{
  "id": "short-unique-id",
  "title": "Title",
  "category": "mission | money | easter_egg | trivia | collectible | shop | other | gun_shop | pay_n_spray | mod_shop | garage | clothing | tattoo | hair",
  "text": "What the source says. Nothing beyond the source.",
  "place": "A name from data/places.json",
  "x": 3668, "y": 3913,
  "status": "confirmed | unconfirmed",
  "spoiler": false,
  "source": { "name": "Publisher", "url": "https://…", "quote": "The passage that supports the point, verbatim." },
  "added": "2026-11-20"
}
```

- `x`/`y` are pixels in the cropped map image (5378 × 7502). Set them only when the exact spot is documented.
  Without `x`/`y` the point sits at the place name in `place` and is shown as "the area", not an exact spot.
- `precision: "map"` marks a position read from a screenshot of the in-game map: the screenshot is matched to this
  map image automatically and the icon's pointer is converted to map pixels (a pixel or two of error).
- `status` is `confirmed` only when an established source has verified the find in the released game.
  Rumours, leaks and trailer readings are not added at all.
- `spoiler: true` hides the point until the visitor turns on "Show spoilers".
- Do not copy other sites' marker collections. Individual facts with their own source are fine.

## The map image

`tiles/` is cut from Rockstar's own download ("Leonida Map – Printable" at rockstargames.com/VI/downloads).
Rebuild with `python3 scripts/build_tiles.py Leonida_Map_Poster_Printable.jpg` (needs Pillow).
Zoom levels 4 and 5 are that same image upscaled with [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) so it
stays sharp when zoomed in: `python3 scripts/upscale_tiles.py path/to/realesrgan-ncnn-vulkan.exe` (needs
opencv-python-headless and numpy). Upscaling sharpens edges and lettering; it adds no real detail.
The names in `data/places.json` are read off the same map; each coordinate is the centre of the label.

The map image belongs to Rockstar Games. This is a fan project with no connection to
Rockstar Games or Take-Two Interactive.

## Other

- Map engine: Leaflet 1.9.4 (`vendor/leaflet`, BSD-2 licence).
- Device linking: PeerJS 1.5.4 (`vendor/peerjs`, MIT licence), loaded only when linking is used.
- `scripts/make_preview.py` builds a single-file copy of the page for previews.
- `scripts/make_thumbnail.py` renders the link-preview image (`icons/thumbnail.jpg`) from the app. Needs Playwright and Chrome.
- `scripts/mapshots.py` reads shop positions out of screenshots of the in-game map (needs `opencv-python-headless` and `numpy`).
