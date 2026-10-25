# Job boards: what works

How each board's application form behaves, learned while applying. Add to it whenever you
find something new. Nothing personal here: answers belong in `me/apply_answers.md`.

General:
- `file_upload` needs a real `<input type="file">`. If `find` can't locate one before the
  button is clicked, the button opens the OS file dialog: hand the upload to the person and
  tell them which file (`me/resumes/<file>.pdf`).
- Some "Continue"/"Submit" buttons ignore a ref click; click their coordinates with `computer`.
- A closed posting shows as a 404, "no longer accepting applications", "job not found",
  "this job has expired", or a redirect to the job list.

## Workday (`*.myworkdayjobs.com`)
- Most companies need a candidate account before the form ("Create Account/Sign In" is step 1).
  Each company is a separate account. Hand that screen to the person, then carry on.
- Some allow guest apply: go straight to `<job url>/apply/applyManually` (worked for Light & Wonder).
- "The page you are looking for doesn't exist" = closed.
- `file_upload` on the resume input works.
- After the first application on a tenant, `<job url>/apply/useMyLastApplication` prefills name, address,
  phone and resume; usually only "How did you hear" needs setting again (focus `#source--source`, type
  the option, Enter). Next/Submit is `[data-automation-id=pageFooterNextButton]`; a JS `.click()` works.
- After "Country" loads, step 1 grows: name, address line 1, city, PIN, phone type (a listbox
  button), phone. Typing into the inputs works; check the error banner after Save and Continue.
- Country Phone Code is a search box: type "India", press Enter, click "India (+91)", then click empty
  space before typing the number. Otherwise the digits go into the search and pick another country
  (Albania twice); check the chip reads India (+91).
- Questionnaire dropdowns (`main button[aria-haspopup]`): JS-click the button, then the `[role=option]`.
  Match questions by text, narrowest pattern first (Barclays' screening question mentions "criminal
  records"; its stakeholder question mentions "screening"). Pressing Escape on an open list can pick
  an option; read every answer back before Save and Continue.
- Some number fields take whole numbers only and treat 0 as empty (PTC experience / notice period).
- Field of Study lists are virtualized: typing doesn't filter; scroll the list to the entry (on some
  tenants Enter after typing does filter).
- Barclays (`barclays.wd3`): search.jobs.barclays "Apply for job" links go here; one account covers all
  roles. Address Line 1 and Address Line 1 - Local are both required; 10 screening yes/no questions.
- PTC (`ptc.wd1`): "Sign in with Google" works. Sex (Male/Female only) is required under Voluntary
  Disclosures.
- Monotype: 4 short steps after sign-in (info, resume + LinkedIn, a terms checkbox, review).

## Oracle Recruiting Cloud (`*.oraclecloud.com`, "ohcm"; JPMorgan, Amex, TI, Akamai, Icertis)
- No password: the site emails a code. Ask the person for it.
- Required: full street address, PIN code, and "Preferred First Name".
- Checkboxes need a real click (`form_input` alone doesn't register). City and PIN are typeahead
  dropdowns: type, wait for the list, pick.
- "Import profile from resume" wipes PIN, state, address and preferred name and writes a broken
  Link 1: refill those after importing.
- TI asks an email code again at submit.

## Greenhouse
- If the form sits in a cookie-gated iframe on the company's site, open
  `https://boards.greenhouse.io/embed/job_app?for=<board>&token=<job id>` instead.
- react-select dropdowns: click, type the option, Enter.
- The embed page first shows only an "Apply" button; click it to load the form.
- The School list rarely has Indian colleges: pick "Other". Company questions often ask the
  university again as a free-text box.
- Rubrik: company link redirects to rubrik.com; use the embed URL. Asks for a typed-name
  candidate NDA; graduation-year list stopped at 2026 (Other works).

## Lever (`jobs.lever.co`)
- After the resume upload it fills name, email and phone from the resume and can append them to
  what was typed ("NameName"). Upload first, then check those three fields right before Submit.

## Rippling ATS (`ats.rippling.com`)
- No account. The resume parse fills name, email, company, phone, location and LinkedIn.
- Submit is guarded by Cloudflare Turnstile, which fails for automated clicks ("Unable to apply…
  try again later"; console: "Turnstile failed 300010"). Fill everything, then hand the Apply
  click to the person.
- A Cloudflare "Verify you are human" box can also appear after the first Apply click: hand it over.
- The SMS-consent radio needs a coordinate click; a ref click doesn't register.
- If get_page_text is refused there, use screenshots or JS.

## Ashby
- "Job not found" = closed.

## Eightfold (Qualcomm, PayPal, NetApp)
- Apply needs a sign-in (email or Google): hand over.
- Qualcomm: after the first application, address, gender and state prefill. Submit sometimes
  needs a second click.

## Microsoft (`apply.careers.microsoft.com`)
- Sign-in wall (Microsoft, LinkedIn, Google or Facebook): hand over.

## Google careers
- Uses the Chrome profile's Google account; check it's the person's.
- At most 3 applications per candidate per 30 days.
- "Browse for résumé" creates its file input only on click: hand the upload to the person.

## Amazon (`amazon.jobs`)
- Needs sign-in. Apply via `/applicant/jobs/<id>/apply`.
- "Continue" needs a coordinate click.
- Check prefilled answers: it once had "permanent resident elsewhere: Yes" and education
  "High school". The CGPA field takes whole numbers only.

## Cisco
- careers.cisco.com has its own form with no account, unlike Cisco's Workday links: open
  `careers.cisco.com/global/en/job/<req number>` (the number in the Workday link) and Apply Now, or go
  straight to `careers.cisco.com/global/en/hvhapply?jobSeqNo=CISCISGLOBAL<id>EXTERNALENGLOBAL`.
- After every file upload (step-1 parse and step-2 "Additional attachments") Cisco pops a native
  browser alert ("uploaded") that blocks the tab and looks like a freeze to the browser tools. Ask the
  person to click OK on it, then carry on. The step-1 parse saves its data (step 2 comes back prefilled).
- Native selects there ignore `form_input`; set them with JS (`value` + `change` event) one at a time and
  read them back: answering one can re-render or reveal others. The earliest-start date needs typing
  into the date field (dd-mm-yyyy digits); a JS-set value fails validation.
- "Pursuing further education: Yes" reveals a checkbox list that can arrive with "Doctorate" ticked:
  untick it and tick Bachelor's. Check the Review page before Submit.
- "Highest level of education you have completed" means completed: a student answers
  High School and "pursuing further education: Yes".

## LinkedIn Easy Apply
- Check the signed-in name first (this Chrome was once signed in as someone else).
- The resume picker can't be automated: if the right resume isn't already on the profile, hand
  the upload over. Untick "Follow company".

## Keka (`*.keka.com`)
- No account. The resume parse fills fields well. CAPTCHA at submit: hand over.
- Asks "Current CTC (Fixed Component) – Per Annum".

## Others
- Internshala: sign-in (Google or email) needed: hand over.
- Screenloop (e.g. AryaXAI): the resume button creates its file input on click: hand over.
- Google Forms: uploads go through the Drive picker: hand over.
- mokahr (Tesla): needs an account.

## Citi (`citi.wd5.myworkdayjobs.com/2`)
- jobs.citi.com pages link to Workday; `<workday job url>/apply/applyManually` after the account step.
- My Experience asks for all employers, and Education uses a school search (type the name, Enter).
  Clicking the Languages "Add" makes Language + Reading/Speaking/Writing required.
- Application Questions 1: answering "legally authorized" inserts a follow-up question, which shifts
  the dropdowns; answer by question text and re-check all of them before Next.

## Notes from 2026-10-23
- PayPal (Eightfold): sign-in needed. The form preselects the last resume used (it was the Applied_AI
  variant): replace it. A "Data Privacy Agreement" modal appears on first click; country India adds
  name/address/phone fields; dropdowns open below the field (Yes then No). After Submit the URL moves to
  `/apply/success` a few seconds later.
- HPE (Workday): `useMyLastApplication` errors if the account has no previous application; fill manually.
  Phone type "Pers Mobile"; source "HPE Career site > HPE Careers webpage"; gender has "Undeclared".
- Light & Wonder: guest `applyManually` works; questions include desired base band (INR ranges),
  notice period and "current employee" (option "No, I am not an internal applicant").
- S&P Global (Workday): Application Questions 2 requires a photo upload for identity verification;
  also asks HiredScore (AI screening) consent, which is optional.
- Cisco: step 1 now has a required "I acknowledge & agree to my personal data..." checkbox. Typing into
  name/email by ref click can silently fail; click the field by coordinate. A submit during Workday
  downtime returns `status=offline-success` (queued).

## Notes from 2026-10-25
- Mastercard (`mastercard.wd1`, account needed): 6 steps. Application Questions 1: work auth, sponsorship,
  restrictive covenant/NDA, Gender (has "Prefer Not To Self-Identify"), ever worked there, free-text desired
  salary. Questions 2: six conflict-of-interest yes/no questions. One terms checkbox on Voluntary Disclosures.
  Success page: "Application Received".
- Nasdaq (`nasdaq.wd1`, account needed): "How did you hear" search "Nasdaq" gives "Nasdaq Corporate Website".
  Application Questions reveal follow-ups only after Save and Continue (sponsorship, three Cuba/Iran/North
  Korea/Syria/Crimea trade-control questions, "citizen of the job's country"): answer the new empty dropdowns
  and click again until the step changes. Answers on that step are not kept if the tab closes mid-step.
  Gender has "Wish to not disclose".
- Cisco: a second application on careers.cisco.com prefills step 1 and step 2 (job, education, skills) from
  the last one. Typing into a prefilled field inserts at the cursor: select all first. An email shown in the
  field may not be registered ("Please enter email address"): clear and retype it. A `file_upload` to
  step 2 "Additional attachments" works but the native "uploaded" alert then freezes the tab until the person
  clicks OK; the file shows under Attachments on Review.
