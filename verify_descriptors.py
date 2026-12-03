"""The written feedback on the project report.

    "New project Report - Priority before Dec"   -- Phase 2 deck, slide 48,
    linking to the client's "Profile descriptor" document.

The report showed a competency's name and its score and nothing else, which
told a family what was measured but not what it means. The client supplied,
for every competency, a question the student can answer for themselves and
three write-ups — one per band — plus a description for each of the eight
profiles.

**The band rule is the thing to protect.** The client's bands are below 4,
4 to under 7, and 7 and above. The platform already has two other banding
schemes — the A+/A/B/C/D letter grades, and the Very Strong / Strong /
Emerging chips on the report — and all three disagree. A score of 3.5 is a C,
an Emerging, and a Needs Improvement. Borrowing one for another would print a
paragraph under a label it was never written for, so the boundaries are
checked here one by one, including the exact values 4 and 7.

**Nothing written means nothing shown.** A competency with no write-up has to
render exactly as it did before, not as an empty box.

And all three readers — student, parent, principal — share one assembly, so
the suite reads the same report through two of them and compares.

Everything runs inside a transaction that is rolled back.

Run with:  python verify_descriptors.py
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

from competencies.descriptor_data import (COMPETENCY_DESCRIPTORS,
                                          PROFILE_DESCRIPTORS)
from competencies.descriptors import attach_descriptors, band_for, label_for
from competencies.models import (Competency, CompetencyDescriptor, Framework,
                                 Pillar, Profile, Project, ProjectReport,
                                 SubPillar)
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


# ------------------------------------------------------------------ fixtures

def build():
    """One framework, three competencies with write-ups, one scored student."""
    fw = Framework.objects.create(name='ZZ Desc FW', prefix='ZZDESC')
    pillar = Pillar.objects.create(name='ZZ Desc Pillar', number='1',
                                   color='teal', order=1, framework_ref=fw)
    sub = SubPillar.objects.create(pillar=pillar, sp_number=905,
                                   name='ZZ Desc Sub')

    comps = {}
    for i, name in enumerate(['Zz Low Skill', 'Zz Middle Skill',
                              'Zz High Skill'], start=1):
        comps[name] = Competency.objects.create(
            sub_pillar=sub, code=f'ZZDESC-SP1.C{i}', name=name,
            stage='Middle', status='Active')

    # Deliberate: only two of the three get a write-up. The third proves a
    # competency with nothing written still renders as it always did.
    for name in ['Zz Low Skill', 'Zz Middle Skill']:
        CompetencyDescriptor.objects.create(
            competency=comps[name],
            guiding_question=f'{name}: how are you doing at this?',
            needs_improvement=f'{name} — you need to work on this.',
            developing=f'{name} — you are developing here.',
            proficient=f'{name} — you are proficient at this.')

    school = School.objects.create(school_name='ZZ Desc School',
                                   school_code='ZZDESC')
    student_user = U.objects.create_user(
        username='ZZDESC-STU-1', password=PASSWORD, role='STUDENT',
        email='zz.desc.student@example.com')
    student = Student.objects.create(
        first_name='Zz', last_name='Pupil', school=school,
        student_class='6', division='A', is_active=True,
        date_of_birth=DOB, enrollment_date=DOB,
        skill_lab_reg_id='ZZDESC-STU-1', user=student_user)

    profile = Profile.objects.create(
        number=901, name='Zz Desc Profile',
        student_descriptor='Your strength lies in testing things properly.')

    project = Project.objects.create(title='Zz Desc Project', grade='6',
                                     status='Active', framework_ref=fw,
                                     sequence_number=1)

    # One score in each band: 2 low, 5 developing, 9 proficient.
    scores = [
        {'competency_id': comps['Zz Low Skill'].id, 'code': 'ZZDESC-SP1.C1',
         'name': 'Zz Low Skill', 'competency_name': 'Zz Low Skill',
         'score': 2},
        {'competency_id': comps['Zz Middle Skill'].id, 'code': 'ZZDESC-SP1.C2',
         'name': 'Zz Middle Skill', 'competency_name': 'Zz Middle Skill',
         'score': 5},
        {'competency_id': comps['Zz High Skill'].id, 'code': 'ZZDESC-SP1.C3',
         'name': 'Zz High Skill', 'competency_name': 'Zz High Skill',
         'score': 9},
    ]
    report = ProjectReport.objects.create(
        student=student, project=project,
        all_competency_scores=scores,
        top_5_competencies=scores[:1],
        top_3_profiles=[{'profile_id': profile.id,
                         'profile_name': profile.name, 'score': 8}])

    return school, student, student_user, comps, profile, project, report


# -------------------------------------------------------------------- checks

def check_bands():
    """The client's three bands, at and around every boundary."""
    print('\n1. a score lands in exactly one band')
    cases = [
        (0, 'needs_improvement'), (3.9, 'needs_improvement'),
        (4, 'developing'), (4.0, 'developing'), (6.9, 'developing'),
        (7, 'proficient'), (7.0, 'proficient'), (10, 'proficient'),
    ]
    for score, expected in cases:
        check(f'{score} is {expected}', band_for(score) == expected,
              band_for(score))

    check('no score has no band, rather than the lowest one',
          band_for(None) is None, band_for(None))
    check('a non-number is handled, not raised on',
          band_for('abc') is None, band_for('abc'))
    check('the label reads as the client wrote it',
          label_for(5) == 'Developing', label_for(5))


def check_bands_are_their_own():
    """Three banding schemes exist and they disagree. This one has to stay
    separate, or a paragraph lands under a label it was not written for."""
    print('\n2. these bands are not the letter grades')
    from competencies.grading import grade_for

    check('3.5 is a C but still Needs Improvement',
          grade_for(3.5) == 'C' and band_for(3.5) == 'needs_improvement',
          f'{grade_for(3.5)} / {band_for(3.5)}')
    check('2 is a D and also Needs Improvement, so D and C both fall here',
          grade_for(2) == 'D' and band_for(2) == 'needs_improvement')
    check('5 is a B and Developing',
          grade_for(5) == 'B' and band_for(5) == 'developing')
    check('6.5 is a B but Developing, not Proficient',
          grade_for(6.5) == 'B' and band_for(6.5) == 'developing')


def check_attach(comps):
    print('\n3. the right write-up is attached to each score')
    rows = [
        {'competency_id': comps['Zz Low Skill'].id, 'score': 2},
        {'competency_id': comps['Zz Middle Skill'].id, 'score': 5},
        {'competency_id': comps['Zz High Skill'].id, 'score': 9},
        {'competency_id': comps['Zz Low Skill'].id, 'score': 9},
    ]
    attach_descriptors(rows)

    check('a score of 2 gets the Needs Improvement words',
          'need to work on' in rows[0]['descriptor'], rows[0]['descriptor'])
    check('a score of 5 gets the Developing words',
          'developing here' in rows[1]['descriptor'], rows[1]['descriptor'])
    check('the same competency at 9 gets the Proficient words',
          'proficient at this' in rows[3]['descriptor'], rows[3]['descriptor'])
    check('the guiding question comes with it',
          rows[0]['guiding_question'].startswith('Zz Low Skill:'))
    check('the band label comes with it',
          rows[1]['band_label'] == 'Developing', rows[1]['band_label'])

    check('a competency with nothing written gets empty text, not a crash',
          rows[2]['descriptor'] == '' and rows[2]['guiding_question'] == '')
    check('but it still gets its band label',
          rows[2]['band_label'] == 'Proficient', rows[2]['band_label'])

    unscored = [{'competency_id': comps['Zz Low Skill'].id, 'score': None}]
    attach_descriptors(unscored)
    check('an unscored competency gets no write-up and no label',
          unscored[0]['descriptor'] == '' and unscored[0]['band_label'] == '',
          unscored[0])


def check_report(student_user, project, comps):
    print('\n4. the report shows it')
    client = sign_in(student_user)
    html = page(client, f'/student/reports/{project.id}/')

    check('the report opens', 'Zz Desc Project' in html or 'Top Skills' in html)
    check('the guiding question is on the page',
          'Zz Low Skill: how are you doing at this?' in html)
    check('the low score shows the Needs Improvement words',
          'Zz Low Skill — you need to work on this.' in html)
    check('the middle score shows the Developing words',
          'Zz Middle Skill — you are developing here.' in html)
    check('the band label is shown beside the words',
          'Needs Improvement' in html and 'Developing' in html)

    check('the wrong band is never shown for a score',
          'Zz Low Skill — you are proficient at this.' not in html)

    check('the competency with nothing written still appears',
          'Zz High Skill' in html)
    # Counted on the rendered tag, not the bare word: the stylesheet names
    # the same class and would make an empty block look like a filled one.
    check('and shows no empty write-up block for it',
          html.count('class="comp-note-body"') == 2,
          html.count('class="comp-note-body"'))

    check('the profile description is on the report',
          'Your strength lies in testing things properly.' in html)
    return client


def check_same_for_parent_and_head(student, project):
    """One assembly, three readers. If they drift, a child has two reports."""
    print('\n5. the parent and the principal read the same words')
    from parent.models import Parent
    from school_admin.models import SchoolAdmin

    parent_user = U.objects.create_user(
        username='zz.desc.parent@example.com', password=PASSWORD,
        role='PARENT', email='zz.desc.parent@example.com')
    parent = Parent.objects.create(
        user=parent_user, full_name='Zz DescParent',
        relation_to_student='Father', mobile_number='9000000021',
        email='zz.desc.parent@example.com', residential_address='Nowhere')
    parent.students.add(student)

    head_user = U.objects.create_user(
        username='zz.desc.head@example.com', password=PASSWORD,
        role='SCHOOL_ADMIN', email='zz.desc.head@example.com')
    SchoolAdmin.objects.create(user=head_user, school=student.school,
                               full_name='Zz DescHead',
                               email=head_user.email, phone='9000000022')

    wanted = 'Zz Low Skill — you need to work on this.'

    parent_html = page(sign_in(parent_user),
                       f'/parent/child/{student.id}/reports/{project.id}/')
    check('the parent sees the same write-up', wanted in parent_html)

    head_html = page(sign_in(head_user),
                     f'/school-admin/reports/students/{student.id}/{project.id}/')
    check('the principal sees the same write-up', wanted in head_html)


def check_super_admin_screen(school):
    print('\n6. the Super Admin can edit the words')
    boss = U.objects.create_user(
        username='zz.desc.super@example.com', password=PASSWORD,
        role='SUPER_ADMIN', email='zz.desc.super@example.com',
        is_staff=True, is_superuser=True)
    client = sign_in(boss)

    html = page(client, '/super-admin/skill-passport/report-descriptors/')
    check('the page loads', 'Report Descriptors' in html)
    check('it states the client’s bands, not the letter grades',
          'below 4' in html and '7 and above' in html)
    check('the profile description is editable there',
          'Your strength lies in testing things properly.' in html)
    check('the sidebar carries it',
          'nav-report-descriptors' in html)


def check_supplied_text():
    print('\n7. the supplied document is loaded whole')
    check('all eight profiles are carried', len(PROFILE_DESCRIPTORS) == 8,
          len(PROFILE_DESCRIPTORS))
    check('all fifteen competencies are carried',
          len(COMPETENCY_DESCRIPTORS) == 15, len(COMPETENCY_DESCRIPTORS))

    empty = [e['code'] for e in COMPETENCY_DESCRIPTORS
             if not (e['question'] and e['needs_improvement']
                     and e['developing'] and e['proficient'])]
    check('every competency has a question and all three write-ups',
          not empty, empty)

    missing_alias = [e['code'] for e in COMPETENCY_DESCRIPTORS
                     if len(e['names']) < 1]
    check('every entry names at least one competency to attach to',
          not missing_alias, missing_alias)

    # 8 profiles + 15 x 4 = 68 pieces of text.
    pieces = len(PROFILE_DESCRIPTORS) + len(COMPETENCY_DESCRIPTORS) * 4
    check('sixty-eight pieces of text in all', pieces == 68, pieces)


# ---------------------------------------------------------------------- run

def run():
    print('=' * 60)
    print('Report descriptors — the written feedback on the report')
    print('=' * 60)

    try:
        with transaction.atomic():
            (school, student, student_user, comps,
             profile, project, report) = build()
            check_bands()
            check_bands_are_their_own()
            check_attach(comps)
            check_report(student_user, project, comps)
            check_same_for_parent_and_head(student, project)
            check_super_admin_screen(school)
            check_supplied_text()
            raise Rollback
    except Rollback:
        pass

    print('\nNothing survives')
    left = (School.objects.filter(school_code='ZZDESC').count()
            + Competency.objects.filter(code__startswith='ZZDESC').count()
            + Framework.objects.filter(name='ZZ Desc FW').count()
            + Profile.objects.filter(number=901).count()
            + U.objects.filter(username__startswith='zz.desc.').count())
    check('no row this suite created survived', left == 0, left)

    print(f'\n{"=" * 60}\nPASS {len(PASS)}   FAIL {len(FAIL)}')
    for f in FAIL:
        print(f'  FAILED: {f.strip()}')


if __name__ == '__main__':
    run()
