from django.conf import settings
from django.db import models


class Framework(models.Model):
    """Skill framework — each school follows one framework."""
    name      = models.CharField(max_length=100, unique=True)  # e.g. "FSL", "CSL+"
    prefix    = models.CharField(max_length=20, unique=True)   # e.g. "SP", "CSL-SP", "ABC-SP"
    is_fixed  = models.BooleanField(default=False, help_text='Fixed frameworks have read-only pillars (e.g. FSL)')
    # Whether the skill-profiling / passport engine runs for this framework.
    # Kept separate from is_fixed: a framework can stay editable and still
    # carry profiling (that overload is what disabled profiling everywhere
    # once every framework was recreated through Manage Frameworks).
    has_profiling = models.BooleanField(default=False, help_text='Run profile mapping and Skill Passport for this framework')
    # Whether Kaushal Bodh applies. It is a CSL idea -- FSL records no KB
    # scores at all -- so the report is hidden where it does not apply.
    # A flag of its own rather than reading `not has_profiling`: that
    # overload is exactly what broke profiling once already, one comment up.
    has_kaushal_bodh = models.BooleanField(
        default=True,
        help_text='Show the Kaushal Bodh report for this framework')
    # Whether the annual report page exists for this framework at all. Kept
    # apart from has_profiling, which only decides whether career matching
    # runs: CSL+ shows the annual report without profiles, CSL Foundation
    # shows no annual report at all, and one flag cannot say both.
    show_annual_report = models.BooleanField(
        default=True,
        help_text='Show the annual report page for this framework')
    # What that page is called. The client asked for "Annual Skill Report" on
    # CSL+ while FSL keeps "Annual Skill Passport", so the name belongs to the
    # framework rather than to the template.
    annual_report_title = models.CharField(
        max_length=60, default='Annual Skill Passport',
        help_text='Title shown for the annual report, e.g. Annual Skill Report')
    order     = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name


STAGE_CHOICES = [
    ('Foundational', 'Foundational — Class 1–2'),
    ('Preparatory',  'Preparatory — Class 3–5'),
    ('Middle',       'Middle — Class 6–8'),
    ('Secondary',    'Secondary — Class 9–12'),
]

# Projects target one individual grade (1–12) rather than a whole stage.
# The program currently runs for grades 6–9; the full 1–12 range is offered
# so it can expand without a code change.
GRADE_CHOICES = [(str(i), str(i)) for i in range(1, 13)]
DEFAULT_PROGRAM_GRADES = ['6', '7', '8', '9']

# Used by the stage → individual-grade data migration and by any remaining
# code that still receives a legacy stage value.
STAGE_TO_GRADES = {
    'Foundational': ['1', '2'],
    'Preparatory':  ['3', '4', '5'],
    'Middle':       ['6', '7', '8'],
    'Secondary':    ['9', '10', '11', '12'],
}

STATUS_CHOICES = [
    ('Active', 'Active'),
    ('Draft',  'Draft'),
]

PILLAR_COLOR_CHOICES = [
    ('teal',   'Teal'),
    ('purple', 'Purple'),
    ('blue',   'Blue'),
    ('orange', 'Orange'),
    ('green',  'Green'),
    ('red',    'Red'),
    ('pink',   'Pink'),
    ('indigo', 'Indigo'),
    ('amber',  'Amber'),
]


class Pillar(models.Model):
    """Learning pillars — each belongs to a Framework."""
    name      = models.CharField(max_length=100)
    number    = models.CharField(max_length=10)
    color     = models.CharField(max_length=20, choices=PILLAR_COLOR_CHOICES)
    order     = models.PositiveSmallIntegerField(default=0)
    framework_ref = models.ForeignKey(Framework, on_delete=models.SET_NULL, related_name='pillars', null=True, blank=True)
    framework = models.CharField(max_length=10, default='FSL', blank=True)  # Legacy CharField — views use framework_ref
    is_kb     = models.BooleanField(
        default=False,
        help_text='Kaushal Bodh pillar — scores only, excluded from passport/profiling calculations'
    )

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.number}. {self.name}"


class SubPillar(models.Model):
    """17 sub-pillars (SP1–SP17), each under a Pillar."""
    pillar    = models.ForeignKey(Pillar, on_delete=models.CASCADE, related_name='sub_pillars')
    sp_number = models.PositiveSmallIntegerField(unique=True)   # 1–17
    name      = models.CharField(max_length=150)

    class Meta:
        ordering = ['sp_number']

    def __str__(self):
        return f"{self.code}: {self.name}"

    @property
    def code(self):
        if self.pillar.is_kb:
            kb_sps = list(SubPillar.objects.filter(pillar=self.pillar).order_by('sp_number').values_list('id', flat=True))
            idx = kb_sps.index(self.id) + 1 if self.id in kb_sps else self.sp_number
            return f"KB{idx}"
        fw = self.pillar.framework_ref
        if fw and not fw.is_fixed:
            fw_sps = list(SubPillar.objects.filter(pillar__framework_ref=fw).order_by('sp_number').values_list('id', flat=True))
            idx = fw_sps.index(self.id) + 1 if self.id in fw_sps else self.sp_number
            prefix = fw.prefix
            # Ensure prefix ends with separator before number
            if not prefix.endswith('-') and not prefix.endswith('SP'):
                prefix = f"{prefix}-SP"
            return f"{prefix}{idx}"
        return f"SP{self.sp_number}"


class Competency(models.Model):
    """Individual competency under a SubPillar."""
    sub_pillar  = models.ForeignKey(SubPillar, on_delete=models.CASCADE, related_name='competencies')
    code        = models.CharField(max_length=20, unique=True)   # e.g. SP1.C3
    name        = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    stage       = models.CharField(max_length=20, choices=STAGE_CHOICES)
    status      = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Active')
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sub_pillar__sp_number', 'code']
        verbose_name_plural = 'Competencies'

    def __str__(self):
        return f"{self.code} — {self.name}"


class Profile(models.Model):
    """The student skill profiles of the neoRiSE Skill Passport.

    The client confirmed 8; the count is not fixed in code, so adding or
    removing one only means adding or removing a row.
    """
    number = models.PositiveSmallIntegerField(unique=True)
    name   = models.CharField(max_length=100)
    # What the student reads about this profile on their report, written in
    # the second person ("Your strength lies in..."). Held here rather than in
    # a template so the client can reword it without a release.
    student_descriptor = models.TextField(
        blank=True,
        help_text='Shown to the student when this profile is one of their top matches.')
    primary_competencies   = models.ManyToManyField(
        Competency, related_name='primary_profiles',   blank=True)
    secondary_competencies = models.ManyToManyField(
        Competency, related_name='secondary_profiles', blank=True)

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f"{self.number}. {self.name}"


PROJECT_TYPE_CHOICES = [
    ('Life Form',          'Life Form'),
    ('Machines & Materials', 'Machines & Materials'),
    ('Human Services',     'Human Services'),
    ('Plug In',            'Plug In'),
    ('Final Project',      'Final Project'),
]

# Spec slide 8/9/12: Type dropdown is [Presentation, Written, Oral/Portfolio].
# The three the product shipped with. The list is a table now -- the client
# adds their own from Project & Assessment -- and this stays as the seed for a
# fresh database and as the fallback if the table is ever emptied.
ASSESSMENT_TYPE_CHOICES = [
    ('Presentation',    'Presentation'),
    ('Written',         'Written'),
    ('Oral/Portfolio',  'Oral/Portfolio'),
]


class AssessmentType(models.Model):
    """A kind of assessment, as offered in the dropdown.

    `Assessment.assessment_type` stays a plain string rather than pointing
    here. That is deliberate: removing a type must never alter an assessment
    that already has it, and a foreign key would either refuse the delete or
    blank out the field on live reports. A removed type simply stops being
    offered for new ones.
    """
    name = models.CharField(max_length=30, unique=True)
    order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def usage(self):
        """(assessments, projects) currently carrying this type."""
        used = Assessment.objects.filter(assessment_type=self.name)
        return used.count(), used.values('project').distinct().count()


class Project(models.Model):
    title           = models.CharField(max_length=200)
    project_type    = models.CharField(max_length=20, choices=PROJECT_TYPE_CHOICES, default='Capstone')
    grade           = models.CharField(max_length=20, choices=GRADE_CHOICES,
                                       help_text='Individual grade this project runs for (1–12).')
    framework_ref   = models.ForeignKey(Framework, on_delete=models.SET_NULL, null=True, blank=True, related_name='projects')
    framework       = models.CharField(max_length=10, default='FSL', blank=True)  # Legacy
    status          = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Draft')
    sequence_number = models.PositiveSmallIntegerField(
        null=True, blank=True,
        help_text='Order of this project in the year (1, 2, 3, 4). Used for Annual Passport — latest score wins.'
    )
    linked_project  = models.ForeignKey(
        'self', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='plugins',
        help_text='Only for Plug-In type: select the Project this Plug-In belongs to'
    )
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Assessment(models.Model):
    project                  = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='assessments')
    name                     = models.CharField(max_length=200)
    assessment_type          = models.CharField(max_length=30, choices=ASSESSMENT_TYPE_CHOICES, default='Presentation')
    placement_after_challenge = models.PositiveSmallIntegerField(blank=True, null=True, help_text='After Challenge #')
    output_descriptor        = models.TextField(blank=True)
    additional_instructions  = models.TextField(blank=True, help_text='Additional instructions for the teacher')
    rubric_file              = models.FileField(upload_to='rubrics/', blank=True, null=True)
    order                    = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.project.title} — {self.name}"


class AssessmentCompetency(models.Model):
    COMP_TYPE_CHOICES = [
        ('individual', 'Individual'),
        ('group',      'Group'),
    ]
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='competency_mappings')
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE, related_name='assessment_mappings')
    comp_type  = models.CharField(max_length=10, choices=COMP_TYPE_CHOICES, default='individual')
    order      = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']
        unique_together = [('assessment', 'competency')]


class StudentAssessmentFeedback(models.Model):
    student    = models.ForeignKey('student.Student', on_delete=models.CASCADE, related_name='assessment_feedbacks')
    assessment = models.ForeignKey('Assessment', on_delete=models.CASCADE, related_name='student_feedbacks')
    feedback   = models.TextField(blank=True)
    entered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [('student', 'assessment')]

    def __str__(self):
        return f"{self.student} — {self.assessment} — feedback"


class StudentProjectFeedback(models.Model):
    student    = models.ForeignKey('student.Student', on_delete=models.CASCADE, related_name='project_feedbacks')
    project    = models.ForeignKey('Project', on_delete=models.CASCADE, related_name='student_feedbacks')
    feedback   = models.TextField(blank=True)
    entered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [('student', 'project')]

    def __str__(self):
        return f"{self.student} — {self.project} — overall feedback"


class ScoreEntry(models.Model):
    student               = models.ForeignKey('student.Student', on_delete=models.CASCADE, related_name='score_entries')
    assessment_competency = models.ForeignKey(AssessmentCompetency, on_delete=models.CASCADE, related_name='scores')
    score                 = models.PositiveSmallIntegerField(null=True, blank=True, help_text='Score 1–10')
    entered_by            = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at            = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [('student', 'assessment_competency')]

    def __str__(self):
        return f"{self.student} — {self.assessment_competency} — {self.score}"


class ProjectReport(models.Model):
    student               = models.ForeignKey('student.Student', on_delete=models.CASCADE, related_name='project_reports')
    project               = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='reports')
    top_3_profiles        = models.JSONField(default=list)
    # Spec slide 16 step 5 — primary competencies shared by >=2 of the reported
    # profiles, i.e. the theme running through the student's career matches.
    common_strengths      = models.JSONField(default=list, blank=True)
    top_5_competencies    = models.JSONField(default=list)
    skills_to_work_on     = models.JSONField(default=list)
    all_competency_scores = models.JSONField(default=dict)
    generated_at          = models.DateTimeField(auto_now=True)
    is_outdated           = models.BooleanField(default=False)

    class Meta:
        unique_together = [('student', 'project')]

    def __str__(self):
        return f"{self.student} — {self.project} — Report"


# ==================== ESL PRODUCT (Program) ====================

class ESLProduct(models.Model):
    """ESL Product / Program — e.g. Future Skills Lab, CSL Plus, CSL Foundation."""
    name = models.CharField(max_length=200, verbose_name="Program Title")
    description = models.TextField(blank=True, verbose_name="Description of the Program")
    competencies_description = models.TextField(blank=True, verbose_name="Competencies", help_text="Competencies applicable at program level")
    applicable_grades = models.JSONField(default=list, blank=True, verbose_name="Grades Applicable", help_text='e.g. [1,2,6,7,8]')
    applicable_boards = models.JSONField(default=list, blank=True, verbose_name="Boards Applicable", help_text='e.g. ["CBSE","ICSE"]')
    program_document = models.FileField(upload_to='esl_products/', null=True, blank=True, verbose_name="Program Document (SKU/Concept Note/Brochure)")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "ESL Product"
        verbose_name_plural = "ESL Products"

    def __str__(self):
        return self.name


class ProductProject(models.Model):
    """Project under an ESL Product — multiple projects per grade."""
    esl_product = models.ForeignKey(ESLProduct, on_delete=models.CASCADE, related_name='projects')
    project_number = models.PositiveSmallIntegerField(default=1)
    name = models.CharField(max_length=200, verbose_name="Project Name")
    description = models.TextField(blank=True, verbose_name="Project Description")
    grade = models.CharField(max_length=5, blank=True, verbose_name="Grade")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['esl_product', 'grade', 'project_number']

    def __str__(self):
        return f"{self.esl_product.name} — Project {self.project_number}: {self.name}"


class ProjectSession(models.Model):
    """Session under a ProductProject."""
    product_project = models.ForeignKey(ProductProject, on_delete=models.CASCADE, related_name='sessions')
    session_number = models.PositiveSmallIntegerField(default=1)
    title = models.CharField(max_length=200, verbose_name="Session Title")
    description = models.CharField(max_length=200, blank=True, verbose_name="Brief Session Descriptor")

    class Meta:
        ordering = ['product_project', 'session_number']

    def __str__(self):
        return f"Session {self.session_number}: {self.title}"


# ==================== ANNOUNCEMENTS ====================

class Announcement(models.Model):
    ANNOUNCEMENT_TYPE_CHOICES = [
        ('event', 'Event'),
        ('newsletter', 'Newsletter'),
        ('success_story', 'Student Success Story'),
    ]
    announcement_type = models.CharField(max_length=20, choices=ANNOUNCEMENT_TYPE_CHOICES)

    # Common
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Program the announcement targets — sourced from the onboarding
    # program schools fill (School.skill_program), not the ESLProduct catalog.
    PROGRAM_CHOICES = [
        ('fsl', 'Future Skills Lab'),
        ('csl_plus_pc', 'CSL Plus with PC'),
        ('csl_plus_tc', 'CSL Plus with TC'),
        ('csl_foundation_pc', 'CSL Foundation with PC'),
        ('csl_foundation', 'CSL Foundation'),
    ]
    program = models.CharField(max_length=20, choices=PROGRAM_CHOICES, null=True, blank=True)

    # Target roles an announcement can be published to (stored in `publish_to`
    # JSON list). Super Admin picks these; each role's dashboard/bell filters on
    # its own key. 'school' is a legacy alias still honoured for school admins.
    PUBLISH_TO_CHOICES = [
        ('student', 'Student'),
        ('parent', 'Parent'),
        ('teacher', 'Thinking Coach (Teacher)'),
        ('coordinator', 'Program Coordinator'),
        ('school_admin', 'School Admin'),
    ]

    # Event fields
    # (Deprecated: kept for backward-compat; new announcements use `program`.)
    esl_product = models.ForeignKey('ESLProduct', on_delete=models.SET_NULL, null=True, blank=True, related_name='announcements')
    applicable_schools = models.ManyToManyField('schools.School', blank=True, related_name='announcements')
    applicable_grades = models.JSONField(default=list, blank=True)
    event_name = models.CharField(max_length=200, blank=True)
    event_date = models.DateField(null=True, blank=True)
    event_description = models.TextField(blank=True)
    event_link = models.URLField(blank=True)
    publish_to = models.JSONField(default=list, blank=True, help_text='Target roles, e.g. ["student","parent","teacher","coordinator","school_admin"]')

    # Newsletter fields
    newsletter_date = models.DateField(null=True, blank=True)
    newsletter_month = models.CharField(max_length=20, blank=True)
    newsletter_file = models.FileField(upload_to='newsletters/', null=True, blank=True)
    newsletter_weblink = models.URLField(blank=True)

    # Success Story fields
    story_student_name = models.CharField(max_length=100, blank=True)
    story_grade = models.CharField(max_length=10, blank=True)
    story_school = models.ForeignKey('schools.School', on_delete=models.SET_NULL, null=True, blank=True, related_name='success_stories')
    story_text = models.CharField(max_length=500, blank=True)
    story_photo_1 = models.ImageField(upload_to='success_stories/', null=True, blank=True)
    story_photo_2 = models.ImageField(upload_to='success_stories/', null=True, blank=True)
    story_youtube_link = models.URLField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_announcement_type_display()} — {self.event_name or self.story_student_name or 'Newsletter'}"


class RubricCriterion(models.Model):
    """Editable rubric grid (PPT slide 28). One row per competency of an assessment,
    with descriptor text for each of the 4 score bands. Complements (does not replace)
    Assessment.rubric_file."""
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='rubric_criteria')
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE, related_name='rubric_criteria')
    band1_text = models.TextField(blank=True, help_text='1-4 Not meeting expectations')
    band2_text = models.TextField(blank=True, help_text='4-7 Approaching expectation')
    band3_text = models.TextField(blank=True, help_text='7-9 Fully meeting expectation')
    band4_text = models.TextField(blank=True, help_text='9-10 Exceeding expectation')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [('assessment', 'competency')]
        ordering = ['id']

    def __str__(self):
        return f"Rubric {self.assessment_id} / {self.competency.code}"


class CompetencyDescriptor(models.Model):
    """The guiding question and the three write-ups for one competency.

    The report used to show a competency's name and its score and nothing
    else, which told a family what was measured but not what it means. The
    client supplied, for every competency, a question the student can answer
    for themselves and three write-ups -- one for each band of achievement.
    The report shows the question and whichever write-up the score falls into.

    The bands here are the client's own, from the descriptor document:

        Needs Improvement   below 4
        Developing          4 to below 7
        Proficient          7 and above

    They are NOT the letter grades in competencies/grading.py. Those run
    A+ / A / B / C / D over five bands and answer a different question -- a
    score of 2 is a D there and "Needs Improvement" here, and a score of 3.5
    is a C there and still "Needs Improvement" here. Reusing one for the other
    would put a letter on a paragraph that was never written for it.

    One row per competency, so a competency with nothing written for it simply
    has no row and the report falls back to showing the name and score alone,
    exactly as before.
    """
    competency = models.OneToOneField(
        'Competency', on_delete=models.CASCADE, related_name='descriptor')
    guiding_question = models.TextField(
        blank=True,
        help_text='The heading the student reads, e.g. "How well do you plan '
                  'and organise the steps needed to complete a task?"')
    needs_improvement = models.TextField(
        blank=True, help_text='Shown for a score below 4.')
    developing = models.TextField(
        blank=True, help_text='Shown for a score from 4 to below 7.')
    proficient = models.TextField(
        blank=True, help_text='Shown for a score of 7 and above.')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['competency__sub_pillar__sp_number', 'competency__code']
        verbose_name = 'Competency descriptor'

    def __str__(self):
        return f"Descriptor — {self.competency.code}"

    def text_for(self, score):
        """The write-up for a score, or '' when none was written."""
        from .descriptors import band_for

        band = band_for(score)
        return getattr(self, band, '') if band else ''

    @property
    def is_filled(self):
        return bool(self.guiding_question and self.needs_improvement
                    and self.developing and self.proficient)
