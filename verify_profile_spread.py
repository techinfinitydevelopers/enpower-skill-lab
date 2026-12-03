"""Where every student sits across the eight skill profiles.

    "TAB : Reports and Analytics : Show grade wise student population
     distribution across all 8 skill profiles. Consider only the primary
     (1st) profile to calculate this."
                        -- Phase 2 deck, slide 37 ("Priority before Dec")

Two sentences, two rules, and both are easy to get wrong in a way nobody
would notice for months.

**Only the first profile counts.** A report carries three matches. The panel
that already existed, `top_profiles_by_grade`, tallies all three and answers
"which profiles come up most often". This answers "where does each student
belong", so the second and third are ignored.

**Each student is counted once.** A student with three project reports has
three sets of matches. Only their most recent report is read -- ordered by
the project's sequence number, then by when it was generated. Counting every
report would quietly multiply a grade by however many projects it has run,
and the total would still look plausible.

All eight profiles come back whether or not anyone matched them. A profile
nobody reached is a finding, not a row to leave out.

Everything runs inside a transaction that is rolled back.

Run with:  python verify_profile_spread.py
"""

import datetime
import os

import django

if not os.environ.get('DJANGO_SETTINGS_MODULE'):
    os.environ['DJANGO_SETTINGS_MODULE'] = 'enpower_skill_lab.settings'
    django.setup()

from django.conf import settings

settings.ALLOWED_HOSTS = list(settings.ALLOWED_HOSTS) + ['testserver']

from django.contrib.auth import get_user_model
from django.db import transaction

from competencies.models import Profile, Project, ProjectReport
from competencies.report_panels import profile_distribution
from school_admin.models import SchoolAdmin
from schools.models import School
from student.models import Student
from verify_client import HttpsClient as Client

U = get_user_model()
PASSWORD = 'Zz!2026pw'
DOB = datetime.date(2014, 5, 1)

PASS, FAIL = [], []


def check(label, ok, detail=''):
    (PASS if ok else FAIL).append(label)
    print(f'  {"PASS" if ok else "FAIL"}  {label}'
          f'{("  - " + str(detail)) if detail else ""}')


class Rollback(Exception):
    """Raised once the checks are done, to undo everything they created."""


def sign_in(user):
    user.set_password(PASSWORD)
    user.save(update_fields=['password'])
    client = Client()
    assert client.login(username=user.username, password=PASSWORD), user.username
    return client


def page(client, url):
    return client.get(url, follow=True).content.decode('utf-8', 'replace')


def counts(spread):
    """profile name -> {grade: count}."""
    return {p['name']: {c['grade']: c['count'] for c in p['by_grade']}
            for p in spread['profiles']}


# ------------------------------------------------------------------ fixtures

def build():
    school = School.objects.create(school_name='ZZ Spread School',
                                   school_code='ZZSPREAD')
    other = School.objects.create(school_name='ZZ Other Spread',
                                  school_code='ZZSPREAD2')

    profiles = list(Profile.objects.order_by('number')[:8])
    assert len(profiles) >= 3, 'needs at least three profiles seeded'
    first, second, third = profiles[0], profiles[1], profiles[2]

    def pupil(sch, grade, tag, active=True):
        return Student.objects.create(
            first_name=f'Zz{tag}', last_name='Pupil', school=sch,
            student_class=grade, division='A', is_active=active,
            date_of_birth=DOB, enrollment_date=DOB,
            skill_lab_reg_id=f'ZZSPR-{tag}')

    def report(student, project, ordered, generated=None):
        r = ProjectReport.objects.create(
            student=student, project=project,
            top_3_profiles=[{'profile_id': p.id, 'profile_name': p.name,
                             'score': s} for p, s in ordered],
            all_competency_scores=[])
        if generated:
            ProjectReport.objects.filter(pk=r.pk).update(generated_at=generated)
        return r

    p1 = Project.objects.create(title='Zz Spread P1', grade='6',
                                status='Active', sequence_number=1)
    p2 = Project.objects.create(title='Zz Spread P2', grade='6',
                                status='Active', sequence_number=2)

    made = {}

    # Grade 6: two students on `first`, one on `second`.
    made['a'] = pupil(school, '6', 'G6A')
    report(made['a'], p1, [(first, 9), (second, 8), (third, 7)])
    made['b'] = pupil(school, '6', 'G6B')
    report(made['b'], p1, [(first, 8), (third, 7)])
    made['c'] = pupil(school, '6', 'G6C')
    report(made['c'], p1, [(second, 9), (first, 8)])

    # Grade 7: one on `third`.
    made['d'] = pupil(school, '7', 'G7A')
    report(made['d'], p1, [(third, 9), (first, 6)])

    # A student with two reports. The later project puts them on `third`;
    # the earlier one said `first`. Only the later may count.
    made['moved'] = pupil(school, '7', 'G7MOVED')
    report(made['moved'], p1, [(first, 9)])
    report(made['moved'], p2, [(third, 9)])

    # An inactive student, and one at another school. Neither is ours.
    made['gone'] = pupil(school, '6', 'G6GONE', active=False)
    report(made['gone'], p1, [(first, 9)])
    made['outsider'] = pupil(other, '6', 'OUT')
    report(made['outsider'], p1, [(first, 9)])

    head_user = U.objects.create_user(
        username='zz.spread.head@example.com', password=PASSWORD,
        role='SCHOOL_ADMIN', email='zz.spread.head@example.com')
    SchoolAdmin.objects.create(user=head_user, school=school,
                               full_name='Zz SpreadHead',
                               email=head_user.email, phone='9000000031')

    boss = U.objects.create_user(
        username='zz.spread.super@example.com', password=PASSWORD,
        role='SUPER_ADMIN', email='zz.spread.super@example.com',
        is_staff=True, is_superuser=True)

    return school, other, made, (first, second, third), head_user, boss


# -------------------------------------------------------------------- checks

def check_first_profile_only(school, trio):
    print('\n1. only the first profile on a report counts')
    first, second, third = trio
    spread = profile_distribution([school.id])
    tally = counts(spread)

    check(f'grade 6 puts two students on "{first.name}"',
          tally[first.name].get('6') == 2, tally[first.name])
    check(f'and one on "{second.name}"',
          tally[second.name].get('6') == 1, tally[second.name])
    check('a second-place match is not counted as a placement',
          tally[third.name].get('6', 0) == 0, tally[third.name])


def check_one_report_per_student(school, trio):
    print('\n2. a student is counted once, from their latest report')
    first, second, third = trio
    spread = profile_distribution([school.id])
    tally = counts(spread)

    check('the student who moved counts under their later report',
          tally[third.name].get('7') == 2, tally[third.name])
    check('and not under the earlier one as well',
          tally[first.name].get('7', 0) == 0, tally[first.name])
    check('four active students in grade 6 become three placements',
          sum(v.get('6', 0) for v in tally.values()) == 3,
          sum(v.get('6', 0) for v in tally.values()))
    check('the overall total is five, not seven',
          spread['total'] == 5, spread['total'])


def check_scope(school, other, trio):
    print('\n3. who is left out')
    first = trio[0]
    spread = profile_distribution([school.id])
    tally = counts(spread)

    check('an inactive student is not counted',
          tally[first.name].get('6') == 2, tally[first.name])

    both = profile_distribution([school.id, other.id])
    check('another school is only counted when it is asked for',
          both['total'] == 6, both['total'])


def check_all_eight(school):
    print('\n4. all eight profiles come back, filled or not')
    spread = profile_distribution([school.id])
    check('eight rows', len(spread['profiles']) == 8,
          len(spread['profiles']))
    empty = [p['name'] for p in spread['profiles'] if p['total'] == 0]
    check('profiles nobody matched are present with zero, not missing',
          len(empty) >= 1, empty)
    numbers = [p['number'] for p in spread['profiles']]
    check('they come in profile order', numbers == sorted(numbers), numbers)


def check_grade_filter(school, trio):
    print('\n5. the grade selector narrows the card')
    first, second, third = trio

    six = profile_distribution([school.id], grade='6')
    check('grade 6 alone totals three', six['total'] == 3, six['total'])
    check('and shows only that grade', six['grades'] == ['6'], six['grades'])
    check('every grade is still offered in the dropdown',
          six['all_grades'] == ['6', '7'], six['all_grades'])
    check('the chosen grade is reported back', six['selected_grade'] == '6')

    seven = profile_distribution([school.id], grade='7')
    check('grade 7 alone totals two', seven['total'] == 2, seven['total'])

    unknown = profile_distribution([school.id], grade='9')
    check('a grade nobody is in falls back to all, not an error',
          unknown['total'] == 5 and unknown['selected_grade'] == '',
          unknown['total'])


def check_empty_school():
    print('\n6. a school with no reports')
    blank = School.objects.create(school_name='ZZ Blank Spread',
                                  school_code='ZZSPREAD3')
    spread = profile_distribution([blank.id])
    check('the total is zero, not an error', spread['total'] == 0)
    check('all eight profiles still come back',
          len(spread['profiles']) == 8, len(spread['profiles']))
    check('the peak is zero rather than None, so a bar can divide by it',
          spread['peak'] == 0, spread['peak'])


def check_screens(head_user, boss, trio):
    print('\n7. it is on the screens the deck names')
    first = trio[0]

    html = page(sign_in(head_user), '/school-admin/reports/download/')
    check('the School Admin report page shows the card',
          'Top 8 Skill Profiles' in html)
    check('it names a profile', first.name in html)
    check('it shows the school total row', 'School Total' in html)
    check('it offers the grade selector', 'profile_grade' in html)

    narrowed = page(sign_in(head_user),
                    '/school-admin/reports/download/?profile_grade=7')
    check('choosing a grade is carried through',
          'value="7" selected' in narrowed or 'selected>Grade 7' in narrowed,
          'grade 7 not marked selected')

    html = page(sign_in(boss), '/super-admin/reports/analytics/')
    check('the Super Admin analytics page shows it too',
          'Top 8 Skill Profiles' in html)


# ---------------------------------------------------------------------- run

def run():
    print('=' * 60)
    print('Skill profile distribution across the eight profiles')
    print('=' * 60)

    try:
        with transaction.atomic():
            school, other, made, trio, head_user, boss = build()
            check_first_profile_only(school, trio)
            check_one_report_per_student(school, trio)
            check_scope(school, other, trio)
            check_all_eight(school)
            check_grade_filter(school, trio)
            check_empty_school()
            check_screens(head_user, boss, trio)
            raise Rollback
    except Rollback:
        pass

    print('\nNothing survives')
    left = (School.objects.filter(school_code__startswith='ZZSPREAD').count()
            + Student.objects.filter(skill_lab_reg_id__startswith='ZZSPR-').count()
            + Project.objects.filter(title__startswith='Zz Spread').count()
            + U.objects.filter(username__startswith='zz.spread.').count())
    check('no row this suite created survived', left == 0, left)

    print(f'\n{"=" * 60}\nPASS {len(PASS)}   FAIL {len(FAIL)}')
    for f in FAIL:
        print(f'  FAILED: {f.strip()}')


if __name__ == '__main__':
    run()
