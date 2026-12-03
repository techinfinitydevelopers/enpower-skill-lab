"""Load the client's profile and competency descriptors.

    python manage.py load_descriptors            # show what would happen
    python manage.py load_descriptors --apply    # write it

Nothing is written without --apply, because this replaces student-facing
words on live reports.

Competencies are matched by NAME. The descriptor document renames most of
them -- what the platform calls "Tool Usage" it calls "Tool Selection & Use"
-- so each entry carries both, and whichever exists is what it attaches to.
Matching on code would find nothing: every framework numbers its own
competencies differently.

A name that matches more than one competency is not a mistake. The same
competency exists under more than one framework, and each copy needs its own
descriptor row, or a school on one framework would see the words and a school
on another would not.

Anything that matches nothing is listed and left alone. The command never
guesses which competency was meant.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from competencies.descriptor_data import (COMPETENCY_DESCRIPTORS,
                                          KNOWN_TYPOS, PROFILE_DESCRIPTORS)
from competencies.models import Competency, CompetencyDescriptor, Profile


class Command(BaseCommand):
    help = "Load the profile and competency descriptors from the client's document."

    def add_arguments(self, parser):
        parser.add_argument(
            '--apply', action='store_true',
            help='Write the descriptors. Without it, nothing is changed.')
        parser.add_argument(
            '--typos', action='store_true',
            help='List the slips in the supplied copy and stop.')

    # ---------------------------------------------------------------- output

    def line(self, text=''):
        self.stdout.write(text)

    def heading(self, text):
        self.line()
        self.line(self.style.MIGRATE_HEADING(text))

    # ----------------------------------------------------------------- work

    def match_competencies(self, names):
        """Every active competency carrying any of these names."""
        found = []
        seen = set()
        for name in names:
            for c in (Competency.objects
                      .filter(name__iexact=name.strip(), status='Active')
                      .select_related('sub_pillar__pillar__framework_ref')):
                if c.id not in seen:
                    seen.add(c.id)
                    found.append(c)
        return found

    def handle(self, *args, **opts):
        if opts['typos']:
            self.heading('Slips in the supplied copy, left as written')
            for where, note in KNOWN_TYPOS:
                self.line(f'  {where:<12} {note}')
            self.line()
            self.line('  These are the client\'s own words. Fix them in the '
                      'document, then run this again.')
            return

        apply = opts['apply']

        # ---- profiles -------------------------------------------------
        self.heading('Profiles')
        profile_writes = []
        for number, (doc_name, text) in sorted(PROFILE_DESCRIPTORS.items()):
            profile = Profile.objects.filter(number=number).first()
            if not profile:
                self.line(self.style.WARNING(
                    f'  {number}. {doc_name:<28} no profile with this number'))
                continue
            same = (profile.student_descriptor or '').strip() == text.strip()
            mark = 'unchanged' if same else ('set' if apply else 'would set')
            note = '' if profile.name == doc_name else f'  (platform: "{profile.name}")'
            self.line(f'  {number}. {doc_name:<28} {mark}{note}')
            if not same:
                profile_writes.append((profile, text))

        # ---- competencies ---------------------------------------------
        self.heading('Competencies')
        comp_writes = []
        unmatched = []
        for entry in COMPETENCY_DESCRIPTORS:
            matches = self.match_competencies(entry['names'])
            if not matches:
                unmatched.append(entry)
                self.line(self.style.WARNING(
                    f'  {entry["code"]:<8} {entry["names"][0]:<32} '
                    f'no competency found'))
                continue

            where = ', '.join(sorted({
                (c.sub_pillar.pillar.framework_ref.name
                 if c.sub_pillar and c.sub_pillar.pillar
                 and c.sub_pillar.pillar.framework_ref else '?')
                for c in matches}))
            self.line(f'  {entry["code"]:<8} {entry["names"][0]:<32} '
                      f'{len(matches)} competency(ies) — {where}')
            for c in matches:
                comp_writes.append((c, entry))

        if unmatched:
            self.line()
            self.line(self.style.WARNING(
                f'  {len(unmatched)} descriptor(s) matched nothing. They are '
                f'left alone — no competency was guessed at.'))
            self.line('  Check the competency names on this installation '
                      'against the names above.')

        # ---- summary / write -------------------------------------------
        self.heading('Summary')
        self.line(f'  profiles to set     : {len(profile_writes)}')
        self.line(f'  competency rows     : {len(comp_writes)}')
        self.line(f'  descriptors unmatched: {len(unmatched)}')

        if not apply:
            self.line()
            self.line('  Nothing was written. Run again with --apply.')
            return

        with transaction.atomic():
            for profile, text in profile_writes:
                profile.student_descriptor = text
                profile.save(update_fields=['student_descriptor'])

            for competency, entry in comp_writes:
                CompetencyDescriptor.objects.update_or_create(
                    competency=competency,
                    defaults={
                        'guiding_question': entry['question'],
                        'needs_improvement': entry['needs_improvement'],
                        'developing': entry['developing'],
                        'proficient': entry['proficient'],
                    })

        self.line()
        self.line(self.style.SUCCESS(
            f'  Wrote {len(profile_writes)} profile descriptor(s) and '
            f'{len(comp_writes)} competency descriptor(s).'))
        self.line('  Run with --typos to see the slips left in the copy as '
                  'the client wrote them.')
