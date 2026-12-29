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
  `useMyLastApplication` with no earlier Barclays application shows a "didn't autofill" alert but leaves
  the empty form usable. "How Did You Hear" is two-level: Career Websites > Careers Site. Phone code
  defaults to India (+91); State shows as "Mahārāshtra" (open the list, type, Enter). My Experience is the
  resume upload only. Right-to-work options are long ("Yes - I am a citizen"). Voluntary Disclosures: DOB,
  ethnicity, orientation, gender, pronoun, disability, military are all optional; only the terms box is
  required. Submit lands on Candidate Home with an "Application Submitted" popup. (2026-11-11)
- Barclays (2026-12-14): `useMyLastApplication` after an earlier Barclays application prefills My Information
  (name, address, phone) and the OLD resume file: delete it and upload the new one. "How did you hear" and all 10
  screening questions start empty. Right-to-work options: "Yes - I am a citizen" / "Yes - I am not a citizen but have
  the relevant visa..." / two "No" options; the adjustment question adds "Prefer not to say". Reading the list of a
  question button via `aria-controls` and clicking the option by exact text, one at a time, set all 10 correctly.
  Watch the grade: some "Software Engineer" titles are VP-graded (the description has "Vice President Expectations").
- The Playwright browser works for Workday when Claude in Chrome isn't connected: hand the sign-in screen over, the
  person signs in in that window, the session holds for the whole form.
- Matching questionnaire buttons by walking up to an ancestor whose text fits a pattern fails: the first
  button's ancestors soon contain every question, so every pattern matches button 0. Answer by index
  (after reading the question order) or stop at the nearest ancestor holding exactly one button.
- PTC (`ptc.wd1`): "Sign in with Google" works. Sex (Male/Female only) is required under Voluntary
  Disclosures.
- Monotype: 4 short steps after sign-in (info, resume + LinkedIn, a terms checkbox, review).
- Read the Review page before Submit: a phone number typed right after a JS `.focus()` can be dropped
  ("Phone: No Response"). Retyping it (triple-click, type, Tab) fixed it.
- Questionnaire dropdowns: open one, pick from the options visible right then (`offsetParent !== null`),
  close it (click empty space) before the next. Clicking options left over from an earlier list answers
  the wrong question; picking "Select One" doesn't clear an answer.
- S&P Global (`spgi.wd5`): account needed. Questions page 1 wants today's date typed to confirm the
  HiredScore notice, then two HiredScore consents (grading; keeping the application for future roles).
  Page 2 requires a photo of the candidate for identity checks: the person decides whether to upload one.
- Questionnaire dropdowns: the open list is `document.getElementById(button.getAttribute('aria-controls'))`;
  pick options only inside it. Answering one can reveal a follow-up and shift the button order.
- Expedia (`expedia.wd108`): account needed. 9 questions, including a required background-check consent
  and a pledge not to use AI in assessments/interviews (the person answers that one). Single-select
  Gender (Female/Male/Undeclared) and a consent checkbox under Voluntary Disclosures.
- Visa (`visa.wd5`, site `Visa_Talent_Portal` for interns/early careers): account needed. Step 1 "How Did You
  Hear" is a two-level list: click "Career Site", then the "Career Site" leaf (a JS click on the category only
  opens it). State is a long list: with it open, type the name and press Enter. Experience: no autofill from
  the resume; Field of Study scrolls inside `[data-automation-id=activeListContainer]`. 5 questions (ID
  verification, eligible, sponsorship, SMS opt-in/out, AI review opt-in/out); then Gender (required) and one
  privacy + background-check consent checkbox. Opening several questionnaire dropdowns in one script skips
  every other one: set them one at a time and read each back.
- Visa (2026-11-18): "Save and Continue" on Application Questions can return "Something went wrong" (Error VPS|...)
  and drop the session. Sign in again, then Candidate Home > the draft's Related Actions > Continue Application;
  steps 1-2 are kept but the 5 questions must be set again. `/apply/useMyLastApplication` works only after one
  submitted application (before that it errors too); afterwards it prefills steps 1-2 (re-pick "How did you hear").
  A closed Visa posting shows "The page you are looking for doesn't exist". Success = "Application Submitted" popup
  (`/jobTasks/completed/application`).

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
- If the job-boards page's resume upload fails ("Cannot read properties of undefined (reading
  'uploadFile')", Commvault), the embed URL's uploader works.
- The School list rarely has Indian colleges: pick "Other". Company questions often ask the
  university again as a free-text box.
- Stripe (board `stripe`): stripe.com/careers/apply/... wraps the form in an iframe; open
  `job-boards.greenhouse.io/embed/job_app?for=stripe&token=<job id>` directly. No login, no visible CAPTCHA.
  Indian colleges (e.g. Chitkara University) are in the School list. Yes/No dropdowns: a real click opens them,
  then typing a few letters and clicking the option works; a script click on the combobox does not open the menu.
  Required extras: offer-deadline textarea, start quarter (New Grad) or cohort checkboxes (Intern), WhatsApp opt-in (Intern).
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
- Apply needs a sign-in (email or Google): hand over. PayPal (2026-10-21) needed none: one long page
  at `/careers/apply?pid=<id>`.
- PayPal: upload the resume first, accept the "Data Privacy Agreement" popup, and wait ~10 s: the parse
  fills name/email/phone late and appends to anything typed ("SudhanshuSudhanshu"); select-all and
  retype. Picking Country = India reveals a second block (given/family name, address, phone code, phone
  device type, phone). "Direct Source Candidates" reveals a radio (PayPal Career site). Six
  conflict-of-interest Yes/No questions, a declaration dated today (calendar picker), privacy and
  candidate-NDA checkboxes. The first Submit can answer "Please try again later"; the next one worked
  (POST `/api/application/v2/submit` 201, then a "Thank you" popup).
- Comboboxes: click the input, then click a visible `[role=option]`; read values back as JSON (output
  shaped like `key=value; ...` gets blocked by the browser tool).
- Qualcomm: after the first application, address, gender and state prefill. Submit sometimes
  needs a second click.

## Microsoft (`apply.careers.microsoft.com`)
- Sign-in wall (Microsoft, LinkedIn, Google or Facebook): hand over.
- The sign-in can lapse between runs: hand it over again. One-page form: location, resume, contact, work
  authorization, gender, 4 candidate questions, 3 acknowledgment boxes, Submit; success URL ends /apply/success.
- Uploading a new resume re-parses it and overwrites Contact Information: first and last name both became the
  joined full name, and address, country, state, city and PIN were cleared. Re-check and refill them after the upload.

## Google careers
- Uses the Chrome profile's Google account; check it's the person's.
- At most 3 applications per candidate per 30 days.
- "Browse for résumé" creates its file input only on click: hand the upload to the person.
- Before Apply, read the Review page: the Careers profile is parsed from an old resume and can carry a wrong
  resume file, a wrong PIN, a project misread as a second job, and stray skills (e.g. "Salesforce", "Lead Generation").
  Fix them under Edit profile → "Submit profile & continue". Phones saved as "+91…" in the number box fail
  validation ("Invalid phone number"): keep one phone, digits only. Degree is required ("Missing response…" toast).
  Skill chips: the Remove button works with a ref click; a JS check can still see hidden copies, so verify on screen.
- Self-identification needs its consent box ticked even when every answer is "I choose not to disclose"; the
  final Apply stays disabled until the privacy-consent box on Review is ticked. After Apply it lands on /dashboard.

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
  person to click OK on it, then carry on.
  Better (2026-10-30): run `window.alert=function(m){window.__lastAlert=String(m)}` on the form page before
  the upload; no native alert appears and nothing is handed over. Re-run it after each step change. The step-1 parse saves its data (step 2 comes back prefilled).
- Native selects there ignore `form_input`; set them with JS (`value` + `change` event) one at a time and
  read them back: answering one can re-render or reveal others. The earliest-start date needs typing
  into the date field (dd-mm-yyyy digits); a JS-set value fails validation.
- "Pursuing further education: Yes" reveals a checkbox list that can arrive with "Doctorate" ticked:
  untick it and tick Bachelor's. Check the Review page before Submit.
- Step 1 asks "issued a Cisco Employee ID or email?" (Yes/No radios) and How-did-you-hear (form_input works on
  that select). Step 3 also asks office days per week (0-1 / 2-4 / 5) after the start date; form_input sets the
  step-3 selects fine. The step-2 skills box gets "Salesforce" from the parse: remove it.
- "Highest level of education you have completed" means completed: a student answers
  High School and "pursuing further education: Yes".

## HPE (`careers.hpe.com`, Phenom like Cisco)
- careers.hpe.com job pages have their own form with no account (`/us/en/apply?jobSeqNo=...`), unlike
  HPE's Workday links: open `careers.hpe.com/us/en/job/<req number>` (the number in the Workday link)
  and Apply Now. The page renders blank for ~10 s first. A full-time role asks work experience instead
  of education (tick "I currently work here" for the internship).
- Resume upload goes through a real `<input type=file>`, then a native alert blocks the tab (as on Cisco):
  ask the person to click OK. The parse fills names in CAPITALS: retype them.
- Native selects: set with JS (`value` + `change`). Step 1 has optional AI-screening, SMS and email
  consents (left unticked) and a required personal-data agreement. Education dates are year pickers
  (2027 allowed for "To"). 9 screening questions (US government work, sanctioned-country citizenship,
  conflicts, restrictive agreements, government ties, sponsorship text "N/A", work/residency permit).
  Success page: `/applythankyou?status=success`.
- 2026-11-17/18: override `window.alert` before the upload and no one has to click OK. The resume parse runs ~15 s
  after upload and can rewrite the phone (to 91...) and untick the personal-data consent: wait, then re-check both.
  The Next button responds to a JS `.click()` more reliably than a coordinate click. Re-type the skills box from the
  person's own skills list (the parse adds skills they don't claim). A filled job shows "the job you are trying to
  apply for has been filled": mark it Closed.

## LinkedIn Easy Apply
- Check the signed-in name first (this Chrome was once signed in as someone else).
- The resume picker can't be automated: if the right resume isn't already on the profile, hand
  the upload over. Untick "Follow company".

## Keka (`*.keka.com`)
- No account. The resume parse fills fields well. CAPTCHA at submit: hand over.
- Asks "Current CTC (Fixed Component) – Per Annum".

## Others
- Internshala: sign-in (Google or email) needed: hand over.
- Screenloop (e.g. AryaXAI): the resume button creates its file input on click: fill everything else,
  then hand the Browse click over. The job page can hang blank on first load; navigating again fixed it.
  Phone country is a native select (`form_input` works); Location and currency are react-selects
  (type, pick); expected CTC takes a number only (no "per month"). Success page: `/submit/success`.
- Google Forms: uploads go through the Drive picker: hand over.
- mokahr (Tesla): needs an account.
- thejobcompany.co.in (aggregator): "Apply Now" on `job_details.php?job_id=N` goes to `apply_page.php?job_id=N`,
  whose Apply Now is the real link (often a LinkedIn job). LinkedIn's job page shows "Application submitted"
  and "No longer accepting applications", so check it there before applying.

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
  Gender has "Wish to not disclose". Step 4 once threw "Something went wrong" and a reload logged the
  session out (answers on the step were lost).
- Cisco: a second application on careers.cisco.com prefills step 1 and step 2 (job, education, skills) from
  the last one. Typing into a prefilled field inserts at the cursor: select all first. An email shown in the
  field may not be registered ("Please enter email address"): clear and retype it. A `file_upload` to
  step 2 "Additional attachments" works but the native "uploaded" alert then freezes the tab until the person
  clicks OK; the file shows under Attachments on Review.
- Cisco (careers.cisco.com): some reqs add a Step 3 with more questions than the usual three: highest education
  completed (High School Diploma/GED), pursuing further education (Yes, then tick Bachelor's), internship vs
  full-time, earliest start (type digits into the date field), office days per week. Answering one select can
  reveal follow-ups: set selects one at a time and read each answer back.
- Mastercard: "How did you hear" is Mastercard Website > Mastercard Careers Site; Work/Education can stay empty
  when a resume is uploaded.
- HPE (`careers.hpe.com`): phone device type options are Dormitory/Home/Main/Other/Pagers/Personal Mobile.
  The job page can stay blank for 20+ s: reload it once.
- Rippling: Turnstile blocked the Apply click again; the person clicked it.
- Qualcomm: after sign-in the form is prefilled from earlier applications; swap in a fresh resume with the
  file input. The job page takes ~20 s to render.
- IBM (`careers.ibm.com`): closed postings redirect to `/closedjob`. Wellfound: Apply needs a Wellfound account.
  Apply needs an IBMid sign-in (the person signs in). Flow (2026-11-26): resume From Device > "No thanks" to talent
  network > page 1 (privacy "I agree", China/South Korea residency, address, education, work history with "Is current
  position?") > page 2 (how heard = "IBM Careers website", Aadhaar name, DOB month/day/year, highest education,
  work authorisation, work arrangement, gender, disability, "AI Opt In" = terms + AI resume scoring, resume again) >
  summary > Submit Application; the job page then shows "Applied". The residency select ignores clicks: set the
  `<select>` by script and fire `change`. Job pages render client-side (a fetch returns an empty shell); load them in
  hidden same-origin iframes to read many at once. Check the "Years of Experience: N - M" line on the page; it often
  disagrees with or is missing from the description.
- Citi (`jobs.citi.com`): a closed posting shows "Job Not Found".
- Equifax (`equifax.wd5`, account needed): State list uses "Mahārāshtra" (match /Mah.r.shtra/); source option
  "Corporate Site". My Experience needs a job and an education entry typed in (no resume parse); Degree has
  "Bachelor's or Equivalent Degree". Application Questions are free-text boxes (years, notice days, current and
  expected salary per annum) plus based-at-location / notice buy-out / SMS dropdowns. Its only gender decline is
  merged with "Other, Non Binary"; gender is optional there. A submitted application lists as "In Progress".
- TransUnion (`transunion.wd5`, account needed): address is Building / Door Number / Street Number (all
  required). The compensation box is free text; type into it via `find` (a focused-element type once landed in
  another input and left a stray character). Gender is required ("Not declared" exists) and Primary Nationality
  too. `useMyLastApplication` works for a second role. Success page: "Application Received".

### Greenhouse: Graviton (2026-10-26)
- Form asks "All India Rank (JEE Advance)" and "Department Rank" (both free text, required); "NA - ..." was accepted.
- School dropdown has no Chitkara; choose "Other". Degree "B.Tech", discipline "Computer Science". Country is a flag dropdown: type India, click "India +91".

## Notes from 2026-10-31
- PayPal (Eightfold): the "Data Privacy Agreement" modal after the resume upload can make screenshots time out
  for a while (looks like a frozen tab); wait and take another screenshot, then click "I Agree". Given/Family
  name typed while a stale "cannot be left blank" error shows: retype by real click + Tab to clear it. The
  declaration date picker has a "Today" button. Comboboxes: a real click (by `find` ref) opens them, then a
  script click on the `[role=option]` works.
- Rippling: the CV parse can truncate the LinkedIn URL (dropped trailing digits); check it. A posting whose page
  redirected to the openings list one day was live again the next: re-check before treating it as gone.
- KLA (`kla.wd1`, account needed): "How did you hear" is a two-level prompt (Corporate Website > Company Career
  Site). Typing in Workday's Country Phone Code search and pressing Enter can pick the wrong country (Albania);
  remove the chip and search "+91". Application Questions: AI-matching opt-in/out, basic requirements, work
  eligibility, sponsorship, years (No prior / 0-2 / ...), third-party KLA work. Workday Select One buttons: click,
  type the option's first letters, Enter.
- SmartRecruiters: check a posting's age first with the public API (`api.smartrecruiters.com/v1/companies/<co>/postings/<id>`,
  `releasedDate`). Zomato's `Zomato1` account still shows a 2016 "Software Engineer - Back End" (Gurugram) as active; Eternal
  (Zomato, Blinkit) says on eternal.com/careers that it takes applications only through employee referrals (2026-12-14).
- SmartRecruiters oneclick-ui (Bosch, 2026-10-31): the form is built from shadow-DOM web components; `find`,
  `read_page` and `file_upload` can't reach the inputs and screenshots may time out for a few minutes after
  load. Text inputs can be set by walking shadow roots (native value setter + composed input/change events);
  the resume dropzone needs the person. Uploading the resume re-parses and clears LinkedIn/website: refill.
  Bosch's screening page asks PAN (person types it), preferred location (Bangalore/Coimbatore/Hyderabad/Pune/
  Other), qualification, notice, experience (Fresher/1-2/...), gender, current/expected annual INR.
- DiscoverDollar (Keka, `discoverdollar.keka.com/careers/jobdetails/164757`): a Jobfound listing links here.
  The form ends with a text CAPTCHA above Apply Now: hand it over. Keka's parse fills experience/education
  but leaves phone code and gender empty, marks the current job as ended, and adds "Salesforce" to skills.
- Wellfound (signed in): Apply opens a modal with a location box ("too broad": pick a city) and a required
  "What interests you" textarea (React: after a script set, type a space + Backspace so it registers). Success
  shows "Your application has been sent" plus an optional AI video interview (the person's choice).
- TransUnion Associate Developer (`transunion.wd5`, 2026-11-01): 6 steps, no account-free path (Create Account first; the person does it).
  My Information: "How did you hear" is two-level (Corporate Website > TransUnion Careers Site); address is Building / Door
  Number / Street Number. Work and Education can stay empty with a resume uploaded. Application Questions: PwC work, contractual
  obligations, prior TransUnion work (Yes/No), compensation (free text with currency), notice period (Yes reveals a "Please specify"
  box). Questions 2: years excluding internships (bands, "0 - 2 years"), open to relocation. Voluntary Disclosures: Gender, Primary
  Nationality (long list: scroll the list to India, typing doesn't jump) and a terms checkbox. Dropdown options were not found by a
  script `[role=option]` search on the Questions 2 page: real clicks via `find` refs worked. Success: "Application Submitted" popup.
- Wellfound new account (Magi, 2026-11-01): Apply Now opens a sign-up modal that sets a password: hand over (Log in / Google / Create account).
  After sign-up it runs a 5-step onboarding before applying: Profile (location, role chip, years-in-role chip, student Yes reveals school /
  graduation month+year / major / degree; the current-employer boxes disappear), Preferences (interest level, job type, remote tick, two
  REQUIRED US work-authorization / visa Yes-No questions: ask the person), Culture (only the 300-character "next job" blurb is required),
  Resume (optional; the upload is parsed, then "Skip for now" avoids adding 31 parsed items), then the job page. Open
  `<job url>?autoOpenApplication=true` to get the modal: one custom question, then "Send application". Option lists need real clicks on screenshots.
  Success shows an optional AI video interview upsell. The Wellfound jobs page for Pune interns shows ~72 results (a supply source).
- Intuit (`jobs.intuit.com` -> `intuit.avature.net`, Avature, 2026-11-01): Apply Now goes to `/externalCareers/JobApplication?pipelineId=<id>`. "First time here" resume
  upload: `file_upload` onto the "My Computer" file input works, but its Continue is hidden; click the second `button[type=submit]` of
  `#manualRegisterMethodsForm` by script. The parse fills most of the Register page (name, email, city, school, job); fix Major (it wrote the degree
  name), set Mobile phone, zip, LinkedIn, Degree/graduated, Current position. A password (10+ chars, no personal info, no 4 sequential
  characters, no common words) is required: the person types it, and a rejected one only shows after Next. Then 5 screening questions
  (select2 dropdowns; real clicks, options open above the box): <12 months experience, enrolled, expect degree within 6 months, highest degree,
  course, CGPA>=7. The course list had 9 options all labelled "Yes" (bug). Then 4 legal Yes/No radios (script click works) and Submit;
  success page `/Success`. Talent community, SMS consent: No.
- Deutsche Bank (`careers.db.com`, 2026-11-01): navigating to the site twice disconnected the Claude in Chrome extension and closed the browser window.
  Avoid it in the browser; read it with WebSearch or curl instead. Its India graduate and technology programmes are campus-only (apply through the college placement cell).


## Salesforce (`salesforce.wd12.myworkdayjobs.com/External_Career_Site`, 2026-11-07)
- Apply opens a modal (Autofill with Resume / Apply Manually / Use My Last Application); Apply Manually goes to
  Create Account (one account per candidate; the person makes it). Posting asks for max 3 roles in 12 months.
- My Information: "How Did You Hear" is a nested list: typing "Career" + Enter picks "Salesforce Careers Website".
  Name/address/phone inputs take a JS native-setter value; State is a listbox (type to jump); phone code defaults India.
- My Experience: Degree list is US-only (GED/HS/AA/BA/BS/MA/...): no B.E./B.Tech. Field of Study search + Enter
  shows "Computer Science". A Work History entry filled via JS setter showed "No Response" on Review: type it instead.
- Application Questions 1: right to work, sponsorship, export-control countries, future-contact (pick the "No, please
  do not contact me" option), truthfulness acknowledgement; optional preferred-location textarea (typed text was lost).
- Application Questions 2 (Futureforce): university name/location/degree/major are textareas; level-of-education
  and ASEAN-language checkboxes; anticipated graduation date (MM/DD/YYYY, type digits); 3 preferred locations;
  Salesforce event attended; skills; two 250-500 word essays (why Salesforce, why this role); postgrad intent.
  A JS `.click()` on Save and Continue did nothing on this page; a coordinate click worked.
- Voluntary Disclosures: gender (required) + terms consent checkbox. Submit lands on Candidate Home with "Application Submitted".

## Zebra (`zebra.wd501.myworkdayjobs.com/zebra_careers`, 2026-11-18)
- `/apply/applyManually` goes to Create Account (account needed). My Information: "How Did You Hear" is two-level
  (Corporate Websites > Company Career Site); no State field; Address Line 1 - Local / City - Local are required
  alongside the normal ones; phone code defaults to India (+91).
- My Experience: no autofill; Degree list is US-style (pick Bachelors); Field of Study typed + Enter gave
  "Computer and Information Science". Resume `file_upload` works.
- Questions 1: 7 dropdowns (relocate, authorized, sponsorship, family at Zebra, non-compete, export-control country
  citizenship, other citizenship/PR). Questions 2 (interns): enrolled, required major, graduation semester
  (Fall/Spring/Summer + year), hybrid 3 days/week, prior Zebra internship. Answering by index with read-back worked.
- Voluntary Disclosures: gender (Female/Male/Not declared, required) + terms checkbox. Submit lands on Candidate
  Home with "Application Submitted".
- `useMyLastApplication` after the first Zebra application prefills everything except "How Did You Hear" (open the list,
  click Corporate Websites, wait ~2 s, then click the leaf; a fast second click misses). Questions and disclosures need
  answering again each time. Zebra posts one title as many requisitions with different team descriptions: read each
  (2026-11-18: one of nine "Software Engineering" interns was a Data Science role).

## Notes from 2026-11-19
- Cisco (careers.cisco.com form): the browser tool blocks `javascript_tool` output on the apply pages (their URL carries
  query strings): read fields with screenshots, `find` and `get_page_text` instead. Step-3 selects set by JS read back
  "Please Select" in the same script but did stick (check with `find`). The Review page lists every answer as text.
  Some Cisco Workday links (e.g. 2015025) show "We are not accepting new applications for this role": mark Closed.
- Oracle (Amex, second application on the same email): every page comes prefilled from the earlier application,
  including the screening answers and the old resume. "Remove Resume" under Supporting Documents, then the
  "Upload Resume" file input there (not "Import your profile from resume") swaps the file without wiping fields.
  Page 4 is optional demographics, two marketing boxes (leave unticked) and a typed-name e-signature. Success lands on
  the profile page with "Application Submitted".
- Visa `useMyLastApplication` also reattaches the previous application's resume: delete it on My Experience and
  upload the current one.
- Claude in Chrome: closing one tab of the session's group could drop the whole group (the other tab left the group).
  Opening the same URL in a fresh group kept the Workday sign-in.

## Notes from 2026-11-22
- PayPal (Eightfold): "How did you hear" is two-level now (Direct Source Candidates, then a "PayPal Career site" radio).
  Country India adds Local/Given/Family name, Address Line 1, City, Postal Code (no State), then Phone Country Code,
  Device Type and Number. A phone typed right after picking the device type kept a stale "cannot be left blank"
  error: triple-click, retype, Tab cleared it. The previous application's resume is preselected: upload over the hidden input.
- Icertis Oracle (`iaaviz.fa.ocs.oraclecloud.com`, site Jobs-at-Icertis): easy-apply asks email + terms, no email code.
  The "manually" link gives a one-page form. City and Pin are typeaheads (State auto-fills). Extra Information: Current/
  Expected CTC max 20 characters; Total/Relevant Years must be numbers (dot separator). Gender required (has a
  "do not want to disclose" option). Success = profile page "Thank you for your job application", status New Applicant.
- Agoda (Greenhouse embed `for=agoda`): Location is a city typeahead; questions cover internship duration, Gurgaon office
  2 days/week, relocation (options are self-funding levels, not Yes/No), NOC from university, Booking Holdings ties,
  Deloitte ties, SMS opt-in, how heard ("Direct to Careers at Agoda").
- Rubrik winter intern (Greenhouse): School "Other", Degree "Bachelor's Degree", Discipline "Computer Science"; text fields
  for University, CGPA, Past Internship, Codeforces, Codechef; typed-name NDA. The "employed by Rubrik" option is a long
  sentence: typing "No" in the combobox gives "No options"; clear the filter and click the sentence.
- Amazon: when the session lapses, sign-in moves to passport.amazon.jobs, which the extension may not be allowed on: hand over.
  Job questions are native selects (form_input works). Work Eligibility prefills except the government-employee radio.
- Workday, all tenants: a background tab often times out on screenshots; `find` + `get_page_text` + script still work.
  Dropdowns: real click on the button, then click the visible `[role=option]` by script; read back every value.
  `pageFooterNextButton` clicked by script moves through steps and its text is "Submit" on Review.
  - BlackRock (`blackrock.wd1`, BlackRock_Professional): 4 steps, no question page. How heard: Career Site, then
    BlackRock Career Site. Disclosures: gender, ethnicity (India list, "I prefer not to answer (India)"), primary nationality
    (long list; scroll the listbox to reach India), one terms checkbox.
  - Workday's own tenant (`workday.wd5`, Workday): How heard: Website, then Workday.com (typing a search + Enter picks the
    first match, e.g. "Career Returners": avoid). Questions 1: 11 dropdowns; relocation has "I am local to where the job is
    posted"; "do you use the Workday system" has 4 long options; final acknowledgement must be Yes. Questions 2: interview
    recording consent. Disclosures: gender + privacy/VIBE checkbox.
  - Zebra: a second application on the same account does not prefill My Information here (typed it all again).
- TransUnion Associate Developer 19043143: job page says it doesn't exist (closed). NXP: Workday maintenance page again.
- Greenhouse job-boards (Agoda, Rubrik embed): the phone Country picker is a search; typing "India" picked +246 (British
  Indian Ocean Territory). Search "+91" and click "India +91". react-select questions: "type + Enter" sometimes left the
  field empty; clicking the visible option after a `find`-ref click on the combobox worked every time. Read all answers
  back from `[class*=single-value]` before Submit; stale "This field is required" banners don't block the submit.
- Agoda (`job-boards.greenhouse.io/agoda`): intern form asks internship dates (free text), Gurgaon 2 days/week, relocation
  (three options about self-funding the move), 6-month availability, university No Objection Certificate, a data-sharing
  consent (No is accepted), gender, "read our Engineering blog", Booking Holdings employment, SMS, newsletters, source
  ("Direct to Careers at Agoda") and Deloitte association. Education is only an end month/year. Intern postings carry a
  registration deadline in the description: check it first.
- Rubrik winter-intern form (embed URL) adds required free-text boxes: University, CGPA, Past Internship, Codeforces and
  Codechef ratings, typed-name NDA; then onsite Jan-May availability, privacy acknowledgement (only "Yes"), current
  employer, and a "never employed by Rubrik" option. School list has no Indian colleges: "Other".
- Zebra: `useMyLastApplication` reattaches the last resume (like Visa): delete it on My Experience and upload the current one.
  On 2026-11-21 the scanner closed the nine 18 Nov intern reqs and JR103237 appeared (same title).
- Zebra (2026-12-03): setting the Yes/No dropdowns by JS (`button.click()` then `[role=option].click()`) wrote wrong
  values (one answer landed on the next question) and also matched the header's language/settings buttons. Use real
  clicks: click the button by `find` ref (it scrolls to y≈350 of a 702-high viewport), then the option below it (Yes ≈ +63 px,
  No ≈ +97 px), and read every answer back before Submit. The Review page lists all answers as text.
  "How Did You Hear" also has Social Media > Linkedin for links that came from LinkedIn.
- Tesla India (`hire-r1.mokahr.com/social-recruitment/tesla/100004142`): job list loads from the category page; use the
  Keyword box to find a role (the job URL is `#/job/<uuid>`). Apply needs an email-code login that creates a Moka account
  on first sign-in (the person does it).
- TransUnion: a gone posting answers the jd.py API with 403 (not 404); the page shows "doesn't exist".

## Notes from 2026-11-25
- Oracle's own ORC (`eeho.fa.us2.oraclecloud.com`, CX_45001): email code, then 3 steps. A returning profile prefills an old
  address and an old resume: clear State first (it filters City and Pin), then City, then Pin. "Experience" needs at least one
  item or Submit bounces back to step 2 (also "Link 1" must be a full https URL). Step 3: three Yes/No buttons, optional
  diversity, typed-name e-signature. Success lands on My Applications with status "New".
- TI ORC (`edbz`) after the email code can say "You already applied for this job": count as applied.
- Lever "already-received" page = an earlier application on the same email. Lever card questions have a hidden
  `[baseTemplate]` field with the same name prefix: set answers by `[name$="[fieldN]"]`, never by index over all cards inputs.
- Greenhouse phone country: typing "India" then Enter picks British Indian Ocean Territory; click the option matching `^India`.
- amazon.jobs: `/en-GB/applicant/jobs/<id>/apply` goes straight to apply (or to `summary?result=duplicate` if applied); the
  first page asks for a language ("Apply in English").
- Philips Workday (`philips.wd3`): "Apply Manually" works with no account (6 steps). How-did-you-hear has no careers-site
  option; its items open sub-lists (job board > LinkedIn). Field of Study is a search prompt: a script click on the option
  does not stick, use a real click. Step 4 asks consent to keep data for future roles (optional, answer No); step 5 needs
  Gender and a terms checkbox. Success redirects to the job search with title "Congratulations".
  The success popup offers to make an account (optional; close it). Phone code list: an open dropdown covers the
  Phone Number box, so close it by clicking blank space, not Escape + click (that picked "Albania" once).
- Cisco (2026-11-25): the step-3 selects read back "Please Select" after setting by script, but Review showed the answers.

## Apple (`jobs.apple.com`, 2026-11-28)
- "Submit CV" sends you to an Apple Account sign-in (idmsa.apple.com); the person signs in. Then 5 steps: Add CV, Profile
  Information, Self-Disclosure, Questions, Review & Submit.
- Add CV: hidden file input next to "Choose File"; `file_upload` works. Then pick "Use my CV to fill out my profile".
- The parser filled name, phone, city, school, employer and job description well, but set Graduated/Completed = Yes
  (switch to "Still Attending" for students), left County/Province and Postcode empty (required), and added
  "Salesforce" to Skills (remove chips with the "Remove Skill <name>" buttons). Typing works in the address fields.
- Radios are hidden inputs: clicking their `<label>` via JS (`input.labels[0].click()`) sets them; the Gender dropdown
  is a custom listbox (click it, then the option).
- Questions step: 18+, ever employed by Apple, ever agency/contractor for Apple, authorized to work, sponsorship.
- Submit redirects to the profile page with no thank-you screen; check My Profile > Your Roles for "Submitted - <date>".

## Notes from 2026-11-29
- Lever: the resume parse can drop junk (a bare handle as a URL) into a company's custom "Other link" field; clear it.
  "Current location" is a typeahead: click it, type the city, then click the suggestion so `selectedLocation` is set.
  Flex's form (jobs.lever.co/Flex) has no location or work-authorization questions, only contact, location and links.
- CloudSEK (Greenhouse job-boards): two required Yes/No dropdowns, Bangalore office 4 days a week and joining immediately.
- Matrice AI intern Google Form (5 pages, file upload) asks applicants to answer without AI help: leave it to the person.

## Notes from 2026-12-02
- Mastercard: `<job url>/apply/useMyLastApplication` carries details and the last resume into the new application
  (delete the old file on My Experience if uploading a new one; the prefilled phone number can be mangled, retype it).
  Voluntary Disclosures once failed with "Something went wrong (VPS|...)": reopening `<job url>/apply` kept the draft;
  click through with `[data-automation-id=pageFooterNextButton]`.
- Unstop listings that point off-site: "Apply" only opens the employer's page and asks "Did you apply?". Check that
  page exists before treating the role as open.
- UBS graduate board (`jobs.ubs.com/TGnewUI/Search/Home/Home?partnerid=25008&siteid=5131`) loads; search by location.

## Notes from 2026-12-03
- Zebra JR104100: `useMyLastApplication` flow unchanged. "How Did You Hear": click Corporate Websites, wait ~3 s, click
  Company Career Site. Both question pages and the gender dropdown answer by index with script `.click()` and read-back.

## Keka careers (`<company>.keka.com/careers`, 2026-12-04, Convin)
- "Apply for this job" opens `/careers/applyjob/<id>`. Resume upload (hidden file input) auto-fills name (in CAPS: retype),
  email, experience years/months, current location, experience and education cards, and a long skills list. Phone is
  empty: pick +91 in the country select, then type the number. Gender is required.
- The experience card's "Job Title" came back as the parser's guess and "Currently working here" unticked: fix both.
- Optional: DOB, current/expected salary (monthly), "Available To Join (in days)", preferred location.
- A text CAPTCHA sits above "Apply Now": the person types it. Success page: `/careers/success/<id>` "Application Submitted!".
- Companies add their own fields: e.g. salary asked as annual USD, hours-per-day radios, hands-on tool checkboxes,
  and a required privacy-consent checkbox above the CAPTCHA. The uploaded file name shows with underscores for spaces.
  The phone country `form_input` works on the hidden native select, not the visible "Select" span.

## Lever (2026-12-04, Wayground)
- `jobs.lever.co/<co>/<id>/apply`: resume `file_upload` to `#resume-upload-input` fills name, email, location (with a
  selectedLocation), current company and LinkedIn; phone stays empty. Custom questions are textareas named
  `cards[...][fieldN]`. Success: `/thanks` "Application submitted!".

## Workable (`apply.workable.com/<co>/j/<id>/apply/`, 2026-12-04, Richpanel)
- Name, email and phone (+91 preselected) typed by hand; the Resume field's file input takes `file_upload` (no autofill
  needed). Custom questions are plain textareas. Success: `?success` "Your application has been submitted successfully",
  and a copy is emailed to the applicant.

## Ashby form (2026-12-07, Sarvam)
- `jobs.ashbyhq.com/<co>/<id>/application`, no account. The top "Autofill from resume" box has its own file input; the
  second one (labelled Resume) attaches the file without rewriting fields. `form_input` works on every text field.
  Success is a green "Your application was successfully submitted" box on the same URL.
- A company's own careers page (`sarvam.ai/careers/jobs/<id>`) uses the same job id as its Ashby posting.

## Notes from 2026-12-08
- Ashby: field types differ per company (a "Current CTC" box can be a number input: give plain annual INR). A website field
  can be required. Resume `file_upload` on the second file input, then `form_input` for the text fields, worked on three boards.
- Workable on a company domain (`careers.apna.co`): short answer boxes cap at 127 characters and the error shows only after
  leaving the field; `form_input` did not replace an over-long value, so select all and retype it. Yes/No toggles need a real click.
- Dover (`jobs.dover.com`): no account; some postings require a video walkthrough link.

## Notes from 2026-12-09
- Zebra Workday (`useMyLastApplication`): the prefilled phone came back as "078883 20918" (leading 0): retype 10 digits. Dropdown picks by
  coordinate: a click on an option made right after a scroll can land one row off (answered No instead of Yes twice). Open one dropdown,
  screenshot, click the option, wait 1 s, then read all `main button[aria-haspopup]` texts back. A click on the next dropdown right after
  a pick sometimes only closes the old list: click again. Graduation list has Fall 2026 / Spring 2026 / Summer 2026 / Fall 2027 / Spring 2027.

## YC Work at a Startup and hud (2026-12-09)
- Work at a Startup (signed in): Apply opens a "Reach out to <founder>" box, not a form. Needs 50+ characters, no resume upload. A grey "This may not
  be a match" note can show: ignore it. Send turns the button into "Applied". Dialog buttons sit at about (1007, 612) with a long message in the box,
  (1007, 555) with a short one: screenshot first.
- hud on Ashby: Location is a combobox (type "Pune", click the first suggestion); the start-date box takes typed MM/DD/YYYY; Yes/No are real clicks;
  the hidden reCAPTCHA field needed nothing. Success: green "Your application was successfully submitted" box.

## LinkedIn Easy Apply (2026-12-09)
- Search URL that works: `linkedin.com/jobs/search/?keywords=<words>&location=India&geoId=102713980&f_TPR=r86400&sortBy=DD` (`f_AL=true` = Easy Apply only; `r3600` doesn't really limit to the last hour). The page is a list + detail pane; card clicks by coordinate often do nothing, use `find` refs. get_page_text returns the whole list plus the job; a JS filter on `main.innerText` for year/degree/stipend lines is shorter (output over ~1,000 characters is cut).
- Resume step: no file input until "Upload resume" is clicked once; then `find` shows a hidden `file-input` and `file_upload` works. The new file becomes the preselected top entry for the next applications (check the 12/9-dated top row is selected). Radios have no readable labels or values: click them by coordinate. Dialog is 4-5 pages: contact (prefilled), resume, optional "top choice" (skip), questions, review. Untick "Follow <company>" before Submit.
- Prefilled answers (e.g. Bachelor's completed: No, English: Native or bilingual) come from LinkedIn's saved profile; read them before Review.

## Notes from 2026-12-12 (Lever, CLO Virtual Fashion)
- The resume parse now also filled the phone (+91...) and current company. Card questions set by the native value setter plus
  input/change events stayed set. A ref click on "Submit application" only scrolled it into view; a coordinate click submitted
  (`/thanks`, "Application submitted!"). Posting text can ask for things the form has no field for (a 200-word note): the form wins.
- Greenhouse job-boards (2026-12-12, Greenland): picking India in the phone-country list rewrote a typed 10-digit number to
  "078883 20918" (trunk 0). Select all in the phone box and retype the 10 digits after choosing the country; it then reads "78883 20918".

## Lever (2026-12-13, Weekday)
- Staffing-style postings ("for one of our clients") use a short form: resume, name, email, phone, location, current company, LinkedIn, then custom cards (current salary in lakhs per annum as a text box, notice period as a select). After the resume parse (~10 s) name, email, location, company and LinkedIn were filled (LinkedIn as http://: retype with https://); phone stayed empty. Native value setter + input/change events set the card fields; a coordinate click on Submit went to `/thanks`.

## Keka (2026-12-13, GoKwik)
- Some tenants make Current Salary, Expected Salary and Available To Join required. The phone country is a custom list: click it, click the search box, type "India", then click "India (+91)" (the first hit is British Indian Ocean Territory). `form_input` works on the name, phone, experience-months and gender fields; salary boxes reformat to "44,000". The CAPTCHA is typed by the person; success page `/careers/success/<id>`.

## Notes from 2026-12-13 (startup run)
- Work at a Startup caps applications at 5 per week; the sixth Send fails with a red line. Spend them on the best roles.
- Wellfound: some postings refuse applicants outside a set location (the button blocks); log as blocked.
- Instahyre: one-click Apply then shows the next job in the same dialog; don't click again by habit.
- Internshala: the application form can take a custom resume upload, and has a "No" option for immediate availability with a text box.
- Youform (`app.youform.com`): one question per screen; the file input takes `file_upload`; click the Next button (Enter is unreliable).
- Google Forms with a file question: the Drive picker is a cross-origin frame, so fill the rest and hand over the upload.
- LinkedIn guest endpoints (`/jobs-guest/jobs/api/seeMoreJobPostings/search`, `/jobPosting/<id>`) are good for bulk screening from a signed-in tab.

## insiderOne (`insiderone.in/jobs`, 2026-12-15)
- Signed-in profile applies in two clicks: "Apply with verified profile" opens a review dialog, "Confirm & apply" submits (no form; resume is the one saved on the profile). A page can show "Apply with verified profile" for a few seconds before it switches to "Application received": wait ~4 s and re-check before clicking.
- Hard cap: 10 applications to the same company per 24 h (the whole `q=insiderone` list is one company, "insiderOne AI"). The 11th shows a toast and the button sticks on "Applying..."; do not retry, wait ~5 h. Pick the roles to spend the 10 on.
- Skills the role "screens for" can be left unproved: the application goes in with "2 of 4 steps done"; proving a skill is a separate 10-minute live challenge.
- Iframe automation (same-origin hidden frames) does not submit; use real page navigation.
- (2026-12-16) On the real job page, a JS `click()` on the visible "Apply with verified profile" button, a ~2.5 s wait, then
  `click()` on the dialog's "Confirm & apply" works; the buttons read "Application received" ~5 s later. Read the dialog's
  Name line first to check the account.
- Search `q=` matches titles and company names, not locations (`q=jaipur` finds only titles with "Jaipur"). To list a
  company's roles in one city, fetch `/jobs?q=<company>&page=1..N` and grep the HTML for `-at-<company>-<city>-` slugs
  (~7 s a page; run it in a second tab so navigation doesn't kill it, and keep results in localStorage).
- `/app/pipeline` lists every application with "Applied today/yesterday": use it to count against the 10-per-24 h cap.
- The cap is per company and rolling: yesterday's applications count. When it hits, a toast "You have sent 10 applications to
  <Company> in the last..." appears bottom-right and the review dialog stays open (no "Application received").
- The review dialog can take a few seconds to fill in; wait until it shows the Name line and "Confirm & apply" before clicking.
  Slugs can redirect (e.g. "...-labs-r-<uuid>"): compare the uuid, not the whole path.
- Whole-site lists: `/jobs/for/software/in/india?page=N` (42 pages) and `/jobs/for/ai-ml/in/india?page=N` (20). The server HTML of
  a job page has Pay, Experience, "Via Unstop" and the outbound link, so `fetch` + DOMParser reads 100 pages in about a minute.
- Only companies "Hiring on insiderOne" take the verified-profile apply (2026-12-16: insiderOne AI, HyperQuark, Priberry, TISH Labs).
  Everything else is "Apply on <Company>" via Unstop or the company site. Clicking it opens a dialog that saves the role to the
  insiderOne board as "applied" even though nothing was sent; the real link is in that dialog.
- Unstop "Apply" on an external listing opens the employer's site in a new tab and records a registration on Unstop.

## Akamai Oracle (`fa-extu-saasfaprod1`, CX_1, 2026-12-15)
- Same flow as other Oracle boards: email + terms, then (returning email) "Confirm Your Identity": last name, then a 6-digit email code the person types. Section 1 is one page: old resume attached from the earlier profile (Remove Resume, then `file_upload` on the "Upload Resume" input), contact and address prefilled, 3 questions (conflicts free text, sanctions Yes/No buttons that need a coordinate click, ever worked at Akamai list), Experience entry needed (Add Experience), Skills required (prefilled), typed-name e-signature, Submit. My Applications then lists it as "Under Consideration".

## micro1 (`jobs.micro1.ai/post/<id>`, 2026-12-16)
- Two steps: (1) first/last name, phone (country India preselected, type digits only), LinkedIn URL, country/state/city (type to search, click the option), resume .pdf (the file input is hidden: `find` it and use file_upload); (2) screening questions, then Submit.
- Screening asks hourly rate in USD, Yes/No commitments (hours per week, sign the contract in 24h, per-task pay with a weekly minimum), GitHub plus 1-2 repos, core languages (multi-select, type to search) and a Q7 "proof of work". Q7 says "skip if you answered above" but it is REQUIRED: Submit only shows a "Please answer all questions" toast and nothing else.
- After Submit: "Processing" for ~10 s, then a success page with an AI interview (about 30 min, camera, microphone, screen share, a day or two to finish). The interview is the candidate's own to take.
- Roles are contractor gigs paid per approved task (AI training data and RL environment work), not jobs.

## LinkedIn Easy Apply sweep (2026-12-16)
- Pages: contact info, resume, "Mark as top choice" (optional Premium page: just Next), questions, review. A few postings route
  through Lever and then have 4 pages (contact, resume, one question, review); no resume extras.
- After one submit LinkedIn saves that resume as a new file at the top of the list (the first entry then shows today's date and is
  preselected). It is the same bytes, so leaving it selected is fine; check the date and name on the review page.
- Number fields ("years of engineering experience") accept whole numbers only: "0.6" and "0 years 7 months" showed "Invalid input".
  Use 0. The red error can stay on screen until the Review click revalidates; check the review page, not the field.
- The employer's Yes/No questions (Gurugram office, 6 months, start within 30 days, React app, JavaScript, API integration, GitHub)
  are all true for him; answers were taken from `me/apply_answers.md` and the resume.
- The card list is long, so `find` refs for cards below the fold are "off-screen": a click on that ref does nothing (or hits the
  neighbouring Dismiss button). Use `scroll_to` on the ref, take a screenshot, then click the card by coordinates.
- Read a posting's pay, years and degree lines with JS on `main.innerText` after "About the job" (filter lines by stipend, INR, year,
  degree, bachelor, experience). Postings that say "Stipend is 8k", "unpaid first 3 months" or "students currently pursuing should not
  apply" turn up often; check before opening the form. The question page of the form can also reveal a low stipend.
- (2026-12-16 evening) `/jobs/search/?location=...&f_E=...` now redirects to `/jobs/search-results/` and drops the location and
  experience filters. Put the city in the keywords instead ("software developer fresher jobs in Jaipur"); the page then shows
  "Jaipur (25 mi)". `f_AL=true` (Easy Apply) survives. Cards are `[componentkey="job-card-component-ref-<jobId>"]`.
- Easy Apply pre-fills answers from earlier forms, and they can be wrong for this person: VISUTI got "React years 1" and
  "Bachelor's completed Yes". Read every question page; the corrected answer is then saved for later forms.
- Do not bulk-fetch `/jobs-guest/jobs/api/jobPosting/<id>`: ~40 parallel requests gave HTTP 429 and then job pages
  showed a browser error page for a while. Read postings one page view at a time.
- After that throttle, job pages served a CSP without `unsafe-eval`, so helper scripts stored in localStorage and run through
  `new AsyncFunction(...)` stopped working. Send the reading code inline in each javascript call instead.
- Some postings only show pay inside the form ("comfortable with a stipend of Rs. 5000/- in hand?"). Read every question page
  before Review; closing the dialog asks Save/Discard: pick Discard to send nothing.
- Short forms (one page with contact info + resume + Follow, then "Submit application") have no Review step: scroll to the
  bottom and untick Follow before submitting.
- Easy Apply keywords that returned real software roles: "software engineer intern", "backend developer intern", "software developer
  fresher", "AI engineer intern". After those four the results were already applied to or off-profile.

## Naukri (naukri.com, Naukri Campus profile)
- Job pages load in the SPA; `fetch()` of a job URL from the page returns a bot-check stub, so open each posting (navigate) and read `[class*="dang-inner-html"]` for the description. Search result cards: `.srp-jobtuple-wrapper` with `a.title`, `.comp-name`, `.exp-wrap`, `.sal-wrap`, `.loc-wrap`. The javascript tool refuses output containing URL query strings.
- Search URLs that work: `/software-engineer-jobs-in-pune?experience=0&jobAge=7`, remote: `/software-engineer-jobs?experience=0&wfhType=2&jobAge=7`. "0-3 Yrs" is only the range's lower bound; read the posting. Most fresher listings want a finished degree, a 2022-2026 pass-out year, or are consultancies; very few pass the 0-year/not-yet-graduated rules.
- Apply button opens a recruiter chat panel on the right: single-choice questions (tick one, then Save) and free-text questions. Free-text answers: type the whole text, then click Save (do not press Enter mid-typing: Enter sent a 99-character prefix once). Opinion/curiosity questions have a "Skip this question" link. The pencil beside an answer reopens that question. Success page title is "Apply Confirmation".
- Applying uses the resume stored on the profile (Resume section, "Update resume"), not a per-job upload.
- Profile form "All about you" (name, gender, DOB, hometown) cannot be saved until DOB is filled.

## PayPal Eightfold (2026-12-22, ML/AI Intern R0139940)
- `/careers/apply?pid=<id>` is one long page, no sign-in. Upload the resume to the hidden file input first; the "Data Privacy Agreement" popup then needs "I Agree" (needed to process the application). The parse fills first/last name and email but not the phone (type 10 digits in the top Phone box).
- Picking Country = India reveals Legal Name (Given/Family required, Local names optional), Address Line 1, City, Postal Code, then Country Phone Code (typing "India" lists British Indian Ocean Territory first: click "India (+91)"), Phone Device Type (Landline/Mobile) and a second Phone Number box (10 digits, no code).
- Dropdown options open below the box: Yes/No sit about +47 and +91 px under it. Gender has Female/Male/Non binary/Not declared; the disability radio has "I DON'T WISH TO ANSWER (India)". Declaration date: the picker's "Today" button. Two required boxes at the end (privacy statement, NDA). Submit greys out ~10 s, then `/careers/apply/success` shows "Thank you for your application".
- Screenshots mask the values typed into name/address fields; read them back with `javascript_tool` only as lengths, or trust `form_input`.

## Bank of America (`ghr.wd1.myworkdayjobs.com/lateral-ba_continuum`, 2026-12-27)
- `<job url>/apply/applyManually` shows Create Account (account needed). 5 steps; success popup "Application Submitted".
- Step 2: Language is required (Fluent/Intermediate/Basic). Step 3: 13 dropdowns, preferred-location checkboxes,
  two MM/DD/YYYY start dates (need the exact day), salary textareas and the candidate's father's full name.

## Wellfound and insiderOne bulk notes (2026-12-28)
- Wellfound listings: fetch `/role/l/<role>/india?page=N` from a wellfound.com tab and read `__NEXT_DATA__` (`apolloState`,
  `JobListingSearchResult:*` has compensation, yearsExperienceMin, slug; `JobListing:<id>` on a job page has the description).
  The listed minimum years often understates the text. Apply is a one-box note dialog.
- insiderOne: navigate to the job page, then one script that waits for "Apply with verified profile", clicks it, waits for
  "Confirm & apply", clicks and checks for "Application received" (~15 s a role; navigate + script pairs batch well).
  The job page has no `<main>`. City listings in another city are still remote; read the pay card.
- Naukri apply chat: typed answers show cut off at about 100-150 characters; keep each under 100.
- SKT AI Labs careers: needs an account at least 7 days old, and the form declares no automated applications; leave it to the person.

## Notes from 2026-12-29 (LinkedIn, Internshala)
- LinkedIn CTC fields can be numbers only: a value with "LPA" shows "Invalid input"; the bare number passes.
- LinkedIn `/jobs/view/<id>/apply/` still needs the Easy Apply button clicked. "Apply on company website" roles are external.
- Internshala: a saved custom resume is offered on the form; `/student/applications` confirms what was sent.
- Wellfound refuses applications when the profile location is outside the job's allowed list.

## Notes from 2026-12-30
- insiderOne: a helper saved once in localStorage (wait for the button, click, confirm, check "Application received") run with
  `await new Function(localStorage.fn)()` after each navigate sends a role in ~15 s; batch 7-10 pairs per call. "unconfirmed"
  usually works on a second visit. `/jobs?q=<company>&page=1..4` lists that company's roles.
- LinkedIn: a one-page Easy Apply form has its Submit where "Next" sits on multi-page forms: screenshot before clicking.
- Internshala: "Custom resume" comes pre-filled with the last file used; check its name, remove and upload if it is old.

## Instahyre bulk and LinkedIn screening (2026-12-30)
- Instahyre: `/api/v1/candidate_opportunities/job_search?company_size=0&job_type=0&years=0&offset=N&limit=30` (also `skills=`,
  `job_functions=10`) lists jobs; `is_sourced` = "company site" link only (the button then reads "Applied" but nothing is
  sent: do not count it). "Apply now" is one click; success shows "Application sent!". Fetch job pages first and drop
  1+ year and degree lines before visiting.
- Internshala: a form with no questions submits with `#submit`; `/student/applications` confirms. Return forms with
  written questions for hand review.
- LinkedIn: postings often write years in Unicode bold digits; run `innerText.normalize('NFKC')` before matching.
  Closing a half-filled Easy Apply offers Save, which keeps a draft for the person.
