# Workshop optimization: what moves downloads

Running log of what we have learned about getting Steam Workshop
subscribers for a mod, from four Victoria 3 mods. Goal: enough checked
material to publish an article on optimizing a mod for Workshop downloads.

**Rules for adding a learning.** Every entry names its source (sheet tab and
row, file, URL, with the date read) and says how strong it is:

- **Measured**: read directly from data we hold.
- **Inferred**: a pattern in the data with no direct test.
- **Hypothesis**: a plausible idea not yet tested. Say what would test it.

A learning that a later reading contradicts gets corrected here, not deleted:
the wrong turn is useful material for the article.

Main data source: Damien's sheet "Mod subscribers daily"
(https://docs.google.com/spreadsheets/d/161htiOAsVwNh18_1O7H3oWu1GGeOw2PPTWF0HiThJVc),
one tab per mod, one row per day at noon Pacific since 2026-09-11, filled by the
routine described in [workshop-stats.md](workshop-stats.md). "Sheet, Smart
treaties 11/24" below means that tab, the row dated 11/24.

## What Steam lets you measure

- **Measured.** The item page shows three cumulative numbers and Steam keeps no
  public history; a reading not written down is lost. Source:
  [workshop-stats.md](workshop-stats.md) (the `/filedetails/stats/` subpath 404s).
- **Measured.** The key-free Web API (`ISteamRemoteStorage/GetPublishedFileDetails`)
  also returns `lifetime_subscriptions`, `lifetime_favorited` and `time_updated`,
  so churn (lifetime minus current subscribers) is measurable. Smart Treaties
  on 2026-11-25: 4,571 current, 4,833 lifetime. Source: API call 2026-11-25.
- **Measured.** The API's `views` is the stats page's "Total Unique" visitors.
  On 2026-11-25 the QoL Essentials collection's stats page showed 111 total
  unique visitors and the API returned `views` 111 the same day. It also
  continues the sheet's hand-read page values smoothly. Source: Damien's
  screenshot of the collection's stats page, 2026-11-25; API call the same day;
  [workshop-stats.md](workshop-stats.md).
- **Measured.** The author-only stats page also has a daily chart ("Daily item
  action data"), which the API does not give. For the collection it read 42,
  25, 40 and 4 (so far) for 11/22 to 11/25, summing to the 111 total, so it
  appears to be unique visitors per day. Source: same screenshot.
- **Measured. Steam keeps no public timestamp of description or title
  edits.** The "Change Notes" page lists only uploads of the mod itself (Smart
  Treaties: 10/6, 10/16, 11/5, 11/15, 11/19). The API's `time_updated` does not
  move on a description edit: Damien changed Smart Treaties' Chinese first line
  on 2026-11-25 about 6 PM PT and `time_updated` still read 11/19 9:17 PM
  afterwards. The Wayback Machine has no snapshots of the pages. So the dates of
  page edits exist only where we log them (the sheet's Events tab). Source:
  https://steamcommunity.com/sharedfiles/filedetails/changelog/3814823352 and
  the API, both read 2026-11-25; Wayback CDX query the same day.
- **Measured.** Steam gives no traffic source and no visitor language. Every
  channel effect below is read from day-level timing, so anything that happens
  on the same day is confounded.

## Where visitors come from

- **Measured. The "Most Popular" browse view (past three months) is the main
  channel.** Smart Treaties reached its first screen on 2026-10-30 and daily
  visitors went from 35 (10/29) to 100 (10/30) and 138 (10/31). Source: sheet,
  Smart treaties 10/29 to 10/31, column G, and the 10/30 comment "enters most
  popular first screen". [marketing-plan.md](marketing-plan.md) gives "35 to
  106"; the sheet reads 100 for 10/30 as of 2026-11-25.
- **Measured. Rank and daily visitors on the same day**, 2026-11-24: Smart
  Treaties rank 4, 208 visitors; Build All rank 32, 24; Smart Notifications rank
  85, 11. Source: sheet, each tab's 11/24 row, columns G and K.
- **Measured. New items get a separate boost.** Reorder Research Queue had 147
  visitors on 11/24 while ranked 132 in Most Popular, more than Build All at
  rank 32. It was in the hub's "Items / In the past week" carousel, which is the
  top 20 of `browsesort=trend&days=7` and favours items with votes relative to
  their own history. Source: sheet, Reorder research 11/19 (comment "enters the
  top weekly (rank 18)") and 11/24; carousel check 2026-11-18 in memory
  `v3-workshop-growth-facts`.
- **Inferred, strong. The Most Popular (3 months) list counts only votes cast
  in the last 90 days, so launch votes expire 90 days after launch.** There is
  no creation-date gate (an item 210 days old sits at rank 39), but at equal
  lifetime votes, items over 90 days old rank far lower: with 20 to 39 votes,
  median rank 47.5 under 60 days old and 195 over 90; with 10 to 19 votes, 106.5
  against 197. Only 5 of the top 60 are over 90 days old. Our launch bursts
  expire on these dates: Smart Notifications 12/9 to 12/20, Build All 12/17 to
  12/24, Smart Treaties 2027-01-04 to 01-15. **Test:** Smart Notifications'
  column K from 12/9; a fall past 100 with no change on our side confirms it.
  Source: the list's first 300 items with their embedded `time_created` and
  `total_votes`, fetched 2026-12-02,
  [workshop-snapshots/most-popular-90d-2026-12-02.csv](workshop-snapshots/most-popular-90d-2026-12-02.csv).
- **Measured. Rank to daily visitors, all four mods, 11/16 to 12/2:**
  visitors ≈ 481 × rank^-0.78 (n=54, R² 0.92; Reorder Research Queue only from
  11/30, after its weekly-list boost). That predicts about 81 a day at rank 10,
  34 at rank 30, 14 at rank 100. The top is flatter than the fit: Smart Treaties
  averaged 242 a day on its 12 days at rank 3 and 302 on its 2 days at rank 1
  (+25%, the fit says +136%). Smart Notifications runs 1.23x the fit and Build
  All 0.87x, so some traffic comes from elsewhere. Source: sheet, each mod tab,
  columns G and K, 11/16 to 12/2.
- **Measured.** On 11/30 three of our mods jumped at once (Build All 35 to 23,
  Smart Notifications 91 to 61, Reorder 71 to 46) with no change on our side,
  consistent with other items' votes expiring. Visitors moved less than the fit
  predicts: Build All 27.6 to 31.0 a day, Smart Notifications 18.9 to 23.3
  (7 days before against 3 after). Source: sheet, columns G and K.
- **Inferred, weak (3 weeks).** Smart Treaties' visitors run above the weekly
  mean in the readings dated Saturday (1.21x) and Sunday (1.11x), below on
  Tuesday (0.84x). A reading covers noon to noon, so "Saturday" is Friday
  afternoon to Saturday noon. Source: sheet, Smart treaties, column G, 11/9 to
  11/28, each day against its centred 7-day mean.
- **Measured. A Reddit launch post brings about 100 to 130 visitors on the day.**
  Smart Treaties 10/6 to 10/7: 130; Build All 9/19: 104. Its larger value is the
  subscribers and ratings that then lift the ranking. Source: sheet, column G of
  those rows; [marketing-plan.md](marketing-plan.md).
- **Measured. A post that goes viral is a different order of size.** Smart
  Notifications' "show population" post (9/14, about 1,500 upvotes and 56k views
  by 9/15) brought 342 visitors that day and 313 two days later. Source: sheet,
  Smart notifs 9/14 and 9/16, comment on 9/14.
- **Measured.** r/victoria3 allows one self-promotional submission per week.
  Source: subreddit sidebar seen through a mirror (rule number unconfirmed),
  memory `v3-workshop-growth-facts`.

## What turns a visitor into a subscriber

- **Measured. Lifetime conversion differs widely between mods**, 2026-11-24:
  Smart Treaties 54%, Reorder Research Queue 41%, Build All 40%, Smart
  Notifications 27%. Source: sheet, column F of each tab's 11/24 row.
- **Hypothesis.** The gap tracks how concrete the promise is in the title and
  first line (a money figure or a click saved, versus "smart" filtering).
  Untested; a title or first-line change on Smart Notifications with the
  others as controls would test it. **Weakened 2026-12-02:** most of the gap is
  launch traffic, see the next entry.
- **Measured. Reddit and launch traffic converts worse than browse traffic,
  so lifetime conversion understates a page.** Net subs per visitor, launch
  window against 11/1 to 12/2: Smart Notifications 26% (viral post, 9/14 to
  9/21) against 39%; Build All 35% against 45%; Smart Treaties 49% against 56%;
  Reorder 41% in its weekly-list week against 59% after. Smart Notifications'
  27% lifetime made its page look weak; its last 7 days read 50%. Compare pages
  on trailing-7-day conversion, not lifetime. Source: sheet, columns G and H.
- **Measured. Against the 276 Most Popular items with 300+ views**, lifetime
  subs per visitor: median 30%, top decile from 48%. Smart Treaties 57% (95th
  percentile), Reorder 48% (89th), Build All 45% (85th), Smart Notifications
  33% (63rd). Unsubscribed share: median 19%; ours 5% to 13%. Source:
  [workshop-snapshots/most-popular-90d-2026-12-02.csv](workshop-snapshots/most-popular-90d-2026-12-02.csv).
- **Measured. Votes per 100 subscribers fall with size and vary 3x among big
  mods.** Median 2.47 for items with 300 to 1,000 lifetime subs, 1.98 for 1,000
  to 3,000, 1.75 for 3,000+. Among the 11 items with 3,000+ subs it runs 1.12 to
  4.01; Smart Treaties is at 1.62, typical for its size (an earlier reading
  against all sizes put it at the 12th percentile, which overstated the gap).
  Same source.
- **Inferred, confounded. A visible rating ask seems to get more votes.**
  Votes per 100 net new subs, 11/18 to 12/2: Reorder 4.09 (its own "Feedback &
  love" section, the ask a bold bullet; the page is short, so it sits close to
  the screenshots), Smart Notifications 2.24 (a plain closing sentence), Smart
  Treaties 1.28 (a clause inside a bug-report sentence), Build All 0.91 (a
  plain closing sentence). Each Chinese page carries the same form as its
  English one (corrected 12/2: a first reading searched English words only
  and missed them). Reorder is also the newest, which inflates its rate; Build
  All and Smart Notifications rest on 2 and 3 votes. **Test running:**
  Reorder's section copied to the other three mods (English, Chinese, the
  unpasted Russian), 2026-12-02; compare votes per 100 net new subs with the
  rates above. Only Smart Treaties has the volume to read it. At the 90-day
  window above, these votes are what holds its rank in January. Source: sheet,
  columns D and L; the `.bbcode` descriptions in the repo.
- **Measured, not attributable. Smart Notifications' conversion rose by about
  15 points in November, but it started before the 11/16 rewrite.** Weekly net
  subs per visitor: 22%, 19%, 23% (readings 10/20 to 11/9), then 38% (11/10 to
  11/16), 38%, 51%. 30 days before the rewrite against the 16 days after: 28.6%
  to 44.6% (z=4.0, real). Build All rose 7.3 points over the same windows, so
  the gap beyond Build All is 5 to 9 points, and at the rewrite date it is
  +5.4 points, which 12 of 37 other cut dates match or beat (placebo). The jump
  fits the week of 11/10 better. Candidates: Damien's earlier live edits (the
  population and mobilized-army bullets went in between 10/6 and 11/16, day
  unknown), the 0.44 update (11/13), and traffic mix as Smart Notifications'
  visitors went from 12.5 to 19.4 a day. Build All's 11/12 re-sync (42.8% to
  47.6%) and Smart Treaties' 11/15 text (53.2% to 58.5%) sit inside the same
  November drift. **Lesson:** a page edit with no logged paste date, on a mod
  with 15 visitors a day, cannot be read; log the day in Events, and read
  against a control mod. Source: sheet, columns G and H; git log of each
  `STEAM_WORKSHOP_DESCRIPTION.bbcode` (rewrite 2b736dd 11/16 13:34, live sync
  c1355b2 14:30; b94b432 11:23 shows the earlier live edits).
- **Measured. Stars appear only from 25 total ratings.** Across the top 180
  past-week Victoria 3 items on 2026-11-18, every item with 24 or fewer ratings
  showed no stars and every item with 25 or more did. Source: memory
  `v3-workshop-growth-facts`; [workshop-stats.md](workshop-stats.md).
- **Inferred. The star score looks like (up + 50) / (up + down + 100)**, with 4
  stars from 0.60 and 5 from 0.80. A positive-only mod therefore needs 150 up
  votes for 5 stars. No counter-example among 617 Victoria 3 items on
  2026-11-18; the formula comes from an unofficial Steam guide. Source:
  [workshop-stats.md](workshop-stats.md), [marketing-plan.md](marketing-plan.md).
- **Measured, too early to read. Smart Notifications went from 3 to 4 stars
  between the 11/30 and 12/1 readings, at its 30th rating** (consistent with
  28 up / 2 down = 0.600). Conversion: 53% ± 9 (11/24 to 11/29, 3 stars) against
  47% ± 14 (12/1 to 12/2, 4 stars), no readable change. Visitors rose 18.3 to
  25.5 a day, but its rank jumped 91 to 61 a day before the stars changed.
  Seeing a 10-point conversion change needs about 390 visitors a side, 18 days
  at its traffic, and launch-vote expiry and the rating-ask paste fall inside
  that window. At 29 up / 2 down (the likely split, it was 26 / 2 on 11/16)
  one more down vote puts it back at 3 stars. **Better test:** the Most
  Popular list carries stars, views and subscribers for 300 items; saved daily,
  every item crossing a star threshold becomes an event (on 12/2, 17 items sat
  at 20 to 24 ratings, about to get stars). Source: sheet, Smart notifs,
  columns G, H, K, L, M; snapshot CSV above.
- **Measured. The browse grid cuts titles above about 438 px wide at 1920
  pixels.** Smart Treaties' title needs 457 px and is cut. Damien kept it
  (2026-11-16). Source: memory `v3-workshop-growth-facts`.

## Links between your own mods

What we did, from git and the sheet: Smart Treaties' description got a "My
other mods" section linking Build All and Smart Notifications (commit d0ab2ea,
2026-11-15 21:45 PT; sheet Smart treaties 11/16 comment "added links to other
mods at the end + new reddit post"). Build All's and Smart Notifications'
sections were written on 11/16 (ddd7cb8, b94b432) and confirmed live on 11/20
([marketing-plan.md](marketing-plan.md)); the exact paste date is unknown.
Reorder Research Queue was added to every mod's section on 11/18 around noon
(3f74c3e) and has its own section linking the other three. Since then every
mod links every other one.

- **Measured, upper bound. The links moved at most about 4% of Smart
  Treaties' visitors to the two older mods.** Build All plus Smart
  Notifications went from 44.0 to 55.2 visitors a day between the weeks of
  11/9 and 11/16 (+11.1), against +3.9 the week before. Smart Treaties had 276
  visitors a day that week, so the whole rise is 4.0% of them, and 2.6% beyond
  the previous week's trend. Both mods' Most Popular ranks got worse over the
  same weeks (Smart Notifications 75 to 85, Build All 27 to 32), so the rise
  did not come from ranking. Source: tab "Cross-links test" in the proposal
  copy, rows 6 to 17, built 2026-11-25 from the mod tabs' columns B and G;
  ranks from column K, 11/16 and 11/24.
- **Measured, upper bound. For small mods that is a large relative gain.**
  Their combined net new subscribers went from 17.3 to 25.0 a day (+7.7,
  against +3.0 the week before): up to 45% more, or 27% beyond the trend.
  Smart Treaties alone gained 165.6 a day that week, so for the total it is a
  few percent. Source: same tab, columns I and J, row 18; Smart Treaties from
  the sheet, Smart treaties 11/16 to 11/22, column H.
- **Caveat.** The 11/16 Reddit post sent its readers to Smart Treaties' page
  in the same week, and Smart Notifications got its Chinese page at an unknown
  date after 11/16. Both inflate the upper bound. Steam reports no referrers,
  so this cannot be split further.
- **Hypothesis.** A link carries the most when it sits on the page with the
  most traffic and points at mods that page's visitors want too: Smart
  Treaties' visitors are economy players, and Build All is the closest match.
  Untested.

## Collections

- **Measured. Steam already shows your own collection on each item's page**
  ("In 1 collection by" the author, with a "See all N collections" link), with
  no description change. Source: live pages of all four mods, read 2026-11-25.
- **Measured. Players put the mods in their own collections at different
  rates:** collections including each mod, hidden ones included, 2026-11-25:
  Smart Treaties 98, Build All 25, Smart Notifications 8, Reorder Research
  Queue 7. Per 1,000 subscribers on 11/24: 21.9, 27.4, 13.7, 27.8. Source:
  each item page's "See all N collections" link; ratio in tab "Cross-links
  test", rows 20 to 24.
- **Measured.** "QoL essentials: best Quality of Life mods"
  (https://steamcommunity.com/sharedfiles/filedetails/?id=3844524545) was
  created 2026-11-22 17:24 PT, holds the four mods plus "Construction Queue:
  Multi-Select & Drag" (another author, 237 subscribers), and had 111 views and
  0 subscriptions on 2026-11-25. Source: Web API GetPublishedFileDetails and
  GetCollectionDetails, 2026-11-25. Whether "Subscribe to all" counts toward a
  collection's `subscriptions` is unknown.
- **Measured.** 11/26 to 12/2 the collection drew 216 visitors (31 a day, more
  than Smart Notifications' whole traffic) and still 0 subscriptions. Source:
  sheet, QoL collection, column G.

## Translated Workshop pages

Steam lets an item carry a title and description per language; a viewer sees
the one matching their Steam client language (`?l=schinese` serves the Chinese
one). Source: live item pages, checked 2026-11-16 and 2026-11-25.

- **Measured. No effect of the Chinese page on Smart Treaties could be
  separated from noise.** Chinese went live around 2026-11-12. Over 11/12 to
  11/15, Smart Treaties' conversion rose 3.2 to 9.4 points depending on the
  window, but it was already rising before 11/12 (the same comparison cut at
  11/6 to 11/11 gives +3.1 to +8.7 points). Against Build All (never
  translated), the gap ranges from 3.3 to 10.9 points, and the same comparison
  gave gaps at least as large in 4 of 23 windows with no translation change. Visitors rose on all mods those days,
  so no traffic effect either. Source: tab "Chinese test" in the proposal copy
  https://docs.google.com/spreadsheets/d/1m_X8qzF8RKoiW4ZCvfc3aBL3SWQXZAvYdy4lxsUcmn0,
  built 2026-11-25 from the sheet's columns B, G, H.
- **Measured.** If the whole 9.4-point rise came from Chinese-speaking
  visitors making up 22% of traffic, they would have had to convert at about
  93%, against about 50% before. So most of the rise was something else.
  Source: same tab, computed 2026-11-25.
- **Measured.** 0 of 46 Workshop comments across the four mods contain
  Chinese, Japanese, Korean or Cyrillic characters. Those players may comment
  elsewhere.
  Source: Steam comment threads, read 2026-11-25.
- **Measured. Steam-wide language shares, October 2026:** English 39.0%,
  Simplified Chinese 22.0%, Russian 10.1%, Spanish (Spain) 4.8%, Portuguese
  (Brazil) 4.5%, German 2.9%, Japanese 2.5%, French 2.4%. These cover all Steam
  users, not Victoria 3 players, and swing a lot month to month (Simplified
  Chinese moved 9.4 points from September). Source: Steam Hardware & Software
  Survey, read 2026-11-25. No Victoria 3 split was available: the reviews API
  redirected, and the review histogram returned the same 48,997 total for every
  language.
- **Hypothesis, test running.** A Russian page on Smart Treaties alone, with
  the other three mods as controls. Detecting a 4-day effect smaller than about
  10 points is unlikely, so read it over two weeks with the same placebo check.
  See "Open tests".

## Open tests

| Test | Live from | Controls | How to read it | Status |
|---|---|---|---|---|
| Russian title and description on Smart Treaties | paste date, in the sheet's Events tab | Build All, Smart Notifications, Reorder Research Queue | "Chinese test" tab method: 7 and 14 days before vs after, plus the placebo rows. The Chinese page's first line changed on 11/25 (Events), so start the before window after 11/25 | description ready in `smart_trade/STEAM_WORKSHOP_DESCRIPTION.russian.bbcode`, not pasted |
| Cross-links between the mods ("My other mods") | 2026-11-16 to 11-20 | none clean (all four changed together) | "Cross-links test" tab: at most 4% of Smart Treaties' visitors, not separable from the 11/16 Reddit post | read 2026-11-25 |
| Launch votes expire from Most Popular after 90 days | 2026-12-09 (Smart Notifications' launch + 90) | Build All (expires 12/17), Smart Treaties (01-04) | each tab's column K; a Smart Notifications fall past 100 by 12/20 with no change on our side confirms it | watching |
| Reorder's "Feedback & love" rating ask on all mods | paste date, in the sheet's Events tab | none (all change); each mod against its own 11/18 to 12/2 rate | votes per 100 net new subs (columns L and D): Smart Treaties 1.28, Smart Notifications 2.24, Build All 0.91; only Smart Treaties has the volume | drafted 12/2 in each mod's `.bbcode`, not pasted |
| QoL Essentials collection link at the bottom of each mod | paste date, in the sheet's Events tab | the collection's own views before the paste | collection visitors per day, tab "QoL collection" (daily routine from 11/26; 11/22 to 11/24 from the stats page chart in the Comment column) | not pasted; wait for a few days of baseline |
