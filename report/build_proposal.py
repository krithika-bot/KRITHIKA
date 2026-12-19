"""Builds the 2-page research proposal PDF. Numbers about the applicant's own work come from the saved results
(see report/build_report.py); numbers about stroke and BCI come from the cited sources."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'assets', 'Research_Proposal_Stroke_Neurotechnology.pdf')
NAVY = colors.HexColor('#1F3A5F')
base = ParagraphStyle('b', fontName='Helvetica', fontSize=9.4, leading=12.8, alignment=TA_JUSTIFY, spaceAfter=4.5)
h1 = ParagraphStyle('h1', fontName='Helvetica-Bold', fontSize=11, leading=13.5, textColor=NAVY, spaceBefore=7, spaceAfter=3)
title = ParagraphStyle('t', fontName='Helvetica-Bold', fontSize=15, leading=18.5, textColor=NAVY, alignment=TA_CENTER, spaceAfter=3)
sub = ParagraphStyle('s', fontName='Helvetica', fontSize=9.4, leading=12.5, alignment=TA_CENTER, spaceAfter=1.5)
ref = ParagraphStyle('r', fontName='Helvetica', fontSize=8.3, leading=10.8, alignment=TA_JUSTIFY, spaceAfter=2.5, leftIndent=10, firstLineIndent=-10)
cell = ParagraphStyle('c', fontName='Helvetica', fontSize=8.5, leading=10.8)
cellb = ParagraphStyle('cb', fontName='Helvetica-Bold', fontSize=8.5, leading=10.8)
note = ParagraphStyle('n', fontName='Helvetica-Oblique', fontSize=8.6, leading=11.5, alignment=TA_JUSTIFY, spaceAfter=4,
                      backColor=colors.HexColor('#F3F5F9'), borderPadding=4)

S = [Paragraph('Predicting and Improving Who Can Use Non-Invasive Brain Interfaces: A Proposal for Low-Cost Stroke Rehabilitation', title),
     Paragraph('Research proposal (draft for discussion) &middot; Krithika K &middot; B.Sc. Computer Science (AI &amp; ML), VISTAS, Chennai', sub),
     Paragraph('Prepared for MRes applications, Imperial College London &middot; 19 December 2026 &middot; krithikamala23@gmail.com', sub),
     Spacer(1, 5),
     Paragraph('This is a proposal, not a result. It builds on analyses I have completed on a public healthy-volunteer dataset; nothing here has been tested in stroke patients or with new hardware.', note)]

S += [Paragraph('1. Motivation', h1),
      Paragraph('Stroke is a leading cause of disability in India: a systematic review reports crude incidence of 108&ndash;172 per 100,000 people per year and one-month case fatality of 18&ndash;42%, and notes that many people with stroke do not reach hospital services, owing to distance, cost and limited awareness (Stroke in India, 2022). '
                'Rehabilitation that is repeatable at home could therefore matter most where specialist services are scarce. '
                'Brain&ndash;computer interface (BCI) training based on motor imagery has shown benefit for upper-limb recovery: a meta-analysis of 16 randomised trials (488 patients) found a standardised mean difference of 0.53 (95% CI 0.26&ndash;0.80) in upper-limb function (Peng et al., 2022), and an earlier meta-analysis evaluated the clinical effectiveness of BCI-based post-stroke rehabilitation (Cervera et al., 2018). '
                'The evidence base is still heterogeneous and the systems are costly and need calibration by trained staff.', base),
      Paragraph('2. The gap I have studied', h1),
      Paragraph('Across 104 healthy participants in a public dataset, a decoder trained on other people reached 70.1% accuracy on average but ranged from 56% to 87% between individuals (EEGNet, 10th&ndash;90th percentile). '
                'Stronger mu/beta desynchronisation was moderately associated with better decoding (Spearman about 0.29, Holm p = 0.030), and a person&rsquo;s mean confidence did not identify who would fail (AUC 0.47). '
                'If some users cannot control a motor-imagery BCI, a rehabilitation device built on one decoder will fail for them without warning. '
                'This echoes the long-standing observation that a subset of users cannot operate sensorimotor-rhythm BCIs, and that resting-state markers can predict this (Blankertz et al., 2010). '
                'Whether such markers predict benefit in stroke patients, whose sensorimotor rhythms are altered by the lesion, is the open question.', base)]

S += [Paragraph('3. Research questions and hypotheses', h1)]
rows = [['Question', 'Hypothesis (written before analysis)', 'Evidence that would count against it'],
        ['RQ1. Can short, pre-training EEG markers (resting mu prominence, ERD strength, lateralisation) predict who will achieve usable motor-imagery control?',
         'H1. Marker values from the first minutes of recording rank-correlate with later decoder accuracy (Spearman &ge; 0.3) in an independent dataset, including patient data where available.',
         'Correlation not distinguishable from zero in independent data; or marker effects vanish after controlling for session and device.'],
        ['RQ2. Can adaptive or calibration-light decoders recover accuracy for low-marker users?',
         'H2. Subject-adaptive fine-tuning with a small number of trials reduces the accuracy gap between low- and high-marker users compared with a fixed cross-subject decoder.',
         'Gap unchanged or confidence intervals include zero improvement; improvement only on average, not in the lowest-marker users.'],
        ['RQ3. Can a decoder report when it should not be trusted for a given user?',
         'H3. A person-level reliability score built from markers plus confidence identifies low-accuracy users better than mean confidence alone (AUC &gt; 0.6 versus my 0.47 baseline).',
         'AUC near 0.5 in held-out participants.'],
        ['RQ4. Is a low-cost acquisition setup sufficient?',
         'H4. Decoding with fewer channels and lower-cost hardware is within a pre-specified margin of a research-grade montage.',
         'Loss larger than the pre-specified margin; unusable signal quality in realistic settings.']]
data = [[Paragraph(c, cellb if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
t = Table(data, colWidths=[52 * mm, 66 * mm, 52 * mm], repeatRows=1)
t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E8EDF4')), ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#9AA5B5')),
                       ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
S += [t, Spacer(1, 5)]

S += [Paragraph('4. Plan for a one-year MRes (indicative; to be agreed with a supervisor)', h1),
      Paragraph('<b>Months 1&ndash;3.</b> Literature review of predictors of BCI performance and of rehabilitation BCIs; identify public motor-imagery datasets that include stroke patients; replicate my healthy-volunteer analyses on an independent dataset. Pre-register hypotheses (OSF). '
                '<b>Months 4&ndash;7.</b> Test H1&ndash;H3 on the independent and patient datasets with participant-wise validation; implement fine-tuning and reliability scoring; report uncertainty at the participant level. '
                '<b>Months 8&ndash;10.</b> Test H4 using channel-reduction analyses on existing recordings; with a supervisor, plan a small healthy-volunteer pilot on low-cost hardware, subject to ethics approval. '
                '<b>Months 11&ndash;12.</b> Thesis, public code and a report with all negative results included.', base),
      Paragraph('5. What I bring, and what I would need', h1),
      Paragraph('I bring working pipelines (participant-wise cross-validation, bootstrap and Holm statistics, calibration analysis, run records with hashes) and public code. '
                'I would need supervision in clinical neurophysiology and stroke rehabilitation, which my degree does not cover, access to patient data or collaborators, and ethics guidance. '
                'My degree has no biology component, so I would need to build a neuroscience foundation and would welcome direction on essential reading.', base),
      Paragraph('6. Limits and what I am not claiming', h1),
      Paragraph('Healthy-volunteer results may not transfer to stroke, where lesions change sensorimotor rhythms; correlations of about 0.3 explain a small share of variance; the analyses are offline and use one dataset. '
                'Any claim of clinical benefit would require a controlled trial and regulatory approval, which are far beyond an MRes. '
                'My longer-term interest in reading peripheral and spinal signals through the skin to guide stimulation and training is a research direction for the future, not part of this proposal, and I do not claim that a whole-body non-invasive nerve map is currently achievable.', base)]

S += [Paragraph('References', h1)]
for r in [
    'Blankertz B, Sannelli C, Halder S, et al. (2010). Neurophysiological predictor of SMR-based BCI performance. <i>NeuroImage</i> 51(4):1303&ndash;1309.',
    'Cervera MA, Soekadar SR, Ushiba J, et al. (2018). Brain-computer interfaces for post-stroke motor rehabilitation: a meta-analysis. <i>Annals of Clinical and Translational Neurology</i> 5(5):651&ndash;663. doi:10.1002/acn3.544.',
    'Peng Y, Wang J, Liu Z, et al. (2022). The application of brain-computer interface in upper limb dysfunction after stroke: a systematic review and meta-analysis of randomized controlled trials. <i>Frontiers in Human Neuroscience</i> 16:798883. doi:10.3389/fnhum.2022.798883.',
    'Stroke in India: a systematic review of the incidence, prevalence, and case fatality (2022). <i>International Journal of Stroke</i>. PMC8821978.',
    'K Krithika (2026). Why cross-subject EEG motor-imagery decoders fail for some people. Technical report; github.com/krithika-bot/KRITHIKA.']:
    S.append(Paragraph(r, ref))


def footer(c, d):
    c.setFont('Helvetica', 8)
    c.setFillColor(colors.grey)
    c.drawCentredString(A4[0] / 2, 9 * mm, 'Krithika K  |  Research proposal (draft)  |  Page %d' % d.page)


SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=14 * mm, bottomMargin=16 * mm,
                  title='Research proposal: predicting and improving who can use non-invasive brain interfaces', author='Krithika K').build(S, onFirstPage=footer, onLaterPages=footer)
print('wrote', OUT)
