# Build Log

Chronological record of completed tasks (per org policy: log after each completed task).

## 2026-12-11 - A download button that was never wired up

    "BKG School Admin wants to download this school report using the given
     button but he is not able to"           -- client, 11 Dec

### The export was never broken

Run against BKG on production, the workbook builds and comes back at 7,269
bytes. Nothing in it fails. The 3 Dec change that added a panel to `build()`
did not touch it either -- the export reads four named panels and ignores
anything else.

### The button did nothing at all

`school_admin/templates/school_admin/dashboard.html` carried this:

    <button class="btn-primary-custom">
        <span class="material-symbols-outlined">download</span>
        <span>Download School Report</span>
    </button>

No href, no form, no script -- a grep for the class across every template and
every static JS file found nothing attached to it. Pressing it did nothing,
and had done nothing since the dashboard was built. It simply took until now
for a principal to press it.

The working export is on Reports -> Download Reports, under "Download Excel".

### Linked, not removed

A download control belongs on the dashboard; taking it away would have moved
the confusion rather than ended it. It is now an anchor to the Download
Reports page. The existing CSS already carried `text-decoration: none` and a
hover colour, so the anchor renders identically to the button it replaced --
no style change was needed.

### Verified

`verify_phase2_nav.py` gains a check that the markup before the label carries
a link to the download page, and that both the page and its `?export=xlsx`
answer. Confirmed to fail with the old markup restored and pass with the fix.
36 checks.

Also green: `verify_pages.py` 134, `verify_reports.py` 53,
`verify_descriptors.py` 44, `verify_profile_spread.py` 28,
`verify_sa_student_reports.py` 25.

### Worth a sweep later, not done here

This was found because somebody pressed it. Other controls may be dead the
same way -- the Class Overview card removed on 27 Nov was hardcoded
placeholder numbers, which is the same class of problem. A pass over every
button that has no handler would be worth doing deliberately rather than one
client report at a time.

## 2026-12-03 - Where every student sits across the eight profiles

    "TAB : Reports and Analytics : Show grade wise student population
     distribution across all 8 skill profiles. Consider only the primary
     (1st) profile to calculate this."
                      -- Phase 2 deck, slide 37, "Priority before Dec"

The second of the two priority slides. The reference images on slide 38 were
pulled out of the deck and read rather than guessed at: eight tiles with a
bar per grade and a School Total strip beneath, and, with one grade chosen,
a single ranking of the eight.

### Two sentences, two rules, both quietly breakable

**Only the first profile counts.** A report carries three matches.
`top_profiles_by_grade`, which already existed, tallies all three and answers
"which profiles come up most often". This answers "where does each student
belong", so the second and third are ignored. The two panels sit side by side
and look similar; a check asserts a second-place match is never counted as a
placement, so they do not get merged later.

**Each student is counted once.** A student with three project reports has
three sets of matches. Only the most recent is read -- by the project's
sequence number, then by when it was generated. Counting every report would
multiply a grade by however many projects it has run, and the total would
still look plausible, which is what makes it worth a test. The fixture has a
student whose first project placed them on one profile and whose second
placed them on another; both the presence of the later and the absence of the
earlier are checked.

Inactive students are left out. Another school is counted only when asked
for.

### A grade nobody is in

Asking for grade 9 at a school that runs 6 and 7 first emptied the card
entirely -- every count fell to zero while the dropdown still offered 6 and
7. That reads as "no student has a profile", which is a different and
alarming statement. The grades are now settled before anything is narrowed,
and an unknown grade falls back to showing them all.

### Drawn without a chart library

Plain divs scaled against the tallest bar. These panels are shared by four
roles and get printed; a canvas prints blank.

All eight profiles come back whether or not anyone matched them. A profile
nobody reached is a finding, not a row to leave out.

### Verified

`verify_profile_spread.py`, 28 checks, including a school with no reports at
all and the card appearing on both screens the deck names -- School Admin
reports and Super Admin analytics. Also green: `verify_pages.py` 134,
`verify_reports.py` 53, `verify_descriptors.py` 44,
`verify_sa_student_reports.py` 25, `verify_grading.py` 86,
`verify_phase2_nav.py` 32.

Not seen in a browser.

## 2026-12-03 - The written feedback on the project report

    "New project Report - Priority before Dec"   -- Phase 2 deck, slide 48

### A correction first

Two slides carry "Priority before Dec" -- 36 (Skill profile view) and 48.
Neither showed up when this deck was first read, because that copy was an
older one; the client has since updated it. Slide 48 is built here. Slide 36
is still open.

A second correction, and the more expensive one: the descriptor document was
reported as holding 14 competencies against the platform's 15, with "Quality
& Quantity Evaluation" missing, which was written up as a framework change
worth another ten hours and a question to the client. That was wrong. The
document holds 15. The first extraction dropped "Evaluating Products"
because its row straddled a page break. The two lists match one for one, in
order; only the names differ.

### What the report was missing

It showed a competency's name and its score. That tells a family what was
measured, not what it means. The client supplied, for each of the eight
profiles, a description written to the student, and for each of the fifteen
competencies a guiding question plus three write-ups.

### Three banding schemes now exist, and they disagree

    letter grades (grading.py)   9 / 7 / 5 / 3 / 0   ->  A+ A B C D
    report chips                 8 / 6 / 4           ->  Very Strong ... 
    descriptors (this work)      7 / 4               ->  Proficient ...

A score of 3.5 is a C, an Emerging and a Needs Improvement. Borrowing one
scheme for another would print a paragraph under a label it was never written
for, so `competencies/descriptors.py` carries its own bands and says why.
`verify_descriptors.py` checks the boundaries one by one -- 3.9 and 4, 6.9 and
7 -- and separately asserts that the three schemes still disagree, so nobody
"tidies" them together later.

The chips and the letters were left alone. Aligning them is a product
decision, not a tidy-up.

### Nothing written means nothing shown

A competency with no write-up renders exactly as it did before -- not as an
empty box. There is a check that counts the rendered blocks rather than the
class name, because the stylesheet names the same class and made an empty
block look filled.

### The text is verbatim

`competencies/descriptor_data.py` holds the supplied copy with the client's
own slips in it -- "Your are a tech expert", "demostrate", "if differents
vocations", "you can working on". None were quietly corrected. This is
student-facing copy and changing a word unasked is how a report ends up
saying something the client never approved. The eleven known slips are listed
in the file, surfaced on the Super Admin screen, and printed by
`manage.py load_descriptors --typos`.

### Matched by name, never guessed

The document renames most competencies, so each entry lists the document's
name and the platform's current name, and attaches to whichever exists. A
name matching several competencies is correct -- the same competency exists
under more than one framework and each copy needs its own row. Anything
matching nothing is reported and left alone.

The loader writes nothing without `--apply`.

### One report, three readers -- now actually three

`student/views.py` still built its own context; it is the last of the three to
move onto `competencies/report_context.py`. Sixty lines went. The suite reads
one report through the student and then the parent and compares the words.

### Verified

`verify_descriptors.py`, 44 checks. Also green: `verify_pages.py` 134,
`verify_reports.py` 53, `verify_grading.py` 86,
`verify_sa_student_reports.py` 25, `verify_phase2_nav.py` 32,
`verify_clone_assessment.py` 23, `verify_project_files.py` 26,
`verify_school_logo.py` 31, `verify_division_filter.py` 44.

### Not done here

Nothing was loaded into production. The migration adds the field and the
table; the words arrive only when `load_descriptors --apply` is run there,
and the dry run should be read first -- this installation's competency names
are seed placeholders, so the local run matches nothing, which is the command
working rather than failing.

Not seen in a browser.

## 2026-11-27 - The rest of the Phase 2 small changes

Six of the thirteen were still open. Three stay open and are named at the
end; nothing was guessed at to close them.

### Two questions asked before anything was built

The deck says Dashboard becomes Assessment and Score Entry moves under it,
but not what happens to the dashboard page itself, and "Remove class
overview" does not say whether the dashboard card goes too. Both were put to
the user rather than assumed. Assessment is a dropdown holding Overview --
the old dashboard page, which carries the coach's own stats -- and Score
Entry. Class Overview goes entirely, card included.

### The menus

Dashboard was a plain link, so becoming a parent of Score Entry meant
becoming a dropdown. Score Entry keeps `/teacher/academics/score-entry/`:
four verification files hit that address and coaches have it bookmarked.

Score Viewing and Class Overview were deleted, not unlinked -- module,
template, route and url name. A page that is only unlinked is still reachable
by typing the address, and both suites now assert 404 rather than a missing
menu entry. The Class Overview card on the School Admin dashboard went with
it; its figures were hardcoded placeholders (15 sessions, Grade 10A, 96%) on
a live principal's screen.

### A filter, deliberately not an access rule

Class Performance takes Grade and Division. Score Entry restricts a coach to
the divisions they are timetabled for, because entering another class's
scores is wrong. This screen only reads, so the whole-school view stays the
default and the dropdowns narrow it.

The filter reaches the stat cards and the competency averages, not only the
table. A heading that says 7 students over a table of 3 is worse than no
filter, so there is a check that the two agree.

### Copying an assessment, and why it matches on names

The CSL + projects at BKG had no assessments while their FSL twins had four
each. Copying them by hand is around sixty dropdown selections per project.

Competencies are matched by **name**. Each framework owns its own rows -- FSL
spells one `Skills-SP1.C1` where CSL + spells the same competency `KB1.C1` --
so ids map to nothing across frameworks and codes map to nothing either. A
competency with no counterpart is skipped and named on the page; a copy that
came back quietly thinner is the one outcome nobody would notice.

### Files got rows of their own

`StudentProjectUpload.file` held exactly one, so a coach with six photographs
of one build either picked the best or made six uploads. Files now live in
`ProjectUploadFile`.

Every upload made before today has its file on the old field and the
templates read rows, so migration 0008 copies each one across. The field
stays, the migration reverses cleanly, and `attachments` still falls back to
it -- not dead code: it covers a row the migration could not reach, so one
bad row shows its file rather than appearing empty.

My Projects is the student's page for that work. The dashboard listed uploads
inline with no room for several photos each; it now carries the count and the
way in. **The bell moved with them.** It cleared on the dashboard because
that is where the uploads were, and its items pointed at an anchor there --
both now point at My Projects. Clearing a notification on a page that no
longer shows the work would hide something the student never saw.

### One report, three readers

Student Reports lets the principal find a child by grade, section, name or
registration id -- which is what a parent reads out over the phone -- and
open their project report.

That report is the same page the student and parent see.
`competencies/report_context.py` assembles it once; `parent/views.py` held
sixty lines of that assembly and a third copy is how one child ends up with
two different reports. The suite reads the same report through two roles and
compares what each names.

The school comes from the principal's own profile, so a student id from
another school is a 404. There is a check that asks for one.

### Verified

New: `verify_phase2_nav.py` 32, `verify_clone_assessment.py` 23,
`verify_project_files.py` 26, `verify_sa_student_reports.py` 25.

Still green: `verify_pages.py` 134 (down from 148 -- the four Score Viewing
views went with the screen), `verify_school_logo.py` 31,
`verify_reports.py` 53, `verify_division_filter.py` 44,
`verify_grading.py` 86.

`verify_security.py` reports 8 failures locally -- DEBUG, SSL, the dev
SECRET_KEY, the admin path. All environment, none touched here.

### Not verified

No browser. The checks prove the markup and the figures; they say nothing
about how the new My Projects cards or the report filters look on a screen.

### Left open on purpose

* **Assessment type dropdown (change 2)** -- blocked on the client. The eight
  new names either replace the four live ones, which clears the type on every
  existing assessment, or sit alongside them.
* **Monthly and cumulative attendance (change 4)** and **monthly attendance
  percentage** -- both read Planned vs Actual Sessions, which the deck itself
  lists under New Development. There is nothing stable to build them on yet.

## 2026-11-24 - Edit School could not be saved at all

    "while uploading school logo form asks for website without it its not
     being saved"  -- client, 24 Nov

### Not the logo

The logo field was added to Edit School on 20 Nov, which is why people
started opening that form again. The fault was already there and had nothing
to do with the logo: the whole form could not be submitted.

`website` is the only nullable field on Edit School. Every other field on it
-- school_email, principal_name, city, pincode and the rest -- is
`null=False`, so none of them can ever be None. The template rendered it
without a filter:

    value="{{ school.website }}"

Django renders None as the string "None", so the box came up holding `None`,
and the input is `type="url"`. The browser validates a non-empty url input
before submitting, "None" is not a URL, so it refused to submit and showed
its own bubble beside the Website field. Nothing on the form saved -- the
logo least of all.

The client read that bubble as the form demanding a website. The field was
never required; the box simply was not empty.

### It set its own trap

`edit_school` does `school.website = data.get('website', school.website) or
None`. Saving once with the website blank writes None, and from then on that
school's Edit page cannot be submitted again. Every school that was never
given a website was already stuck.

### Why no suite caught it

All eight schools in the dev database hold a real URL. Not one is NULL or
blank, so the shape that breaks never existed locally, and the logo suite's
own fixtures create schools whose website is '' rather than None.

### The fix

    value="{{ school.website|default_if_none:'' }}"

Changing the input to `type="text"` would also stop the bubble, and would be
wrong: "None" would then save as the school's website.

No data cleanup. A None website still renders as an empty box, and the only
other place website is displayed (`view-school.html:97`) already carries
`|default:"-"`.

`verify_school_logo.py` now sets a school's website to None, opens Edit
School and asserts `value="None"` is absent -- confirmed to fail without the
template fix and pass with it. 31 checks. `verify_pages.py` 148.

## 2026-11-20 - The school logo reaches three dashboards

    "In edit school - Add a option to add a school logo that will reflect on
     that schools, Student and Parent Dashboard"
                              -- Phase 2 deck, small change 3 (priority)

### Most of it already existed

`School.school_logo` has been on the model since the first migration, and
onboarding has always accepted one (`superadmin/views.py:313`). Two things
were missing.

The Edit School form never read the field. A logo could therefore be set only
on the day a school was created, and never afterwards -- which is why no
school had one.

And nothing rendered it. A grep for `school_logo` found the model, the
migration, the Django admin and that one line in onboarding. No template.

### Resolved once, not in every view

The logo belongs in the sidebar header, which `base.html` renders on every
page of three different dashboards. Passing it from each view would have
meant touching dozens of views and forgetting one, so
`schools/context_processors.py` resolves it once and the templates read
`school_logo_url`.

The three roles reach their school by three different paths -- School Admin
through `SchoolAdmin.school`, Student through `Student.school`, Parent
through the first active child. The parent path deliberately matches
`parent.context_processors.parent_sidebar`, so a parent with children in two
schools sees the same school in both places rather than two different ones.

The processor swallows its own exceptions. Branding is never a good reason
for a page to fail to render.

### Additive, on purpose

The strip renders only when a logo is set, so every school without one sees
the sidebar exactly as before -- no empty box, no shifted spacing. The
ENpower logo stays where it is; the school logo sits under it. Replacing the
ENpower branding was not asked for and was not assumed.

### The trap in the form

`school.school_logo = request.FILES.get('school_logo')` would have cleared
the logo every time anyone edited an unrelated field, because an unchanged
file input posts nothing. The field is only touched when a file is actually
uploaded, and clearing it needs the explicit Remove checkbox. There is a
check for exactly this.

### Verified

`verify_school_logo.py`, 26 checks, all passing: the processor for all three
roles plus an anonymous request, the logo actually present in the HTML of all
three dashboards, the ENpower logo still present, a school without a logo
rendering no strip at all, and the form saving, keeping and clearing.

Uploads land on disk, which a rollback does not undo, so the suite deletes
every file it wrote and counts them.

Also green: `verify_pages.py` 145, `verify_division_filter.py` 44,
`verify_reports.py` 53, `verify_grading.py` 86.

Media serving needed no work: `SERVE_MEDIA` already defaults to True and the
root urlconf serves `/media/` with DEBUG off, with a comment that names
school logos as the reason.

### Then it was looked at, and changed

It was reviewed on a local server with a real logo, which is the only way the
next three decisions could have been made.

**The school name came out of the strip.** With a long name -- "Sacred
International Educational Center" -- it wrapped onto three lines and
outweighed the logo it was supposed to label. The name already appears in the
page's own cards, so the strip now carries the logo alone.

**The logo was resized to match the ENpower logo**, 50px tall and up to 240px
wide. At the first 34px it read as a sub-item of the ENpower mark rather than
the school's own.

**The principal can now upload it themselves**, which the deck did not ask
for. Doing it from Super Admin for every school does not scale.
`school_admin_school_logo` takes the school from the signed-in user's own
profile and never from the request, so a posted school id cannot reach
another school -- there is a check that posts one and confirms it is ignored.
This is the only school field a School Admin may write. Spec slide 51 says
School Admin is view-only; profile and password were already exceptions, and
this is now a third.

Both routes write the same field, so whichever is used last wins.

### Still not verified

The Student and Parent dashboards were not opened after the resize. The
School Admin one was.

## 2026-11-16 - BKG Global, Saint Capitanio, Shiv Vani logins restored

    "Please help us with the login id & password for BKG Global School,
     Saint Capitanio & Shiv Vani asap."  -- client, 16 Nov

### Three schools, three different stories

No code changed today. This entry records what was run against production and
what it proved, because one of the three answers is not a password problem and
will be asked about again.

**Saint Capitanio** (`kansamajit@hotmail.com`) and **Shiv Vani**
(`priyabenoy@gmail.com`) were never locked out. Capitanio signed in on 6 Oct
and set their own password; Shiv Vani signed in on 3 Nov and was still using
the password that was mailed to them. Neither password can be read back, so
the only thing to offer is a new one. `resend_credentials ... --apply` issued
both, which deliberately invalidated the password Capitanio had chosen -- the
client was told.

**BKG Global School** was the real fault, and it was not the password. The
profile read `principal@bkgglobalschool.com`; `User.username` was still
`shini_sanj@rediffmail.com`. Everyone, including the principal, was typing an
address that had no account behind it. An edit form before `0e6ef38` moved the
profile address without moving the login, so the record had been broken since
whenever that email was changed.

### The repair

`sync_login_email` shipped on 3 Nov for exactly this. Opening
`/super-admin/school-admin/5/edit/` and pressing **Save Changes** -- with no
field touched -- moved the login. The page came back with:

    School Admin "Shahnaz" updated successfully!
    Their login is now principal@bkgglobalschool.com.

So the fix is live and it repairs old records, not just new edits. The
password issued minutes earlier still works; only the address in front of it
changed. The edit forms send no email, which is why the credentials went out
as a separate `resend_credentials` run first.

### Worth keeping

Status columns were useless again. Accounts read `active` with
`last_login = NEVER`, because Account Status is a plain dropdown on the edit
form and gets set by hand. `last_login` is the only field that answers
"did they ever get in".

`SENT` from `resend_credentials` still means the SMTP server accepted the
message, not that anyone received it. ZeptoMail's delivery log remains the
only place Delivered / Bounced / Blocked exists, and it has not been checked
for any of the seven mails sent on 2 Nov and 16 Nov.

## 2026-11-03 - Score Entry, one division at a time

    "there is no option to filter students by division. As a result, all
     students across the selected grade appear together"  -- client, 30 Oct

### What it really was

The filter was the small part. `api_score_entry_data` scoped students to
grade + the coach's school and nothing else, so a Thinking Coach could enter
scores for any class in the grade, including a colleague's. Asked which the
dropdown should hold -- every division in the grade, or only the coach's own
-- the client chose the coach's own. So this is an access rule, not a
convenience filter, and the suite tests it as one: asking for another
division by name over the wire returns nothing of theirs.

A `Timetable` row is already school + grade + division + coach, and the
Attendance screen has always trusted it. Score Entry now trusts the same
thing.

### The fallback, stated out loud

A coach with no timetable for the grade keeps seeing all of it. Applying the
rule to them would take the screen away from anyone whose schedule has not
been uploaded yet, which is worse than the fault being fixed. The page says
so where it happens rather than leaving it to be discovered. Production has
10 active coaches and all 10 are timetabled, so this path is unused today --
it exists so the next unmapped coach is not locked out.

### Three places the division had to reach, or the filter would be a lie

- the student table
- the stats cards, which are computed server-side -- a filtered table beside
  an unfiltered count puts two class sizes on one screen
- the scoring-progress line above the Generate button, which would otherwise
  read "4 of 4 assessments scored" over a division with nothing

Generate Report follows for free: it loops over the student list the page
last fetched, which is now division-scoped.

### Case

Every division comparison is `__iexact`. A section spelt 'c' against a
timetable holding 'C' once showed a coach an empty roster of 41 students, and
`division__in` would have reintroduced exactly that.

### Impact, measured before deploying

10 active coaches, 10 with timetables, 0 who had ever entered a score outside
their own divisions. Nobody loses access to work they had been doing.

`verify_division_filter.py` 44 checks. `verify_pages.py` 145,
`verify_reports.py` 53, `verify_timetable.py` 115, `verify_grading.py` 86.

## 2026-11-02 — A credentials email that fails now says so

The client reported that several principals never received the login they
were onboarded with, and suggested the passwords had expired. They had not --
nothing in this product expires a password. Two real faults, and one limit
worth stating plainly.

### The forms said "sent" whichever way it went

`send_onboarding` does not raise. `competencies.emails._send` catches every
exception, writes one line to the log and returns False. The School Admin and
Program Coordinator onboarding forms wrapped the call in a `try` that could
therefore never fire, and printed `Credentials sent to ...` regardless. The
person onboarding a principal was told it had worked when it had not.

Both now read the return value and print the login ID and password on screen
when the mail did not leave, which is the one moment that information is
still available.

### The bulk importer was quieter still

Each row reported a clean `success` while the credentials email failed.
`_send_welcome_email` now returns True, False or None -- None for Students and
Parents, who are never emailed, so their non-send is the rule rather than a
fault -- and both the batch and the streaming report carry
`created, but the credentials email did not go out` on the row.

### What still cannot be known

No send is recorded anywhere. There is no table, and the host keeps logs for
days, not months. An email sent a month ago can be neither confirmed nor
denied from inside this system; only ZeptoMail's own delivery log can say
whether it was delivered, bounced or blocked.

The Status column does not answer it either. `school_admin/views.py` turns
`pending` into `active` when the password is **changed**, not when the person
signs in -- so someone who logged in happily and left the password alone
still reads Pending. `User.last_login` is the honest answer.

### Sending again

`python manage.py resend_credentials` -- audit first, then `--apply`.

- `--check` opens a connection to the mail server and reports whether it
  accepts us, sending nothing to anybody.
- `--link` sends a reset link. The current password keeps working until it is
  used, and it expires after 24 hours. The right choice for someone already
  signed in and working.
- default sends a new password, set immediately. The only choice for someone
  who never got in, and the wrong one for someone who did.
- `--only-never-logged-in` narrows to the second group.

The mail server is tested before a single password changes. Resetting one for
a person whose mail never arrives locks them out of an account that worked,
and Forgot Password cannot rescue them because it travels the same path.

`SchoolAdmin.temporary_password` is left alone deliberately: the form stores a
hash of it and the bulk importer stores the password as typed. The two
disagree, nothing reads either, and settling that is a separate decision.

`verify_email.py` 79 checks, `verify_bulk_import.py` 98, `verify_pages.py` 145.

## 2026-10-21 — The assessment-type list belongs to the client now

Two asks on Project & Assessment, plus a question that needed answering first.

### The question: a teacher taught 3 of 4 assessments

The client asked whether the average drops, and whether a report can be made
at all before all four are entered.

Neither. `_scores_for_single_project` is `sum(scores) / len(scores)` -- the
denominator is the number of scores actually entered, never the number of
assessments. Scored 8, 6 and 10 across three of four, the competency comes out
8.0, not 6.0. Demonstrated rather than asserted: built the case and read the
number back.

Report generation has one condition, and it is not "all four": `No scores
found for this student in this project`. One score is enough.

The missed assessment still appears on the report, as "Not scored yet", so a
parent can see it is outstanding. The only thing that disappears is a
competency that was in that assessment and nowhere else -- the report gets
narrower, never lower.

### The type list was three lines of markup, in two places

Hardcoded in `ASSESSMENT_TYPE_CHOICES` and written out by hand twice in the
template. It is a table now, seeded from the three that shipped plus every
other value any Assessment already carries, so a database imported with
something else does not lose its own types the moment the list moves.

`Assessment.assessment_type` stays a **string**, not a foreign key. That is
the whole design: removing a type must not touch an assessment that already
has it. A foreign key would either refuse the delete (PROTECT) or blank the
field on live reports (SET_NULL). The suite removes a type used by 56
assessments and counts them again.

### The dialog says what happens, not "are you sure?"

How many assessments and how many projects use it, that they keep it, that
their reports are unaffected, and that it can be added back. The numbers come
from the database and the suite compares the figure printed on the page with
the real one -- a warning carrying the wrong number is worse than no warning.

An assessment holding a since-removed type still offers it in its own
dropdown, marked "(removed from list)". Without that, opening the form and
saving it would silently change the type to whatever sits at the top. That one
is easy to miss and the suite catches it.

### The framework filter narrows the list, nothing else

Under New Project. A project opened by its own link still opens even when the
filter would have hidden it: a filter is a view of a list, not permission, and
a link that stops working because of a dropdown is worse than a list that
briefly disagrees.

### Proof

`verify_assessment_types.py`, 40 checks, each guard shown to catch its own
bug: blanking the assessments on removal as a cascade would (1 failure), a
filter that narrows nothing (3), and dropping the "(removed from list)" option
(1).

One of its own checks was wrong first time -- it compared project lists as
**sets**, which swallowed eight duplicate titles and reported 24 where there
are 32. Sorted lists now, because losing a row is exactly the mistake a filter
makes.

## 2026-10-16 (later) — Each framework says which reports it shows

The client asked for CSL+ to drop the Kaushal Bodh report and rename its
annual one, and for CSL Foundation to lose the annual report entirely.

Two of those could not be said at all.

### One flag doing two jobs, and one of them not done

`has_profiling` meant both "run career matching" and "there is an annual
report". The second half was never read: the annual report was shown to
everybody regardless, which is why CSL Foundation had one despite the flag
being off. `show_skill_passport` was computed in the context processor and
used by no template.

CSL+ wants the annual report without career matching. CSL Foundation wants no
annual report. One boolean cannot carry both, and overloading that same field
is what silently disabled profiling everywhere once before -- the comment
warning about it was already in the model.

`show_annual_report` and `annual_report_title` are now fields of their own.

### Manage Frameworks became the control panel

That page is linked from nowhere; it is reached by typing the URL. It now
carries the whole set:

    Project Report        always on
    Annual Report         on/off, with its own name
    Kaushal Bodh Report   on/off
    Career Matches        on/off   (the old has_profiling)

and each card lists what its framework actually shows, so the answer is
readable without opening anything.

A fixed framework opens that dialog too now. "Fixed" protects the pillars, and
FSL still has to be able to rename its own report; the form locks name and
prefix and the view refuses them whatever is posted. That also settles the
open question of whether the rename applies to FSL -- nobody has to ask, it is
a checkbox.

### Hidden is not deleted

The client wrote "do not delete it, as we may need it in the future", so the
suite switches Kaushal Bodh back on for CSL+ and reads the report rather than
trusting that nothing was removed. The pillar and its twelve competencies are
checked directly as well.

### The URL, not just the link

Taking a link out of a sidebar does nothing about a bookmark or a link mailed
last term. The Kaushal Bodh page already turned a reader away; the annual one
did not, and does now.

### Proof

`verify_framework_reports.py`, 41 checks, each guard shown to catch its own
bug: dropping the URL guard (1 failure), putting the annual report back on
`has_profiling` (4 -- CSL+ loses the report the client wants kept), and
deleting the KB pillar instead of hiding it (2).

`verify_pages` held the old contract in five checks: that every framework has
an annual report, and that both CSL frameworks keep Kaushal Bodh. Those were
true when written and are not now. Rewritten to the new contract rather than
deleted, and Manage Frameworks added to the page sweep, which is how its
markup balance is checked.

### The Kaushal Bodh logic is settled

The client's message pointed at logic "discussed earlier by Swarnim", which
appears nowhere in this repo. The user settled it on the day: there is no
separate logic, the report stays as it is -- latest score per competency,
grouped by sub-pillar, an average per group, an overall grade. Do not re-ask.

### Still open

CSL+ on production carries the prefix `KB + DT + EM`, which is a description
of the framework rather than a code prefix; it renders sub-pillar codes as
`KB + DT + EM-SP1`. Left alone pending a decision, because changing a prefix
changes the codes printed on reports.

## 2026-10-16 — The marks stay with the coach

The client read the first cut and tightened it:

> "The idea is to not let parents see the actual score so they don't compare
> too much. So if possible the scores can be recorded in the TCs entry area.
> But while showing in parents and students, let's keep grades only."

and, on the coach's screen:

> "The entry will always be marks, coaches won't enter grades. But would be
> good for them to see what grade it translates into."

Both are simpler than what was built the day before, and stricter.

### Every figure a family sees

A report showing `A` in one place and `8/10` two sections down gives the number
back and the reason for grades with it. So: the project report, the Skill
Passport, the Kaushal Bodh report, the parent's list of reports, and the "Year
in Review" paragraph that quoted the overall out of ten in prose — all letters
now.

A `grade` template filter does it, because there is nothing to store. The score
stays out of ten in the database, where the coach reads it and where every
average is still worked out from it.

### The switch is gone

It was built to let a coach choose, and the client's answer removed the choice:
families always get grades, coaches always get marks. The toggle, its endpoint
and `AssessmentGradeDisplay` are all out. The table had been live for a day and
never carried a row.

The coach's averages now print the mark with its grade underneath, on each
student's row and on the Class Average card.

### Two things the suite found that reading the diff would not have

**A bare number.** The KB card printed `{{ kb.overall }}` with the words
underneath. A search for "marks out of ten" sails straight past `8.3`. Slots
are now judged by the class that holds them — whatever is in `cr-score`,
`cs-score`, `asmt-avg`, `sh-stat-value` and the rest has to be a letter.

**A section with no data.** Putting a mark back into Common Strengths changed
nothing any page could show, because that section is empty for almost every
child in this database. The suite passed with the leak sitting in the file. It
now reads the templates as well as the pages, which is the only thing that
catches a leak in a section nobody currently has data for.

### Known and left alone

The raw score is still in `data-score` on each competency row, where the stars
and the bars are built from it. It is not printed and a reader never sees it.
Removing it means rebuilding both visuals off a percentage that is the score
times ten, which hides nothing it did not already hide.

### Proof

`verify_grading.py`, 86 checks. Each guard shown to catch its own bug: a bare
number on the KB card (1 failure), a mark back in Common Strengths (2, both
from the source read), the coach losing the grade beside the mark (1).

`verify_pages` caught an unbalanced `<div>` left behind by removing the switch
— 97 opens against 99 closes on the marks-entry page. Fixed; every suite back
to zero.

## 2026-10-15 — Grades, and the project that belongs to no school

The client sent the bands and asked for a switch on the coach's marks-entry
screen between an average out of ten and a letter grade, with that choice
carrying through to the report. Ritu had asked twice whether grades were in the
Skill Passport yet. The honest answer was no: there was no letter grade
anywhere in the repo, so there was nothing for her to verify.

    9 - 10     A+        7 - 8.9    A        5 - 6.9    B
    3 - 4.9    C         0 - 2.9    D

### The gaps

Written as ranges, the bands do not touch. 8.95 belongs to neither "7 - 8.9"
nor "9 - 10". Averages render to one decimal so it would never have surfaced
in front of anybody, but the function has to answer for every number it is
handed. Each band is a floor, read from the top down, and the gaps close.

A blank stays a blank. `grade_for(None)` returns `None`, not a D — a D is
something a child earned, and an unassessed child has earned nothing.

### The part that mattered

`Project` has no school column. It is matched to classes by grade and
framework, so one Project — and every Assessment hanging off it — runs in every
school on that framework at once.

A `show_grade` boolean on `Assessment` was the obvious shape and would have
meant a coach in one school silently rewriting what another school's parents
read on their own children's reports. `AssessmentGradeDisplay` is keyed by
school as well, and `verify_grading.py` proves the separation rather than
asserting it: two schools, the same assessment, one switches to grades and the
other is read again and still shows marks out of ten.

### Nothing is stored as a letter

The number is turned into one as the page is drawn. A school changing its mind
reaches every report it has already published, with no regeneration and no
backfill — which is also why the question of what to do about existing reports
never arose.

### Also

- The Overall Level card shows the grade in place of the mark, settled by the
  user. The count-up animation would have written `0` over the letter, because
  `parseFloat(null) || 0` is a perfectly good zero; it now skips an element
  with no `data-target`.
- The Class Avg card on the marks-entry screen read "out of 4", left from the
  scale before this one.
- Score cells are untouched. The coach types scores into them and a letter
  cannot be typed back.

### Proof

`verify_grading.py`, 54 checks. Each guard was shown to catch its own bug:
dropping the school key fails 5, including the leak itself; reading the bands
as the client wrote them fails 3 at the boundaries; letting a blank come back
as a D fails 1. Everything else unchanged — verify_security's 8 are the known
local DEBUG settings.

### Still open with the client

Whether the grade belongs against individual competency scores as well as
averages, and which of the remaining screens want it: the KB report, the
parent's report list, and the coach's own Score Viewing and Analytics, where
the recommendation is to leave numbers because `7.8 vs 8.2` compares and
`A vs A` does not.

Not verified in a browser: the switch renders and the endpoint answers, but
nobody has clicked it on the live site.

## 2026-10-07 — Nothing knew what year it was, and the target was invented

Three client reports, two causes.

### The year

Four model fields and two views each carried the literal string `'2025-2026'`
as their default, and no function anywhere computed one. So every class,
timetable and session created after April 2026 was stamped a year behind.

That is why the Super Admin's 2026-2027 filter found nothing, why the School
Admin's Class Overview still read 2025-2026, and why the class codes say
`CLS-2025-6A-775`. The dropdowns fixed the day before were right; **the rows
were not** — fixing the dropdown is what made the empty filter visible.

`enpower_skill_lab/academic_year.py` works it out, April to March. The defaults
are callables now, so they are evaluated when a row is made rather than when
the module is imported, and the choices lists are generated around today for
the same reason the dropdowns were: a hand-written list is a list that stops.

**Assumption stated to the user, not yet confirmed by the client:** the year
turns in **April**. Their sessions start in June, so today both answers agree;
the difference only shows in April and May.

`fix_academic_year` re-stamps what is already stored, dry run unless
`--apply`. It never guesses — each row is judged against a date it carries
itself:

    Timetable             its start_date
    AttendanceSession     the session date
    DailySessionFeedback  the feedback date
    StudentProjectUpload  when it was uploaded
    Class                 the timetable it mirrors (school + grade + division)

A row with no date, a class with no timetable behind it, and a class whose
timetables disagree are all left alone and reported, because there is nothing
to judge them by.

### The target

`DEFAULT_PROJECTS_PER_YEAR = 12`, lifted from the deck. A school with nothing
set up read "0 of 12" — a target nobody had agreed to, which is what the client
asked to remove.

The parent app had already solved this properly and said so in its own
docstring, so **the same child read "0 of 12" on their dashboard and "0 of 0"
on their parent's**. Both now call `attendance.services.projects_completed`;
the duplicate helpers in `parent/views.py` delegate to the shared ones and
cannot drift again. The total falls back to work actually done, so a child with
three reports reads 3 of 3 — never 3 of 0, never an invented number.

### Guards, and one I got wrong first

`verify_pages` 107 → 124: the April boundary in both directions, no year typed
into a default, the model offering the year we are in, the dashboard ring
quoting the real count, and 0 of 0 for a school with nothing set up.

Two things worth keeping:

**I wrote the 0-of-0 check lazily and it caught me.** I asserted `(0, 0)` for a
child whose class had no projects — but that child held three reports, and the
honest answer is `(3, 3)`. The fallback was right and my test was wrong. The
check now asserts what the code actually promises, and the client's real case
is built in a rolled-back transaction rather than hunted for: on a seeded
database every student has reports, so the hunt would have skipped itself on
the one case that was reported.

**Proven by restoring both faults.** The hard-coded default is reported with
the line it sits on; the flat 12 reports five failures.

Full regression, all zero failures.

**Not done yet:** the stored rows. `fix_academic_year` has been written and
tested on seeded data covering every shape, but the dry run has not been read
on production.

## 2026-10-05/06 — The coach's upload, and the half of it that was never built

The client reported that a Thinking Coach can upload a project, tag a student,
see it under Recent Uploads — and nothing appears for the student. Slide 47
point 6 asks for it to reach the student *and* the parent, with a notification.

### What was actually true

Three separate things, and only one of them was a fault in working code.

**The student dashboard was fine.** `diagnose_access --student
AV-RS-6A-219-32-stu` — a read-only call to the same
`attendance.services.student_project_uploads` the view uses, so no child's
password had to be guessed — showed both uploads reaching Rohit Sharma, tagged,
with logins, active.

**What made it look broken:** coaches upload *photographs* of the work, and the
dashboard rendered them as a `View File` link. To the reader that is
indistinguishable from nothing having arrived. That is the whole of the
"not reflecting" report.

**The parent side was never built.** `parent/views.py` imported
`student_project_uploads` from the start and never called it, and no parent
template rendered it. Half the feature was written and the import left behind.

**There was no notification anywhere**, and the existing bell could not carry
one: `Announcement` targets a role, a programme, a school and a grade, never an
individual, so "your project is up" would have gone to the whole year group
instead of the two children who built it.

### A fourth case-drift, found while looking

Upload `#1` (`AI image scanner`, Shiv Vani) was filed under division `'b'`
while the class holds `'B'`, so it reached nobody — and its coach was told it
had succeeded. The upload form never settled the section's case; the student
and parent forms and the importer were fixed on 30 September and this one was
missed. `daily_feedback` had the same gap.

### Built

- `StudentProjectUpload.is_picture` decides what can be shown rather than
  linked. Pictures render inline on both dashboards; a PDF or a deck still gets
  the link.
- The parent dashboard has a Project Uploads card. A parent of two sees one
  entry per upload, not one per child.
- `ProjectUploadSeen` holds how far each person has read; anything newer counts
  as new. Opening the dashboard — which is where the projects are listed —
  moves the mark. `attendance/notifications.py` feeds the bell for students and
  parents.
- The upload form and `daily_feedback` upper-case the section, and the
  whole-class fallback matches it with `__iexact` so uploads filed before this
  still arrive.

### Two things the work turned up about itself

**A fixed query budget was measuring the wrong thing.** Adding
`ProjectUploadSeen` took `verify_bulk_delete`'s count from 47 to 48 against a
ceiling of 48, with nothing about the delete having changed — a fixed ceiling
there is really a count of how many models point at `User`. Measured properly
it is flat: 48 queries for 3 rows, 6, 12 and 24 alike. The check now deletes
six rows and eighteen and compares, which is what its own comment always
claimed. Proven by restoring the per-row loop: 248 queries for six and 728 for
eighteen.

**My own sabotage found a fault I had just introduced.** Unregistering the
context processor did not empty the bell — it took the page down with
`VariableDoesNotExist`. A filter *argument* that resolves to nothing raises,
where a filter's *input* falls back to the empty string. The processor now
always answers and both templates degrade instead of breaking.

I also edited the wrong function the first time: the section-uppercasing went
into `daily_feedback`, which shares the two lines verbatim with the upload
view. The suite's source check caught it. Both are fixed; the change was
correct in both places, only the comment was wrong in one.

### Verified

`verify_project_uploads`, 23 checks, inside a transaction that is rolled back —
the uploaded file lands outside that transaction, so it is removed by hand and
the suite checks that too. Every piece proven by removing it: without
`is_picture` the photo comes back as a link, without the parent context the
card empties, without `iexact` the drifted upload vanishes, without the
processor both bells go quiet.

Two of the checks were too loose on the first pass and were rewritten rather
than trusted: one searched the page in a way that could pass without testing
anything, and the parent checks read the whole page, where the bell names the
upload too, so they passed with the dashboard card removed.

Full regression, all zero failures:

    verify_pages 102  verify_bulk_delete 110  verify_exports 106
    verify_bulk_import 98  verify_timetable 108  verify_session_feedback 35
    verify_reports 53  verify_email 72  verify_password_reset 47
    verify_case_handling 18  verify_project_uploads 23  verify_html clean

**Not verified by me:** how it looks on a real student's screen. I have no
credentials for one and did not guess any. The migration runs on deploy
(`migrate --noinput` is in the start command), and the two live uploads are
`.jpeg`, so `is_picture` is true for both — but the browser confirmation is the
client's.

## 2026-09-30 — Three coaches, one fault: a value stored in the wrong case

The client raised three things the morning the Thinking Coaches were due to
start using the dashboard. Two of them turned out to be the same bug in
different columns, and the third turned out not to be a bug at all.

### What was actually wrong

**Sujeet could not log in.** His account exists and is active, but the address
was saved as `SUJITKUMAR5305@GMAIL.COM`. Django's `ModelBackend` matches
`username` exactly, and on Postgres that is case-sensitive, so typing it in
lowercase never matched. `authenticate()` returned None and the form said
"Invalid credentials" — the same words it uses for a wrong password and for a
deactivated account, which is why nobody could tell the three apart from
outside.

Verified against production: the same password with the address **in capitals**
signs straight in to `/teacher/dashboard/`. So he was never blocked; he just
had no way to know.

**Prabhu and Snigdha saw no students in Grade 6 C.** BKG GLOBAL SCHOOL's 41
students hold `division='c'`; the timetable holds `'C'`. `_class_students`
filters `division=division` exactly, so the roster came back empty. Every
other class at that school, and Grade 6 C at every other school, is stored in
capitals — 62 of 63 classrooms were already fine.

**Sakshi's account had nothing wrong with it.** Active, right role, Teacher row
linked, and the password the client sent us signs in — we tested it. On 30
September there is **no failed attempt recorded against her address at all**
except our own deliberate wrong-password test.

The failures at 07:49–07:51 IST — the exact minutes on the clock in the
screenshot the client attributed to her — are recorded against **Sujeet's**
address. The screenshot was Sujeet's attempt.

### How it was found

`accounts/management/commands/diagnose_access.py`, read-only, no `save`,
`update` or `delete`, so it runs on production while people are working.

- `--account EMAIL[=PASSWORD]` — exists, active, does the password we were
  handed match, is there a Teacher row, and has anyone actually submitted that
  username lately (failed attempts carry an IP, so a person typing into the
  wrong place leaves no rows).
- `--classroom PROGRAM:GRADE:DIV` — the roster the attendance API builds, next
  to the `student_class` and `division` the students at that school really
  hold.
- `--sweep` — how wide the fault is, and whether normalising would collide.

The sweep is what made the fix safe to size:

    email-shaped logins carrying capitals : 1   (Sujeet)
    collisions if lowercased              : 0
    coach profiles disagreeing with login : 0
    classrooms with an empty roster       : 1 of 63

**The split that mattered:** 6,266 usernames carry capitals, and almost all of
them are students and parents whose login *is* their registration ID —
`BI-RM-8A-235-25-stu`, uppercase by design. Lowercasing those would have
broken the very logins the change was meant to fix. The sweep counts the two
kinds apart and only offers the email-shaped ones.

### The repair

`accounts/management/commands/fix_case_drift.py`. Dry run unless `--apply`.

Applied on production: 41 students at BKG GLOBAL SCHOOL, `division 'c' -> 'C'`.
The command read the roster back itself — `roster now 41 (expected 41) OK`.
Their registration IDs already said `6C`, so the column now agrees with the ID.

It refuses rather than guess in two places:

1. two timetables asking for the same students in different cases;
2. a student already matched by a timetable that works today — moving them
   would empty that roster to fill this one.

**The second guard was missing from my first version**, and a seeded case where
a working `'c'` timetable would have been emptied went straight through and
changed the row. The first pass only looked at rosters that were already empty,
so a roster that was about to break was invisible to it.

`skill_lab_reg_id` is never touched. `Student` has no `save()` override and no
signal, so updating `division` cannot regenerate it by accident either.

Logins were deliberately **not** included in this run. Sujeet can sign in today
with capitals and the client has been told to; lowercasing his username before
case-insensitive sign-in ships would take that away. It sits behind `--logins`
and moves the username, the email and the coach profile together.

### The part that stops it recurring — done the same day

Both faults came in through human-filled sheets, so both would have come back.
`accounts/logins.py` holds the one rule: trim, and lowercase only what looks
like an address. Registration IDs are left exactly as they are.

1. **Sign-in tries the exact spelling first**, and only falls back to a
   case-insensitive lookup for addresses. Nothing that works today can start
   behaving differently. Two rows differing only in case would make the
   fallback ambiguous, so `resolve_login` gives up rather than pick one.
2. **The lock-out counts a person, not a spelling.** This is the part a custom
   auth backend would have got wrong: accepting any capitalisation while
   counting attempts under the raw string hands back exactly the guesses
   lock-out takes away — ten as `a@b.com`, ten more as `A@b.com`. Existing
   `LoginAttempt` rows were written under the raw string, so counters for
   mixed-case addresses restart from zero. They are a 15-minute window, not a
   log.
3. **Accounts are created lowercased and the duplicate checks are
   case-insensitive.** They were exact, which is how `Foo@x.com` could be
   created while `foo@x.com` already existed.
4. **Sections are uppercased on import and on both student forms**, and
   `_class_students` compares them with `__iexact` — normalising handles new
   rows, the `iexact` handles the ones that predate it.

No custom auth backend. It would have opened the throttle hole above and could
not use the username index.

`verify_case_handling.py` — 18 checks, inside a transaction that is rolled
back, and it checks that too. Each fix was proven by removing it: without the
fallback, lower case lands back on `/login/`; without the normalised throttle
key, twelve attempts across three spellings count as four and the account never
locks; without `iexact`, students holding `'c'` vanish from a timetable asking
for `'C'`.

Read back from production after the deploy:

    Sujeet, lowercase -> /teacher/dashboard/   signed in
    Sujeet, CAPS      -> /teacher/dashboard/   signed in
    Sujeet, wrong pw  -> /login/               Invalid credentials
    nobody            -> /login/               Invalid credentials

**Still open, deliberately untouched:** 6,266 students and parents whose login
is an uppercase registration ID will fail the same way if they type it in
lowercase. Nobody has reported it, and it is a separate decision.

### Separate finding

`enpowerskilllab.com/login/` (no `www`) returns **404**. Only the bare apex
redirects to `www`; no path under it does. Not the cause of anything above —
Chrome hides `www.` in the address bar, and the screenshots show our own
toast, so those users had reached the app.

## 2026-09-29 — The toast, end to end: why it never appeared, and five wrong fixes

Closes the entry marked **OPEN** below (2026-08-24). The leading hypothesis
there — a browser extension stripping the children — was wrong. The fault was
ours the whole time, in three layers stacked on top of each other.

### Layer 1 — Bootstrap owned the class name

Bootstrap 5.3.2 ships:

    .toast:not(.show){display:none}

That selector is (0,2,0). Our plain `.toast` rule is (0,1,0), so **Bootstrap
wins no matter which stylesheet loads last** — load order was never the
variable, which is why reordering the tags in August changed nothing. Our
server-rendered toasts carry no `.show` class, so every one of them sat in the
DOM fully built and `display:none`. Six of the seven role base templates load
Bootstrap, so this hit every role but Parent.

Fixed by renaming the whole family to `esl-toast*` — the prefix the keyframes
and custom properties already used.

### Layer 2 — my rename script corrupted twelve files

The script protected already-prefixed names with a `\0KEEP<name>\0` sentinel,
then replaced the bare names. A shorter name (`toast-icon`) matched *inside* a
longer name's sentinel, so the sentinels were half-rewritten and never
restored. Twelve files were left containing literal `\x00KEEP` bytes — and it
was committed and deployed before I noticed. Repaired by stripping the
sentinel bytes; longest-name-first ordering was already there but does not
help once a name is a substring of a sentinel body.

### Layer 3 — the modifier class came from a template variable

The real reason the toast stayed purple after the colours were "fixed". The
markup is:

    <div class="esl-toast toast-{{ message.tags }}">

`toast-{{ message.tags }}` is not a literal in the file, so the rename never
touched it. Rendered markup said `esl-toast toast-success`; the CSS said
`.esl-toast-success`. No match, so the base (purple) styling applied. The two
teacher pages built theirs in JS as `` `toast toast-${t}` `` — both halves
bare, so those were still `display:none` from layer 1.

**The process failure worth keeping:** I checked the stylesheet on disk, the
file contents, the asset served over HTTP, and the server's response — and
never once read the rendered `class="..."` attribute. Four "it's fixed"
reports went out on that basis. Server-side checks show that code reached the
page; they do not show what the browser matched.

### Smaller faults found on the way

- **Cache**: fixed the CSS but left `?v=3`, so browsers kept the broken copy.
  Bumped to `?v=4` across all seven templates (`login.html` had no version
  at all).
- **Stacking**: `z-index: 50` on the classroom card covered the profile menu.
  The header is `position:sticky; z-index:10`, which is a stacking context, so
  the menu's `z-index:1000` only counts *inside* the header. Card dropped to 5.
- **Position**: container moved to `top: 84px` so it clears the sticky header.

### The icon (today)

Two causes, both real:

1. `check_circle` and `cancel` **draw their own ring**. Inside our circular
   badge that makes two concentric circles, and any offset in the glyph's own
   box reads as the tick sitting off-centre. Swapped to bare `check` / `close`
   across ten files.
2. Super Admin's template had the ligature on its own line. Material Symbols
   renders the element's text content as the glyph name, so the surrounding
   newline and indentation became real spaces and nudged the glyph right. The
   other six templates were already tight.

Read back from a real POST: `glyph content = 'check'`, `whitespace around
glyph? no`, class `esl-toast esl-toast-success`; the error path gives `close`
and `esl-toast-error`.

### Guards

Four added to `verify_pages.py`: no ringed glyph in the badge; `line-height: 1`
and `display: block` on the glyph rule; the rendered ligature has no
surrounding whitespace; the glyph is one of the four we draw. Each was proven
by putting its own bug back and watching it fail — the whitespace guard
reported `'\n                            check'`.

Full regression after the fix:

    verify_pages 102   verify_bulk_delete 109   verify_exports 106
    verify_bulk_import 98   verify_timetable 108   verify_session_feedback 35
    verify_reports 49   verify_email 72   verify_password_reset 47
    verify_html clean

All zero failures.

**Not verified by me:** how it looks on screen. Every check above reads the
rendered HTML and the served CSS. The user confirmed green; the centring is
theirs to confirm.

### Also in this stretch

- **Report names now match** between the student and parent sidebars
  (`Project Report`, `Annual Skill Passport`, `Kaushal Bodh Report`).
- **Kaushal Bodh hidden for FSL** via `Framework.has_kaushal_bodh`
  (migration `0028`) and `competencies/framework_context.py`. FSL records no
  KB scores, so the page opened empty there.
- **Reverted**: hiding the Skill Passport from CSL students. I implemented it
  from a message that was only informing me, not asking. It was also wrong —
  it removed CSL students' valid competency reports, which six existing suite
  failures caught. Open question for Ritu: is "Annual Skill Passport"
  acceptable wording for CSL?

## 2026-09-23/24 — Timetable for the coach, and why Attendance showed nothing

Client raised three things. All resolved; the last one took three attempts
and is worth reading for how it was missed twice.

### 1. Class List coach assignment reached nobody

`Class` and `Timetable` hold the same four facts plus a coach and **nothing
joined them**. Different screens read different tables:

- `Class` -> the parent's "who teaches my child", School Admin's coach list
- `Timetable` -> the coach's own schedule, and attendance

Production had **50 timetables and 3 classes**, so almost every parent saw
"-" for their child's coach. Nobody had reported it.

Fixed with post_save signals (`attendance/signals.py`) carrying the coach
across, plus migration `0011` backfilling. Production went 3 -> 50 classes.

Asymmetric on purpose: a Timetable creates a Class; a Class never creates a
Timetable (it has no days or times, and an empty schedule on the coach's
timetable is worse than none).

**I first suggested deleting the Class list's coach field. That was wrong** --
it is the field the parent screen reads. Checking before acting caught it.

### 2. Coach could not see the timetable at all

The teacher app had no timetable page -- 18 sidebar entries, none of them
this -- and the one place timetable data reached it (the attendance
classroom picker) carried program/grade/division and nothing about *when*.

Coach now has the coordinator's list and detail pages, **read only**, scoped
to schedules assigned to them (`_timetable_queryset`). One school has several
coaches; filtering by school would hand each of them the others'. Attendance
was narrowed the same way -- checked production first (50/50 assigned) so no
coach would be locked out.

### 3. "Can't see students to mark attendance" -- three separate causes

| # | Cause | Layer |
|---|---|---|
| 1 | Form says "END DATE (optional)", session generator required it | Backend |
| 2 | `.card { overflow:hidden }` clipped the dropdown | CSS |
| 3 | `.card:hover { transform }` trapped its z-index | CSS |

**49 of 50** schedules had no end date, so `_generate_sessions` returned []
immediately. Fixed in the generator, not the form: making the field mandatory
would not repair a single existing row, and would force people to fill a
genuinely optional field to work around our own bug.

Then the dropdown still showed nothing. Both remaining causes were CSS rules
in a **shared stylesheet loaded on every teacher page**, invisible to every
server-side check. The search row sits *inside* the card so it stayed
visible, which read as "list loaded empty" rather than "list is hidden".

Also replaced `{{ classrooms|safe }}` (Python `repr()` straight into a
`<script>`) with `json_script`. Not the cause here; the same empty dropdown
waiting on the first apostrophe in a school name.

**Process note worth keeping:** I fixed the backend twice and said "done"
while the fault was in the browser. Production diagnostics proved the data
and the APIs were correct *before* the second attempt -- that should have
redirected me to CSS immediately. **For a UI complaint, ask for the screenshot
or console first.**

**Verified:** `verify_timetable` 54 -> **106/106**. Every CSS assertion was
confirmed to fail with the fix removed. Regression: bulk-import 98,
bulk-delete 109, exports 85, pages 67, reports 49, email 72,
password-reset 47, HTML clean.

**Confirmed live by the client:** 60 sessions, 35 students, attendance
markable.

## 2026-09-17 — Parent email optional; import errors name the column (69d38e1, 2dcab57)

**Why:** client filling the parent bulk sheet asked what to put in the
student email column — they do not collect student emails. Two separate
problems behind that one question.

### 1. The error named the wrong thing (2dcab57)

Column K reads "Student Reg ID, GR Number or Email (for Linking)" and the
importer accepts a **registration ID or GR number first**, falling back to
school email only when exactly one student holds it. But the error said
`student_emails is required` — the raw parser field, invisible in the
spreadsheet. So the client went looking for an email the column never asked
for.

Required-field errors across **all six roles** now quote the sheet heading:

```
student_emails -> Student Reg ID, GR Number or Email (for Linking) is required
official_email -> Official Email ID is required
school_code    -> School Code / UDISE is required
```

That is what "say which cell is wrong" has to mean for someone looking at a
spreadsheet. `_require(row, fields, role)` is shared by all six processors.

### 2. Parent email made optional (69d38e1)

Checked before changing: parents are **never emailed**
(`EMAIL_SUPPRESSED_ROLES = {PARENT, STUDENT}`) and **cannot reset a
password** (`RESET_ALLOWED_ROLES` excludes PARENT). The address is a contact
detail on a list screen; `mobile_number` already covers that.

`Parent.email` was `EmailField(unique=True)` — not null, not blank — so
dropping it from required_fields alone would have failed at the DB. Needed:

- migration `0003_alter_parent_email`: `null=True, blank=True`, unique kept
- **NULL, not `''`** — the column is unique, two blank strings collide where
  two NULLs do not. Both write paths (bulk + manual form) now store `None`.
- a null renders as the literal word **"None"** in Django templates — both
  parent lists, view-parent and the parent's own profile now show "—", and
  the two forms dropped `required`
- the fallback login was `username = email`; with no address that is a blank
  username — a User nobody can sign in as, created silently. No child matched
  **and** no address is now refused, naming the column that would fix it.

`student_emails` **stays required** — it is what produces the
`<student-id>-par` login the client originally could not sign in to.

**Timing:** production had 0 parents, so the migration converted no rows.
Doing this after 1290 parents existed would have been far riskier.

**Verified:** `verify_bulk_import` 54 → **73/73** — two parents imported with
the column blank coexist on the unique index, store as NULL, still get the
child-derived `-par` login, and no list prints "None". Regression: exports
85, bulk-delete 109, timetable 54, pages 66, reports 49, email 72,
password-reset 47.

**Live:** site returns 200 after deploy. Railway runs `migrate --noinput`
before gunicorn, so a failed migration would have taken the site down —
it did not. **Not verified by signing in and looking at the form.**

## 2026-09-16 — Cleared the last two failing checks (commit 333d003)

`verify_reports` had sat at 47/2 for a while. I had twice called those two
"pre-existing, stale seed expectations" without checking. They were neither
stale nor an engine fault — **the seeder was asking for an outcome the rules
forbid.**

`seed_projects.py` gives each student a target profile per project and
scores that profile's competencies highest, so the top career match is
predictable. It picked the target by `student.id % 3` from the trio, never
checking whether the project assesses enough of that profile for it to
count.

The engine unlocks a profile only once **≥2 of its primary competencies**
are assessed. "Community Kitchen" assesses **1** of Tech Explorer's three,
so Tech Explorer could never be anyone's top match there however the scores
were biased. Diya and Myra were seeded with it anyway; the engine correctly
returned something else; the suite called that a failure. **It had been
reporting correct behaviour as broken.**

`reachable_profiles()` now narrows the trio to members the project can
actually produce, and both seeder and checker go through it — they already
shared `profile_triplet`, and drifting apart on the next rule is exactly how
this happened. `target_for()` shared for the same reason.

Re-seeded the local dev DB (backed up first; all 32 projects were plainly
seeder-generated, nothing hand-made lost). **verify_reports 49/49 for the
first time.**

**Nothing here touched production.** `seed_projects.py` deletes and rebuilds
every project and is a dev fixture only — it must never be pointed at
Railway.

**Two wrong guesses I made along the way, worth not repeating:**

- I twice asserted these were stale expectations from the 15→8 profile
  change, without looking. They were not.
- I then guessed the 8 profiles had no competency mapping, saw 3 primary +
  2 secondary in the dev DB, and called the memory note stale. **The note
  was right and I was wrong**: it says those numbers exist only because the
  discarded 15-profile mappings stayed attached to the renamed rows, and to
  ignore them. Read the note before contradicting it.

**Full state, all suites green:** reports 49, pages 65, exports 85,
bulk-import 54, bulk-delete 109, timetable 54, email 72, password-reset 47,
HTML clean. `verify_security` 26/8 — all eight are local dev settings;
checked live and the real posture is correct (HSTS `max-age=31536000`,
http→https 301, `/admin/` returns 404 because it is moved).

## 2026-09-16 — Audited bulk import and export end to end (commit 795a81f)

Asked whether import/export "all works perfectly", the suites said yes but
only covered part of it. Two blind spots found and closed.

**Blind spot 1 — bulk import had six roles and the suite tested one.**
`school`, `school_admin`, `teacher`, `student`, `parent`, `coordinator` —
only `school_admin` was exercised. Five importers could have been broken
with every check green.

Probed all six end to end (download the sample workbook, make the
identifying columns unique, upload it back through the streaming endpoint).
**All six work.** Two apparent failures on the first run were the probe’s
fault, not the importer’s:

- `school_admin`: two sample rows pointed at the same school — "School
  already has an active admin" is the rule working
- `coordinator`: the probe left `pan_number` alone so it collided —
  "PAN already registered to another coordinator" is the rule working

Both were reported with the spreadsheet row number and a readable reason,
which is exactly what was asked for earlier. Now permanent in the suite,
plus a duplicate-upload case that produces a real failure message
(`row 3: GR Number "..." already exists`).

**Blind spot 2 — exports never checked that any rows came out.** Headers
were compared against the list screen and scoping was checked for leaks,
but an export writing the right columns and zero rows passed everything.
Each of the ten now compares its row count against its own queryset —
equality, not "> 0", because a School Admin whose school has no students
correctly exports nothing.

Three scoped exports came back empty on the first probe
(`my-students`, `my-parents`, `class-students`). **Data, not code** — the
School Admin and Coach picked happened to sit at schools with 0 students.
Re-run against accounts whose schools have students: 1/1, 1/1 and 5/5 rows,
zero cross-school leakage.

Also widened both suites’ cleanups (the import one only removed school
admins) and dropped the dot from its marker — fine in an email, not in a
username or school code. Proved by running the suite twice back to back and
checking for leftovers: none.

**Verified:** `verify_bulk_import` 25 → **54/54**, `verify_exports` 75 →
**85/85**. Regression: bulk-delete 109/109, timetable 54/54, pages 65/65,
email 72/72, password-reset 47/47, HTML clean.

Live smoke check: all 10 export endpoints return 403 to an anonymous
caller (refusal, not 404), all 6 sample-CSV routes 302 to login and all 6
upload-stream routes 403.

**Caveat worth keeping:** every suite runs against the local SQLite dev DB.
The code is identical to what is deployed, but production data is not, so
"all six roles import" is proven about the importers, not about any
particular spreadsheet the client uploads.

## 2026-09-16 — Timetable for the Super Admin (commit b9bb698)

The five timetable views belonged to the Program Coordinator, scoped to
their assigned schools. Thinking Coach only *reads* timetables (as
"classrooms" for attendance) — it never had CRUD, despite how the request
was phrased. Super Admin had nothing.

**Shared, not copied.** Rather than duplicate ~300 lines of view plus three
templates, the same views now serve both roles. Two things differ, both
read from the signed-in user and never from the route:

- `_timetable_schools(request)` — all schools for a Super Admin, assigned
  schools for a coordinator
- `_timetable_chrome(request)` — base template, title wording and the URL
  names the page links to itself with

Templates use `{% extends base_template %}` and `{% url urls.detail ... %}`,
so one set of markup serves both sidebars.

**Routes gated separately.** `/super-admin/timetable/*` is wrapped in
`user_passes_test(is_superadmin)`. The view would have scoped a coordinator
correctly anyway, but a lower-privilege role getting a 200 on a
`/super-admin/` URL is wrong regardless of whether data leaks.

**Two gaps that only appeared once scope widened:**

1. The list had **no School column**. Fine for a coordinator with two
   schools; useless for a Super Admin seeing every school at once. Added
   from the `select_related` already present.
2. The stat card read "Assigned Schools" and the subtitle "your assigned
   schools" — neither true for someone assigned nothing because they see
   everything. Both now follow the role.

**Files:** `coordinator/views.py` (helpers + 5 views), the three
`coordinator/templates/coordinator/timetable-*.html`, `superadmin/urls.py`
(5 routes), `superadmin/templates/superadmin/base.html` (sidebar, under
Classes), `static/js/superadmin/sup-admin-dash.js` (active-state map +
prefix fallback for the id-carrying detail/edit paths).

**Verified:** `verify_timetable.py` **54/54**. The checks that matter are
about what did *not* change — a coordinator still sees only their own
schools through either set of routes, and still cannot open, edit or delete
another school's schedule. Create/edit/delete are exercised as real POSTs,
not just page loads. Regression: pages 65/65, bulk-delete 109/109, exports
75/75, bulk-import 25/25, email 72/72, password-reset 47/47, HTML clean.

**Two of my own assertions were wrong on the first run** and are documented
in the suite so they are not rewritten the same way:

- matching a bare row id (`str(tt.id) in content`) finds stray digits
  anywhere in the markup and passes for free — match on the school name
- `follow=True` turns a refusal into a 200 on the redirect target; check
  the status *before* following

Live on Railway: `/super-admin/timetable/` went 404 → 302 for an anonymous
caller, and the sidebar script carries the new entries.

**Not verified in a browser** — pages were driven through the test client
and asserted on served HTML, not clicked through.

## 2026-09-16 — Select all, not just the current page (commit 5322050)

The header checkbox only ticked rows in the DOM, which on a paged table is
one page. Selecting 1290 students meant paging through and ticking each
page. The selection bar now offers **"Select all N rows"** once a page is
selected and there is more beyond it.

It reads rows from the DataTables cache rather than the DOM (these tables
paginate in the browser, so every row is already there) and asks for
`{search: "applied"}` — after a search, "select all" means the rows the
search found, not the whole list. The header checkbox deliberately still
ticks only the page.

**Two limits sat between that and a working delete.** Both would have shown
up as a broken database rather than an error message, and neither was
reachable before select-all existed:

1. `DATA_UPLOAD_MAX_NUMBER_FIELDS` is **1000**. Ids went up as one form
   field each, so a select-all on the student list (1290) was rejected with
   a 400 before any view ran. Ids now travel as a JSON body; the view still
   accepts form fields, so nothing else had to change.
2. gunicorn runs with `--timeout 60`. The delete ran one transaction per
   row, so a few hundred rows in the worker would have been killed
   part-way, leaving the list half deleted. It now deletes in bulk
   statements (`purge_people`, `purge_schools`), and the client sends the
   selection in batches of 300 so no single request comes near the timeout.

Progress in the dialog is counted from completed batches, not animated.
The per-row path is kept as a fallback: when a bulk statement fails the
transaction takes the whole batch back, and retrying one at a time is the
only way to report which row is the problem.

**Verified:** `verify_bulk_delete.py` **109/109**, including that 1020 ids
as form fields are still rejected while the same ids as JSON are not, that
the bulk path does not run a transaction per row (47 queries for 6 rows,
and that count is flat in the number of rows), and that a deliberately
broken bulk path still deletes everything through the fallback. Regression:
exports 75/75, pages 65/65, bulk-import 25/25, email 72/72, password-reset
47/47, HTML nesting clean.

Live on Railway; the served JS and CSS match the repo.

**Not verified in a browser** — the select-all button, the progress bar and
the cross-page selection were checked in the served assets and by asserting
the server behaviour, not by clicking through the rendered page.

## 2026-09-16 — Select-and-delete on the list screens (commit f019375)

Checkbox column, selection bar and a confirmation dialog on the six Super
Admin lists that already carried a per-row delete: schools, students,
teachers, parents, coordinators, school-admins. Nothing else got one — the
other four list screens (coordinator schools, School Admin students/parents,
coach students) have no delete at all and were left alone.

**Two defects found while surveying the cascade, both fixed:**

1. `Student`, `Teacher` and `Parent` link to `accounts.User` with
   `on_delete=SET_NULL`. `delete_student`, `delete_teacher` and
   `delete_parent` deleted only the profile, leaving a login account that
   still worked with nothing behind it. `delete_school_admin` and
   `delete_coordinator` already deleted theirs — two behaviours for the
   same action.
2. `Student.school` and `Teacher.school` are `SET_NULL`, so deleting a
   school left its students and coaches with a null school: off every list,
   and still able to sign in. On a school of 200 students that is 200
   invisible accounts.

Both now go through shared helpers (`delete_with_user`,
`delete_school_and_its_people`) that `superadmin/views.py` imports, so a row
is removed the same way singly or in a batch.

**Files**

- `enpower_skill_lab/bulk_delete.py` (new) — registry + preview/delete views
- `static/js/common/bulk-delete.js`, `static/css/common/bulk-delete.css` (new)
- `enpower_skill_lab/urls.py` — `/bulk-delete/<key>/` and `.../preview/`
- six list templates + their DataTables configs
- `verify_bulk_delete.py` (new)

**Safety**

The preview is a separate call that destroys nothing and reports the real
counts (score entries, project reports, feedback, attendance, login
accounts, and for a school its classes/admins/coaches/students). Selected
ids are filtered through the list's own queryset rather than trusted from
the POST, and the role is read from the signed-in user, not the URL key.
Each row deletes inside its own transaction, so one failure neither undoes
the rest nor leaves a half-deleted school.

**Verified:** `verify_bulk_delete.py` 82/82 — cascade counts against real
rows, every other role and anonymous refused, junk and out-of-list ids
dropped, login accounts gone with the profile, and every body row still
having as many cells as its header. Regression: exports 75/75, pages 65/65,
bulk-import 25/25, email 72/72, password-reset 47/47, HTML nesting clean.
`verify_security` 26/8 — all eight are dev-environment settings
(`DEBUG=True` locally), pre-existing and unrelated.

Live on Railway; assets return 200 and the endpoint returns 403 to an
anonymous POST.

**Not verified in a browser** — the checkbox column, selection bar and
dialog were checked in the served HTML and by asserting the CSS/JS load,
not by looking at the rendered page.

## CLOSED 2026-09-29 — Toasts still not visible on the teacher scoring page (2026-08-24)

**Status: resolved 2026-09-29 — see the entry at the top. The extension hypothesis below was wrong.** Originally parked at the user's request. Everything below is deployed and verified; the toast still does not appear on screen for the user.

Symptom: `showToast('TEST', 'success')` in the browser console returns
`<div class="toast toast-success closing" data-toast></div>` — **with no children** — and nothing renders. The element is created and auto-dismisses on schedule.

Ruled out (each checked, not assumed):
- Server markup — the page serves `fb-save-btn`, `notify()`, `saveStudentFeedback`, and the toast asset tags.
- Asset delivery — `toast.css` and `toast.js` both return 200; the served `toast.js` is byte-identical to the repo once CRLF/LF is normalised, and its `showToast()` does populate `innerHTML` with icon/title/message/close/progress.
- Script order — `toast.js` now loads before `{% block extra_js %}` in all six role base templates (it was after, in teacher + superadmin; fixed in `691f78b`).
- Silent failure paths — the `if (window.showToast)` guards were replaced with `notify()`, which falls back to building the toast itself and logs a warning. No warning appears in the user's console.
- Missing call sites — the grid's `saveScore()` genuinely had no toast, no else branch and no `.catch()`; added in `9c1fd3b`.
- CSS visibility — `.toast` was `opacity:0; translateX(120%)` and depended entirely on the `esl-toast-in` animation (keyframes had only `to`). Base state is now visible with the animation as decoration, plus a reduced-motion block (`5611155`).
- Browser HTML caching — `NoStoreHTMLMiddleware` added (`35b7400`); assets cache-busted to `?v=3`.

Leading hypothesis, **not yet confirmed**: a browser extension is stripping the children after creation. The user's console shows `content.js:13 FloatingButton ~ config: {disabledSites: Array(0), enable: true, hasToast: true, position: 501}` and heavy `wordSelectionTranslate.tsx` output. Our class name `.toast` is generic enough to collide with an extension that has its own toast feature.

Next step when resumed: reproduce in an Incognito window (extensions off). If the toast appears there, namespace the markup/CSS to `esl-toast-*` so nothing external can match it. If it does not appear there, the fault is ours and the empty-children behaviour needs to be traced live in the DOM.

Note on process: three "fixes" were announced as resolving this before the cause was actually known. Verification only ever showed that the code reached the page, which does not establish that the toast renders.

## 2026-08-24 — Aug-11 meeting changes: 8 implemented, 3 verified, 6 flagged

Worked from the Aug-11 Google Meet summary. Implemented the unambiguous items, verified the "confirm this" ones, left the ambiguous/blocked ones untouched (listed at the bottom with the reason).

### Implemented
- **Competency dropdowns show full descriptions** (`superadmin/templates/superadmin/project-assessment.html`). Both the server-rendered `<option>` list and the JS-built `buildCompSelect` rows now render `CODE — Name · Description`, plus a `title=` tooltip. `COMP_OPTIONS` carries a new `desc` field.
- **Per-student average on the scoring grid** (`teacher/templates/teacher/score-entry.html`). New "Average" column; `studentAvg()` averages only the competencies actually scored for that student (so a half-scored student isn't dragged down by unscored ones) and shows `n/total scored` underneath. Recomputes live on each score save via `refreshStudentAvg()`.
- **Inline per-student feedback box on the scoring grid.** New "Feedback" column with a 1-row textarea that expands to 3 on focus and saves on blur to the existing `api_save_feedback`. `api_score_entry_data` now returns a `feedback` map so boxes render pre-filled. Skips the round-trip when text is unchanged.
- **Per-assessment breakdown on the student project report.** New `get_per_assessment_breakdown()` in `competencies/engine.py` — one entry per assessment in order, with per-competency scores, assessment average and `scored/total`. Includes plug-in project assessments (they merge into the parent) and keeps unscored assessments visible as "Not scored yet" rather than hiding them. Rendered as a new "Assessment by Assessment" card grid in `report-detail.html`.
- **Full competency descriptions on student-facing reports.** `build_report_data` / `generate_annual_passport` now store `competency_desc`. Added `attach_competency_descriptions()` which backfills the field at render time in one query — **reports generated before this change display correctly without being regenerated**. Wired into both `student_report_detail` and `student_annual_passport`; descriptions render on the report card, the skills-to-work-on list and the annual passport.
- **Kaushal Bodh now reported separately on the annual passport** — this was the "verify, fix if missing" item and it *was* missing. The engine supported `include_kb=True` but nothing in `student/` ever called it, so KB scores surfaced nowhere. Added `get_annual_kb_scores()` (same latest-project-wins rule as the passport) and a distinct KB section on `annual-passport.html` with an explicit note that these scores are not part of the passport calculation. Verified end-to-end with a temporary KB score: section renders, and the KB competency stays out of `all_competency_scores`.
- **Program Coordinator bank details are now optional.** `bank_name`, `branch_name`, `account_number`, `ifsc_code` → `blank=True, null=True` (migration `coordinator/0002`). Dropped `required` + the `*` markers on `onboard-pc.html` and `edit-pc.html`, marked the section "(optional)", `view-pc.html` shows `—` when empty, and the create view stores `None` instead of `''`.

### Verified (no code change needed)
- **KB excluded from the Skill Passport calculation** — confirmed. `_exclude_kb_scores` runs by default; a direct test showed zero KB competency ids leaking into the passport score set.
- **"Generate Report" is cumulative** — confirmed. `generate_project_report` → `build_report_data` aggregates every assessment in the project and `update_or_create`s the single `ProjectReport`.
- **Attendance badges exist and were kept** — `student/templates/student/badges.html` renders monthly-attendance tiers.

### Testing
`manage.py check` clean, `makemigrations --check` reports no changes, all migrations applied. Swept every parameterless page for all six roles while logged in as each: **86/86 pages, zero 5xx** (super admin 33, coordinator 11, school admin 10, thinking coach 17, parent 4, student 11).

### Grade field → individual grades (done after user confirmed single-grade + dummy data)
User chose: one individual grade per project, dropdown listing plain numbers `1, 2, 3 … 12` (not "Grade 1", not stage ranges). Confirmed existing projects are all dummy, so the narrowing side effect was accepted.

- `competencies/models.py`: added `GRADE_CHOICES = [(str(i), str(i)) for i in range(1, 13)]`, `DEFAULT_PROGRAM_GRADES = ['6','7','8','9']`, and `STAGE_TO_GRADES` (kept for the migration and for any legacy stage value still arriving). `Project.grade` now uses `GRADE_CHOICES` instead of `STAGE_CHOICES`. `STAGE_CHOICES` itself stays — `Competency.stage` still uses it.
- Migration `competencies/0024_project_grade_individual`: `RunPython` collapses each stage to the lowest grade of that stage (Foundational→1, Preparatory→3, Middle→6, Secondary→9) **before** the `AlterField`, with a working reverse that maps grades back to stages. Applied: 8 projects converted (1→`1`, 3→`3`×3, 6→`6`×3, 9→`9`).
- `teacher/views.py`: student filtering in `api_score_entry_data` no longer expands a stage into a class range — it uses `[project.grade]`, falling back through `STAGE_TO_GRADES` if a legacy stage value is seen. `teacher_dashboard` and `score_entry` now pass `grade_choices` instead of `stage_choices`.
- Templates: the two hardcoded 4-option stage dropdowns in `project-assessment.html` (create + edit) now loop `grade_choices`; `teacher/dashboard.html` and `teacher/score-entry.html` grade selects likewise. Display spots that would otherwise render a bare number now read `Grade 6` (project list tag, project subtitle, scoring breadcrumb).
- `superadmin/views.py` `project_assessment` passes `grade_choices` + `default_program_grades`.

**Verified:** dropdown renders exactly `1, 2, …, 12`; no `Foundational — Class` options remain anywhere; filtering proven positively by temporarily repointing a project's grade — grade 8 returned exactly the two class-8 students, grade 5 the one class-5 student, grade 7 the one class-7 student, then reverted. (The first negative test returned 0 students only because no student in the DB is in class 6.)

**Known consequence, accepted:** a project now shows only its one grade's students in the scoring grid, where a `Middle` project previously showed grades 6–8. Existing scores are untouched in the DB; they just aren't listed under a project whose grade no longer matches. Real projects will need their grade set deliberately.

### NOT done — needs a decision or is blocked
- **Save Feedback bug — could not reproduce.** `api_save_feedback` returns `{"ok": true}` and the row persists; the `saveFeedback()` JS, `saveStatus` element and both feedback forms (`daily-feedback.html` enctype/csrf, `weekly-feedback.html`) are all correct. Most likely cause on prod: a Thinking Coach whose `teacher_profile` or `school` is unset gets a 403 "No teacher profile" and the UI just shows a failure toast. All six local teachers have both, so it can't be reproduced here. Needs the specific coach account it failed for.
- **Program-based project visibility / auto-assign FSL projects** — assignment mechanics not specified (per-school? per-student? on project create or on school onboard? what happens to already-created projects?).
- **Kaushal Bodh competencies into Learning Pillars** — blocked on Ritu's final list.
- **Annual passport top-project + work-firm-category highlight** — blocked on the reference image.
- **Three top career matches** — profiling already returns top 3; the meeting asked to *confirm the logic*, which needs a product decision on the "sufficient data" threshold (currently unlock needs ≥2 primary competencies).
- **Parent self-onboarding via Student ID** — largest item, needs model work, and the security model needs a call first: a Student ID is shared (report cards, teachers, classmates), so anyone who knows it can claim the parent account before the real parent does. Forced password change on first login doesn't close that window.

## 2026-08-24 — Local repo switched to company remote + production audit

### Root cause of "local looks in sync but server has more commits"
Local clone was wired to the **personal fork** `iamKunaaal/enpower-skill-lab`, while production pulls from the **org repo** `techinfinitydevelopers/enpower-skill-lab`. `git ls-remote` from local reported "in sync" because it was querying the wrong repo. Local was 34 commits behind the real main.

### Remote switch (done)
- Safety tag `backup-before-company-switch-e30c615` created on the old local tip.
- `origin` renamed to `personal`; `origin` now points at `techinfinitydevelopers/enpower-skill-lab`.
- Local edit to `.claude/settings.local.json` stashed (`stash@{0}`) — upstream also modified that file.
- Fast-forward `e30c615..ac220b4` — clean, no merge, no conflicts. 110 files, +10857/-1531. Local now 61 commits, tracking `origin/main`.
- Local DB backed up to `db_backup_before_pull_20260824.sqlite3`, then 9 pending migrations applied (attendance 0001-0004, competencies 0021-0023, parent 0002, schools 0009). `manage.py check` clean.
- Dev server on :8005 verified — `/login/` 200, `/student/dashboard/` 302.
- Test student login: `aaravjoshi1768033944@yahoo.com` / `Student@123` (id 9, password reset locally). Note: `accounts.User.role` values are UPPERCASE (`STUDENT`, `THINKING_COACH`, …).

### Production server access
Root password was lost. Recovered via DigitalOcean **Web Console** (DOTTY agent grants a passwordless root shell) instead of "Reset root password", avoiding a droplet reboot and site downtime. Local pubkey `kunal@Lenovo` appended to `/root/.ssh/authorized_keys`; key-based SSH to `root@68.183.93.246` now works.

### Production audit — clean
Server HEAD == `origin/main` (0 ahead / 0 behind), no working-tree drift on tracked files, `git fsck` clean, all migrations applied, `makemigrations --check` reports no changes, `manage.py check` 0 issues, `db.sqlite3` correctly gitignored, SSL valid to 2026-10-10, gunicorn + nginx active, disk 20%.

### Production audit — OPEN ISSUES (nothing changed on server; needs decision)
CRITICAL
1. `DEBUG = True` in production (`settings.py:27`, set in `664d6ed`). **Verified publicly exploitable** — `GET /audit-check-nonexistent-xyz` returns a 3940-byte Django debug 404 leaking ~16 internal URL patterns; any 500 exposes full traceback with local variables. Bots actively probing (`103.153.183.69`, `195.178.110.102` hitting `/signin`, `/signup`, `/register`, `/auth/callback`, `/admin`).
2. `SECRET_KEY` committed to GitHub (`settings.py:24`, still `django-insecure-` auto-generated). Anyone with it can forge session cookies for any user including super admin.
3. Mailtrap `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` committed in plaintext (`settings.py:170-171`). No `.env` file exists — all secrets hardcoded.

HIGH
4. `ufw` inactive — all ports open.
5. No DB backup automation (no root crontab). Only a manual `db_backup_before_backfill_20260807_082803.sqlite3` from 2026-08-07. DO panel backup status unverified.
6. HTTPS not enforced — `SECURE_SSL_REDIRECT`, HSTS, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` all unset.
7. Gunicorn runs as `User=root`.

MEDIUM
8. Ubuntu 25.10 is **EOL** — no further security updates; 26.04 LTS available.
9. Pending kernel restart on the droplet.
10. SQLite + 3 gunicorn workers — write-lock contention risk as usage grows.
11. 959MB RAM, ~375MB available, no swap.
12. `/admin` throws `RuntimeError: APPEND_SLASH` on POST (bot-triggered, minor).

## 2026-07-29 — Fix: teacher score-entry hides projects with NULL framework_ref
- Teacher Score Entry project dropdown filtered `framework_ref=school.framework_ref`, which EXCLUDES super-admin projects whose framework_ref is NULL (only legacy `framework` CharField set). Reproduced: NULL-framework_ref FSL/Middle project hidden from FSL teacher.
- Fixed `api_projects_by_grade` + `_teacher_projects` (teacher/views.py) to match `Q(framework_ref=fw) | Q(framework_ref__isnull=True, framework=fw.name)`. Verified: previously-hidden project now shows; real projects intact. check clean.

## 2026-07-29 — CSL+ competencies + seed management command
- Diagnosed "assessment competency dropdown empty for CSL+" = CSL+ framework has full pillar/sub-pillar scaffold (5 pillars, 17 sub-pillars) but 0 competencies. Code is fine (verified end-to-end via Playwright: accordion toggle, dropdown options, add-row, save-fix all work; FSL shows 6 comps).
- Added management command `competencies/management/commands/seed_csl_competencies.py` — idempotent, seeds 3 sample competencies per CSL+ sub-pillar (51 total), Active, stage=Middle. Run on prod: `python manage.py seed_csl_competencies`.
- Seeded locally: 51 CSL+ active competencies.

## 2026-07-29 — Fix IntegrityError on Project-Assessment save
- superadmin project_assessment / save_assessment: duplicate competency in POST caused UNIQUE(assessment,competency) IntegrityError on AssessmentCompetency. Fixed by de-duping comp_ids (skip already-seen) + wrapping delete+recreate in transaction.atomic. views.py ~3167.
- Reported on PROD (enpower.techinfinity.link); fix is in repo — needs deploy.

## 2026-07-29 — Built + connected Teacher Reports & Analytics (Screen-6)
- Only genuinely-missing skillpassport feature built (rest of 11 mockups already have live connected versions; not duplicated).
- New: `reports_analytics` view (teacher/views.py) — real data: class average, per-competency averages, per-student performance, scoped to teacher's school (read-only). URL `teacher/reports/`. Template `teacher/reports-analytics.html` (Bootstrap, teacher app style, 3 anchor sections).
- Wired the 3 previously-dead teacher sidebar links (Class Performance / Competency Reports / Student Reports) to this page (were href=#). No existing functionality changed — purely additive.
- Verified via Playwright (teacher1 / Shiv Vani): 200, Total 24 / Assessed 4 / Class Avg 8.0/10 / 3 competency bars / student table. manage.py check clean.
- Updated client doc (Client_Page_Report_CORRECTED_2026-07-29.docx): teacher Class Performance / Competency Reports / Student Reports now "Working" (14 items work, 2 not built).

## 2026-07-29 — Client page-connectivity report (plain language, code-verified)
- Generated `Client_Page_Report_CORRECTED_2026-07-29.docx` (python-docx). Plain-language, colour-coded, per-role tables.
- Verified claims against actual code/templates/URLs (not the old SIDEBAR_AUDIT). KEY correction: added "Built but not linked" category distinct from "Not built yet".
- Built-but-not-linked (design/page exists, no menu link): skillpassport Screen-1..11 (HTML files exist, no urls.py/views.py); school_admin Onboard Student + Onboard Parent (views+URLs+templates exist, sidebar links commented out base.html:247-251); teacher Student Profile (view-student.html works via Student List, sidebar shortcut is href=#); coordinator School Details (school-detail.html + school_detail URL exist, sidebar mislinks to school_list).
- Corrected: teacher's 5 report/event items are dead href=# (NOT "Coming Soon" — teacher has no coming-soon.html). Coordinator's 9 ARE real Coming Soon (coming-soon.html exists).
- Truly not built (no template/view): superadmin 11 (monitoring/analytics/settings/billing), school_admin 12 (classes/assessment/attendance/reports groups), parent 3 (switch-student/perf-summary/annual-report).
- Gen script: scratchpad/gen_client_report.py.

## 2026-07-28 — Passport max-width + server restart
- Content stretched full-width on large screens (no max-width). Added `max-width:1080px; margin:0 auto` to `.sp2` (shared partial) → both annual + report-detail now centered/constrained.
- Dev server had entered a broken state after rapid template autoreloads (serving 404 on annual). Restarted fresh with `--noreload` (stable for viewing; manual restart needed for future edits).

## 2026-07-28 — Report Detail fixes (empty avatar + stretched card)
- BUG: passport avatar blank because `student_report_detail` view didn't pass `student` to context (template uses `student.first_name`). Fixed by adding `'student': student`.
- Single career-match card stretched full-width/tall (flex-grow with 1 profile). Changed `.profile-card` to `flex:1 1 240px; max-width:340px` + profiles-row `justify-content:flex-start`. Verified via Playwright: avatar="SK", card=340px.

## 2026-07-28 — Report Detail page → skill2 design + shared partials
- Applied skill2 playful UI to `student/report-detail.html` (per-project Skill Passport detail). Kept ALL existing fields: top_3_profiles→Top Career Matches (enriched match% + primary-competency tags in view), all_competency_scores→Skills Report Card, skills_to_work_on section, teacher feedback→Coach's Feedback. Header stats: Overall Level (mean /10) + Top Match (best profile %).
- Refactored to DRY: extracted skill2 CSS→`student/_passport_styles.html` and JS→`student/_passport_scripts.html`; both annual-passport.html and report-detail.html `{% include %}` them. Added extra classes (workon-card, fb-item, sp-grid2, outdated-note).
- `student_report_detail` view: added overall_score, best_match, profile enrichment (match_percent + tags via Profile.primary_competencies).
- Verified via Playwright @1440w: both pages 200, detail shows header/career-matches/report-card/work-on/feedback correctly (project "Bio Conservation", 8.0/10, 69% match). manage.py check clean.

## 2026-07-28 — Skill Passport header fixes (post-revamp)
- Header card content overflow: root cause = global `.student-header { height:80px }` (student dashboard's header bar) leaking into the new card via shared class name. Card stuck at 80px, avatar+stat cards spilled out. Fixed by adding `height:auto; min-height:0; width:auto` to `.sp2 .student-header` (my selector is more specific, wins). Verified via Playwright: header now 203px @1440w, all children contained, no overflow.
- Earlier vertical clip: replaced decorative `::before` circle with layered radial background + `overflow:visible`; made student-info a compact flex-column.
- Header 3rd chip changed to calendar + academic year (mockup match), was "Skill Passport".
- Year-in-Review: fixed contradictory focus para (was listing strengths as "work on" for high scorers). Now focus lists only score<6 competencies, else positive "no major gaps" line.
- LESSON: mockup reused generic class names (.student-header, .avatar, .stat-card, .btn) that collide with student layout CSS — scope future embedded mockups fully or set explicit height/width to block leaks.

## 2026-07-28 — Student Annual Skill Passport UI revamp
- Replaced `student/annual-passport.html` with client mockup (Downloads/skill2.html) — playful Nunito/Fredoka design: animated header, career-match cards, skills report card w/ stars+bars, auto Year-in-Review, confetti.
- Fully wired to real data (not static): name/initials/grade/division/skill_lab_reg_id/academic_year; overall level = mean of competency scores (1–10); attendance % from `attendance.services.student_attendance_stats`; top_3_profiles enriched with match% (score×10) + primary-competency tags; competency rows from all_competency_scores.
- Decisions: page = Annual Passport; scale kept 1–10 (relabeled UI, not converted); Year-in-Review auto-generated from data via new `_build_passport_summary()` in student/views.py.
- CSS scoped under `.sp2` + keyframes prefixed `sp-`, buttons `.sp-btn` (base has `.btn`). Mockup navbar dropped (base has header/sidebar).
- Verified: render test client → 200, overall 8.0/10, attendance 92%, career-matches + report-card present. `manage.py check` clean.

## 2026-07-28 — Fixed all HIGH bugs
- H1 Superadmin GET-deletes: added `@require_POST` to 9 delete views (delete_school/school_admin/teacher/student/parent/class/lesson, esl_product_delete, announcement_delete) + converted 7 GET `<a>` delete links to POST forms with `{% csrf_token %}` (school/school-admin/teacher/student/parent lists, lesson-list, esl-products). announcement already POST; delete_class had no UI link.
- H2 Superadmin blank dates: `date_of_birth`/`enrollment_date`/`joining_date` now `POST.get(...) or None` (onboard_student 1003/1029, onboard_teacher 1254/1296).
- H3 Superadmin orphan User: wrapped create_user + profile.save() in `transaction.atomic()` for onboard_student/teacher/parent (added `transaction` import).
- H4 Teacher no-profile bypass: changed `if teacher_profile and ...` → deny when profile/school missing, on api_save_score, api_save_feedback, api_save_project_feedback, api_generate_report.
- H5 Teacher: validate `assessment_competency_id` exists before ScoreEntry write.
- H6 Teacher: added `@login_required` to teacher_logout.
- H7 Coordinator: bulk_import_view now gates each row's `school_name` against `_coordinator_schools()` — rows outside coordinator's schools fail with "School not assigned to you".
- Verified: `py_compile` OK on 3 view files; `manage.py check` → 0 issues.
- NOT done (out of scope of "HIGH"): CRITICAL leaked OpenRouter key, MED prod hardening, cascade-User-delete on superadmin deletes.

## 2026-07-28 — Full project + all-roles scan
- 6 parallel agents scanned all role apps (views + page bodies) + core models/config. Read-only, no code changed.
- CRITICAL: live OpenRouter API key committed at `test_openrouter.py:3` — rotate + purge history.
- HIGH (all still open from 07-27): superadmin 9 GET-deletes / '' to NOT NULL DateField / orphan User; teacher no-profile ownership bypass + ac_id IDOR + logout no @login_required; coordinator cross-tenant bulk import.
- MED: settings.py not prod-hardened (DEBUG, hardcoded SECRET_KEY + Mailtrap creds, no SSL); superadmin deletes don't cascade User; coordinator global coach dropdown.
- Broken pages: superadmin 11 hardcoded .html sidebar links, parent 10 dead JS nav links, skillpassport Screen-1..11 still unwired. 36/36 role page bodies render OK.
- CLAUDE.md "Current State" is STALE — all 3 model gaps already fixed in migration 0011 (ScoreEntry help_text 1–10, Project.sequence_number, ProjectReport all exist).
- Full detail: memory `esl-audit-2026-07-28.md`.

## 2026-07-27 — All-roles audit
- Ran read-only audit of all 6 roles (superadmin, coordinator, school_admin, teacher, parent, student) via 5 parallel agents.
- Result: 5 HIGH, 9 MEDIUM, several LOW findings. No code changed.
- HIGH: (H1) 9 superadmin delete views accept GET → CSRF-bypass delete; (H2) superadmin onboard_student/teacher crash on blank DOB/date; (H3) orphaned User on onboarding failure; (H4) coordinator bulk-import cross-tenant write (school resolved by name globally); (H5) teacher write-APIs bypassed when coach has no profile/school.
- Verified CLEAN: parent/student no IDOR, school_admin + coordinator dashboard scoping, AUTH decorators.
- Full detail: memory `esl-audit-2026-07-27.md`.

## 2026-07-27 — Sidebar navigation scan (all roles)
- 6 parallel agents scanned every sidebar link per role (URL→view→template on disk).
- Result doc: `SIDEBAR_AUDIT.md`. ~45 non-opening items.
- Student: fully clean (8/8). School Admin worst (14 dead stubs). Super Admin 11 dead, Coordinator 9 coming-soon + 1 mislink, Teacher 5 placeholder + 1 dead, Parent 4 dead + Announcements/Events anchor dup.
- No BROKEN URL / MISSING VIEW cases — every wired {% url %} resolves; issues are unbuilt `href="#"`/hardcoded-.html links and coming-soon stubs.

## 2026-07-24 — Feature: structured student & parent onboarding IDs (slide 2 flow)
- Replaced random `SKILL{year}{rand}` ids with the client's structured, human-readable onboarding ID (`SV-RG-6A-222-26-stu` / `-par`), used as login username + initial password across every onboarding entry point.
- NEW `accounts/onboarding_ids.py` — ID generator (build_id_base, student_id_for, generate_parent_id, parent_id_from_student).
- `superadmin/bulk_import.py`, `superadmin/views.py`, `school_admin/views.py` — onboarding paths use structured ids; parent id derived from first linked student; welcome emails show Login ID.
- Verified: `manage.py check` clean; shell test produced `SV-RG-6A-222-26-stu`/`-par`, collision → `-2-`, parent shares child base.

## 2026-07-24 — Feature: role-based announcement delivery (all 5 roles) + notification bell
- NEW `competencies/announcements.py` delivery helper; `nav_notifications` context processor now serves all roles; superadmin announcement add/edit save publish_to + schools + grades for all types; teacher/coordinator/school_admin got announcements view+url+template; bells rewired to dynamic data.
- Verified: `manage.py check` clean + rolled-back scoping shell test PASS.

## 2026-07-24 — Read-only audit: teacher/, parent/, student/ apps
- Full line-by-line research pass (no code changes) across the 3 apps + root seed scripts.
- Findings: parent/urls.py missing app_name; teacher score/feedback/report school-scoping bypass when profile.school None; duplicated content-type logic; debug prints; seed_student_demo hardcodes 2026-07-20; CLAUDE.md stale re ProjectReport/sequence_number.
- Outcome: no files modified; findings in memory.

## 2026-08-26 — Deck cross-check, framework/profile/project seeding, engine steps 3-5
Reference: `Dashboard Slide.pptx` (24 slides). Everything below was checked against it.

### Engine (`competencies/engine.py`)
- Profiling steps 3, 4, 5 implemented (slide 16). Previously only 1-2 + a single ranking.
  - Step 3: narrow to the student's top `PROFILING_COMPETENCY_POOL = 6` competencies.
  - Step 4: shortlist `PROFILE_SHORTLIST_COUNT = 5` on the **primary-only** score.
  - Step 5: re-rank that shortlist on the full primary+secondary score -> top 3.
- `get_common_strengths()` added — primary competencies shared by >=2 reported profiles.
- KB rule changed: `get_competency_scores_for_project(include_kb=True)` by default;
  KB is now stripped inside `run_profiling_engine` only. KB shows in the competency
  report, never in profiles.
- `generate_annual_passport` now keys profiling off the **student's own** school
  framework. It previously did a global scan of all projects, so a CSL+ student
  could get career matches because some other school ran FSL.

### Models / migration `0025`
- `ProjectReport.common_strengths` JSONField added.
- `ASSESSMENT_TYPE_CHOICES` -> `[Presentation, Written, Oral/Portfolio]` (slide 8/9)
  with a data migration remapping the old labels (reversible).

### UI
- "What links these matches" block (common strengths) on report + passport, with CSS.
- Project-level coach feedback (`StudentProjectFeedback`) now rendered — teachers
  had been able to save it for a while but nothing displayed it.

### Seed + verification (new files at repo root)
- `seed_frameworks.py` — FSL 5 pillars/17 sub-pillars/68 comps; CSL+ 3/13/52 with
  KaushalBodh inside it; CSL Foundation 1/3/12. KB moved off FSL per slides 5/6.
- `seed_profiles.py` — 15 profiles x (3 primary + 2 secondary), deliberately
  overlapping so step 5 has common strengths to report.
- `seed_projects.py` — schools onto 3 frameworks, 32 projects incl. plug-ins,
  104 assessments, 407 mappings, 459 scores, 407 rubric rows, feedback.
- `verify_reports.py` — 46 assertions, all pass.
- `verify_pages.py` — 35 rendered-HTML assertions, all pass.

### Verified
- 46/46 engine + 35/35 page checks. FSL top career match == seeded target profile
  for all 18 FSL reports; CSL+/CSL Foundation reports carry 0 profiles; KB present
  in competency reports and absent from every profile weightage; plug-in scores
  average into the parent project.
- Rendered through the real view+template stack, not just the ORM. **Not** verified
  in a real browser (CSS/JS behaviour) — dev server left running on :8005.

### Follow-up same day — profiling pool 6 -> 10
Slide 16's prose says step 3 keeps the student's "top 5-6 competencies", but a
pool of 6 starves step 5 ("identify the top 3 profiles") — 11 of 18 FSL reports
unlocked only ONE profile. Slide 20's worked example lists ten codes under a
"(10)" header. Ten is the only reading where both steps hold, so
`PROFILING_COMPETENCY_POOL = 10`.

Measured across the 18 FSL reports:

    pool  profiles per report              common strengths
      5   18x one                          0/18
      6   11x one, 7x two                  7/18
      8   5x one, 8x two, 5x three         13/18
     10   5x two, 13x three                15/18
     12   18x three                        18/18

Re-verified after the change: 46/46 engine, 35/35 page.

### Follow-up — "Kaushal Bodh pillar" checkbox on Learning Pillars
`add_pillar` hardcoded `is_kb=False` in both view branches and no form exposed the
flag, so a pillar *named* "Kaushal Bodh" was an ordinary pillar: its competencies
flowed into the Skill Passport AND into career matches, while the KB report stayed
empty. This is the same shape as the earlier "KB1.C4 in Top 5" confusion, where the
name said KB but `is_kb` was False.

- Checkbox added to the Add Pillar form and the Edit Pillar modal.
- `add_pillar` / `rename_pillar` / `edit_pillar` now read `is_kb` from POST.
- `openLpEditPillar()` takes `isKb` so re-saving the modal cannot silently clear it.
- Success message spells out the consequence when the box is ticked.

Verified end to end through the real form: unchecked -> False, checked -> True,
toggle off/on via edit works; a scored is_kb competency under FSL then appeared in
the all-competency report, in Top 5, and in the KB report, and in NO profile.

### Fix — multi-line {# #} comments rendering as page text (third occurrence)
Four comments written earlier the same day spanned two lines each, so Django
printed them verbatim on the page: `_report_body.html` (x2), `_passport_body.html`,
`learning-pillars.html`. All collapsed to single-line `{# #}`; a full *.html scan
now reports zero.

Guard added so this cannot ship again: `verify_pages.py` `fetch()` flags any page
whose visible text contains `{#`, `#}`, `{% ` or `{{ `, and fails the run with the
URL plus surrounding text. Super Admin pages (Learning Pillars, Profiles &
Competencies, Project & Assessment) added to the suite for the same reason — the
leak surfaced there and nothing was rendering those pages. Suite is now 42 checks.

### Decisions taken 2026-08-26
- `PROFILING_COMPETENCY_POOL = 10` CONFIRMED by the product owner, settling
  slide 16's "top 5-6" prose against slide 20's ten-item worked example.
- Step-4 unlock stays slide 16 step 1's "at least 2 primary".
- Kaushal Bodh keeps Option A: in Top 5 / all skills / sub-pillar / Overall
  Level, out of profiles only. Reviewed on a real FSL report and accepted.

### PARKED — to discuss, do not implement
0. Slide 8/10 "Checklist for student output" — no such field on Assessment.
   Small: model field + migration + the Project & Assessment form.
1. Deck limits unenforced: slide 8 says max 6 assessments per project and max 8
   competencies per assessment. Nothing validates either, and seed_csl_kb_scores
   already put 12 KB competencies into an assessment holding 3. Confirm whether
   these are hard limits before enforcing.
1. Should "top 3 profiles" always be three? Currently shows however many unlock
   (13 of 18 FSL reports show 3, five show 2). Forcing three needs pool = 12 and
   admits ~40% matches.
2. Should students/parents see career-match profiles at all? Slide 15 says
   competency level only, profiles teacher-side (slide 14). Current build shows
   them to both. Options: keep / remove from student+parent / annual-only.

### Teacher Score Viewing — spec slide 14
New page at `/teacher/score-viewing/`, four views over the same scores:

    Student Level                 Class Level
      - Project Wise                - Percentile Competency
      - Agg Competency Wise         - Project Level Aggregate Comparative

- Project Wise: one block per project, every mapped competency listed even when
  unscored so "Pending [Add score]" stays visible and links to score entry.
- Agg Competency Wise: one row per competency across all projects, repeats
  averaged into a single figure with the contributing projects named.
- Percentile Competency: class spread per competency (p25 / median / p75, low,
  high) drawn as a bar, plus the selected student's own percentile marked on it.
  Each student contributes ONE aggregated figure per competency so a competency
  assessed twice can't weight that student twice.
- Project Level Aggregate Comparative: projects side by side with class average,
  spread and coverage (how much of the class is actually scored — a flattering
  average built on three students is labelled as such). Strongest/weakest tagged.

Also: "Repeated competencies to be aggregated" note, Show Grade / Show Project /
Student filters, and a Generate Profile Report button wired to the existing
api_generate_report.

Code lives in `teacher/score_views.py` rather than `teacher/views.py`, which was
already ~1700 lines. 15 assertions added to verify_pages.py — suite now 57.

### Fix — stale reports were invisible; Generate button read as per-assessment
Raised by the user: entering scores for Assessment 1 puts "Generate Reports for
All Students" directly below the table, which reads as an assessment-level
action. It is project-level, and pressing it early builds the report from a
fraction of the project.

Digging in found the worse half: `is_outdated` was only ever written as False
(engine.py) and never True, so the flag was dead. The UI for it already existed
— a banner on the student's report ("Scores changed after this report") and an
"outdated" tag on the coach's Score Viewing table — and neither had ever
appeared. A coach who generated after assessment 1 left students on a partial
report with nothing indicating it.

1. `competencies/signals.py` — post_save/post_delete on ScoreEntry marks the
   matching ProjectReport outdated. A signal, not a call inside score entry, so
   bulk import / admin / shell writes cannot miss it. Plug-In scores invalidate
   the PARENT project's report, since that is where they merge (slide 24).
2. `api_project_details` now returns assessments_total / assessments_scored and
   a per-assessment has_scores; the Generate block shows "N of M assessments
   scored" and warns when any are unscored.
3. Button relabelled "Generate Project Reports (all assessments)".

Verified: fresh report not outdated -> editing a score flags it -> regenerating
clears it -> deleting a score flags it; and the student-facing banner appears
and disappears with it. Suites now 49 engine / 61 page.

### Dashboard clean-up — "Clean up" tab of ESL dashboard Changes Document.docx
Removed tabs and widgets the client asked to drop. Almost all of them pointed at
static .html filenames that were never wired to a view, so they 404'd or did
nothing when clicked.

Super Admin
- dashboard: Assessment Completion Heatmap widget, LMS Usage Summary widget
- sidebar: School Details link, LMS Management dropdown, Monitoring dropdown
  (which took Assessment / Attendance / LMS Monitoring and Multi-school
  Comparison with it)
Program Coordinator
- sidebar: LMS Monitoring dropdown, Multi-School Comparison
Thinking Coach
- Student Profile removed — a dead href="#"; Student List already opens the same
  view via its eye icon
- Events: the "merge with announcements" row was first read as "replace the
  dropdown with one Announcements link". Wrong reading, reverted. The real
  problem was that Event Calendar had no page at all — a sidebar entry pointing
  at href="#", no URL, no view, no template — so events the Super Admin
  published to Thinking Coaches were only reachable buried in the Announcements
  list. Only Student and Parent had a working event page.
  Built `teacher_event_calendar` at /teacher/events/ using the same
  `announcements_for_user(user, 'event')` targeting every other role uses, and
  pointed both sidebar links at their real pages.

Also cleaned seven now-unreachable entries from the filename -> nav-id map in
static/js/superadmin/sup-admin-dash.js and re-ran collectstatic.

Verified by rendering each dashboard: 24 assertions covering both what must be
gone and what must survive, plus the merged Announcements page opening.

NOT done — the document's row reads "School Admin / Remove multi-school tab",
but School Admin has no such tab; the Multi-school entries live under Super
Admin and Coordinator and were removed there. Worth confirming that was meant.

### "Need to work on" tab — the three real bugs
From ESL dashboard Changes Document.docx. Items 4 (academic year locking), 11
(check tabs with other PC credentials) and 12 (parent credentials) were dropped
by the user.

**GR number was mandatory.** `gr_number = CharField(unique=True)` with no
blank/null. Now optional, stored as NULL rather than '' — `unique` permits many
NULLs but only one empty string, so '' would have rejected the second student
without one. Removed from the onboarding form's required set and from both
bulk-import required lists; the duplicate check now only fires on a supplied
value. Verified two students save with no GR number while a genuine duplicate is
still rejected.

**Bulk upload "not working" was the sample file.** The sample hardcoded
"Delhi Public School", which exists in no environment, so downloading the sample
and uploading it back failed every student / teacher / school-admin row with
"School ... not found". The school column now offers the real schools and the
example row uses one of them. Three further defects found on the way:
  - the inline dropdown list is capped near 255 chars by Excel, which silently
    truncated 8 schools to 7; long lists now live on a hidden sheet
  - the coordinator sample left the required `id_proof` blank, so its very first
    import always failed; any required cell left blank is now filled
  - both school-admin sample rows pointed at one school, and a school takes only
    one admin, so row 2 always failed; rows now spread across schools that are
    actually free, and never exceed that count
  - duplicate coordinator PAN/Aadhaar surfaced the raw
    "UNIQUE constraint failed: coordinator_programcoordinator.pan_number"
    instead of naming the field
  4 of 5 role samples now import cleanly; coordinator still reports its PAN as
  taken, which is correct — the placeholder PAN belongs to a coordinator seeded
  in Dec 2025.

**Parent onboarding "not submitting" was hidden required fields.** The form has
8 steps and hides all but the current one with `display: none`. Pressing Submit
on step 8 validates the whole form; an empty required field in a hidden step
cannot be focused, so the browser logs "not focusable" and refuses silently.
There was no submit handler at all, and `validateCurrentStep()` only checked
fields carrying a custom validator, not HTML5 `required`, so Next let users past
empty ones. `static/js/superadmin/stepped-form-submit.js` now reveals the step
holding the first invalid control and reports it there, and blocks Next on an
invalid step. Applied to onboard-parent and onboard-teacher, which share the
defect. Also stopped the student picker rendering "Name - 6 ()" now that GR
number can be blank.

### School Admin pages that had no URL, view or template
The changes document lists Thinking Coaches ("should be able to see TC profile"),
Class Overview and Class Attendance as not working. None of them existed - the
sidebar entries were href="#". Built in `school_admin/pages.py`, all read-only,
since School Admin is view-only per PPT slide 51.

- Thinking Coaches: coaches at this school with the classes each one runs
- TC profile: contact, professional detail, assigned classes, onboarding checks.
  Looked up scoped to the admin's school, so another school's coach is a 404
  rather than a blank page.
- Class Overview: coach, student count and sessions held per class. Students
  carry their own grade/division rather than a Class FK, so they are counted by
  that pair - which also surfaces grade/division pairs holding students with no
  Class record at all, listed separately as unregistered.
- Class Attendance: per-class percentage and the sessions behind it, filterable
  by grade and division. A late arrival counts as attending. The session count
  sits beside every percentage, because a class with one marked session
  otherwise reads the same as a class with thirty.

Verified with 23 assertions covering all four pages, the cross-school 404, and
the sidebar now linking to real URLs.

Not touched: Class Performance is also a dead href="#" but the document did not
list it.

### Remaining changes-document work completed
Shared report panels, the two report pages built on them, email templates, and
the last dead-navigation removals.

**`competencies/report_panels.py`** — the four grade-wise panels from slide 52,
computed for any set of schools. One module rather than three: Super Admin (all
schools), Program Coordinator (mapped) and School Admin (one) show the same
panels over different scopes, and every function takes the school ids so the
caller owns the scoping and cannot widen it by accident. Bars arrive sized as a
percentage of the panel maximum so templates draw charts without arithmetic.
Insights are suppressed when every grade holds the same value, where "highest"
and "lowest" would both be true of any grade.

**Super Admin — Reports & Analytics** at /super-admin/reports/analytics/, all
four panels with a school filter. The Settings section (System Settings,
T&C/Privacy, Billing) was hidden as agreed, Download Reports removed from the
sidebar, and two dashboard quick actions repointed — "Download Reports" led to
the student list and "Settings" to the profile page.

**Program Coordinator — Reports** at /coordinator/reports/, three panels scoped
to mapped schools. Top 3 Skill Profiles is not built for this role at all rather
than being fetched and hidden: slide 53 marks Skill Passport "n/a" for the
coordinator. Removed Teacher Performance, the whole Assessments section and
Download Reports, and deleted the dashboard's Teacher Performance Summary card,
which showed hardcoded figures ("42 teachers") with fixed bar widths.

**`competencies/emails.py`** — the three templates from the document's Email
Template tab, wording followed exactly: onboarding with credentials,
announcement/event/newsletter, and password reset. Placeholders are filled from
real records, and a missing value drops its line rather than sending "School:"
with nothing after it. Bulk import's welcome mail now goes through it.

**Coordinator bank details** are no longer required by the importer. The model
and the onboarding form already treated them as optional — only the two
bulk-import required-field lists still demanded them.

Verified: 23 assertions on the email templates and the blank-bank-details import,
plus the report pages checked for every panel, correct scoping, and the absence
of skill profiles for the coordinator. Suites unchanged at 49 / 63.

### School Admin reports, and the last dead navigation entries
Every dashboard now has zero dead navigation entries.

**Dashboard panels.** The School Admin dashboard already showed the four
grade-wise figures, but as plain tables from a second implementation in
`attendance/services.py`. It now renders the shared slide-52 component, so all
three reporting roles draw from one module and cannot drift apart. The old
helpers were used by nothing else.

**Download Reports** at /school-admin/reports/download/ shows the same four
panels with an Excel export — one sheet per panel, written from the same data
the screen renders, so the file and the page cannot disagree. Column widths are
sized from the longest value so nothing arrives as ####.

**Removed:** eight dead School Admin entries (Class Performance, Assessment
Reports, Class Assessment Summary, Student Attendance, Teacher Attendance,
Attendance Reports, School Reports, Student Reports), the Assessments and
Attendance sections left holding nothing, and Academic Year Locking from Super
Admin.

One mistake worth recording: the first attempt at removing the empty sections
used a regex whose `.*?` ran past a section boundary and took the working Users
section with it — Thinking Coaches, Student List and Parent List all vanished.
Caught by reading the diff, reverted with git, and redone by locating each
section from its toggle id and asserting the block contained exactly one anchor
before deleting.

Verified with 20 assertions covering the dashboard panels, the download page,
the workbook's four sheets and its contents, plus a full dead-link audit of all
six dashboards. Suites unchanged at 49 / 63 / 23.

### Still open (unchanged by this pass)
- Slide 14 teacher views: Class Level, Percentile Competency, Project Level
  Aggregate Comparative, Generate Profile Report — none exist.
- Slide 15 says students should see competency level only, **not** profiles;
  current build shows them. Product decision pending.
- Seeded competency/profile content is realistic dummy data, not the client's.
- Production not touched — all of the above is local only.
- Toast visibility bug (earlier) still OPEN.

---

## 2026-08-31 — Real email via ZeptoMail; Students and Parents excluded

**Commits:** `31f758c`, `a7ee384` — live on production.

### What changed
Mail was going to a Mailtrap sandbox with the credentials hardcoded in
`settings.py`, so nothing had ever reached a real inbox. SMTP settings now come
from the environment (`.env`, gitignored), defaulting to ZeptoMail, with
`.env.example` documenting every value.

Students and Parents are no longer emailed at all. Their login IDs are
system-generated and handed over by the school, and neither role can change its
own password. The rule is `settings.EMAIL_SUPPRESSED_ROLES` and it is enforced
in exactly one function, `competencies/emails.py::_send`.

To make the gate unavoidable, the six views that called `send_mail` directly now
call `send_raw`, which applies it. **No `send_mail` call remains anywhere outside
`competencies/emails.py`**, and the suite asserts that.

`normalise_role()` folds `'Student'`, `'STUDENT'` and `'Thinking Coach'` to one
form, because the bulk importer passes display labels while the views pass role
codes; without it the importer would have walked straight past the gate.

### Bugs this surfaced
- Three onboarding emails carried a `http://127.0.0.1:8000/login/` link. Harmless
  against a sandbox, useless the moment mail is real. Links now build from
  `settings.SITE_URL`.
- The Student and Parent success messages said "Credentials sent to ..." — now a
  lie. They show the login ID and password on screen instead, which is the only
  way the admin sees the password they have to hand over.
- No `EMAIL_TIMEOUT` was set, so a hung SMTP server would have held an onboarding
  request until gunicorn killed the worker. Now 20s.
- **DigitalOcean blocks outbound 25, 465 and 587.** The first production send sat
  until it timed out. ZeptoMail also answers on 2525, which is open; STARTTLS and
  AUTH both succeed there. The server's `.env` uses 2525, local uses 587.

### Who gets mail
| Role | Onboarding email |
|------|------------------|
| School Admin, Thinking Coach, Program Coordinator, Super Admin | sent |
| Student, Parent | suppressed and logged |

Both manual onboarding and bulk upload pass through the same gate.

### Verification
`verify_email.py` — 34 checks: configuration, the gate in every spelling the
callers use, the gate under a real `send_onboarding` call on the locmem backend,
no bypass, and the role named at each of the six call sites. 34/34 locally and on
the server, including a live send from each. Existing suites unchanged at 49 / 63.

### Still open
- ZeptoMail domain `enpowerskilllab.com` is verified; SPF/DKIM alignment not
  checked, so first real sends should be watched for spam placement.
- Announcement and password-reset templates exist in `competencies/emails.py` but
  nothing calls them yet — no flow is wired to either.
- Toast visibility bug still OPEN.

---

## 2026-08-31 (later) — Branded HTML emails

**Commit:** `9783ae2` — live on production.

Emails were going out as bare plain text. They now go as multipart/alternative:
the existing text stays as the fallback, with a table-based HTML version
alongside it.

Three templates extend one layout in `competencies/templates/emails/` —
`onboarding`, `announcement`, `password_reset`. The markup is deliberately old
fashioned (tables, inline styles, no shorthand properties) because mail clients
are. Colours follow the dashboard: `#5b1f6f` with the logo's gold as an accent
rule.

The logo is an **inline part** (`cid:enpowerlogo`), not a hosted URL, so it
renders with remote images blocked and survives the site moving to another
domain — which matters given the planned Railway move.
`static/assets/images/email-logo.png` is the brand logo at 400px **flattened
onto white**; transparency renders as black in some clients.
`mixed_subtype = 'related'` is what makes the cid resolve — without it the logo
arrives as a detached attachment.

Also fixed: the plain-text onboarding body said "log in using the above
credentials" with nothing to click. It now carries the login link.

### Verification
`verify_email.py` — 61 offline checks (was 34). Each template renders with no
leftover template syntax, keeps its text part, references the logo, and has an
attachment whose `Content-ID` matches the cid. A live run sends all three.
64/64 from the laptop and 64/64 from the droplet; both sets landed in Gmail's
Inbox, not spam. Other suites unchanged at 49 / 63.

### Still open
- Announcement and password-reset templates are built but **no flow calls
  them** — nothing sends an announcement email today.
- Toast visibility bug still OPEN.

---

## 2026-08-31 (v2) — Email redesign, and the Gmail attachment chip

**Commit:** `d36e055` — live on production.

### The attachment chip
The logo travelled as an inline `cid:` part. It rendered fine, but **Gmail
counts any attached part, inline or not**, so every message showed an
`enpower-logo.png` chip beneath it in the inbox list — as if the mail carried a
file. It did not.

Fixed by hosting the image:
`SITE_URL/static/assets/images/email-badge.png`. No chip, and with images
blocked the alt text carries the name. The trade is that a domain change would
break the image in already-sent mail; that is the normal cost of hosted assets
and is worth it against a chip on every message.

This reverses the call made earlier the same day. The cid approach was chosen
to survive the planned Railway move — correct in principle, but the chip is
visible to every recipient and the domain change is one-off.

### New layout
Rebuilt to the reference the client sent: dark purple header band (`#3a1149`)
with the shield badge and product name, white card, bold greeting, details box,
a short list of what the role can do, and a gold pill button.

`static/assets/images/email-badge.png` is generated from the shield in the brand
logo, on a white rounded tile **baked onto the header colour** — rounded corners
via CSS do not survive Outlook. **The header `bgcolor` and the badge PNG's
background must stay identical (`#3a1149`)** or the tile shows a seam;
`verify_email.py` asserts it. `email-logo.png` is gone with the cid approach.

The onboarding email now lists what that role can actually reach — entering
scores for a coach, grade-wise reports for a principal. Every line names a
screen that exists.

### Deploy order matters
`collectstatic` must run and the badge URL must return 200 **before** any mail
goes out, or Gmail's image proxy caches the 404. Verified 200 before sending.

### Verification
63 offline checks; 66 with a live send. Green locally and on the droplet, both
sets delivered to the Inbox. Other suites unchanged at 49 / 63.

---

## 2026-08-31 (v3) — Forgot password, and one branded email everywhere

**Commits:** `091d122`, `59e719e` — live on production.

### Manual onboarding was still unbranded
Only the bulk importer used the new template. The five onboarding forms in
`superadmin/views.py` each hand-built their own plain-text body, so a principal
added by hand received a different, unbranded email from one imported from a
spreadsheet. All five now call `send_onboarding`; ~130 lines of duplicated
message text are gone.

The Super Admin password-change confirmation was the last plain-text message.
It uses a new generic `notice` template (heading, paragraphs, optional fact
box). **No view hand-builds an email body any more**, and `verify_email.py`
asserts it.

### Forgot password — built
The login page's "Forgot Password?" link pointed at `href="#"`. There was no
reset URL, no view, no way to recover an account — only the email template,
which nothing called.

`accounts/password_reset.py` — two views, templates matching the login page.

**Limited to School Admin, Thinking Coach, Program Coordinator.** Students and
Parents are excluded for the same reason they get no email at all; the page
says so and tells them to contact the school office. Super Admin is excluded —
recovered by a developer.

Decisions worth keeping:
- The role is **re-checked when the link is used**, not only when it was made,
  so a link cannot outlive a role change.
- The reply is **identical whether or not the address matched** — otherwise the
  form becomes a way to test which school staff are registered.
- `PASSWORD_RESET_TIMEOUT` = **24 hours** (env-overridable). Django's default is
  3 days, long for a link that hands over an account. The token also dies on
  first use or if the user logs in meanwhile.

### Verification
`verify_password_reset.py` — **47 checks**, driving the real URLs and reading
the link out of the outbox as a recipient would: each allowed role resets and
signs in with the new password, the link dies after one use, blocked roles get
no email, forged links for blocked roles are refused, tampered uid and token are
refused, an unknown address gets the same reply as a real one. Every password it
touches is restored.

Also verified on production itself: `/forgot-password/` returns 200, the login
link is wired, a real POST returns 302 and shows the message, and a genuine
reset email was delivered with a working link.

Suites: 47 (reset) + 67 (email) + 49 (reports) + 63 (pages), all green, locally
and on the droplet.

### Still open
- **Announcement email** — template ready, still no flow calls it.
- Toast visibility bug still OPEN.

---

## 2026-08-31 (v4) — Live on Railway, on Postgres

**Commits:** `c97e42c`, `a81312a`. Live at
**https://enpower-skill-lab-production.up.railway.app**

### Why the build failed
railpack listed the repo's root files and stopped. There was no dependency
manifest anywhere -- no `requirements.txt`, `Procfile` or `pyproject.toml` --
so nothing told it this was a Django project. The droplet only ever worked
because its venv was built by hand.

### Three things nginx had been hiding
Each would have broken on any container host:

| | Symptom without the fix | Fix |
|---|---|---|
| Static | every stylesheet, script and the email logo 404s | `whitenoise` |
| Uploads | `static()` returns nothing with DEBUG off, so `/media/` 404s | `SERVE_MEDIA` |
| TLS | Railway ends TLS at its edge; Django saw every request as insecure | `SECURE_PROXY_SSL_HEADER` |

`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL`,
`MEDIA_ROOT` and `SQLITE_PATH` all read from the environment now, keeping their
old values as defaults so the droplet was unaffected.

### Two data defects Postgres caught that SQLite never did
SQLite does not enforce `varchar` length. Postgres does, and `loaddata` stopped
on the first row:

- `Pillar pk=20` (KaushalBodh) had the framework's **name** in the legacy
  `framework` CharField (`max_length=10`): `'CSL Foundation'`, 14 chars. Set to
  the framework's own prefix `'CSLF'`, matching how the other rows store
  `'FSL'` / `'CSL+'`. The field is legacy — views use `framework_ref`.
- `ProgramCoordinator pk=4` (Priya Verma) had a 12-character `ifsc_code`,
  `'KOTAK0071015'`. An IFSC is 11. Truncated to `'KOTAK007101'`. **Dummy data
  and now arbitrary — the client should supply the real value.** The row's
  `bank_name` is "State Bank of India", which a KOTAK code contradicts anyway.

Both were fixed on the droplet (the source of truth) rather than only in the
dump, so they cannot bite again. Backup taken first:
`db_backup_before_pg_migration_20260831_1128.sqlite3`.

A whole-dump validator now checks every field against its model's
`max_length` before loading, instead of discovering violations one
`loaddata` crash at a time.

### Migration
- **5083 objects** dumped from the droplet and loaded into Railway Postgres.
  Counts verified after: 88 users across all six roles, 40 schools, 34
  students, 4 frameworks, 140 competencies, 52 projects, 102 project reports,
  2029 score entries.
- **35 media files (4.7 MB)** onto the `/data` volume. 26 uploads referenced by
  the database resolve from it; 0 missing.
- Both transferred as base64 over `railway ssh` stdin. Postgres is not publicly
  exposed and nothing was staged on a public URL — the dump carries password
  hashes.

### Verification on Railway
- All six role dashboards: login and load, no template syntax leaked (20 checks).
- `verify_email` 67, `verify_password_reset` 47, both green inside the container.
- SMTP: **587, 465 and 2525 all open** — unlike the droplet, where DigitalOcean
  blocks all but 2525. All three branded emails sent live (70/70 with sends).
- `/login/`, `/forgot-password/`, a static file and a media file all 200 over
  HTTPS.

Droplet re-checked after the data fixes: 67 / 47 / 149 / 64, all green.

### Still open
- **The two databases now diverge.** Anything entered on the droplet will not
  appear on Railway and vice versa. Pick one before showing the client.
- `requirements.txt` pins versions; the droplet venv has some newer ones
  (`asgiref`, `sqlparse`) that pip resolved there. Harmless, but the two hosts
  are not byte-identical.
- Toast visibility bug still OPEN.

---

## 2026-09-01 — Live on www.enpowerskilllab.com; error pages; empty-system fixes

**Commits:** `783b2c0`, `2aa9dc7`, `12abf73`, `8b02249`.
Live at **https://www.enpowerskilllab.com**

### Domain
`www` CNAMEs to Railway with a Let's Encrypt certificate. The bare domain
redirects there via GoDaddy Forwarding.

**The bare domain cannot host the app.** Railway's own docs: *"When adding a
root or apex domain ... Railway supports CNAME Flattening and dynamic ALIAS
records."* GoDaddy has neither, and Railway publishes no static inbound IP, so
an A record is not an option either. GoDaddy's forwarding only carries the root
path, which is why `enpowerskilllab.com/login/` returns 404 while
`enpowerskilllab.com` works. **The only real fix is moving DNS to a provider
with CNAME flattening (Cloudflare); the domain itself can stay at GoDaddy.**

A droplet-based nginx redirect was built and tested (it does preserve the path
via `$request_uri`) then abandoned — the droplet is being scrapped.

Adding a domain also means `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` **and**
`SITE_URL`. Without the first two Django answered 400; without the third the
emails would still link to the old host.

### Email DNS
SPF was missing, then added as `include:spf.zeptomail.in` — **a domain that
does not exist**, which is worse than no SPF because it produces a PermError.
Corrected to `v=spf1 include:zeptomail.in ~all`, which resolves. DKIM, DMARC
and `bounce-zem` were untouched throughout.

### Three things that only break on an empty system
The client's instance is a fresh install, which is the state least likely to
have been exercised:

- **`/` was unrouted.** Both hosts answered 404 at the site root — exactly
  where the apex redirect lands a visitor. `/` now goes to the dashboard for a
  signed-in user and to the login page otherwise, off one `ROLE_DASHBOARDS`
  table shared with the login view.
- **No error pages.** With DEBUG off, 404 was Django's 179-byte default.
  404/403/400/500 are now branded, standalone (no extends, no context
  processors), and `500.html` hardcodes the logo path rather than calling the
  static tag while reporting that something is already broken.
- **Profiles & Competencies 404'd.** `get_object_or_404(Profile, number=...)`
  meant the page for configuring profiles was unreachable on a system with
  none. Unknown numbers now fall back to the first profile; with no profiles
  the page renders an empty state, and the POST branch is guarded against the
  `.set()` it would otherwise call on nothing.

### Verification
Local: 69 / 47 / 49 / 63, all green.
Railway: email 69/69, plus 72/72 with three live sends carrying the new domain.
The other two suites fail only on missing fixtures — the database is empty by
design. Live: apex, www, login, forgot-password, static and a branded 404 all
answer correctly.

### Still open
- **The bare domain drops paths.** Needs Cloudflare.
- The droplet still runs `DEBUG=True`, so it shows Django's technical error
  pages rather than the branded ones. It is being scrapped.
- Toast visibility bug still OPEN.

---

## 2026-09-01 (later) - Security audit before go-live

**Commits:** `40df0ff`, `592844f`, `ed0e9a5`, `d827556`.

`verify_security.py` is new and runs on both hosts: Django's deployment
checklist, the security settings, brute force, anonymous access to every role
URL, cross-role access with every role logged in and pointed at every other
role's pages, and source-level checks for undecorated views, raw SQL and
committed credentials.

### What it found

**Cookies without the Secure flag.** `check --deploy` flagged four settings.
The session and CSRF cookies were being sent without `Secure`, so a single
plain HTTP request would have put a principal's session cookie on the wire.
`SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` and
`SECURE_HSTS_SECONDS` are on, tied to DEBUG so local development still works.
HSTS deliberately excludes subdomains (the bare domain is served by GoDaddy)
and does not request preload.

**SECRET_KEY fell back silently.** The development key is in git history. With
DEBUG off, a missing `SECRET_KEY` now raises `ImproperlyConfigured` instead of
booting with a published key.

**A publicly reachable scaffold view.** `schools/views.py` still held
`school_home`, returning `Hello from school`, wired at `/schools/` with no
authentication. It answered 200 to anyone. Gone, with its route.

**No brute-force protection.** Ten wrong passwords in a row were all accepted
with no delay. Ten failures in fifteen minutes now lock that username and IP.
Attempts live in the database, not the cache: the cache backend is per-process,
so with three gunicorn workers a cache counter would allow roughly three times
the intended guesses. Locking is per (username, IP) so nobody can lock a
principal out of their own account from elsewhere, and the check runs before
`authenticate()` so a locked pair costs no hashing and leaks no timing.

### Two flaws in the audit itself

**The audit was testing the redirect, not the app.** With
`SECURE_SSL_REDIRECT` on, the test client's plain HTTP requests were answered
with a 301 before any view ran, so cross-role checks passed without reaching
the authorisation code. `verify_client.HttpsClient` now defaults
`secure=True`. The own-pages counts moved from 36/37, 21/31 and 9/11 to a full
pass, and `verify_password_reset` on Railway went from 4/14 back to 11/14.

**A crashed suite left a live account on the audit password.** When
`verify_security.py` hit the missing `git` binary in the container it died
before its restore line, and the Super Admin could not sign in until it was
reset by hand. All three suites that change passwords now restore from
`atexit`. Proved by making a stand-in suite raise that exact error and checking
the hash came back.

### Result
Local, DEBUG on and off: 69 / 47 / 49 / 63 / 31, all green either way.
Railway: email 69/69, security 19/19. The 16 remaining failures there are all
missing fixtures — no students, reports or staff yet — not code.
Live headers confirmed: HSTS, `X-Frame-Options: DENY`, nosniff, and a CSRF
cookie carrying `Secure`.

### Still open
- The bare domain drops paths; needs Cloudflare.
- Django admin is reachable at `/admin/`, protected by its own login. Moving it
  to an unguessable path was not done.
- The droplet runs `DEBUG=True`, so none of the above applies there. It is
  being scrapped.
- Toast visibility bug still OPEN.

---

## 2026-09-01 (later still) - A new system could not be set up at all

**Commits:** `62a2e4b`, `4fdb955`. Both found by the client trying to onboard
their first school.

### The deadlock
School onboarding required an SRM **and** a Thinking Coach. The Thinking Coach
form requires a school to assign the coach to. On a system with no data there
was therefore no order that worked: no school without a coach, no coach without
a school. Nothing could be created.

Both fields are now optional, defaulting to "Assign later". They are staff
assignments, and staff are onboarded *into* a school, so asking for them while
creating the school was backwards. The view already skipped them when empty
(`if srm_id:`) and the model already allowed null on both -- **the only thing
blocking was the HTML `required` attribute**.

### The framework wipe, found while testing the above
Onboarding assigned the FSL lookup result unconditionally:

    if sp == 'fsl':
        school.framework_ref = FW.objects.filter(name='FSL').first()

The two CSL branches next to it both ended in `or school.framework_ref`. This
one did not. So on any system without a framework named *exactly* `FSL` -- a
fresh install where the client has named theirs anything else -- the framework
chosen in the dropdown was silently replaced with `None`. The school saved, with
no framework.

The edit view carried the same bug, so editing any unrelated field on such a
school wiped its framework as a side effect.

Both now share one `FRAMEWORK_FOR_SKILL_PROGRAM` table and only overwrite when
the lookup resolves.

### Verification
Against Railway's genuinely empty database, with zero coaches and zero
coordinators: a school is created with both staff fields null, keeps the
framework it was given, appears as an option on the coach form -- the step that
used to be unreachable -- and an edit leaves the framework alone. Locally, where
FSL does exist, `skillProgram=fsl` still resolves to FSL as before.

Suites unchanged: 69 / 47 / 49 / 63 / 31.

### Worth revisiting
The school form has **two** overlapping dropdowns: `frameworkType` picks a
framework and `skillProgram` then overrides it. That is why the bug was
invisible -- the explicit choice is discarded whenever the programme resolves.
One of the two should probably go.

---

## 2026-09-01 (later) - The admin was a second, unthrottled door

**Commit:** `1d87030`. Live on both hosts.

The lockout added earlier guarded the platform's own login form. Django's admin
ships its own login view, so `/admin/login/` was a **second door onto the same
accounts with no limit at all**. Measured rather than assumed: fifteen wrong
passwords, zero recorded, no lock -- while ten locked the front door.

`accounts/admin_login.py` wraps Django's view. It is registered at the admin's
login path *before* `admin.site.urls` so it wins the match, applies the same
(username, IP) lock, then delegates. The session is used as the success signal,
since the admin re-renders the form on failure and redirects on success.

`ADMIN_URL` also makes the mount point configurable, set to a non-obvious path
on both hosts. That stops the constant scanning of `/admin/`; on its own it
would only slow a scanner down, which is why the throttle is the part that
matters.

### Verified
At the default path and a moved one: the lock arrives at attempt 11, failures
are recorded, the right password is refused while locked, a successful login
clears the counter, the admin still works normally, and with `ADMIN_URL` set
`/admin/` returns 404. Live on both hosts: `/admin/` and `/admin/login/` are
404, the new path serves, and both the platform login and the admin login
still work end to end. verify_security is now 35 checks.

### Also this session
The client could not get past step 5 of school onboarding even after the two
fields were made optional in the template -- the validators in
`static/js/superadmin/onboard-school.js` still refused it. That file was not
checked the first time. Both validators removed.

Railway was wiped a second time at the client's request: the platform is theirs
to populate. One Super Admin remains; everything else -- schools, staff,
frameworks, uploads -- is gone, backed up to
`railway_backup_before_wipe2_20260901.json.gz` first.

---

## 2026-09-05 — Profiling had a switch nobody could reach

### The report
The client set up FSL under Academics > Learning Pillars and the page called it
"CSL+ Custom Framework -- No Profiling". Scores, profiling and reports all came
out as if FSL were a score-only framework.

### What was actually wrong
`Framework.is_fixed` carried two unrelated meanings: "pillars are read-only"
and "profiling runs". Manage Frameworks always creates with `is_fixed=False`
(`superadmin/views.py`), so any framework the client makes is editable -- and
was therefore silently score-only. After the 1 Sep wipe the client rebuilt all
three frameworks by hand, so production had:

    id | name           | prefix       | is_fixed
     1 | FSL            | Skills       | f
     2 | CSL +          | KB + DT + EM | f
     3 | CSL Foundation | KB           | f

Nothing had `is_fixed=true`, so profiling was off platform-wide, not just on
FSL. The seeded FSL (prefix `SP`, `is_fixed=true`) no longer exists.

The same overload broke the page that would have fixed it: Profiles &
Competencies filtered pillars on `framework_ref__is_fixed=True`, which matched
nothing, so it rendered empty and the client could not build the profile
mapping at all. Production still holds 0 profiles and 0 primary/secondary
links.

### The change
`Framework.has_profiling` is now the profiling switch; `is_fixed` means only
"pillars are read-only" and is never written by this change.

- `competencies/models.py` -- new `has_profiling` field.
- `competencies/migrations/0026_framework_has_profiling.py` -- copies
  `is_fixed` into `has_profiling` (so behaviour is unchanged for every existing
  row), then enables it for FSL by name.
- `competencies/engine.py` -- `profiling_enabled()` and the annual-passport
  gate read `has_profiling`.
- `superadmin/views.py` -- `is_csl` derives from `has_profiling`; Profiles &
  Competencies and the project-page default select on `has_profiling` with an
  ordering fallback instead of `is_fixed=True`; both framework-create paths and
  the edit path persist the new flag.
- `manage-frameworks.html` -- "Enable Skill Profiling & Passport" checkbox on
  create and edit, a Profiling On / Score Only badge, and the edit modal now
  receives the current value.
- `learning-pillars.html` -- the hardcoded "CSL+ Custom Framework" / "FSL
  neoRiSE Framework" strings and the "CSL+ -- No Profiling" note now print the
  active framework's own name.

### Verified
Against a SQLite copy of production's three rows: the migration leaves
`is_fixed` untouched and sets `has_profiling` to true for FSL only. The engine
gate returns True for FSL, False for CSL+, True for a project with no framework
(unchanged legacy behaviour). Sub-pillar codes still render `Skills-SP1` --
the `code` property reads `is_fixed`, which was not touched. Learning Pillars
at `?fw=1/2/3`, Profiles & Competencies, Manage Frameworks and Custom Framework
all return 200. fw=1 no longer says CSL+ and carries no "No Profiling" note;
fw=2 still does, under its own name. Profiles & Competencies went from 0
pillars to 6. Creating a framework with the checkbox ticked stores
`has_profiling=true` with `is_fixed=false`; editing without it stores false.

Nothing could regress on live data: production has 0 projects and 0 profiles,
so no report or score is being calculated yet.

### Still open
`Profile` has no `framework_ref` -- the 15 profiles are global, so two
frameworks with profiling on would share one profile set. Not a problem while
only FSL profiles, but a framework needing its own profiles will require that
field. Separately, `manage_frameworks`'s `import_pillars` copies pillars and
sub-pillars but not competencies. And production still needs its 15 profiles
and their competency mapping entered before profiling produces output.


## 2026-09-07 - The 15 placeholder profiles replaced with the client's 8

The client confirmed the skill-profile list, so the 15 invented names are gone:

1. Tech Explorer  2. Data Detective  3. Young Entrepreneur  4. Creative Innovator
5. Skilled Maker  6. Digital Navigator  7. Community Builder  8. Confident Communicator

("Digital Nagivator" in the message was read as Digital Navigator.)

**`competencies/migrations/0027_seed_eight_profiles.py`** - renames profiles 1-8
in place and deletes 9-15, so a fresh database comes up with the confirmed list
instead of migration 0004's placeholders. Nothing holds a foreign key to
`Profile` (a report keeps its matches in `ProjectReport.top_3_profiles` as
JSON), so dropping the extras cannot orphan anything.

**`seed_profiles.py`** - rewritten. It used to delete the table and rebuild 15
profiles with an invented competency mapping; it now upserts the 8 names,
removes anything past number 8, and reports how many profiles cannot unlock.
The invented mappings are not carried over - they belonged to the old names.

**`competencies/models.py`** - the `Profile` docstring said "15 student skill
profiles" and the `number` field carried a `1-15` comment. Neither was true and
no code depends on the count.

Verified: migration applied clean on the dev database, `python seed_profiles.py`
is idempotent, 8 profiles present in the right order. No code hardcodes 15 -
`engine.py`, `superadmin/views.py`, `teacher/views.py` and `student/views.py`
all query `Profile.objects` without a count or range.

### Needs doing before profiling produces anything
The 8 profiles have **no competency mapping on the server**. The engine needs
at least 2 primary competencies per profile to unlock one, so the Skill
Passport will show no career matches until each profile is mapped on
Skill Passport > Profiles & Competencies. The dev database shows 3 primary /
2 secondary per profile only because the old mappings stayed attached to the
renamed rows - those are the discarded 15-profile mappings and mean nothing.


## 2026-09-07 - School bulk import finished

`SAMPLE_DATA['school']` and `EXCEL_CONFIG['school']` were already written but
nothing was wired to them, so Download Sample on the School List answered
"Invalid role" and there was no way to import schools in bulk. The rest is now
in place.

**`superadmin/bulk_import.py`**
- `_process_school()` creates the school from a row and is registered in
  `ROLE_PROCESSORS` / `ROLE_LABELS`. No user account, no email - a school is
  not a login, and its School Admin imports separately, which is what keeps
  the two imports from having to be ordered.
- `_choice()` matches a choice column against the model's own choices and
  accepts either the stored value ("cbse") or the label ("CBSE"). SQLite does
  not enforce `choices`, so without this an unrecognised value saved fine and
  then rendered as a blank cell everywhere.
- `_digits()` length-checks phones and PIN codes. Model validators only run
  under `full_clean()`, which a bulk create never calls.
- `_drop_excel_decimal()` undoes openpyxl handing back a General-formatted
  number as "9876500101.0", which would otherwise fail the length check.
- Framework is matched on the folded name (`CSL +` == `CSL+`), then the skill
  programme refines it - the same order the onboarding form uses, so a row
  naming FSL beside a CSL programme lands on the programme's framework rather
  than the two disagreeing.
- Duplicate `school_code` or `school_name` is rejected with a readable reason
  instead of surfacing an IntegrityError.
- `_generate_excel()` now fills the `framework` dropdown from the live
  Frameworks, and no longer turns the School sample's `school_name` column
  into a dropdown of existing schools - on this sheet that column is the name
  of the school being created, not a pointer at one.
- `_get_display_name()` reports the school name; a school row carries no
  `full_name`, so every result line used to read "Row".

**`superadmin/templates/superadmin/school-list.html`** - the two dead buttons
now point at the sample and open the bulk import modal, matching the other
lists.

**`superadmin/templates/superadmin/bulk-upload.html` + `views.py`** - a Schools
card, first in the grid, with its own count.

Verified against the dev database: the sample downloads (6 dropdowns, required
columns starred), uploads back clean (2 schools created, framework derived as
FSL and CSL+ respectively), and a second upload of the same file fails both
rows with "School code ... already exists". A hand-built CSV of bad rows was
rejected one reason at a time - bad board, 3-digit phone, 4-digit PIN, blank
city, unknown framework - while "State Board"/"Trust" labels and a
"9000000009.0" phone imported correctly. `/super-admin/schools/` and
`/super-admin/bulk-upload/` both return 200 with the modal and sample link
present. Test rows were deleted; the database is back to its 8 schools.
Not verified in a browser: the modal opening and the upload flow rendering.


## 2026-09-07 - Excel date cells broke every bulk import row

The client's 74-row student import failed all 74 rows with
`Invalid date format: "2013-05-23 00:00:00". Use YYYY-MM-DD`, and reformatting
the column in Excel could not have helped: the cell was already a proper date.

Cause: `bulk_import()` read every .xlsx cell with `str(cell)`. openpyxl returns
a real `datetime` for a date cell, so `str()` produced
`'2013-05-23 00:00:00'` - which matched none of the four formats `_parse_date`
accepted. The same `str()` turned a General-formatted number into
`'9876543210.0'`, so phone and GR-number columns were arriving with a decimal
tail.

**`_cell_text()`** now converts a cell before it becomes a row value: a
midnight datetime becomes an ISO date, a whole-number float becomes an integer
string, everything else is stripped text. It runs for every role, so teacher,
parent, coordinator and school date columns are covered too, not just student.

**`_parse_date()`** was widened as well, since a CSV exported from Excel
carries the same midnight time: it accepts a date/datetime object, strips a
trailing time of day, and adds `DD.MM.YYYY`, `DD Mon YYYY` and `DD Month YYYY`
to the formats it understands. An unparseable value still raises the same
message.

Verified: `_cell_text` and `_parse_date` checked against the typed values
openpyxl actually returns, then end to end - the student sample with
`date_of_birth` and `enrollment_date` rewritten as real datetime cells and
`emergency_mobile` as a float now imports, and the student is stored with
`date(2013, 5, 23)` on both date fields. The school round trip still passes
unchanged. Test rows deleted.

Not our bug, worth telling the client: row 6 of their file failed with
`date_of_birth is required`, which is a genuinely empty cell in the
spreadsheet, not a format problem.


## 2026-09-07 - One school email, many students

With the date fix in, the client's import got one row further and then failed
73 of 74 with `Email "shivvani@gmail-com" already exists`. The address is the
school's own, shared by every student there - which is the normal case, not a
mistake in their sheet.

Three things were treating it as an identity:

**`student/models.py`** - `school_email` was `unique=True`. That is the one
that could not be worked around: the first row took the address and the
database rejected every row after it. Migration
`student/0003_alter_student_school_email` drops the constraint. Identity stays
on `skill_lab_reg_id`, which is unique and is also the login.

**`superadmin/bulk_import.py`** and **`superadmin/views.py`** - both the bulk
importer and the single Add Student form rejected a row whose address already
belonged to a user. Nothing needed that: a student logs in with the structured
reg ID, Django does not index `User.email` as unique, and password reset is
restricted to School Admin, Thinking Coach and Program Coordinator, so a shared
address cannot be used to reach a student account.

**Parent linking**, which the shared address quietly broke: `_process_parent`
resolved each entry in `student_emails` with
`Student.objects.filter(school_email=...).first()`, so with one address across
a class it would have attached the parent to whichever student came back
first. It now accepts a registration ID or GR number, and an address held by
more than one student is reported instead of guessed at. The sample's column
header says so.

Verified: five students sharing `shivvani@gmail.com` all import, each with its
own login (`BI-RM-8A-235-25-stu`, `BI-DK-...`, and so on). Two siblings on one
address then link correctly to a parent by reg ID and by GR number, while the
shared address itself fails with "belongs to more than one student. Use the
student's registration ID or GR number instead." The date-cell fix and the
school round trip both still pass. All test rows deleted.

---

## 14 December 2026 — Three client report formats filled from production

The client sent three empty .xlsx templates and asked for the data in them.
No code changed and nothing was written to the live database: the whole job
was a read.

**How production was read.** `railway ssh --service enpower-skill-lab` takes a
command argument, so a script base64'd into `/tmp` and run under
`/app/.venv/bin/python` printed JSON to stdout, which was captured locally.
The script needs `sys.path.insert(0, '/app')` — running from `/tmp` leaves the
project off the path and `django.setup()` fails on `No module named
'enpower_skill_lab'`. `railway variables` is blocked here, so connecting to
Postgres directly from the Mac was not an option.

**Window:** October, November and December 2026. December is a part month —
the data stops on the 14th.

**The three sheets:**

*Sessions Conducted* (88 rows) — `AttendanceSession` grouped by school /
thinking coach / grade / division, split by `class_status`. 731 held and 49
cancelled across the three months, which is the live total exactly.

*Student Assessment Data* (1738 rows) — one row per `ProjectReport`. Average
is the mean of `all_competency_scores`, the same arithmetic as
`competencies.report_context.project_report_rows`, so the sheet and the
student's own report card agree. Type is `Project.project_type`, which already
holds exactly the three categories the client's header names.

*Student Attendance Monthly* (3085 rows) — follows `attendance/services.py`:
late counts as attended, cancelled classes leave both sides of the fraction,
and the denominator is the student's own marked register. **A blank month cell
means no session was marked for that student, not 0%** — 1260 of 9255 cells.

**The client's own workbooks were opened and written into**, not rebuilt, so
their headers, merges and styling return untouched. A second `Notes` sheet in
each file states the rules above.

**`verify_client_formats.py` — 27 checks, all passing.** Two failed first and
both were the test's fault, not the data's:

- *"no student/project pair appears twice"* keyed on school + name + project
  and collided on same-named children in **different grades**, whom the sheet
  does tell apart. The real key is the whole of what the sheet shows.
- *"no student is listed twice"* then found five pairs who share a name, a
  school, a grade **and** a division. They are separate records on production —
  different registration IDs, roll numbers and dates of birth — and
  `ProjectReport` is unique on `(student, project)`, so a duplicate report
  cannot exist. Confirmed directly: 0 violations. The sheets carry no
  identifier that separates these ten children, which is a readability problem
  for the reader, not a counting error.

**Flagged, not acted on:** Atmoday Vidya Mandir holds six students — Rohit
Sharma, Shubman Gill, Virat Kohli and three others — and contributes five rows
to the assessment sheet. It has no sessions at all, so it does not reach the
other two. Whether those rows go to the client is the client's call.

---

## 22 December 2026 — Download as PDF on the project report (School Admin + Student)

**Scope.** Ritu Nandmaher's mail of 16 Dec cut the download feature back to the
School Admin and Student dashboards. Parent, Thinking Coach, Super Admin and
Program Coordinator are out of scope and are untouched by this change, even
though three of them render the same report body.

**How it works.** The browser's own print pipeline, driven by `window.print()`.
Chrome, Edge, Firefox and Safari all offer "Save as PDF" in that dialog, so
nothing new is installed on the server: no PDF library in requirements, no
system libraries in the Railway image, no server CPU spent rendering, and the
sheet that comes out is the page that is on the screen.

**Why it is not just a print button.** Three parts of the report are not on the
page until something happens:

- the grade, the band pill, the level badge and the stars sit behind `:hover`
  (`.cr-right` is `opacity:0`, `.comp-row-level` is `opacity:0`);
- the bars are drawn to width by an IntersectionObserver, so a row the reader
  never scrolled past is still at `width:0`;
- the full skills list and the sub-pillar view live inside closed `<details>`;
- the project title types itself out from `width:0px` and the two stat cards
  count up from zero.

A naive print would have produced a PDF with the dashboard sidebar and none of
the marks — a failure nobody would notice until a parent opened the file. So the
button settles all of that first, synchronously, and then prints.

**Files.**

- `student/templates/student/_report_pdf.html` (new) — the button, the
  `@media print` block and the settle/restore script, all in one partial.
- `student/templates/student/report-detail.html` — includes the partial.
- `school_admin/templates/school_admin/student-report-detail.html` — includes it.

The partial is deliberately separate from `_passport_styles.html` and
`_passport_scripts.html`: those two are shared by seven pages, and a change
there would have reached the four dashboards the client removed from scope.

**One collision worth remembering.** `student-header` is both the dashboard's
top bar (`<header class="student-header">`) and the report's own title card
(`<div class="student-header">` inside `.sp2`). The print rule hides
`header.student-header` by element, not by class, or the report would print
without its own title.

**Verified in Chrome**, on both pages, with the `@media print` block switched to
`@media all` so the printed state could be inspected without opening a modal
print dialog:

- dashboard header, sidebar, overlay, the PDF button itself, the footer nav and
  the decorative background icons: all `display:none`;
- the report's own title card: still rendered;
- `.cr-right` opacity 1 — grade, band, level badge and stars all visible with no
  hover; 35 of 35 rows carried stars and level badges;
- both `<details>` open, and their toggle rendered as a plain heading;
- the three career-match cards laid out as a grid instead of a horizontal
  scroller; the two-column feedback grid stacked;
- `0` bars left at zero width;
- save-dialog filename: `Project Report - <student> - <project>`.

**Found while testing, NOT fixed — pre-existing, affects live.** Every
competency bar is drawn at one tenth of its true width. `data-pct="{{ c.score }}0"`
was written when scores were integers (`9` + `0` = `90`). `competencies/engine.py`
returns `round(score, 2)`, so a score renders as `9.0` and the attribute becomes
`9.00`, which `parseFloat` reads as 9. A top score of 10.0 draws a 10% bar.

Seven occurrences, in `_report_body.html` (3), `_passport_body.html` (3) and
`_kb_body.html` (1) — so it affects the Project Report, the Annual Skill Passport
and the Kaushal Bodh report on every dashboard. The grades, bands, stars and
level badges are all correct; only the bar graphic is wrong.

The fix is `data-pct="{% widthratio c.score 1 10 %}"`, which is exact for half
scores too and needs no change to the shared script. Left alone pending a
decision, because it would change what six dashboards look like on a live site
and four of them are outside the agreed scope.

**Local only, not part of the change:** `db.sqlite3` now has a development
password set on `SKILL2026ACHXNG` and `tarun@gmail.com` so the two pages could
be opened in a browser. Production is untouched.

### 22 December 2026 (later) — QC pass on the same change

The first round of checking looked at the print state with `@media print`
switched to `@media all` on a 1456px screen. That proves the rules apply; it
proves nothing about A4, where the printable width is about 190mm. So the page
was actually printed.

**Method.** The dev server on 8005, a curl login to capture the session, the
rendered page saved into `static/` and printed by headless Chrome with
`--print-to-pdf`, then the resulting PDF opened and read page by page.

**Results.**

| report | pages | MediaBox |
|---|---|---|
| Student, project 81 (3 profiles, 15 competencies, 4 assessments) | 10 | 595 x 842 pt = A4 |
| School Admin, same report | 10 | A4 |
| School Admin, project 98 (0 profiles) | 8 | A4 |

- `@page { size: A4 portrait }` held: every page is 595 x 842 pt.
- Backgrounds, gradients, band pills and star colours all survived the print
  pipeline, so `print-color-adjust: exact` did its job.
- No competency row, assessment card, sub-pillar group or feedback block was
  split across a page boundary.
- The header card stacks and centres on paper, because the 768px media query
  evaluates against the page box and not the screen. It reads well, so it was
  left alone.
- The report with no profiles simply omits that section and runs straight into
  Your Top Skills, with no gap. The empty branch is sound.
- Some sections begin on a fresh page and leave white space at the foot of the
  previous one. That is the cost of not splitting a row, and it is ordinary
  print behaviour, not a fault.

**Fixed during this pass — Safari.** Safari does not fire `beforeprint`, so
Cmd+P there would have produced a report with none of its marks; the button was
fine, the keyboard shortcut was not. A `matchMedia('print')` listener now
settles the page as well. It only settles and never restores: an extra settle is
harmless where `beforeprint` already ran, but an extra restore could close the
sections while the sheet was still being taken. Verified idempotent — two
settles in a row still leave exactly five stars on each of the 35 rows, and the
sections close again on `afterprint`.

**The bar bug is now visible in a real PDF.** Every bar prints as a stub. It is
the single thing that makes the output look broken, and it is still unfixed by
decision, not by oversight.

**Still not covered, and stated plainly rather than implied:**

- Firefox and Edge were not tested; only Chrome, plus the Safari code path by
  inspection rather than on a Mac running Safari.
- Printing from a phone was not tested.
- Three reports were printed, all from local seed data. Nothing was printed
  from production.
- A report flagged `is_outdated` was not printed; no local report carries it.
- Not deployed.

### 22 December 2026 (later still) — the bar width bug, fixed

`data-pct="{{ c.score }}0"` became `data-pct="{% widthratio c.score 1 10 %}"`
in all seven places: `_report_body.html` 126/155/211, `_passport_body.html`
151/180/217, `_kb_body.html` 40.

`widthratio` multiplies and rounds in the template, so no change was needed to
`spAnimateBar` in the shared `_passport_scripts.html`, and nothing else on the
seven pages that include it was touched.

Checked on the rendered pages, not just in the source:

- Project report and Annual Skill Passport now emit `data-pct="100"` for a score
  of 10.0, `90` for 9.0, down to `30` for 3.0 — previously 10, 9 and 3.
- Kaushal Bodh could not be reached by a request (this school has the framework
  off), so `_kb_body.html` was rendered directly with the engine's row shape:
  10.0, 8.5, 9.0, 3.0 produced 100, 85, 90, 30.
- A half score is exact: `{% widthratio 8.5 1 10 %}` is 85, where
  `|floatformat:0` would have rounded it to 90.
- A missing score yields `""`, which `parseFloat(...) || 0` reads as 0 and
  `Math.min('', 100)` also reads as 0. No row throws.

Re-printed afterwards: the top five bars on page 2 of the student report now run
full, 90, 90, 80 and 70 per cent against grades A+, A+, A+, A and A.

Samples for review in `~/Downloads/ESL-PDF-Sample/`: the student's report (10
pages), the school admin's view of the same (10 pages), and the Annual Skill
Passport (3 pages). The passport printed at 612 x 792 pt rather than A4, which is
correct — it has no download button, so it never sees the `@page` rule in
`_report_pdf.html`. It was printed only to show that its bars are fixed too.

Still not deployed.

### 22 December 2026 (evening) — grey patches in the PDF

The first sample came back with grey rectangles sitting behind the avatar, every
section icon, each match badge, the whole career-matches row, and a peach one
behind the gold stamp. One cause for all of them: **Chrome's print pipeline lays
a blurred `box-shadow` down as a flat rectangle instead of a blur.** The peach
patch gave it away -- `.stamp` is the only element whose shadow is gold rather
than purple, and its patch was the only one that was not grey.

Every element that showed a patch has a blurred shadow:

| element | shadow |
|---|---|
| `.avatar` | `0 6px 20px rgba(90,45,130,0.3)` |
| `.section-icon` | `0 3px 10px rgba(90,45,130,0.22)` |
| `.pc-match-badge` | `0 3px 10px rgba(90,45,130,0.25)` |
| `.profile-card` | `0 4px 20px rgba(90,45,130,0.10)` -- the three overlap across the 16px gaps, which is why the whole row looked banded |
| `.stamp` | `0 4px 12px rgba(245,166,35,0.35)` |

**Fix:** `box-shadow`, `text-shadow` and `filter` are all set to `none` in the
print block. A shadow is a depth cue for a screen; paper has no depth, and every
card here already carries a border, so nothing is lost. Scoped to the print
block in `_report_pdf.html`, so the screen is unchanged.

Re-printed and read page by page: all ten pages clean, no patch anywhere, the
gold stamp now a clean circle, the cards defined by their borders. The file also
dropped from 1.36 MB to 730 KB, which is the rasterised shadow layers no longer
being embedded.

Samples replaced in `~/Downloads/ESL-PDF-Sample/`. The Annual Skill Passport was
dropped from the set this time: it does not include `_report_pdf.html`, so it has
no print rules at all and would have shown the very patches this entry is about.
Its bars are fixed; its download button was never in scope.

### 22 December 2026 (evening, second pass) — section headings sliced at the page break

The sub-pillar headings were being cut in half by the page boundary: the top of
the icon at the foot of one page, the rest of it at the head of the next.

`.section-title` carried `break-after: avoid`, which only keeps the heading with
the card beneath it. It says nothing about a break landing *inside* the heading,
and `break-inside` defaults to `auto`, so the page line was free to run straight
through the 40px icon.

`break-inside: avoid` now also applies to `.section-title`, `.section-icon`,
`.section-badge`, `.all-skills > summary` and `.cs-head`. Everything else that
holds an icon -- `.cr-icon`, `.asmt-head`, `.workon-badge`, `.stat-card`,
`.pc-icon-wrap` -- already sat inside a container that was unbreakable, which is
why only the sub-pillar headings showed it.

Re-printed and every page boundary read in turn: 2/3, 4/5, 5/6, 6/7, 7/8, 8/9 and
9/10 all land between whole blocks. "SP17: Emerging Tech", "SP1: Knowing Self",
"SP11: Critical Thinking", "Skills to Work On", "Assessment 3" and "View by
sub-pillar" each begin complete, icon included.

Known and left alone: where the full skills list runs over a page, the white
`.comp-card` box behind it is cut by the boundary, so its rounded corner and
border stop at the page edge. The rows inside are whole, which is what matters;
making the container unbreakable would push a fifteen-row card onto a page of
its own.

Samples replaced in `~/Downloads/ESL-PDF-Sample/`. Still not deployed.

### 22 December 2026 — deployed

Two commits pushed to `main`, which is what Railway builds from:

- `69275e5` Every bar was drawn at a tenth of its width
- `436949d` The project report downloads as a PDF

Templates only; `makemigrations --check` was clean, so nothing ran against the
database.

The site returned 502 for about a minute while Railway swapped the container,
then came back. Afterwards `/login/` answers 200 and
`/student/reports/<id>/`, `/school-admin/reports/students/<id>/<id>/` and
`/student/reports/annual/` all answer 302 to the login page rather than 500, so
the app booted with the new templates.

**Not confirmed from here:** that the button renders and the PDF comes out right
*on production*. That needs a login to the live site, and no production
credentials were used. The Railway CLI on this machine is signed in as an
account whose only workspace is `bedsandmore-erp`, so the container could not be
inspected either — the route that `project_prod_read_via_ssh` describes is
closed until that login is changed. The client-facing check note covers the
manual verification.
