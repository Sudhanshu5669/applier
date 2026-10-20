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
- Questionnaire dropdowns (`main button[aria-haspopup]`): JS-click the button, then the `[role=option]`.
  Match questions by text, narrowest pattern first (Barclays' screening question mentions "criminal
  records"; its stakeholder question mentions "screening").
- Some number fields take whole numbers only and treat 0 as empty (PTC experience / notice period).
- Field of Study lists are virtualized: typing doesn't filter; scroll the list to the entry.
- Barclays (`barclays.wd3`): search.jobs.barclays "Apply for job" links go here; one account covers all
  roles. Address Line 1 and Address Line 1 - Local are both required; 10 screening yes/no questions.
- PTC (`ptc.wd1`): "Sign in with Google" works. Sex (Male/Female only) is required under Voluntary
  Disclosures.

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
- Rubrik: graduation-year options stop at 2026 (pick Other); a typed-name NDA field is required.

## Lever (`jobs.lever.co`)
- After the resume upload it fills name, email and phone from the resume and can append them to
  what was typed ("NameName"). Upload first, then check those three fields right before Submit.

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
- careers.cisco.com has its own form with no account, unlike Cisco's Workday links: search the
  role's title there. The tab froze once while parsing the resume upload.
- Direct form: `careers.cisco.com/global/en/hvhapply?jobSeqNo=CISCISGLOBAL<id>EXTERNALENGLOBAL`.
  `file_upload` freezes the tab every time (step-1 parse and step-2 attachment): skip the step-1 upload,
  type the fields, and hand the step-2 "Additional attachments" upload to the person.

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

## Rippling (`ats.rippling.com`)
- No account. The resume upload parses name, email, phone, company, location and links well.
- A Cloudflare "Verify you are human" box appears after the first Apply click: hand it over.
- The page text can't be read with get_page_text (permission); use screenshots or JS.
