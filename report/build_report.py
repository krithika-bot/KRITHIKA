"""Builds the technical report PDF. Every number below is copied from a saved results file:
 eeg-gnn-fyp/results/full_cohort/summary.md, subject-variability/results/summary.md,
 decoder-confidence/results/summary.md, erd-mechanism/results/{summary.md,window_sensitivity.csv},
 erd-timecourse-latency/results/summary.md."""
import os
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image as RLImage, KeepTogether)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'projects')
OUT = os.path.join(ROOT, 'docs', 'assets', 'Technical_Report_EEG_Decoder_Failure.pdf')
NAVY = colors.HexColor('#1F3A5F')

base = ParagraphStyle('base', fontName='Helvetica', fontSize=9.6, leading=13.2, alignment=TA_JUSTIFY, spaceAfter=5)
h1 = ParagraphStyle('h1', fontName='Helvetica-Bold', fontSize=11.5, leading=14, textColor=NAVY, spaceBefore=9, spaceAfter=4)
h2 = ParagraphStyle('h2', fontName='Helvetica-Bold', fontSize=10, leading=13, spaceBefore=5, spaceAfter=2)
title = ParagraphStyle('title', fontName='Helvetica-Bold', fontSize=16, leading=20, textColor=NAVY, alignment=TA_CENTER, spaceAfter=4)
sub = ParagraphStyle('sub', fontName='Helvetica', fontSize=9.6, leading=13, alignment=TA_CENTER, spaceAfter=2)
cap = ParagraphStyle('cap', fontName='Helvetica-Oblique', fontSize=8.4, leading=11, alignment=TA_JUSTIFY, spaceAfter=7)
small = ParagraphStyle('small', fontName='Helvetica', fontSize=8.6, leading=11.5, alignment=TA_JUSTIFY, spaceAfter=3, leftIndent=10, firstLineIndent=-10)
cell = ParagraphStyle('cell', fontName='Helvetica', fontSize=8.4, leading=10.5)
cellb = ParagraphStyle('cellb', fontName='Helvetica-Bold', fontSize=8.4, leading=10.5)


def fig(path, width_mm, caption):
    w, h = Image.open(path).size
    width = width_mm * mm
    return KeepTogether([RLImage(path, width=width, height=width * h / w), Paragraph(caption, cap)])


def table(rows, widths):
    data = [[Paragraph(str(c), cellb if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E8EDF4')),
                           ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#9AA5B5')),
                           ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                           ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return [t, Spacer(1, 6)]


S = []
S += [Paragraph('Why Cross-Subject EEG Motor-Imagery Decoders Fail for Some People', title),
      Paragraph('Individual differences, confidence, and a raw-EEG mechanism analysis in 104 public-dataset participants', sub),
      Paragraph('Krithika K &middot; B.Sc. Computer Science (AI &amp; ML), VISTAS, Chennai &middot; krithikamala23@gmail.com', sub),
      Paragraph('Technical report, 18 December 2026. Not peer reviewed. Code, results and run records: github.com/krithika-bot/KRITHIKA', sub),
      Spacer(1, 6)]

S += [Paragraph('Abstract', h1),
      Paragraph('Decoders for left/right motor imagery that are trained on other people work well for some new users and fail for others. '
                'Using the public PhysioNet EEG Motor Movement/Imagery Dataset (104 participants, 4,680 trials), I asked how large this spread is, '
                'whether a decoder can tell when it is wrong, and whether a measurable brain signal explains who fails. '
                'With participant-wise five-fold cross-validation (three seeds), EEGNet reached 70.1% mean participant accuracy (95% CI 67.9&ndash;72.4%), '
                'better than CSP+LDA (61.9%) and band-power logistic regression (58.3%); a graph convolutional network on electrode graphs did not beat its identity-graph control (Holm p = 0.053 for distance versus identity). '
                'Accuracy varied widely between people (EEGNet 10th&ndash;90th percentile 56.3&ndash;86.7%), and people who were hard for one method tended to be hard for others (Spearman 0.42&ndash;0.65). '
                'Calibration was good (ECE 0.036) and keeping the 50% most confident trials raised accuracy to 80.2%, but mean confidence did not identify the hardest people (AUC 0.47). '
                'In raw EEG, participants with stronger mu and beta desynchronisation were easier to decode (EEGNet Spearman 0.28&ndash;0.29, Holm p = 0.030 in the 0.5&ndash;1.5 s window); '
                'a window sensitivity analysis showed that the beta and lateralisation associations were more stable than the mu association. '
                'Contrary to my pre-stated expectation, decoding accuracy did not increase with more EEG: it was highest in the first second (64.1%) and lower with all 4 s (61.3%), with pre-cue and label-shuffle controls at 50%. '
                'All analyses are offline, correlational and use one dataset.', base)]

S += [Paragraph('1. Introduction and questions', h1),
      Paragraph('Brain&ndash;computer interfaces that decode imagined movement are usually evaluated as an average over users, but individual users differ strongly in how well they can be decoded '
                '(sometimes called BCI inefficiency; Blankertz et al., 2010). A decoder trained on other people and applied to a new person is the practically relevant setting, because it removes the calibration session. '
                'This report connects three questions through one dataset: (Q1) how well does a cross-subject decoder work for a new person and how much does this vary; '
                '(Q2) can the decoder tell when it is wrong; (Q3) is there a measurable property of a person&rsquo;s EEG that explains who is hard to decode, and when in the trial does the useful information appear?', base)]

S += [Paragraph('2. Data and methods', h1),
      Paragraph('<b>Data.</b> PhysioNet EEG Motor Movement/Imagery Dataset v1.0.0 (Schalk et al., 2004; Goldberger et al., 2000; DOI 10.13026/C28G6P; ODC-By 1.0). '
                'Runs 4, 8 and 12 (imagined left or right fist) of 104 participants (five excluded by protocol), 64 channels at 160 Hz, 4 s epochs, 45 trials per person, 4,680 trials in total '
                '(2,360 left, 2,320 right). All 312 EDF files were checksum-verified (SHA-256).', base),
      Paragraph('<b>Decoders and evaluation.</b> EEGNet (Lawhern et al., 2018), CSP+LDA (Ramoser et al., 2000), log band-power logistic regression, and graph convolutional networks with distance, '
                'correlation, random, uniform and identity adjacency. Participant-wise five-fold cross-validation, seeds 0&ndash;2; test participants were never used in fitting or early stopping. '
                'Participant accuracy is the unit of analysis; confidence intervals are bootstrapped over participants; paired comparisons use Wilcoxon signed-rank tests with Holm correction (Holm, 1979). '
                'Training-label-shuffle controls were run for the classical methods.', base),
      Paragraph('<b>Mechanism analysis.</b> From the raw EDF files I computed, per participant, event-related desynchronisation (ERD; Pfurtscheller and Lopes da Silva, 1999) in the mu (8&ndash;13 Hz) and beta (13&ndash;30 Hz) bands at C3, C4 and Cz '
                '(baseline &minus;1 to 0 s, task window 0.5&ndash;1.5 s), a lateralisation AUC, and resting mu prominence. These were correlated (Spearman, bootstrap CI, Holm over 15 tests) with the stored participant accuracies. '
                'Hypotheses were written in the script before the first run. A sensitivity analysis repeated the EEGNet correlations over four windows (Holm over 12 tests).', base),
      Paragraph('<b>Time course.</b> Group ERD over contralateral and ipsilateral motor cortex in 0.25 s steps, and cross-subject CSP+LDA accuracy for cumulative and non-overlapping windows, with a pre-cue control and a label-shuffle control.', base)]

S += [Paragraph('3. Results', h1), Paragraph('3.1 Decoder comparison (Q1)', h2)]
S += table([['Method', 'Mean participant accuracy (95% CI)', 'Note'],
            ['EEGNet', '0.701 (0.679&ndash;0.724)', 'best method'],
            ['CSP + LDA', '0.619 (0.594&ndash;0.644)', 'label-shuffle control 0.496'],
            ['Band-power logistic regression', '0.583 (0.566&ndash;0.601)', 'label-shuffle control 0.503'],
            ['GCN, identity graph', '0.581 (0.566&ndash;0.597)', 'control graph'],
            ['GCN, distance graph', '0.569 (0.554&ndash;0.585)', 'vs identity: &minus;0.012, Holm p = 0.053'],
            ['GCN, correlation graph', '0.562 (0.548&ndash;0.577)', 'vs identity: &minus;0.019, Holm p = 0.003']],
           [52, 55, 63])
S += [Paragraph('EEGNet exceeded CSP+LDA by 0.082 (95% CI 0.065&ndash;0.100, Holm p &lt; 0.001). '
                'The graph models did not outperform a graph with no electrode relations, so this study does not support a benefit of the tested graph structures. '
                'The direct distance-versus-correlation comparison was added during final review and was not pre-registered.', base)]

S += [Paragraph('3.2 Individual differences (Q1)', h2),
      Paragraph('Accuracy spread widely across people (Figure 1): EEGNet 10th&ndash;90th percentile 56.3&ndash;86.7%; nine participants were at or below 55% and 21 at or above 80%. '
                'With about 45 trials per person, a one-sided binomial test flagged 67&ndash;71 of 104 people as above chance depending on the seed. '
                'People who were hard for one method were hard for others (EEGNet vs CSP+LDA Spearman 0.65, 95% CI 0.50&ndash;0.76; vs band-power 0.42; vs identity GCN 0.57), '
                'and five participants (IDs 28, 39, 63, 66, 109) stayed at or below 55% under all three main methods. '
                'A participant&rsquo;s accuracy was stable across training-set resamplings (mean between-seed Spearman 0.79 for EEGNet), so the spread is not only seed noise. '
                'Per-person estimates remain imprecise because each rests on about 45 trials.', base),
      fig(os.path.join(P, 'subject-variability', 'figures', 'subject_spread.png'), 150,
          'Figure 1. Spread of participant accuracy across decoders (from projects/subject-variability).')]

S += [Paragraph('3.3 Can the decoder tell when it is wrong? (Q2)', h2),
      Paragraph('EEGNet was well calibrated (mean confidence 0.675 vs accuracy 0.701; Brier 0.196; ECE 0.036). Keeping only the most confident trials raised accuracy from 70.1% to 73.9% (80% coverage), 80.2% (50%) and 86.0% (20%). '
                'The same ordering held for CSP+LDA (61.9% to 70.6% at 50% coverage) and band-power regression (58.3% to 64.3%). '
                'However, a person&rsquo;s mean confidence was only moderately related to their accuracy (Spearman 0.39) and did not flag the hardest people (AUC 0.47, near chance). '
                'In practice the decoder can abstain on uncertain trials, but a mean confidence score cannot yet identify users for whom it will fail.', base),
      fig(os.path.join(P, 'decoder-confidence', 'figures', 'confidence_summary.png'), 150,
          'Figure 2. Calibration and accuracy versus coverage (from projects/decoder-confidence).')]

S += [Paragraph('3.4 Does desynchronisation strength explain who is hard to decode? (Q3)', h2),
      Paragraph('All 15 correlations between the three features and the three decoders were positive (0.20&ndash;0.37). For EEGNet, mu ERD (Spearman 0.284, 95% CI 0.102&ndash;0.445) and beta ERD (0.288, 0.114&ndash;0.454) '
                'remained significant after Holm correction (p = 0.030); lateralisation AUC (0.214) and resting mu prominence (0.231) did not (Holm p = 0.072). '
                'Correlations with CSP+LDA were larger (up to 0.374, Holm p = 0.001), as expected for a decoder that relies directly on band-power differences. '
                'Participants at or below 55% had a lower median beta ERD than the rest (&minus;0.006 vs 0.044; uncorrected p = 0.024, n = 9). '
                'Effects are moderate; a Spearman of 0.29 corresponds to about 8% of rank variance.', base)]
S += table([['Window (s)', 'mu ERD', 'beta ERD', 'lateralisation AUC (mu)'],
            ['0.5&ndash;1.5', '0.284 (Holm 0.024)', '0.289 (0.023)', '0.212 (0.155)'],
            ['0.5&ndash;4.0', '0.165 (0.234)', '0.282 (0.024)', '0.346 (0.004)'],
            ['1.0&ndash;3.0', '0.182 (0.234)', '0.299 (0.018)', '0.315 (0.012)'],
            ['2.0&ndash;4.0', '0.109 (0.271)', '0.186 (0.234)', '0.316 (0.012)']],
           [32, 45, 45, 48])
S += [Paragraph('Table 2. EEGNet Spearman correlations by analysis window (Holm p in brackets; Holm over 12 tests). '
                'Beta ERD and lateralisation stay associated with accuracy across several windows, whereas the mu ERD association appears only in the first second. '
                'An earlier write-up of this analysis stated a 0.5&ndash;4 s window although the code used 0.5&ndash;1.5 s; this was found during the sensitivity check and corrected (see project README).', cap),
      fig(os.path.join(P, 'erd-mechanism', 'figures', 'erd_vs_accuracy.png'), 150,
          'Figure 3. Participant ERD strength versus decoder accuracy (from projects/erd-mechanism).')]

S += [Paragraph('3.5 When does the decodable signal appear? (Q3)', h2),
      Paragraph('I expected that more EEG would help. It did not (Figure 4): cumulative-window CSP+LDA accuracy was 0.632 (0&ndash;0.5 s), 0.641 (0&ndash;1 s; 95% CI 0.622&ndash;0.660), 0.615 (0&ndash;2 s) and 0.613 (0&ndash;4 s; 0.589&ndash;0.638). '
                'Non-overlapping windows fell from 0.638 (0.5&ndash;1 s) to 0.585 (1&ndash;2 s), 0.554 (2&ndash;3 s) and 0.546 (3&ndash;4 s). '
                'The pre-cue control was 0.501 (0.490&ndash;0.511) and label-shuffle controls were 0.502 (1 s) and 0.506 (4 s), so the result is not a pipeline artefact. '
                'Group ERD reached about &minus;27% to &minus;29% over both hemispheres at 0.6&ndash;1.1 s and about &minus;20% by 3&ndash;4 s; contralateral minus ipsilateral differences were small and mostly included zero '
                '(e.g. &minus;2.6, 95% CI &minus;5.8 to &minus;0.7 at 0.6 s; &minus;3.6, &minus;6.9 to &minus;0.9 at 0.9 s; uncorrected). '
                'Information in the first 0.5 s could reflect early imagery-related desynchronisation or a cue-evoked response; this dataset cannot separate the two.', base),
      fig(os.path.join(P, 'erd-timecourse-latency', 'figures', 'time_course_and_latency.png'), 150,
          'Figure 4. ERD time course and decoding accuracy versus window (from projects/erd-timecourse-latency).')]

S += [Paragraph('4. Limitations', h1),
      Paragraph('(1) One public dataset of healthy volunteers recorded in one laboratory; no external replication yet. '
                '(2) Offline, cue-locked analysis; no online BCI evaluation. '
                '(3) About 45 trials per person, so individual accuracies are imprecise. '
                '(4) The feature&ndash;accuracy associations are correlational and moderate, and depend on the analysis window; mu ERD was not robust across windows. '
                '(5) The time-course analysis used only CSP+LDA, a percent-change baseline that is biased for non-stationary power, and one deterministic participant split; a cue-bin transient was not investigated. '
                '(6) The graph-network comparison used the architectures and hyperparameters I implemented; it does not show that graph methods cannot help. '
                '(7) Nine participants lost one to three ERD epochs to artefact handling. '
                '(8) The comparison of distance and correlation graphs was added after the main analysis and was not pre-registered.', base)]

S += [Paragraph('5. Conclusion', h1),
      Paragraph('In this dataset, a cross-subject EEGNet decoder performed well on average but unevenly across people; its confidence helped at the trial level but not at the person level; '
                'and stronger mu/beta desynchronisation was moderately associated with better decoding, with the early part of the trial carrying most of the usable information. '
                'The most useful next steps are replication on an independent dataset, a test of whether hard-to-decode status is stable across tasks within the same people, '
                'and an online evaluation with adaptive training for low-ERD users.', base)]

S += [Paragraph('Reproducibility', h1),
      Paragraph('Each project folder contains a README, the analysis script, committed results and a run record with software versions and input hashes. '
                'The stored-prediction analyses re-run in seconds and assert agreement with the committed predictions; raw-EEG analyses need about 15&ndash;25 minutes and 4 GB RAM. '
                'Unit tests and these re-runs execute on every push (GitHub Actions). See REPRODUCE.md.', base)]

S += [Paragraph('References', h1)]
refs = [
    'Blankertz B, Sannelli C, Halder S, et al. (2010). Neurophysiological predictor of SMR-based BCI performance. <i>NeuroImage</i> 51(4):1303&ndash;1309.',
    'Goldberger AL, Amaral LAN, Glass L, et al. (2000). PhysioBank, PhysioToolkit, and PhysioNet. <i>Circulation</i> 101(23):e215&ndash;e220.',
    'Holm S (1979). A simple sequentially rejective multiple test procedure. <i>Scandinavian Journal of Statistics</i> 6(2):65&ndash;70.',
    'Lawhern VJ, Solon AJ, Waytowich NR, et al. (2018). EEGNet: a compact convolutional neural network for EEG-based brain&ndash;computer interfaces. <i>Journal of Neural Engineering</i> 15(5):056013.',
    'Pfurtscheller G, Lopes da Silva FH (1999). Event-related EEG/MEG synchronization and desynchronization: basic principles. <i>Clinical Neurophysiology</i> 110(11):1842&ndash;1857.',
    'Ramoser H, M&uuml;ller-Gerking J, Pfurtscheller G (2000). Optimal spatial filtering of single trial EEG during imagined hand movement. <i>IEEE Transactions on Rehabilitation Engineering</i> 8(4):441&ndash;446.',
    'Schalk G, McFarland DJ, Hinterberger T, Birbaumer N, Wolpaw JR (2004). BCI2000: a general-purpose brain&ndash;computer interface system. <i>IEEE Transactions on Biomedical Engineering</i> 51(6):1034&ndash;1043.',
]
S += [Paragraph(r, small) for r in refs]


def footer(c, d):
    c.setFont('Helvetica', 8)
    c.setFillColor(colors.grey)
    c.drawCentredString(A4[0] / 2, 10 * mm, 'Krithika K  |  Technical report, 18 Dec 2026  |  Page %d' % d.page)


os.makedirs(os.path.dirname(OUT), exist_ok=True)
SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=16 * mm, bottomMargin=18 * mm,
                  title='Why Cross-Subject EEG Motor-Imagery Decoders Fail for Some People', author='Krithika K').build(S, onFirstPage=footer, onLaterPages=footer)
print('wrote', OUT)
