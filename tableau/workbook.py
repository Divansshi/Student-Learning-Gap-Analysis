"""Shared parts of the two dashboards. A .twbx is a zip of data extracts, images and XML for the sheets."""

import tempfile
import uuid
import zipfile
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape, quoteattr

import pandas as pd
from tableauhyperapi import (
    Connection, CreateMode, HyperProcess, Inserter, SqlType, TableDefinition, TableName, Telemetry,
)

from background import CARD, NAVY, PAGES, draw_background

PINK, PURPLE, LILAC, QUIET, SOFT = "#E0318C", "#7C3AED", "#D9C6F5", "#6B6490", "#C9C2EE"
COLOURS = {
    "Possible misconception": PINK, "Knowledge gap": PURPLE, "Rushed": "#3B82C4",
    "Shaky": "#F59E0B", "Secure": "#0E9FA8",
    "Mixed": "#9A93B5", "Not enough to say": "#9A93B5", "No confidence score": LILAC,
    "Right": NAVY, "Wrong": LILAC, "Given": NAVY, "Missing": LILAC, "Sure": PINK, "Unsure": PURPLE,
    "Lowest marks first": PURPLE, "Logistic regression": LILAC, "Points rule": LILAC, "Picking at random": LILAC,
}

PROJECT_NAME = "Student Learning Gap Analysis"

SOURCES = {}  # each dashboard adds its own: name -> (csv path, {columns that aren't text: type}, coloured columns)
REMOTE_TYPE = {"string": 129, "real": 5, "integer": 20, "date": 133}
HYPER_TYPE = {"string": SqlType.text(), "real": SqlType.double(), "integer": SqlType.big_int(), "date": SqlType.date()}

# Tableau saves newer features under these prefixes
MODEL = "_.fcp.ObjectModelEncapsulateLegacy.true..."
MODEL_OFF = "_.fcp.ObjectModelEncapsulateLegacy.false..."
VIEWER_OFF = "_.fcp.SchemaViewerObjectModel.false..."
ZONE = "_.fcp.SetMembershipControl.true..."
SINGLE = "show-all='false'"  # no "(All)" where adding the choices together makes no sense
ZONE_OFF = "_.fcp.SetMembershipControl.false..."

RING_SIZE, HOLE_SIZE = 1.85, 1.3
WHOLE, PERCENT = "n#,##0;-#,##0", 'n#,##0"%";-#,##0"%"'
SUMMARIES = {"sum": "Sum", "avg": "Avg", "min": "Min"}


def new_id(name):
    return "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, name)).upper() + "}"


def kind(source, column):
    return SOURCES[source][1].get(column, "string")


def short(source, column):
    """What a column is called once it's on a sheet. Write "sum:Answers" for a total."""
    summary, _, name = column.rpartition(":")
    if summary:
        return f"[{summary}:{name}:qk]"
    ending = {"string": "nk", "integer": "ok", "date": "ok"}[kind(source, name)]
    return f"[none:{name}:{ending}]"


def field(source, column):
    return f"[{source}].{short(source, column)}"


def column_xml(source, name):
    datatype = kind(source, name)
    role = {
        "string": "role='dimension' type='nominal'", "integer": "role='dimension' type='ordinal'",
        "date": "role='dimension' type='ordinal'", "real": "role='measure' type='quantitative'",
    }[datatype]
    return f"<column datatype='{datatype}' name={quoteattr(f'[{name}]')} {role} />"


def instance_xml(source, column):
    summary, _, name = column.rpartition(":")
    ending = short(source, column)[-3:-1]
    scale = {"nk": "nominal", "ok": "ordinal", "qk": "quantitative"}[ending]
    return (
        f"<column-instance column='[{name}]' derivation='{SUMMARIES.get(summary, 'None')}' "
        f"name='{short(source, column)}' pivot='key' type='{scale}' />"
    )


def source_xml(source):
    path, _, coloured = SOURCES[source]
    columns = list(pd.read_csv(path, nrows=0))
    name = path.stem
    object_id = f"{name}_{uuid.uuid5(uuid.NAMESPACE_URL, path.name).hex.upper()}"
    table = f"connection='hyper.{source}' name='Extract' table='[Extract].[Extract]' type='table'"
    records = "".join(
        f"<metadata-record class='column'><remote-name>{escape(c)}</remote-name>"
        f"<remote-type>{REMOTE_TYPE[kind(source, c)]}</remote-type><local-name>[{escape(c)}]</local-name>"
        f"<parent-name>[Extract]</parent-name><remote-alias>{escape(c)}</remote-alias><ordinal>{i}</ordinal>"
        f"<local-type>{kind(source, c)}</local-type>"
        f"<aggregation>{'Sum' if kind(source, c) == 'real' else 'Count'}</aggregation><contains-null>true</contains-null>"
        f"<{MODEL}object-id>[{object_id}]</{MODEL}object-id></metadata-record>"
        for i, c in enumerate(columns)
    )
    data = pd.read_csv(path)
    palettes = ""
    for c in coloured:
        maps = "".join(
            f"<map to='{COLOURS[value]}'><bucket>&quot;{value}&quot;</bucket></map>" for value in sorted(data[c].unique())
        )
        palettes += f"<encoding attr='color' field='[none:{c}:nk]' type='palette'>{maps}</encoding>"
    return (
        f"<datasource caption='{name.replace('_', ' ')}' inline='true' name='{source}' version='18.1'>"
        f"<connection class='federated'><named-connections><named-connection caption='{name}' name='hyper.{source}'>"
        f"<connection authentication='auth-none' class='hyper' dbname='Data/{name}.hyper' default-settings='yes' "
        f"schema='Extract' sslmode='' tablename='Extract' username='tableau_internal_user' />"
        f"</named-connection></named-connections><{MODEL_OFF}relation {table} /><{MODEL}relation {table} />"
        f"<metadata-records>{records}</metadata-records></connection><aliases enabled='yes' />"
        f"{''.join(column_xml(source, c) for c in columns)}{''.join(instance_xml(source, c) for c in coloured)}"
        f"<layout {VIEWER_OFF}dim-percentage='0.5' {VIEWER_OFF}measure-percentage='0.4' dim-ordering='alphabetic' "
        f"measure-ordering='alphabetic' show-structure='true' />"
        f"<style><style-rule element='mark'>{palettes}</style-rule></style>"
        f"<{MODEL}object-graph><objects><object caption='{name}' id='{object_id}'><properties context=''><relation {table} />"
        f"</properties></object></objects></{MODEL}object-graph></datasource>"
    )


def runs(*parts):
    # parts are (words, size, colour, bold)
    return "<formatted-text>" + "".join(
        f"<run {'bold=' + repr('true') if bold else ''} fontcolor='{colour}' fontsize='{size}'>{escape(words)}</run>"
        for words, size, colour, bold in parts
    ) + "</formatted-text>"


def filter_xml(source, column, values, shared=False):
    """values=None shows everything but still lets the reader change it."""
    level = short(source, column)
    group = " filter-group='2'" if shared else ""
    if values is None:
        inside = f"<groupfilter function='level-members' level='{level}' />"
    else:
        mark = "" if kind(source, column) == "integer" else "&quot;"
        ticked = "user:ui-domain='database' user:ui-enumeration='inclusive' user:ui-marker='enumerate'"
        start = "<groupfilter function='member' "
        members = [f"{start}level='{level}' member='{mark}{v}{mark}' />" for v in values]
        if len(members) == 1:
            inside = members[0].replace(start, start + ticked + " ")
        else:
            inside = f"<groupfilter function='union' {ticked}>{''.join(members)}</groupfilter>"
    return f"<filter class='categorical' column='{field(source, column)}'{group}>{inside}</filter>"


def pane_xml(source, mark, hovers, colour=None, label=None, size=None, wedge=None, axis=None, number=1, label_size=9,
             label_colour=NAVY, fill=None):
    encodings = "".join([
        f"<color column='{field(source, colour)}' />" if colour else "",
        f"<text column='{field(source, label)}' />" if label else "",
        f"<wedge-size column='{field(source, wedge)}' />" if wedge else "",
    ])
    position = f" id='{number}'" + (f" y-axis-name='{field(source, axis)}'" if axis else "")
    text = "<format attr='mark-labels-show' value='true' /><format attr='mark-labels-cull' value='true' />" if label else ""
    size_xml = f"<format attr='size' value='{size}' />" if size else ""
    fill_xml = f"<format attr='mark-color' value='{fill}' />" if fill else ""
    hover = "".join(
        f"<run fontcolor='{QUIET}'>{words}: </run><run bold='true' fontcolor='{NAVY}'>&lt;{field(source, c)}&gt;</run><run>&#198;&#10;</run>"
        for words, c in hovers.items()
    )
    tooltip = f"<customized-tooltip show-buttons='false'><formatted-text>{hover}</formatted-text></customized-tooltip>"
    middle = "<format attr='vertical-align' value='center' />" if mark == "Circle" else ""
    label_style = (
        f"<style-rule element='cell'><format attr='text-align' value='center' />"
        f"{middle}</style-rule>"
        f"<style-rule element='datalabel'><format attr='font-size' value='{label_size}' />"
        f"<format attr='font-weight' value='bold' /><format attr='color-mode' value='user' />"
        f"<format attr='color' value='{label_colour}' /></style-rule>"
    ) if label else ""
    return (
        f"<pane{position} selection-relaxation-option='selection-relaxation-allow'><view><breakdown value='auto' /></view>"
        f"<mark class='{mark}' /><encodings>{encodings}</encodings>{tooltip}"
        f"<style>{label_style}<style-rule element='mark'>{text}{size_xml}{fill_xml}</style-rule></style></pane>"
    )


def sheet_xml(name, source, rows, cols, panes, uses, filters="", filtered=(), sort="", style="", axes=(), formats=None):
    """uses lists every column on the sheet, so Tableau knows what to load."""
    used = list(dict.fromkeys([*uses, *filtered]))
    base = sorted({c.rpartition(":")[2] for c in used})
    needed = "".join(column_xml(source, c) for c in base) + "".join(instance_xml(source, c) for c in used)
    slices = "".join(f"<column>{field(source, c)}</column>" for c in filtered)
    hidden = "".join(
        f"<format attr='display' class='0' field='{field(source, c)}' scope='{scope}' value='false' />" for c, scope in axes
    )
    # number formats have to be set for the marks and for the axis labels
    formatted = "".join(
        f"<style-rule element='{e}'>" + "".join(
            f"<format attr='text-format' field='{field(source, c)}' value={quoteattr(f)} />" for c, f in formats.items()
        ) + "</style-rule>" for e in ("cell", "label")
    ) if formats else ""
    return (
        f"<worksheet name='{name}'><layout-options><title><formatted-text><run> </run></formatted-text></title></layout-options>"
        f"<table><view><datasources><datasource name='{source}' /></datasources>"
        f"<datasource-dependencies datasource='{source}'>{needed}</datasource-dependencies>"
        f"{filters}{sort}{f'<slices>{slices}</slices>' if slices else ''}<aggregation value='true' /></view>"
        f"<style><style-rule element='axis'><format attr='stroke-size' value='0' />{hidden}{style if style.startswith('<encoding') else ''}</style-rule>"
        f"<style-rule element='table'><format attr='background-color' value='{CARD}' /></style-rule>"
        f"<style-rule element='worksheet'><format attr='color' value='{NAVY}' />"
        f"<format attr='display-field-labels' scope='cols' value='false' /></style-rule>{formatted}"
        f"{style if not style.startswith('<encoding') else ''}"
        + "".join(
            f"<style-rule element='{e}'>" + "".join(
                f"<format attr='line-visibility' scope='{s}' value='off' />" for s in ("rows", "cols")
            ) + "</style-rule>" for e in ("gridline", "zeroline")
        )
        + "".join(
            f"<style-rule element='{e}'>" + "".join(
                f"<format attr='stroke-size' scope='{s}' value='0' />"
                f"<format attr='line-visibility' scope='{s}' value='off' />" for s in ("rows", "cols")
            ) + "</style-rule>" for e in ("table-div", "header-div")
        )
        + f"</style><panes>{''.join(panes)}</panes><rows>{rows}</rows><cols>{cols}</cols></table>"
        f"<simple-id uuid='{new_id(name)}' /></worksheet>"
    )


def ring_sheet(name, colour, centre, only=None):
    """A ring is a pie with a card-coloured circle on top."""
    s = "answers"
    left, right = "avg:Ring", "min:Ring"
    fold = (
        f"<encoding attr='space' class='0' field='{field(s, right)}' field-type='quantitative' fold='true' "
        f"scope='rows' synchronized='true' type='space' />"
    )
    hovers = {name: centre}
    panes = [
        pane_xml(s, "Automatic", hovers),
        pane_xml(s, "Pie", hovers, colour=colour, wedge="sum:Answers", axis=left, number=2, size=RING_SIZE),
        pane_xml(s, "Circle", hovers, label=centre, axis=right, number=3, size=HOLE_SIZE, label_size=16, fill=CARD),
    ]
    only = only or {}  # e.g. {"Answer type": ["Knowledge gap"]}
    filters = "".join(filter_xml(s, column, values) for column, values in only.items())
    filters += filter_xml(s, "Likely reason", None, shared=True)
    return sheet_xml(
        name, s, f"({field(s, left)} + {field(s, right)})", "", panes,
        [colour, centre, "sum:Answers", left, right], filters,
        ["Likely reason", *only], style=fold,
        axes=[(left, "rows"), (right, "rows")], formats={centre: PERCENT},
    )


def simulation_sheets():
    percent = "sum:Percent of mistakes"
    scale = (
        f"<style-rule element='mark'><encoding attr='color' field='{field('sim', percent)}' type='custom-interpolated'>"
        f"<color-palette custom='true' name='' type='ordered-sequential'><color>#F6E3FA</color><color>#B58AF5</color>"
        f"</color-palette></encoding></style-rule>"
    )
    return [
        sheet_xml(
            "Right labels by noise", "sim", field("sim", percent), field("sim", "Noise"),
            [pane_xml("sim", "Line", {"True reason": "True reason", "Given the right label (%)": percent},
                      colour="True reason", label=percent, label_size=10)],
            ["Noise", "True reason", percent], filter_xml("sim", "Outcome", ["Right label"]), ["Outcome"],
            style=(
                f"<encoding attr='space' class='0' field='{field('sim', percent)}' field-type='quantitative' max='110' "
                f"min='0' range-type='fixed' scope='rows' type='space' />"
            ),
            axes=[(percent, "rows")], formats={percent: WHOLE},
        ),
        sheet_xml(
            "Which reasons get mixed up", "sim", field("sim", "True reason"), field("sim", "Label given"),
            [pane_xml("sim", "Square", {"True reason": "True reason", "Label given": "Label given", "Mistakes": percent},
                      colour=percent, label=percent, label_size=12)],
            ["True reason", "Label given", percent], filter_xml("sim", "Noise", ["2 Medium"]), ["Noise"], style=scale,
            formats={percent: PERCENT},
        ),
    ]


def widths(source, sizes):
    return "<style-rule element='header'>" + "".join(
        f"<format attr='width' field='{field(source, c)}' value='{w}' />" for c, w in sizes.items()
    ) + "</style-rule>"


class Page:
    """Places things on a 1400 x 800 page, in pixels."""

    def __init__(self, name):
        self.name, self.zones, self.sheets = name, [], []

    def add(self, box, attributes, inside=""):
        x, y, w, h = box
        place = f"h='{h * 125}' w='{round(w * 100000 / 1400)}' x='{round(x * 100000 / 1400)}' y='{y * 125}'"
        self.zones.append(f"<zone {place} id='{len(self.zones) + 10}' {attributes}>{inside}</zone>")

    def typed(self, box, zone_type, attributes="", inside=""):
        self.add(box, f"{ZONE_OFF}type='{zone_type}' {ZONE}type-v2='{zone_type}' {attributes}", inside)

    def text(self, box, *parts):
        self.typed(box, "text", inside=runs(*parts))

    def sheet(self, box, name):
        self.sheets.append(name)
        self.add(box, f"name='{name}' show-title='false'")

    def choice(self, box, sheet, source, column, mode):
        only_one = SINGLE if mode == "radiolist" else ""
        self.typed(box, "filter", f"mode='{mode}' {only_one} name='{sheet}' param='{field(source, column)}'")

    def button(self, box, words, target, current):
        colour = "#FFFFFF" if current else SOFT
        self.typed(box, "dashboard-object", inside=(
            f"<button action='tabdoc:goto-sheet window-id=&quot;{new_id('window ' + target)}&quot;' button-type='text'>"
            f"<button-visual-state><caption>{words}</caption>"
            f"<button-caption-font-style bold='true' fontcolor='{colour}' fontname='Tableau Bold' fontsize='12' />"
            f"</button-visual-state></button>"
        ))

    def xml(self, image):
        whole = "h='100000' w='100000' x='0' y='0'"
        picture = (
            f"<zone {whole} id='3' {ZONE_OFF}type='layout-basic' {ZONE}type-v2='layout-basic'><zone {whole} id='4' "
            f"is-scaled='1' param='Image/{image}' {ZONE_OFF}type='bitmap' {ZONE}type-v2='bitmap' /></zone>"
        )
        return (
            f"<dashboard name='{self.name}'><style />"
            f"<size maxheight='800' maxwidth='1400' minheight='800' minwidth='1400' />"
            f"<zones>{picture}{''.join(self.zones)}</zones><simple-id uuid='{new_id(self.name)}' /></dashboard>"
        )


def key(names):
    return [part for n in names for part in (("\u25cf ", 10, COLOURS[n], True), (n + "    ", 9, NAVY, False))]


def sidebar(page):
    page.text((20, 146, 170, 52), (PROJECT_NAME, 12, "#FFFFFF", True))
    for i, name in enumerate(PAGES):
        page.button((20, 212 + i * 48, 170, 40), name, name, name == page.name)


def action_xml(number, caption, sheet, column, hide_from):
    """Clicking a mark filters the other sheets by one column, e.g. the student."""
    clicked = field("answers", column)
    link = f"tsl:Weekly%20list?{quote(clicked, safe=':.')}~s0=<{clicked}~na>"
    return (
        f"<action caption='{caption}' name='[Action{number}]'><activation auto-clear='true' type='on-select' />"
        f"<source dashboard='Weekly list' type='sheet' worksheet='{sheet}' /><link caption='{caption}' delimiter=',' escape='\\' "
        f"expression={quoteattr(link)} include-null='true' multi-select='true' url-escape='true' /><command command='tsc:tsl-filter'>"
        f"<param name='exclude' value='{','.join(hide_from)}' /><param name='target' value='Weekly list' /></command></action>"
    )


def window_xml(name, page=None):
    if page:
        fits = "".join(
            f"<viewpoint name='{s}'><zoom type='{'fit-width' if s == 'Topics' else 'entire-view'}' /></viewpoint>"
            for s in page.sheets
        )
        front = " maximized='true'" if name == PAGES[0] else ""
        inside = f"<viewpoints>{fits}</viewpoints><active id='-1' />"
        return f"<window class='dashboard'{front} name='{name}'>{inside}<simple-id uuid='{new_id('window ' + name)}' /></window>"
    return (
        f"<window class='worksheet' hidden='true' name='{name}'><cards><edge name='left'><strip size='160'><card type='pages' />"
        f"<card type='filters' /><card type='marks' /></strip></edge><edge name='top'><strip size='2147483647'>"
        f"<card type='columns' /></strip><strip size='2147483647'><card type='rows' /></strip></edge></cards>"
        f"<simple-id uuid='{new_id('window ' + name)}' /></window>"
    )


def workbook_xml(all_pages, sheets, actions):
    windows = "".join(window_xml(p.name, p) for p in all_pages)
    windows += "".join(window_xml(name) for p in all_pages for name in p.sheets)
    dashboards = "".join(p.xml(f"background_{i}.png") for i, p in enumerate(all_pages))
    return (
        "<?xml version='1.0' encoding='utf-8' ?>\n"
        "<workbook original-version='18.1' source-build='2021.1.2 (20211.21.0511.0935)' source-platform='mac' version='18.1' "
        "xmlns:user='http://www.tableausoftware.com/xml/user'><document-format-change-manifest>"
        f"<{MODEL}ObjectModelEncapsulateLegacy /><_.fcp.ObjectModelTableType.true...ObjectModelTableType />"
        f"<_.fcp.SchemaViewerObjectModel.true...SchemaViewerObjectModel /><{ZONE}SetMembershipControl />"
        "<BasicButtonObject /><BasicButtonObjectTextSupport /><SheetIdentifierTracking /><WindowsPersistSimpleIdentifiers />"
        "</document-format-change-manifest>"
        "<preferences><preference name='ui.encoding.shelf.height' value='24' /></preferences>"
        f"<datasources>{''.join(source_xml(s) for s in SOURCES)}</datasources><actions>{actions}</actions>"
        f"<worksheets>{''.join(sheets)}</worksheets><dashboards>{dashboards}</dashboards>"
        f"<windows>{windows}</windows></workbook>"
    )


def write_extract(source, path):
    file, types, _ = SOURCES[source]
    data = pd.read_csv(file, parse_dates=[c for c, t in types.items() if t == "date"])
    for c, t in types.items():
        data[c] = data[c].dt.date if t == "date" else data[c].astype(float if t == "real" else int)
    rows = [[None if pd.isna(v) else v for v in row] for row in data.astype(object).values.tolist()]
    table = TableDefinition(TableName("Extract", "Extract"), [
        TableDefinition.Column(c, HYPER_TYPE[kind(source, c)]) for c in data
    ])
    with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU, parameters={"log_config": ""}) as hyper:
        with Connection(hyper.endpoint, path, CreateMode.CREATE_AND_REPLACE) as db:
            db.catalog.create_schema("Extract")
            db.catalog.create_table(table)
            with Inserter(db, table) as inserter:
                inserter.add_rows(rows)
                inserter.execute()


def save_workbook(path, all_pages, sheets, actions, panels):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z, tempfile.TemporaryDirectory() as temp:
        z.writestr(f"{path.stem}.twb", workbook_xml(all_pages, sheets, actions))
        for source, (file, _, _) in SOURCES.items():
            extract = Path(temp) / f"{file.stem}.hyper"
            write_extract(source, extract)
            z.write(extract, f"Data/{extract.name}")
        for i, page in enumerate(all_pages):
            image = Path(temp) / f"background_{i}.png"
            draw_background(page.name, panels[i], image)
            z.write(image, f"Image/{image.name}")
    print(f"Wrote {path}")
