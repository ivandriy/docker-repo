# Plex: TheTVDB to TMDB migration plan

Checked 2026-12-11. Draft: nothing has been changed yet.

## Why

Plex stopped pulling metadata from TheTVDB on 2026-12-03 ([Plex announcement](https://forums.plex.tv/t/upcoming-change-thetvdb-metadata-support-ending-on-december-3rd/946215)). What's already in the library stays. A show still on a TheTVDB episode order is frozen from then on: no new episodes, air dates or corrections. TMDB has no DVD or absolute orders. Plex has said it will support TMDB "episode groups" for those, with no date.

Sources: the [r/PleX guide](https://www.reddit.com/r/PleX/comments/1y67qh7/tvdb_tmdb_migration_a_struggle_and_a_guide/) (text pasted by the user; its author migrated 1,120 shows), plus [TechSpot](https://www.techspot.com/news/114659-plex-thetvdb-failed-reach-deal-carefully-sorted-libraries.html), [Archyde](https://www.archyde.com/plex-ends-thetvdb-metadata-support-dec-3-tmdb-episode-groups-not-ready/), [free-codecs](https://www.free-codecs.com/news/plex-is-dropping-thetvdb-on-december-3-how-to-keep-your-tv-shows-updated.htm) and the [UMTK 2026.11.24 release notes](https://github.com/netplexflix/Upcoming-Movies-TV-Shows-for-Kometa/releases/tag/2026.11.24).

## Where TMDB differs from TheTVDB (from the guide)

1. **Movies aren't episodes.** TheTVDB lists some movies as specials (The Simpsons Movie, Serenity, Bandersnatch). TMDB doesn't, so they become unmatched specials.
2. **Some specials don't exist** on TMDB (the South Park pandemic specials, the Parks and Rec reunion).
3. **Two-part episodes.** TheTVDB lists the Friends and Lost double finales as two episodes and TMDB as one, which leaves an extra unmatched file.
4. **Anthologies are split.** TheTVDB has The Haunting as one show with two seasons. TMDB has Hill House and Bly Manor as separate shows (same for Monster, The Terror, Cunk on…, Jury Duty).
5. **Season 0 numbering** is arbitrary and differs between the two.
6. **TMDB can have more episodes than TheTVDB.** Plex can't show those as missing, and neither can Sonarr, which counts by TheTVDB.

## The rule the guide uses, applied to our library

| Show | Action |
|---|---|
| Ended, and its specials, order or seasons differ on TMDB | Set the show's ordering to **TheTVDB (Aired)** (or DVD) and lock it. Its metadata is frozen, but nothing about an ended show changes much. |
| Ended, matches TMDB | TMDB. |
| Ongoing, matches TMDB | TMDB. |
| Ongoing, differs | TMDB, then fix the unmatched episodes (Phase 3). Otherwise new episodes stop showing up. |
| Ongoing anime, or ongoing DVD/absolute order | Stays on TheTVDB until episode groups ship. Check new episodes by hand. |

**Not taking the NFO route.** The guide mentions having Sonarr or TinyMediaManager write TheTVDB `.nfo` files for Plex to read. Even the author didn't trust it long term, and Plex's built-in NFO support isn't confirmed for our PMS version. Revisit only if the anime/absolute list turns out to be long.

## What in this repo is affected

| Piece | Where | Affected? |
|---|---|---|
| Plex `Series` library | Beelink, `portainer/plex` (`linuxserver/plex`, `VERSION=latest`, Watchtower off) | **Yes.** This is the migration. |
| Plex `Movies`, `Mults` | same | No. Movie libraries already use TMDB. Check that `Mults` has no TV shows in it. |
| Sonarr | NAS, `portainer/media` | Its own data is unaffected (still TheTVDB). **But it owns the file and folder names**, so the guide's fixes that rename, merge or move files go against Sonarr. See Phase 3. |
| Kometa `Series` collections and overlays | Beelink, `portainer/kometa` | **Check.** Kometa matches shows by the IDs Plex holds. Shows added after 2026-12-03 may have no `tvdb://` ID, so lists that resolve to TVDB IDs (`imdb`, `golden`, `emmy`, `ribbon`, `streaming`) may miss them. `kometateam/kometa` is unpinned under Watchtower, so upstream fixes come in on their own. |
| Maintainerr | NAS, `portainer/media` | **Check.** Report-only. It links Plex shows to Sonarr by TVDB ID. |
| Sonarr "Plex Watchlist" import list | Sonarr UI | **Check.** It may get no TVDB ID for shows added after the cutoff. |
| Bazarr, Homepage, Home Assistant Plex integration, ImageMaid | | No. |

## Decisions to make before starting

1. **Anime.** Is there any in `Series`? Ongoing anime stays on TheTVDB order for now.
2. **Movies that TheTVDB lists as specials** (the guide's Simpsons case) in ongoing shows: move them to `Movies` and let Radarr own them, or leave them unmatched in the show? Recommended: move only the ones you care about.
3. **Two-part episodes in ongoing shows:** Plex's `- pt1`/`- pt2` file naming, or skip them. Merging the files with MKVToolNix (the guide's other fix) isn't an option here because Sonarr would see two missing episodes and download them again.

## Phase 0: safety

1. Update Plex Media Server: restart the `plex` stack (`VERSION=latest` installs the newest PMS on start; Watchtower doesn't touch it). Note the version.
2. Back up the Plex database: a manual copy of `Plug-in Support/Databases` from `${VOLUME_DATA}/plex`, with Plex stopped.
3. Keep the last Kometa run report (`config/logs`) as a baseline of how many Series items each collection and overlay matched.

## Phase 1: inventory (read-only)

A script that I write, run on the LAN, using the Plex API (`PLEX_TOKEN`), the TMDB API (Kometa's key) and the Sonarr API. It writes one row per show in `Series`:

- status (ended or continuing) from Sonarr;
- the show's ordering setting and whether it differs from the library default (the guide's "custom ordering" list, like Firefly on DVD order);
- the external IDs Plex holds (`tmdb://`, `tvdb://`, `imdb://`);
- season 0 episodes in Plex and on TMDB (the guide's "specials" list);
- per season, episode counts in Plex compared with TMDB, flagging seasons where TMDB has fewer episodes (two-parters, missing specials) or more (episodes Sonarr will never fetch);
- whether TMDB has episode groups for the show (a possible stand-in for DVD or absolute order).

Each row gets an action from the rule table above. Done when the table is in this folder and you've reviewed it.

## Phase 2: switch

1. Apply the per-show locks first: ended shows that differ get TheTVDB (Aired/DVD) explicitly, and so does ongoing anime. Shows with their own ordering keep it when the library default changes.
2. `Series` > Edit > Advanced > Episode ordering: **The Movie Database**. Plex refreshes the library.
3. Don't use "Fix Match" unless a show matches the wrong title. A refresh keeps watch history, collections and labels.

## Phase 3: fix the unmatched episodes

1. Find them in Plex: `Series` library > change the view from "TV Shows" to "Episodes" > filter **Unmatched**.
2. For each, by cause:
   - **Season 0 numbering:** edit the episode number in Plex to TMDB's and lock the field. This only changes Plex's data; the file keeps Sonarr's name.
   - **Two-part episodes:** per decision 3. With `- ptX` naming, also turn off "Rename Episodes" for that series in Sonarr or it will rename the files back. Otherwise leave them unmatched.
   - **Movie as special:** per decision 2.
   - **Anthology split** (Hill House / Bly Manor): an ongoing case would need the season moved into its own folder and its own Sonarr series. If the show has ended, lock it to TheTVDB in Phase 2 instead. The guide also says Monster doesn't match on TMDB yet, so lock it to TheTVDB.
3. Seasons where TMDB has more episodes (from the Phase 1 table): look these up by hand. Sonarr won't find them because it counts by TheTVDB.
4. Check: an ongoing TMDB show shows its next episode with an air date, and watched marks are unchanged.

## Phase 4: tools around Plex

1. **Kometa:** after the next scheduled run, compare the Series counts with the Phase 0 baseline and check the log for "not found in Plex" or TVDB lookup errors. If new shows are missing, check Kometa's release notes before changing config.
2. **Maintainerr:** open each Series rule and check that a show added after 2026-12-03 is still evaluated.
3. **Sonarr Plex Watchlist:** add a test show to the Plex watchlist and check that Sonarr picks it up.

## Optional: TMDB ID in Sonarr folder names

Change the Series Folder Format to include `{tmdb-{TmdbId}}` next to the TVDB ID, so Plex matches on TMDB directly. Apply it to new series only at first. Renaming existing folders makes Plex rescan every show, so test on one show and check that watch history survives.

## Later

- When Plex ships TMDB episode groups: move ongoing anime and DVD-order shows using the episode-groups column from Phase 1.
- Shows locked to TheTVDB stay frozen. Recheck the ended-but-locked ones if they get revived.
