import { Workbook, SpreadsheetFile, FileBlob } from '@oai/artifact-tool';
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';

import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const outputDir = path.join(root, 'output');
const file = path.join(outputDir, 'Employee_Survey.xlsx');
const survey = JSON.parse(await fs.readFile(path.join(root, 'data', 'survey.json'), 'utf8'));
const book = Workbook.create({ defaultFont: 'Helvetica Neue' });
const [raw, view, reg, dict, guide] = [
  'Raw Data',
  'Analysis',
  'Regression',
  'Item Guide',
  'Methods',
].map((s) => book.worksheets.add(s));
const ink = '#153550',
  sea = '#00665F',
  pale = '#E6F4F1',
  grey = '#EFF4F7';
// English display labels in the same order as the source survey.
const qInfo = [
  ['Collaboration', 'Team coordination', 'How well employees work together', 'Other'],
  ['Collaboration', 'Colleague accountability', 'Commitment to quality', 'Other'],
  ['Collaboration', 'Department roles', "Clarity about other teams' work", 'Other'],
  ['Collaboration', 'Cross-team work', 'Working across departments', 'Other'],
  ['Collaboration', 'Shared goal', 'Alignment around a common goal', 'Other'],
  ['Pay', 'Pay satisfaction', 'Current income', 'Other'],
  ['Pay', 'Influence over pay', 'Knowing how to affect earnings', 'Other'],
  ['Pay', 'Pay discussion', 'Income discussion in the past six months', 'Other'],
  ['Pay', 'Pay fairness', 'Pay relative to skills and performance', 'Other'],
  ['Culture', 'Confidence in the future', 'Confidence while working here', 'Engagement'],
  ['Culture', 'Company support', 'Help with work problems', 'Health culture'],
  ['Culture', 'Workplace climate', 'Friendly, productive atmosphere', 'Health culture'],
  ['Culture', 'Tolerance for mistakes', 'Support for reasoned risk-taking', 'Health culture'],
  ['Culture', 'Access across levels', 'Ability to approach people at any level', 'Inclusion'],
  ['Engagement', 'Talking about work', 'Enjoyment of sharing work experiences', 'Engagement'],
  ['Engagement', 'Intent to stay', 'Plans to stay for six months', 'Engagement'],
  ['Engagement', 'Recommendation', 'Willingness to recommend the employer', 'Engagement'],
  ['Communication', 'Company information', 'Information about operations', 'Other'],
  ['Communication', 'Finding information', 'Knowing where to find team information', 'Other'],
  ['Leadership', 'Decision clarity', 'Understanding management decisions', 'Leadership'],
  ['Leadership', 'Decision alignment', 'Agreement with management decisions', 'Leadership'],
  ['Leadership', 'Supervisor support', 'Help from a direct manager', 'Leadership'],
  ['Performance', 'Review fairness', 'Fairness and objectivity of evaluations', 'Inclusion'],
  ['Performance', 'Performance discussion', 'Feedback in the past six months', 'Leadership'],
  ['Inclusion', 'Employee voice', 'Whether opinions count', 'Inclusion'],
  ['Development', 'Clear expectations', 'Understanding expected outcomes', 'Leadership'],
  ['Development', 'Peer support', 'Help from experienced colleagues', 'Health culture'],
  ['Development', 'Career path clarity', 'Knowing how to advance', 'Health culture'],
  ['Development', 'Career growth', 'Access to real career opportunities', 'Health culture'],
  ['Development', 'Promotion criteria', 'Clarity of promotion decisions', 'Inclusion'],
  ['Development', 'Learning opportunities', 'Access to skills and knowledge', 'Health culture'],
  ['Strategy', 'Strategy clarity', 'Understanding the strategy', 'Other'],
  ['Strategy', 'Strategic goals', 'Knowledge of strategic goals', 'Other'],
  ['Values', 'Values alignment', 'Fit with company values', 'Engagement'],
  ['Values', 'Company values', 'Awareness of company values', 'Other'],
  ['Well-being', 'Work-life balance', 'Work schedule and personal life', 'Health culture'],
  ['Well-being', 'Schedule comfort', 'Comfort with the current schedule', 'Health culture'],
  ['Well-being', 'Burnout risk', 'Risk of burnout from workload', 'Health culture'],
  ['Well-being', 'Leisure time', 'Time for hobbies', 'Health culture'],
];
const qCode = (n) => 'Q' + String(n).padStart(2, '0');
function col(n) {
  return n <= 26 ? String.fromCharCode(64 + n) : 'A' + String.fromCharCode(64 + n - 26);
}
const font = (color = ink, bold = false, size = 10) => ({ name: 'Helvetica Neue', size, color, bold });
const write = (s, a, v) => {
  s.getRange(a).values = [[v]];
};
const fx = (s, a, v) => {
  s.getRange(a).formulas = [['=' + v]];
};
function setWidths(s, sizes) {
  sizes.forEach((v, i) => {
    s.getCell(0, i).format.columnWidth = v;
  });
}
function header(s, addr, light = false) {
  const r = s.getRange(addr);
  r.format.fill = light ? '#DDEAF0' : ink;
  r.format.font = font(light ? ink : '#FFFFFF', true);
  r.format.verticalAlignment = 'center';
  r.format.horizontalAlignment = 'center';
  r.format.wrapText = true;
  r.format.rowHeight = 32;
  r.format.borders = { insideVertical: { style: 'thin', color: '#FFFFFF' } };
}
function setup(s, title, sizes, rows) {
  s.showGridLines = false;
  const last = col(sizes.length);
  const area = s.getRange('A1:' + last + rows);
  area.format.font = font();
  area.format.rowHeight = 22;
  area.format.verticalAlignment = 'center';
  setWidths(s, sizes);
  s.getRange('A1').format.rowHeight = 7;
  write(s, 'B2', title);
  s.getRange('B2').format.font = font(ink, true, 14);
  s.getRange('B2').format.rowHeight = 30;
  s.getRange('B2:' + last + '2').format.borders = { bottom: { style: 'thin', color: '#ABCACB' } };
  write(s, 'B3', s.name);
  s.getRange('B3').format.font = font(sea, true);
  s.getRange('A4').format.rowHeight = 7;
}
function band(s, i, last, label) {
  write(s, 'A' + i, 'x');
  s.getRange('A' + i).format.font = font('#B9C7CC');
  write(s, 'B' + i, label);
  const r = s.getRange('B' + i + ':' + last + i);
  r.format.fill = pale;
  r.format.font = font(sea, true);
  r.format.rowHeight = 24;
  r.format.borders = { preset: 'outside', style: 'thin', color: '#BCDCD7' };
  s.getRange('A' + (i + 1)).format.rowHeight = 6;
}
function line(i, t) {
  write(view, 'B' + i, t);
  view.getRange('B' + i).format.font = { ...font('#445F6C'), italic: true };
}
function makeTable(s, address, name) {
  const tab = s.tables.add(address, true, name);
  tab.style = 'TableStyleLight1';
  tab.showFilterButton = true;
}
// One row per submitted survey. CSV_Row is local to a survey wave.
const periods = survey.map((w) => w.name.slice(0, -4));
const rows = survey.flatMap((w, i) => w.rows.map((r, j) => [periods[i], j + 2, ...r]));
const last = rows.length + 1;
const numericCols = qInfo.map((_, i) => qCode(i + 1));
assert.equal(rows.length, 715);
assert.equal(qInfo.length, 39);
assert(
  survey.every(
    (w) => w.fields.length === 40 && JSON.stringify(w.fields) === JSON.stringify(survey[0].fields),
  ),
);
raw.getRange('A1:AP' + last).values = [['Wave', 'CSV_Row', 'Department', ...numericCols], ...rows];
setWidths(raw, [19, 15, 36, ...qInfo.map(() => 10)]);
raw.getRange('A1:AP' + last).format.font = font();
raw.getRange('A1:AP' + last).format.rowHeight = 17;
raw.getRange('A1:AP' + last).format.verticalAlignment = 'center';
raw.getRange('B2:B' + last).format.horizontalAlignment = 'right';
raw.getRange('D2:AP' + last).format.horizontalAlignment = 'right';
raw.getRange('D2:AP' + last).setNumberFormat('0');
makeTable(raw, 'A1:AP' + last, 'SurveyData');
header(raw, 'A1:AP1', true);
raw.getRange('A1:AP1').format.rowHeight = 25;
raw.freezePanes.freezeRows(1);
raw.freezePanes.freezeColumns(3);

const dictionary = qInfo.map(([area, short, meaning, tag], i) => [
  qCode(i + 1),
  short,
  meaning,
  survey[0].fields[i + 1],
  area,
  tag,
  i === 37 ? 'Higher risk' : 'Agreement',
]);
dict.getRange('A1:G40').values = [
  ['Code', 'Item', 'Interpretation', 'Survey statement', 'Theme', 'SAP theme proxy', 'High score'],
  ...dictionary,
];
setWidths(dict, [12, 29, 34, 53, 21, 22, 18]);
dict.getRange('A1:G40').format.font = font();
dict.getRange('A1:G40').format.verticalAlignment = 'center';
dict.getRange('A2:G40').format.rowHeight = 47;
dict.getRange('B2:G40').format.wrapText = true;
makeTable(dict, 'A1:G40', 'ItemGuide');
header(dict, 'A1:G1', true);
dict.getRange('A2:A40').format.font = font(sea, true);
dict.getRange('A39:G39').format.fill = '#FFF0CF';
dict.getRange('G39').format.font = font('#8A461C', true);
dict.freezePanes.freezeRows(1);
dict.freezePanes.freezeColumns(2);
// Excel formulas compare the two recommendation groups within Q22 >= 4.
setup(
  view,
  'Supervisor support and willingness to recommend the company',
  [2, 27, 16, 18, 18, 18, 18, 18],
  28,
);
band(view, 5, 'H', 'Survey results by wave');
view.getRange('B7:H7').values = [
  [
    'Survey wave',
    'Responses',
    'Support 4-5\nQ22 (n)',
    'Recommend 4-5\nQ17 (n)',
    'Support 4-5\nQ22 (%)',
    'Recommend 4-5\nQ17 (%)',
    'Both 4-5\n(n)',
  ],
];
header(view, 'B7:H7');
const range = (c) => "'Raw Data'!$" + c + '$2:$' + c + '$' + last;
const wave = range('A'),
  support = range('Y'),
  recommend = range('T');
const ratio = (x, y) => 'IF(' + y + '=0,"n.a.",' + x + '/' + y + ')';
periods.forEach((p, i) => {
  const n = i + 8;
  write(view, 'B' + n, p);
  fx(view, 'C' + n, 'COUNTIF(' + wave + ',$B' + n + ')');
  fx(view, 'D' + n, 'COUNTIFS(' + wave + ',$B' + n + ',' + support + ',">=4")');
  fx(view, 'E' + n, 'COUNTIFS(' + wave + ',$B' + n + ',' + recommend + ',">=4")');
  fx(view, 'F' + n, ratio('D' + n, 'C' + n));
  fx(view, 'G' + n, ratio('E' + n, 'C' + n));
  fx(view, 'H' + n, 'COUNTIFS(' + wave + ',$B' + n + ',' + support + ',">=4",' + recommend + ',">=4")');
  if (i % 2) view.getRange('B' + n + ':H' + n).format.fill = grey;
});
view.getRange('C8:H11').format.horizontalAlignment = 'right';
view.getRange('F8:G11').setNumberFormat('0.0%');
view.getRange('B8:B11').format.horizontalAlignment = 'left';
line(12, 'Ratings of 4 or 5 count as agreement. Respondent numbers and department mix vary by wave.');
band(
  view,
  14,
  'H',
  'Among employees who rated supervisor support 4 or 5, how do workplace experiences differ?',
);
write(view, 'B16', 'Select a wave');
write(view, 'C16', 'Q17 rated 4-5');
write(view, 'E16', 'Q17 rated 1-3');
write(view, 'G16', 'Q22 rated 4-5');
view.getRange('B16:H16').format.fill = grey;
view.getRange('B16:H16').format.font = font(ink, true);
view.getRange('B16:H16').format.horizontalAlignment = 'center';
write(view, 'B17', periods.at(-1));
view.getRange('B17').dataValidation = { rule: { type: 'list', values: periods } };
view.getRange('B17').format.fill = '#FFE5A3';
view.getRange('B17').format.font = font('#79430D', true);
view.getRange('B17').format.horizontalAlignment = 'center';
fx(view, 'C17', 'SUMIF($B$8:$B$11,$B17,H$8:H$11)');
fx(view, 'G17', 'SUMIF($B$8:$B$11,$B17,D$8:D$11)');
fx(view, 'E17', 'G17-C17');
for (const a of ['C17', 'E17', 'G17']) {
  view.getRange(a).setNumberFormat('#,##0');
  view.getRange(a).format.horizontalAlignment = 'right';
  view.getRange(a).format.font = font(sea, true);
}
view.getRange('B19:H19').values = [
  [
    'Survey item',
    'Code',
    'Q17 rated 4-5\nAgree (n)',
    'Q17 rated 1-3\nAgree (n)',
    'Q17 rated 4-5\nAgree (%)',
    'Q17 rated 1-3\nAgree (%)',
    'Difference\n(pct. points)',
  ],
];
header(view, 'B19:H19');
const selection = [29, 12, 25, 23, 36, 9];
selection.forEach((q, i) => {
  const n = i + 20;
  write(view, 'B' + n, qInfo[q - 1][1]);
  write(view, 'C' + n, qCode(q));
  const prefix = 'COUNTIFS(' + wave + ',$B$17,' + support + ',">=4",' + recommend + ',';
  fx(view, 'D' + n, prefix + '">=4",' + range(col(q + 3)) + ',">=4")');
  fx(view, 'E' + n, prefix + '">=1",' + recommend + ',"<4",' + range(col(q + 3)) + ',">=4")');
  fx(view, 'F' + n, ratio('D' + n, '$C$17'));
  fx(view, 'G' + n, ratio('E' + n, '$E$17'));
  fx(view, 'H' + n, 'IF(OR($C$17=0,$E$17=0),"n.a.",(F' + n + '-G' + n + ')*100)');
  if (i % 2) view.getRange('B' + n + ':H' + n).format.fill = grey;
});
view.getRange('C20:C25').format.horizontalAlignment = 'center';
view.getRange('D20:H25').format.horizontalAlignment = 'right';
view.getRange('F20:G25').setNumberFormat('0.0%');
view.getRange('H20:H25').setNumberFormat('+0.0;-0.0;0.0');
view.getRange('H20:H25').format.font = font(sea, true);
view.getRange('H20:H25').format.fill = pale;
line(
  27,
  'The gap is the agreement rate for respondents who rated Q17 at 4-5 minus the rate for those who rated it at 1-3. The latter group includes neutral responses.',
);
line(
  28,
  'Change B17 to compare another wave. The Regression sheet and the one-page report use May 2024 throughout. Filtering Raw Data only changes the visible rows.',
);

// Use cross-products across the May 2024 records to fit ordinary least squares.
setup(
  reg,
  'Which workplace ratings are associated with recommending the company?',
  [2, 28, 17, 14, 14, 15, 14, 14, 16, 16, 16],
  44,
);
band(reg, 5, 'K', 'May 2024 respondents across all eight departments');
const items = [0, 22, 29, 12, 25, 23, 36, 9, 17];
const codes = items.map((q) => (q ? qCode(q) : 'Constant'));
const ycol = range(col(17 + 3));
const put = (s, ref, txt) => {
  write(s, ref, txt);
  s.getRange(ref).format.font = font(sea, true);
  s.getRange(ref).format.horizontalAlignment = 'center';
};
for (const [loc, lab] of [
  ['B7', 'Survey wave'],
  ['D7', 'Responses'],
  ['F7', 'R squared'],
  ['H7', 'Residual df'],
  ['J7', 'Residual MS'],
])
  put(reg, loc, lab);
fx(reg, 'C7', 'Analysis!B11');
fx(reg, 'E7', 'C22');
fx(reg, 'G7', '1-K7*I7/(K30-K22^2/E7)');
fx(reg, 'I7', 'E7-ROWS(D11:D18)');
fx(reg, 'K7', '(K30-SUMPRODUCT(D11:D18,K22:K29))/I7');
for (const key of ['C7', 'E7', 'G7', 'I7', 'K7']) reg.getRange(key).format.fill = grey;
reg.getRange('G7').setNumberFormat('0.0%');
reg.getRange('K7').setNumberFormat('0.000');
reg.getRange('B8').values = [
  [
    'Q17 measures willingness to recommend the company on a 1-5 scale. Each coefficient gives the change in fitted Q17 per point, holding the other six ratings constant.',
  ],
];
reg.getRange('B8').format.font = { ...font('#445F6C'), italic: true };
reg.getRange('B10:G10').values = [
  ['Predictor', 'Item', 'Coefficient', 'Std. error', 'Pearson r', 'Item mean'],
];
header(reg, 'B10:G10');
// Last column holds X'y and, on the last row, y'y.
reg.getRange('B21:K21').values = [['Cross-products', ...codes]];
header(reg, 'B21:K21', true);
reg.getRange('B21:K21').format.rowHeight = 22;

band(reg, 19, 'K', 'Cross-products for the May 2024 model, including the outcome in the last column');
band(reg, 32, 'J', 'Inverse of the predictor cross-product matrix');
reg.getRange('B34:J34').values = [['Term', ...codes.slice(0, 8)]];
header(reg, 'B34:J34', true);
reg.getRange('B34:J34').format.rowHeight = 22;
const filter = '--(' + wave + '=$C$7)';
for (let i = 0; i < 9; i++) {
  const row = 22 + i;
  write(reg, 'B' + row, codes[i]);
  for (let j = 0; j < 9; j++) {
    const cell = col(3 + j) + row;
    if (j < i) {
      fx(reg, cell, col(3 + i) + (22 + j));
    } else if (j === 0) {
      fx(reg, cell, 'COUNTIF(' + wave + ',$C$7)');
    } else {
      const factors = [items[i], items[j]].filter((n) => n !== 0).map((n) => range(col(n + 3)));
      fx(reg, cell, 'SUMPRODUCT(' + filter + ',' + factors.join(',') + ')');
    }
  }
  if (i === 8) continue;
  write(reg, 'B' + (35 + i), codes[i]);
  for (let j = 0; j < 8; j++) {
    fx(reg, col(j + 3) + (35 + i), 'INDEX(MINVERSE($C$22:$J$29),' + (i + 1) + ',' + (j + 1) + ')');
  }
  const k = i + 11;
  const c = col(3 + i);
  write(reg, 'B' + k, i ? qInfo[items[i] - 1][1] : 'Intercept');
  write(reg, 'C' + k, codes[i]);
  fx(reg, 'D' + k, 'SUMPRODUCT(' + c + '35:' + c + '42,$K$22:$K$29)');
  fx(reg, 'E' + k, 'SQRT($K$7*' + c + (35 + i) + ')');
  if (i) {
    fx(
      reg,
      'F' + k,
      '($E$7*K' +
        row +
        '-' +
        c +
        '22*$K$22)/SQRT(($E$7*' +
        c +
        row +
        '-' +
        c +
        '22^2)*($E$7*$K$30-$K$22^2))',
    );
    fx(reg, 'G' + k, c + '22/$E$7');
  }
  if (i % 2 === 1) reg.getRange('B' + k + ':G' + k).format.fill = grey;
}
reg.getRange('B11:G18').format.rowHeight = 21;
reg.getRange('D11:G18').setNumberFormat('0.000');
reg.getRange('D11:G18').format.horizontalAlignment = 'right';
reg.getRange('C11:C18').format.horizontalAlignment = 'center';
reg.getRange('D11:D18').format.fill = pale;
reg.getRange('D11:D18').format.font = font(sea, true);
reg.getRange('C22:K30').setNumberFormat('#,##0');
reg.getRange('C35:J42').setNumberFormat('0.00000');
for (const a of ['C22:K30', 'C35:J42']) reg.getRange(a).format.horizontalAlignment = 'right';
for (const [n, label, line1, line2] of [
  [
    10,
    'Pearson correlation',
    'Pearson r describes each item’s association with',
    'Q17 before adjusting for the other six ratings.',
  ],
  [
    13,
    'Model assumptions',
    'Linear regression treats ratings as equally spaced.',
    'Standard errors assume constant residual variance.',
  ],
  [
    16,
    'Interpretation',
    'Respondents rated all items at the same time.',
    'These associations cannot establish causation.',
  ],
]) {
  put(reg, 'I' + n, label);
  write(reg, 'I' + (n + 1), line1);
  write(reg, 'I' + (n + 2), line2);
}
reg.freezePanes.freezeRows(8);
// Methods and attribution.
setup(guide, 'Employee advocacy at an online education company', [2, 27, 87, 30], 29);
function note(n, label, body, height = 36) {
  write(guide, 'B' + n, label);
  write(guide, 'C' + n, body);
  guide.getRange('B' + n).format.font = font(sea, true);
  guide.getRange('C' + n).format.wrapText = true;
  guide.getRange('B' + n + ':C' + n).format.rowHeight = height;
  if (n % 2 === 0) guide.getRange('B' + n + ':D' + n).format.fill = '#F3F7FA';
}
band(guide, 5, 'D', 'Survey design and data preparation');
note(
  7,
  'Business question',
  'Among employees who feel supported by their manager, how do views of career growth and workplace climate differ by willingness to recommend the company?',
);
note(
  8,
  'Unit of analysis',
  'One row represents one response in one wave. Four surveys from October 2022 to May 2024 contain 715 responses. The files provide no employee ID to track people across waves.',
  42,
);
note(
  9,
  'Coverage',
  'All 39 ratings are present in each row. Workforce participation rates are unknown. Respondents came from six departments in the first wave and eight in the last.',
  38,
);
note(
  10,
  'Raw Data',
  'Wave is the original CSV filename without its extension. CSV_Row counts the header as row 1. Department retains the original label. Q01 to Q39 follow the question order in all four files.',
  42,
);
note(
  11,
  'Scoring',
  'The scale runs from 1 (strongly disagree) to 5 (strongly agree). A high Q38 indicates greater burnout risk. Raw ratings are unchanged. No composite engagement score is used.',
  39,
);
band(guide, 13, 'D', 'From individual responses to the report');
note(
  15,
  'Analysis',
  'Q22 measures supervisor support. Q17 asks whether the respondent would recommend the company to a close friend. The top table uses all responses in each wave. Ratings of 4 or 5 count as agreement.',
  45,
);
note(
  16,
  'Group comparison',
  'Select a wave in Analysis B17. Within Q22 ratings of 4 or 5, compare those rating Q17 at 4 or 5 with those rating it at 1 to 3. The gap is the first group’s agreement rate minus the second’s, in percentage points.',
  46,
);
note(
  17,
  'Regression',
  'The May 2024 model uses all 206 respondents and original 1-5 scores. It estimates Q17 from Q22 plus the six items in the group comparison. Pearson correlations describe each pair. The regression estimates associations holding other predictors fixed.',
  52,
);
note(
  18,
  'Reading the report',
  'The report uses the May 2024 comparison in Analysis and the seven-predictor model in Regression. Its percentages use the full group denominators. Neutral respondents are included in the 1-3 group.',
  43,
);
band(guide, 20, 'D', 'How the items relate to SAP’s employee survey');
note(
  22,
  'Item Guide',
  'The SAP theme column links individual questions to the public #Unfiltered themes of engagement, leadership, inclusion and business health culture. These links reflect the analyst’s interpretation. Other indicates a separate topic.',
  49,
);
note(
  23,
  'Scope',
  'Q17 measures a single aspect of employee advocacy. SAP combines five questions in its Employee Engagement Index. The scales and populations differ, so the scores cannot be compared directly.',
  41,
);
band(guide, 25, 'D', 'Sources and attribution');
note(
  27,
  'Employee survey',
  'Vitalii Kaplan, Employee Engagement Survey, Kaggle, version 3. Four files combined, with source row numbers, question codes, topic labels and analysis added.',
  40,
);
note(
  28,
  'License',
  'CC BY-NC 4.0. Credit the creator, identify changes and use the survey data for noncommercial purposes.',
  36,
);
note(
  29,
  'Reference framework',
  'SAP Integrated Report 2025, pages 48 and 160. Employee Engagement Index and #Unfiltered survey methodology.',
  36,
);
for (const [n, url, label] of [
  [27, 'https://www.kaggle.com/datasets/vitaliikaplan/employee-engagement-survey', 'Kaggle dataset'],
  [28, 'https://creativecommons.org/licenses/by-nc/4.0/', 'CC BY-NC 4.0'],
  [
    29,
    'https://www.sap.com/docs/download/investors/2025/sap-2025-integrated-report.pdf#page=160',
    'SAP Integrated Report',
  ],
]) {
  fx(guide, 'D' + n, 'HYPERLINK("' + url + '","' + label + '")');
  guide.getRange('D' + n).format.font = { ...font('#1059AA'), underline: 'single' };
}
book.recalculate();
await fs.mkdir(outputDir, { recursive: true });

const xlsx = await SpreadsheetFile.exportXlsx(book);
await xlsx.save(file);
// Confirm that the exported selector returns the same rates as the raw responses.
const check = await SpreadsheetFile.importXlsx(await FileBlob.load(file));
const checked = check.worksheets.getItem(view.name);
for (let i = 3; i >= 0; i--) {
  checked.getRange('B17').values = [[periods[i]]];
  check.recalculate();
  const cohort = survey[i].rows.filter((a) => a[22] >= 4);
  const yes = cohort.filter((a) => a[17] >= 4);
  const rest = cohort.filter((a) => a[17] < 4);

  assert.equal(checked.getRange('C17').values[0][0], yes.length);
  assert.equal(checked.getRange('E17').values[0][0], rest.length);
  selection.forEach((q, j) => {
    const actual = checked.getRange('H' + (20 + j)).values[0][0];
    const expected =
      (yes.filter((row) => row[q] >= 4).length / yes.length -
        rest.filter((row) => row[q] >= 4).length / rest.length) *
      100;
    assert(Math.abs(actual - expected) < 1e-6);
  });
}
checked.getRange('B17').values = [['']];
check.recalculate();
assert.equal(checked.getRange('H20').values[0][0], 'n.a.');
checked.getRange('B17').values = [[periods[3]]];
check.recalculate();
assert.equal(checked.getRange('G17').values[0][0], 189);

console.log('Verified the workbook for all four waves. See output/Employee_Survey.xlsx.');
