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
