# Leonida Side Quests (fork of LiveBlip)

This repo is **jeanclawd/gtavi-map**, a fork of eeebuilds/gtavimap. It is published by **GitHub Pages via `.github/workflows/pages.yml`** on every push to `main` (the workflow stamps `sw.js` VERSION with the commit ID)
(https://jeanclawd.github.io/gtavi-map/), not by Vercel. Report to the owner in English. The fork's own work is the
side-quest layer: `data/quests.json` (same schema as points + `done`), the `#quests` panel and `quest_*` CATS (gun, ride, loot) in
`js/app.js`. To log progress, set `"done": true` in `data/quests.json` and update the quest-log table in `README.md`.
The upstream notes below describe LiveBlip; the Vercel, liveblip.com and Swedish-reporting parts don't apply here.

### One pin per item: merge repeat sources

Many videos show the same vehicles and loot (bulletproof cars, legendary weapons, Scoop containers). **Never add a
second pin for an item that is already on the map**; append the new video as a source on the existing quest instead.

- **Before drafting, check every item the video shows** two ways: by name and by position. Names drift between
  videos and transcripts (Zoruso / Zorusso, "Horner's" / Hauners, "pain spray" = Pay 'n' Spray), so search for
  several spellings, the place, and any code. Titles are often generic ("Supercar with bulletproof wheels"), so also
  check every pin within ~150 px of the new position.
- **Same item** = same vehicle or weapon at the same building or spot. Two videos may place it up to ~50 px apart.
  A same-model vehicle somewhere else (another garage, another container) is a different item and gets its own pin.
- **To merge**, append to the existing quest's `source.note`:
  `Second source: <uploader> on TikTok (<canonical URL>), "<verbatim quote from its transcript>"` (then "Third source", and so on).
  Keep the first `source.name` / `source.url` as they are. Add to `text` only facts the new video adds (a code,
  a price, a build tip), and say they come from another video.
- **Better position:** if the new frames match on the official map and the old pin was placed by hand (no
  `precision`), move it to the agreeing matches, set `"precision": "map"`, and say in the note how far it moved and why.
- A video with nothing new still gets a batch paragraph in README.md that says which pins it was added to. It gets no
  quest-log row.

---

# LiveBlip

Unofficial interactive map of Leonida (GTA VI) at https://liveblip.com. A static site: no build step, no server.
Read `README.md` for what the site does and for the `data/points.json` schema.

## Working agreements

- The site, code and comments are in English. Report to the owner in Swedish.
- **A push to `main` goes straight to production** (Vercel deploys it to liveblip.com). Test first.
- "Looks good" is not verification. Before reporting something as done: run `python3 scripts/check_points.py`,
  load the page in a browser at desktop and phone size (Playwright is available), and check the live site after the push.
- Keep the "unofficial fan map, not affiliated with Rockstar Games or Take-Two" notice on the page.

## Rules for map data

1. **No point without a source.** Every point carries a source link and the passage that supports it. Nothing from
   memory, no rumours, leaks or trailer readings. `scripts/check_points.py` enforces the schema.
2. **Positions come from the in-game map**, read out of screenshots with `scripts/mapshots.py`. Screenshots may be
   the owner's own or ones the owner downloaded by hand.
3. **Do not get around bot checks or paywalls**, and do not copy another site's marker database. If a site answers
   with a challenge page, stop and tell the owner.
4. A point without an exact position sits at a place name and is shown as "the area". Do not guess coordinates.
5. Mark a point `unconfirmed` when its only source is weak, hedged, or sources disagree. `spoiler: true` for story content.

## Layout

- `index.html`, `css/app.css`, `js/app.js`: the whole app. Layers are defined in `CATS` at the top of `js/app.js`.
- `data/places.json`: place names read off the official map. `data/points.json`: everything shown in the layers.
- `tiles/`: the map image (Rockstar's printable Leonida map, cropped to 5378 x 7502, zoom 0-3). Rebuild with `scripts/build_tiles.py`.
  Zoom 4 and 5 are the same image upscaled with Real-ESRGAN (`scripts/upscale_tiles.py`): sharper, but no added detail.
  `tiles/surround/` holds four strips that carry the poster's sea colour on past its edges (`scripts/build_surround.py`);
  `js/app.js` lays them and a continuation of the poster's grid around the map so the page reads as one sheet.
- `scripts/mapshots.py`: matches a pause-map screenshot to the map image and converts icon positions to map pixels.
  `scripts/icon_templates/` holds one 27 x 27 icon per category; cut new ones with `--cut`.
- `vendor/`: Leaflet and PeerJS. `vercel.json`: redirects to liveblip.com and tile caching.

## State on 2026-11-20

Live: map (sharp to full zoom since the upscaled levels 4-5), place search, 44 sourced finds (area-level positions), shops with exact positions (23 of 24 gun stores,
16 of 19 Pay 'n' Sprays, 10 of 14 mod shops, 7 of 12 garages; all but the gun stores named), shop layers that appear
when zoomed in, found-tracking, a link per point, and device linking (peer-to-peer through PeerJS's public server).

Open, roughly in the owner's order of interest:

1. **More shops.** Missing: Pay 'n' Spray Key Lento, Grayson, Millport; garages Vela Rota Drive, Persistence Road,
   Wyatt Motors, Bonita Court, Store n' Bolt; mod shops Lowballers Customs, Rideout Customs, Stockyard Speedshop,
   Ledford Motorcycle Workshop; 1 gun store and names for the gun stores; all clothing, tattoo and hair stores.
   PowerPyx's guide pages show one in-game map screenshot per shop with that shop selected in the list; the map
   centres on it and its name shows in the label, so `mapshots.py --selected` gives name and position together.
   PowerPyx sometimes answers with a "One moment, please..." challenge page (the clothing and Ammu-Nation pages, and
   the map images for the shops above did): stop and let the owner download those by hand. Screenshots go in `work/`
   (git- and deploy-ignored); they are PowerPyx's images and are not published.
2. **Live position.** Not started. The idea: the player's console picture reaches a computer (Remote Play or a capture
   card) and the page reads the position from the picture. Needs gameplay screenshots that show the minimap. The
   in-game map matches the site's map closely, so `mapshots.py` is the starting point.
3. **Exact positions for the 44 finds.**
4. **A page per point** so search engines can find them; today the site is one script-driven page.
5. **Accounts / follow a friend.** Needs a real backend. Supabase was planned but the owner's free plan already has
   two projects.
6. **Ads.** Take-Two's policy tolerates non-commercial fan use; ad funding is outside that. The owner knows and has
   not decided. Replacing Rockstar's poster with an own-drawn base map would lower the risk.
7. The redirects in `vercel.json` are temporary (307); make them permanent once the domain is settled.

Hosting: Vercel project `gtavimap` in the team `galaxxyeriks-projects`; `liveblip.com` is registered through Vercel
with auto-renew on.
