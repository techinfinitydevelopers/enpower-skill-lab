"""Which write-up a score earns, and the words that go with it.

The client's descriptor document gives three bands:

    Needs Improvement   0 - 4     (marked C in the document)
    Developing          4 - 7     (marked B)
    Proficient          7 - 10    (marked A / A+)

Written that way the edges overlap -- 4 appears in two rows and 7 in two --
so each band is read here as "this value and up", best first, and a score
lands in exactly one.

**These are not the letter grades.** `competencies/grading.py` runs five
bands, A+ down to D, and answers a different question. A score of 2 is a D
there and Needs Improvement here; a 3.5 is a C there and still Needs
Improvement here. The two were deliberately kept apart: putting a letter on a
paragraph written for a different scale is how a family ends up reading
praise under a poor grade.
"""

# Lowest score that earns each band, best first, matching the field names on
# CompetencyDescriptor. Order matters.
BANDS = [
    (7.0, 'proficient'),
    (4.0, 'developing'),
    (0.0, 'needs_improvement'),
]

LABELS = {
    'proficient':        'Proficient',
    'developing':        'Developing',
    'needs_improvement': 'Needs Improvement',
}


def band_for(score):
    """The band name for a score out of ten, or None when there is no score.

    None in, None out. An unscored competency has no band, and must not come
    back as Needs Improvement -- that is something a student was told, not
    something a blank means.
    """
    if score is None:
        return None
    try:
        value = float(score)
    except (TypeError, ValueError):
        return None
    for floor, band in BANDS:
        if value >= floor:
            return band
    # Only reachable for a negative score, which the 1-10 scale cannot make.
    return 'needs_improvement'


def label_for(score):
    """'Proficient', 'Developing', 'Needs Improvement', or None."""
    band = band_for(score)
    return LABELS.get(band) if band else None


def attach_descriptors(score_rows):
    """Add the guiding question and the right write-up to competency rows.

    `score_rows` are the dicts a ProjectReport stores -- they carry
    `competency_id` and `score`. Each gains `guiding_question`,
    `descriptor` and `band_label`, left empty where nothing was written, so a
    template can print them without checking first.

    One query for every row, however many lists are passed through.
    """
    from .models import CompetencyDescriptor

    rows = [r for r in (score_rows or []) if isinstance(r, dict)]
    if not rows:
        return score_rows

    ids = {r.get('competency_id') for r in rows}
    ids.discard(None)

    written = {}
    if ids:
        written = {d.competency_id: d for d in
                   CompetencyDescriptor.objects.filter(competency_id__in=ids)}

    for row in rows:
        found = written.get(row.get('competency_id'))
        score = row.get('score')
        row['band_label'] = label_for(score) or ''
        row['guiding_question'] = found.guiding_question if found else ''
        row['descriptor'] = found.text_for(score) if found else ''

    return score_rows
