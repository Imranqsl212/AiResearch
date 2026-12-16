// Run through talk.py. The working directory is a fresh local review folder.
import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const { SKILL_DIR, RUNTIME_PYTHON } = process.env;
const tools = name => path.join(SKILL_DIR, "container_tools", name);
const helper = file => import(pathToFileURL(tools(file)).href);
const { importRuntimeModule, requireRuntimeModule } = await helper("runtime_helpers.mjs");
const JSZip = await requireRuntimeModule("jszip");
const { Presentation, PresentationFile, FileBlob } = await importRuntimeModule("@oai/artifact-tool");
const { applyPresentationChartFont, finalizePresentation, makeSpeakerNotesParagraphs,
        resolvePresentationFont } = await helper("artifact_tool_utils.mjs");
const { defineLayoutSlot, fillLayoutSlot } = await helper("native_layout_slots.mjs");
const { addPanelHeading, splitEvidencePanels } = await helper("evidence_panels.mjs");

const data = JSON.parse(await fs.readFile("inputs.json", "utf8"));
const family = resolvePresentationFont();
const fontPolicy = { basis: "design", families: [family] };
const ink = "#132E3C", green = "#026B68", mint = "#8FEDDA", gray = "#405963";
const light = "#E7F3F0", pale = "#F1F5F6", white = "#FFFFFF", other = "#597683";
const presentation = Presentation.create({slideSize: {width: 1280, height: 720}});
const bounds = (left, top, width, height) => ({left, top, width, height});
const style = (pt, color = ink, bold = false, extra = {}) => ({
  typeface: family, fontSize: pt + "pt", color, bold, alignment: "left", insets: 0,
  verticalAlignment: "top", autoFit: "none", wrap: "square", ...extra,
});

function createLayout(name, roles) {
  const master = presentation.masters.add(name + " master");
  const layout = presentation.layouts.add(name);
  layout.setParentLayoutId(master.id);
  const slots = roles.map(([name, type, position, style], index) =>
    defineLayoutSlot(layout, {name, type, index, position, style}));
  return {layout, slots};
}

// The earlier ASTRA research talk uses a typography-only cover with a navy
// background, a mint subtitle and an unnumbered body layout.
const cover = createLayout("Research title", [
  ["Title", "title", bounds(76, 150, 1140, 220), style(62, white, true)],
  ["Subtitle", "subtitle", bounds(78, 397, 1120, 80), style(28, mint)],
  ["Authors", "body", bounds(80, 610, 1110, 60), style(18, white)],
]);
const content = createLayout("Study result", [
  ["Title", "title", bounds(60, 44, 1160, 62), style(32, ink, true)],
  ["Subtitle", "subtitle", bounds(60, 113, 1160, 82), style(19, gray)],
  ["Footnote", "body", bounds(60, 665, 1160, 38), style(11, gray, false, {italic: true})],
]);

function page(d, isCover) {
  const {layout, slots} = isCover ? cover : content;
  for (const title of [d.title, d.subtitle, ...(d.points ?? []).map(p => p[0])]) {
    if (title.trimEnd().endsWith(".")) throw new Error("Heading ends in a period: " + title);
  }
  const slide = presentation.slides.add({layoutId: layout.id});
  slide.background.fill = isCover ? ink : white;
  const heading = isCover ? d.title.replace(" Put the", "\nPut the") : d.title;
  [heading, d.subtitle, d.authors ?? d.footer].forEach((text, i) =>
    fillLayoutSlot(slide, slots[i], text));
  slide.speakerNotes.text = makeSpeakerNotesParagraphs({cues: d.cues, sources: d.sources});
  return slide;
}

function prose(slide, name, position, text, textStyle) {
  const item = slide.shapes.add({name, geometry: "textbox", position, fill: "none",
                                  line: {fill: "none", width: 0}});
  item.text = text;
  item.text.style = textStyle;
  return item;
}

function figure(slide, position, value, caption, size) {
  // A number and its interpretation stay together in one editable object.
  const item = prose(slide, "Result", position, value + "\n" + caption, style(20));
  const formatted = item.text.get(value);
  formatted.fontSize = size * 96 / 72;
  formatted.color = green;
  formatted.bold = true;
}

function table(slide, values, top, widths, heights, cellStyle, merges = []) {
  const sum = list => list.reduce((a, b) => a + b, 0);
  const table = slide.tables.add({
    rows: values.length, columns: values[0].length, values, left: 60, top,
    width: sum(widths), height: sum(heights), columnWidths: widths,
  });
  table.styleOptions = {headerRow: false, bandedRows: false, firstColumn: false};
  table.borders.assign({style: "solid", width: 2, fill: white});
  for (const [r, row] of values.entries()) {
    table.rows[r].height = heights[r];
    for (const [c, value] of row.entries()) {
      const cell = table.getCell(r, c);
      const {fill, font, pad = 12} = cellStyle(r, c, value);
      cell.fill = fill;
      cell.anchor = "center";
      cell.margins = {left: pad, right: pad, top: 0, bottom: 0};
      cell.text.style = {...font, verticalAlignment: "middle"};
    }
  }
  for (const [startRow, startColumn, endRow, endColumn] of merges)
    table.merge({startRow, startColumn, endRow, endColumn});
}

function sorting(slide, d) {
  const widths = [161, ...Array(10).fill(50), 125, 206, 168];
  table(slide, d.table, 225, widths, [55, 55, 77, 77], (r, c, value) => {
    const letter = c > 0 && c <= 10;
    const selected = c === 7 || c === 9;
    const match = r > 1 && letter && d.table[1][c] === value;
    const alignment = c === 0 ? "left" : c === 11 || c === 12 ? "right" : "center";
    if (r === 0) return {fill: selected ? green : ink,
      font: style(17, white, true, {alignment}), pad: letter ? 1 : 9};
    if (r === 1) return {fill: white, font: style(17, gray, true, {alignment}), pad: letter ? 1 : 9};
    if (letter) return {fill: match ? (selected ? green : ink) : pale,
      font: style(19, match ? white : ink, true, {alignment}), pad: 1};
    return {fill: r === 2 ? pale : light, pad: 9,
      font: style(c === 12 ? 21 : 17, c >= 12 ? green : ink, c !== 11, {alignment})};
  }, [[0,11,1,11], [0,12,1,12], [0,13,1,13]]);
  prose(slide, "How to read the logs", bounds(60, 548, 1160, 90), d.explanation, style(20));
}

function historical(slide, d) {
  table(slide, d.table, 208, [178, 139, 145, 139, 145, 163, 251],
        [45, 46, 54, 54, 54, 54], (r, c) => {
    const top = r < 2;
    const alignment = c === 0 ? "left" : r === 0 && [1, 3].includes(c) ? "center" : "right";
    return {
      fill: top ? ink : c === 5 ? light : r % 2 === 0 ? pale : white,
      font: style(top ? 17 : 18, top ? white : c === 5 ? green : ink,
                  top || c === 0 || c === 5, {alignment}), pad: 13,
    };
  }, [[0,0,1,0], [0,1,0,2], [0,3,0,4], [0,5,1,5], [0,6,1,6]]);
  prose(slide, "Interpretation of the difference", bounds(60, 547, 1160, 94),
        d.explanation, style(19));
}

function triples(slide, d) {
  table(slide, d.table, 247, [200, 149, 385], [64, 83, 83, 83], (r, c) => ({
    fill: r === 0 ? ink : r === 3 ? light : r % 2 ? pale : white,
    font: style(r === 0 ? 17 : 18, r === 0 ? white : r === 3 ? green : ink,
                r === 0 || c === 0, {alignment: c === 2 ? "left" : "right"}),
    pad: 14,
  }));
  figure(slide, bounds(852, 263, 368, 307), d.highlight, d.explanation, 47);
}

function nearTies(slide, d) {
  const {categories, values, series} = d.chart;
  const axisFont = {typeface: family, fontSize: "17pt", fill: ink};
  const chart = slide.charts.add("bar", {
    position: bounds(60, 198, 1160, 320), categories, hasLegend: false,
    series: [{name: series, categories, values, fill: green,
              valuesFormatCode: "0", points: [0, 4].map(idx => ({idx, fill: other}))}],
    titlePlacement: "none",
    barOptions: {direction: "column", grouping: "clustered", gapWidth: 67},
    xAxis: {textStyle: axisFont, majorGridlines: null, line: {fill: gray, width: 1}},
    yAxis: {min: 0, max: 960, majorUnit: 240, numberFormatCode: "0",
            textStyle: axisFont, line: {fill: "none", width: 0},
            majorGridlines: {style: "solid", fill: "#D5DFE1", width: 1}},
    dataLabels: {showValue: true, position: "outEnd",
      showCategoryName: false, showLegendKey: false, showSeriesName: false,
      showPercent: false, showBubbleSize: false, numberFormatCode: "0",
      numberFormatSourceLinked: false,
      textStyle: {typeface: family, fontSize: "20pt", fill: ink, bold: true}},
    chartFill: white, chartLine: {width: 0, fill: "none"},
  });
  applyPresentationChartFont(chart, {fontFamily: family});
  prose(slide, "Expected outcomes", bounds(60, 548, 1160, 100), d.explanation, style(19));
}

function handoff(slide, d) {
  table(slide, d.table, 218, [160, 263, 212, 233, 292], [93, 85, 85], (r, c) => ({
    fill: r === 0 ? ink : c === 4 ? light : r % 2 ? pale : white,
    font: style(r === 0 ? 17 : 22, r === 0 ? white : c === 4 ? green : ink,
                r === 0 || c === 4, {alignment: c === 0 ? "left" : "center"}),
    pad: 14,
  }));
  prose(slide, "Meaning of a repeated reply", bounds(60, 527, 1160, 115), d.explanation,
        style(20, ink, true));
}

function engineering(slide, d) {
  const {primary, supporting} = splitEvidencePanels(bounds(60, 224, 1160, 307), {gap: 76});
  for (const [i, frame] of [primary, ...supporting].entries()) {
    const [title, number, caption] = d.points[i];
    const {heading} = addPanelHeading(slide, {
      ...frame, height: 40, title, treatment: "plain", textStyle: style(17, ink, true),
    });
    heading.name = "Panel heading";
    figure(slide, bounds(frame.left, frame.top + 44, frame.width, 265), number, caption, 48);
  }
  prose(slide, "Question for the caller", bounds(60, 563, 1160, 80), d.explanation,
        style(24, ink, true));
}

const renderers = [null, sorting, historical, triples, nearTies, handoff, engineering];
if (data.length !== renderers.length) throw new Error("Each slide needs a layout");
data.forEach((d, i) => {
  const slide = page(d, i === 0);
  renderers[i]?.(slide, d);
});

// Validate the staged package. The chart worksheet is generated from literal
// values and locally embedded. It never needs a workbook on another machine.
const workspaceDir = process.cwd();
const candidatePath = path.join(workspaceDir, "candidate.pptx");
const finalPath = path.join(workspaceDir, "output", "astra-next.pptx");
await fs.mkdir(path.dirname(finalPath));
await (await PresentationFile.exportPptx(presentation)).save("export.pptx");
const archive = await JSZip.loadAsync(await fs.readFile("export.pptx"));
// The exporter defaults to a generic title, a software byline and zero pages.
// Correct the document properties before validating the complete package.
for (const [part, fields] of [
  ["docProps/core.xml", {"dc:title": data[0].title, "dc:creator": data[0].authors}],
  ["docProps/app.xml", {"ap:Slides": data.length, "ap:Notes": data.length}],
]) {
  let xml = await archive.file(part).async("string");
  for (const [field, value] of Object.entries(fields)) {
    const text = String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
    const tag = new RegExp("(<" + field + ">)[^<]*(</" + field + ">)");
    if (!tag.test(xml)) throw new Error("Missing property " + field);
    xml = xml.replace(tag, (_, open, close) => open + text + close);
  }
  archive.file(part, xml, {createFolders: false});
}
const [chartPart] = archive.file(/\/charts\/chart\d+\.xml$/);
await fs.writeFile(candidatePath, await archive.generateAsync({type: "nodebuffer", compression: "DEFLATE"}));
const owners = kind => data.flatMap((d, i) => d[kind] ? [i + 1] : []);
const tableOwners = owners("table");
await finalizePresentation({
  workspaceDir, candidatePath, finalPath, fontPolicy, pythonExecutable: RUNTIME_PYTHON,
  explicitTotalSlideCount: data.length, requiredNativeTableOwnerSlides: tableOwners,
  requiredNativeChartOwnerSlides: owners("chart"),
  materializeLiteralChartWorkbooks: true, chartSources: {[chartPart.name]: data.find(d => d.chart).chart.source},
  integrityValidatorPath: tools("inspect_presentation_package_integrity.py"),
  layoutValidatorPath: tools("inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-bullet-geometry",
               ...tableOwners.flatMap(n => ["--require-native-table-slide", String(n)])],
  verifyArtifactToolImport: true, receiptPath: path.join(workspaceDir, "validation.json"),
});

const saved = await PresentationFile.importPptx(await FileBlob.load(finalPath));
for (const [i, slide] of saved.slides.items.entries()) {
  const preview = await saved.export({slide, format: "png", scale: 1});
  await fs.writeFile("slide-" + (i + 1) + ".png", new Uint8Array(await preview.arrayBuffer()));
  const layout = await slide.export({format: "layout"});
  await fs.writeFile("slide-" + (i + 1) + ".json", await layout.text());
}
