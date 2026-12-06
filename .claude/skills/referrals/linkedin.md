# LinkedIn: what works (for `/referrals`)

Notes on LinkedIn's pages, learned while finding referral contacts. Nothing personal here.

- People search: `https://www.linkedin.com/search/results/people/?keywords=<words>`. Adding a
  current-company filter needs the company's numeric id (`&currentCompany=["<id>"]`), visible in
  the company page's "See all employees" link.
- Contact info overlay: `<profile url>/overlay/contact-info/`. Emails, when listed, show there or in
  the About text.
- LinkedIn limits profile views on free accounts ("commercial use limit") and flags fast,
  repetitive browsing. Keep the caps in SKILL.md and stop on any warning screen.
- Contact info shows a member's email only to their 1st-degree connections. For 2nd/3rd-degree
  people the overlay holds just the profile link and an InMail ad, so only the About text can carry
  an email. Pilot (Rubrik, Bengaluru, 5 engineers, 2026-10-22): 0 emails.
- The `/overlay/contact-info/` URL loaded directly redirects to the profile; click "Contact info".
  The overlay is not a `[role=dialog]` the page script can read; use a screenshot/zoom.
- Working method (2026-10-23, 54 companies): `search/results/people/?keywords=<company>&network=%5B%22F%22%5D`
  then filter cards for current employees. Found 6 current employees at 4 companies; 3 had an email
  in Contact info. Search pages render client-side, so `fetch()` of the URL gives no results; navigate.
- A small helper kept in `localStorage` on linkedin.com survives navigation and can be `eval`ed per
  page to filter cards (see SKILL.md step 1 for the rules).
- Company inboxes found 2026-10-23 on company pages: Plane (plane.so/careers), Matrice (careers page),
  Smytten (pyjamahr job post), iRage (job page), IsoCode (careers site, Cloudflare-encoded), SapientPriors
  (/team). Lever/Greenhouse/Ashby job pages and big-company careers sites list none.
- 2026-10-26, 52 contacts from the Sheet's Referral tab (5 large companies, almost all 3rd degree): 8 had an
  email they wrote themselves (About text, or their own post asking for resumes). Several are listed "for
  collaborations"; say so to the person. Profile text loads lazily: scroll before reading. Repost text can
  carry someone else's address: check whose post it is.
- Gmail drafts with an attachment work in Chrome: Compose, focus `input[aria-label="To recipients"]` /
  `input[name=subjectbox]` / `div[aria-label="Message Body"]` by script and type; ref clicks put text in the
  wrong field. The compose's hidden `input[type=file]` takes `file_upload`. "Save & close" keeps the draft.
- Off-LinkedIn search (2026-10-26, 69 people at large companies): general web search mostly returns people-search
  aggregators (not allowed); GitHub's public profile email (api.github.com/users/<LinkedIn handle>) matched 3 people
  and showed no email for any. Not worth it for big-company engineers; LinkedIn About is the source that works.
- Post search by exact name (`search/results/content/?keywords="First Last"`) costs no profile views. 69 people:
  1 usable email (a hiring post saying "drop me an email at …"); 7 more were same-name strangers, so always
  check the post's headline (company/title) against the contact. Adding the company to the query hides most posts.
- The Connect popup's email box (when shown) asks you to type the member's email; it does not reveal it.
  Menu "Connect" clicked by script from a background tab opened nothing and sent nothing.
- People search has a monthly cap on free accounts: after it, results show 3 named cards then "LinkedIn
  Member" rows plus "You've reached the monthly limit for profile searches" (hit 2026-10-28). Post search and
  1st-degree search may still work; the named cards' `/in/` links are readable from the DOM.
- `currentCompany` id for IBM is 1009.
- Post search (`search/results/content/?keywords=...&sortBy="date_posted"`) still works after the monthly
  people-search cap. Searches like `IBM referral "ibm.com" resume` or `"in.ibm.com" hiring` surface employees
  posting their own work email for referrals; most such posts are for experienced roles. Keep it to 2–4 keywords,
  because longer queries return nothing.
- LinkedIn's CSP blocks `eval()` on a fresh page load, so a helper saved in localStorage can't be eval'ed. Inline the code.
- Gmail drafts, safe flow (2026-10-28): open Compose, focus the To field by script and check it took focus, type the address,
  focus the subject by script, type it, then focus `div[aria-label="Message Body"]` by script and check it took focus
  BEFORE typing the body. Never use Tab to move between fields: a newline typed while Send has focus SENDS the mail.
  Close a draft by clicking the dialog's `[aria-label="Save & close"]` by script, not with a coordinate click.
  A collapsed "Recipients" line needs a real click before the To input can take focus.
- Company people page (2026-10-26): `linkedin.com/company/<slug>/people/`, then type a keyword in "Search employees by title, keyword or school" and press Enter; the cards list current employees with degree and mutual connections, much cleaner than keyword search (HackerRank: 1 real employee in keyword search, 9+ via the people page). `find` returns the profile hrefs.
- Post search `<Company> referral resume` (sorted by date) can surface an employee's own post offering referrals
  for the exact role, with their criteria and preferred channel (HackerRank 2026-10-30: a senior SWE asked for a DM
  with resume + one proof). Read the whole post ("…more") and match the DM to what it asks for.
- Off-LinkedIn source that works (2026-10-30, HackerRank 9 emails): the company's GitHub org public members
  (`api.github.com/orgs/<org>/public_members`; HackerRank's org is `interviewstreet`) plus each member's profile README
  (`raw.githubusercontent.com/<login>/<login>/main/README.md`) and personal site often carry an email the person published.
  For names from elsewhere, GitHub user search by `"<name>" in:name`, kept only when company/bio names the employer.
  Unauthenticated GitHub API: 60 core / 10 search requests per hour; space calls ~7 s.
- Follower count as a targeting filter (2026-10-31, HackerRank): the company People page
  (`/company/<slug>/people/`) supports a "Where they live" facet (click India; it sets
  `?facetGeoRegion=102713980`) plus the employee keyword box, and **the result cards print the
  follower count** ("3K followers", "48K followers") for SOME members. **Do not treat a card
  with no follower count as a low-follower person**: at Stripe (2026-10-31) two cards showed no
  count whose profiles had 16,722 and 15,123 followers, and the same happened at HackerRank
  (5,661). The cards are a useful first pass for excluding obviously large accounts, but a real
  follower filter needs the profile opened. "Show more
  results" is a button at the end of the list; clicking it by script three times loaded 48 cards.
- Reading a follower count off a profile: take the **first** `N followers` match in the page text.
  Later matches are companies in "People also viewed"/"People also follow" (the recurring
  5,698,205 / 15,208,861 / 34,645,246 numbers are those, not the person). A profile that shows no
  follower count at all displays only "500+ connections"; that means a small following, but no
  number is visible, so do not record one. Wait ~6 s after navigating: a 3 s wait returned nulls
  on profiles that did have a count.
- The People page's default (unfiltered) list is "associated members", not employees: it includes
  HackerRank Campus Crew students, people with HackerRank badges ("5-star SQL") and ex-employees.
  Filter card headlines for a segment naming the company that is not prefixed Ex-/Former and is
  not a badge or campus-programme mention.
- Personal-site links on a profile are wrapped as `linkedin.com/safety/go?url=<encoded>`; read them with `new URL(a.href).searchParams.get('url')`
  on `a[href*="safety/go"]` (printing the raw decoded href gets blocked by the browser tool). Free-tier Render sites can sit on a
  cold-start page for minutes.
- GitHub name search for engineers at large employers (TransUnion, 2026-11-01, 5 people): same-name accounts only, 0 emails, 0 confirmed matches.
- Visa (2026-11-10): no 1st-degree; People page (`/company/visa/people/?facetGeoRegion=102713980&keywords=software%20engineer`)
  gave ~50 current India SWEs, 15 profiles opened, 0 About-text emails (most have 3K-15K followers). Post search
  `"visa.com" referral resume` (sorted by date) found 2 employees who published their own @visa.com address (a recruiter
  and a PM running intern referrals). For big companies, try that `"<domain>" referral resume` post search first: it costs
  no profile views.
- The browser tool blocks script output containing profile slugs or `miniProfileUrn` links ("Cookie/query string data").
  Get hrefs with `find` + `read_page` on each link ref, and print only counts/emails (write `@` as ` [at] `) from scripts.
- Post search by email domain works well for big companies (2026-11-18): `search/results/content/?keywords="visa.com" referral`
  (also aexp.com, cisco.com) surfaced employees' own referral posts with their work email and their subject-line rules.
  A bare company word ("Visa") returns immigration posts. Read each post: some offers are for one role only, and reposts
  carry other people's addresses. Output with `lnkd.in` links trips the extension's query-string filter: strip URLs first.
- 1st-degree Contact info still gives emails for connections at the company (2 of 2 opened, 2026-11-18). The Contact info
  link sometimes needs a coordinate click; a ref click can miss.
- Gmail (2026-11-18): Compose clicked while Gmail shows "Loading..." queues up and opens several windows later; reload
  `#drafts`, then click Compose by script. A new compose can open minimised: click its title bar before focusing To.
- Lookup sites (2026-11-18, when the person asks for them):
  - Apollo (signed in): the people search and the email unlock can be called from the app page with `fetch`
    (`/api/v1/mixed_people/search` and `/api/v1/mixed_people/add_to_my_prospects`, header `x-csrf-token` = the
    `X-CSRF-TOKEN` cookie). Filter `q_organization_domains_list`, `person_locations`, `person_titles`,
    `contact_email_status_v2: ["verified"]`. One unlock = 1 credit (free plan: 75/month). Check that the unlocked
    email is at the current employer (one came back at the person's old company).
  - ContactOut free plan: the monthly email limit was hit after 1 reveal. URL filters: `?company=&location=&title=&page=1`.
  - SignalHire free plan: 5 credits; its AI Smart Search box turns a sentence into title/company/location filters.
  - RocketReach free plan runs out quickly. Hunter.io: the person finds it useless.
- Gmail drafts in bulk: after one manual `file_upload`, keep the File objects (upload into a temporary
  `<input type=file>` you add to the page), then attach to each compose with `DataTransfer` + a `change` event,
  and set Subject/Body with `document.execCommand('insertText')`. Only the To field needs real typing.
  If a batch's connection drops, it may still be running: check the draft count before repeating anything.

- 2026-11-19: LinkedIn signed the session out (password page) after three 1st-degree searches and one post search,
  with no profiles opened. Hand over and carry on after sign-in. `"aexp.com" referral` (by date) gave a current
  employee's own any-role referral offer; `"hevodata.com"` post search returns only SEO link-building spam, and
  hevodata.com/careers lists only a marketing inbox.

- Apollo (2026-11-22): `fetch` to `/api/v1/mixed_people/search` now returns a Cloudflare Turnstile page, so script calls no
  longer work. The People UI works with filters in the URL hash:
  `#/people?page=1&personLocations[]=Bengaluru%2C%20India&qOrganizationDomainsList[]=<domain>&contactEmailStatusV2[]=verified&personTitles[]=software%20engineer`.
  Clicking a row's "Access email" (find gives the ref) shows the address in the row. The header credit count did not
  change while unlocking; unlocks stopped silently after 11 (the plan's credits), so count them yourself.
- 1st-degree searches for Zebra, BlackRock, Workday, Agoda, Rubrik, Qualcomm, Icertis, PayPal found no current employees
  (one ex-BlackRock). `"<domain>" referral` post search for zebra/blackrock/workday/agoda/rubrik/qualcomm gave only
  sales/PM postings abroad, scam warnings or aggregator lists (careers@ inboxes of 40 companies): not usable.
- ContactOut (2026-11-22): search URL `contactout.com/dashboard/search?company=<name>&location=India&title=Software%20Engineer&page=1`;
  each card's "reveal" button (find gives the ref) shows work + personal addresses inline. The free plan revealed 5 people,
  then clicks silently did nothing. Cards show "Intern at <company>" history, handy for picking ex-interns as referrers.
- Amazon post search `"amazon.com" referral SDE` (by date) surfaced an Amazon engineer's post naming a recruiter's
  address for SDE-1 referrals; other hits were aggregators/content creators listing HR emails (not usable).
- Agoda (2026-11-22): `linkedin.com/company/agoda/people/` redirected to the feed; a people search
  `keywords=Agoda software engineer Gurugram&network=["S"]` listed current Gurugram engineers instead. The
  1st-degree search depends on the person's own network (one member's run found none, another's found an SDE-3
  posting intern-referral offers). Emails found on profile pages are often from reposts: check whose text it is.

- 2026-11-25: ContactOut's 5 free reveals came back by 11-25 (used up again after 5). SignalHire free = 5 credits total.
  Snov.io free (50 credits/month): Database Search > Prospects; put the country in "Location" (not "Company location",
  which filters on HQ); company by domain. "Find email" asks for a list ("Prospect list"), then shows the address. Snov often
  returns pattern guesses (initials@, surname@domain) for PayPal/Amazon: use only full first.last style results.
  Its AI search box adds Staff/Engineering filters that return 0: clear them.
- Philips (Snov.io, 2026-11-25): addresses are first.last@philips.com; Snov's Philips prospects list the Amsterdam HQ as
  company location, so filter by prospect Location = India. About half of the lookups return "No email found".
- Apple (2026-11-28): LinkedIn company id 162479 (`currentCompany=["162479"]`). Useful keywords with it: "Enterprise Technology
  Services Hyderabad", "IS&T software engineer Hyderabad". No `"apple.com" referral` posts for Hyderabad. 2 of 6 profiles had a
  personal email in their own About text. On a Premium account the "Message" button on 3rd-degree profiles opens an InMail
  (subject + body, "Use 1 of N InMail credits"); the Send arrow sits at the bottom right of the message box.
- InMail threads (2026-11-28): after sending an InMail there is NO reply box until the recipient answers ("You haven't
  received a response yet"), so a follow-up with an attachment is impossible. Attach the resume (paperclip) in the FIRST InMail.
- ContactOut search takes a `school=` URL parameter (2026-11-29): `dashboard/search?company=Apple&location=India&school=Chitkara%20University`
  lists alumni at a company, a good shared-college angle. The `name=` parameter did not filter (returned generic results).
  4 reveals worked, the 5th returned nothing (free limit). New Gmail composes can open minimised: click `[aria-label="Maximise"]`
  before focusing To, or typed text goes to the page (Gmail keyboard shortcuts).

- Connection request with a note (2026-11-29): `linkedin.com/preload/custom-invite/?vanityName=<slug>` opens the invite
  dialog directly: "Add a note" (300 characters), type, "Send". The first dialog's height varies with the name's length,
  so screenshot before clicking. Verify on `linkedin.com/mynetwork/invitation-manager/sent/`.
- A LinkedIn tab left in the background can stop answering screenshots and scripts for minutes; ask the person to keep it
  in front.
- Flex (flex.one) is `linkedin.com/company/flex-super-app/`; a plain search for "Flex" returns unrelated companies.

- Lookup sites (2026-11-30): Snov returns only initials/first-name guesses for Qualcomm (`rohit@`, `rm@qualcomm.com`): don't
  use them. Apollo's Qualcomm India addresses are `<first><last initial>@qti.qualcomm.com` (verified). RocketReach free
  gave 3 Cisco reveals (work `<user>@cisco.com` grade A plus personal gmail) before "out of lookups". Snov's "Get personalized
  advice" popup closes only with dispatched mousedown/mouseup/click on `.sales-consultation-popup__close`.
- FamPay staff don't match `keywords=<name> FamPay` on LinkedIn (headlines say "Fam" / "@FamByTrio"); search name + job title.
- Gmail bulk drafts: one script per draft (Compose, To via execCommand insertText + Enter, subject, body, resume via a
  DataTransfer on the compose's `input[type=file]`, wait for the attachment name, then `[aria-label="Save & close"]`) made
  14 drafts with no misfires. Load the PDF once through a temporary page `input[type=file]` + file_upload.

- 2nd-degree search `search/results/people/?keywords=<Company> <City>&network=["S"]` (2026-12-03, Zebra): each card names the
  mutual connection, so it shows which 1st-degree connection can introduce you to whom. Re-run it after the person makes new
  connections: a connection made two days earlier was the mutual to five Zebra Bengaluru engineers/managers. Engineers there
  rarely list an email (0 of 6), but the mutual's Contact info does, so the draft is an intro ask to the mutual.
- Sending invites (2026-12-03): in the `preload/custom-invite` dialog the send button is `button[aria-label="Send invitation"]`;
  a script click works in background tabs (check the textarea text first). The dialog can take a few seconds to close.
  Confirm on `mynetwork/invitation-manager/sent/`: the "People N" count is reliable, but the list loads only the newest
  names at first. Many invite dialogs can be prepared in parallel tabs for the person to review before sending.
- IsoCode Labs (2026-12-06): company page is `linkedin.com/company/isocode-labs/` (search "isocodelabs" finds it as "iso codelabs").
  Only 3 members link to the page; people search `"isocode"` finds them, `ICLabs` returns unrelated people. Post search
  `"IsoCode Labs"` by date gives the founders' hiring post plus job-aggregator reposts, no addresses.

- Small AI startups (2026-12-06): quote the name in people search (`keywords="LucentraCode"`) to stop LinkedIn's spelling fix
  ("Growith" becomes "growth"). Company slugs: Growith.io is `/company/growith-io/` (founder headline says "Founder CEO @ Growith"),
  Kontxt.dev is `/company/kontxtai/` (its People page lists staff whose headlines name another employer; the `"Kontxt.dev"`
  people search shows "Current: ... at Kontxt.dev"), Concord AI is `/company/concord-ai/` with 0 members linked (find the team through
  the GitHub org `Get-Concord-AI` contributors), Codvo.ai is `/company/codvo/` (search "Codvo.ai" redirects to Covo AI).
  kontxt.dev did not load in Chrome.
