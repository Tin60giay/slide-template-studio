"""Inspect presentation order and motion, remap native effects, build fades and check PPTX files."""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import posixpath
from urllib.parse import unquote
from zipfile import ZipFile

from lxml import etree as ET

P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"


def parse(data):
    return ET.fromstring(data, ET.XMLParser(resolve_entities=False, no_network=True))


def part(base, target):
    return posixpath.normpath(posixpath.join("/", base, unquote(target.split("#")[0]))).lstrip("/")


def slides(z):
    pres = parse(z.read("ppt/presentation.xml"))
    rels = parse(z.read("ppt/_rels/presentation.xml.rels"))
    paths = {r.get("Id"): part("ppt", r.get("Target")) for r in rels if r.get("TargetMode") != "External"}
    return [paths[s.get(R+"id")] for s in pres.find(P+"sldIdLst")]


def objects(root):
    tree = root.find(P+"cSld/"+P+"spTree")
    for nv in tree.iter(P+"cNvPr"):
        obj = nv.getparent().getparent()
        if obj == tree:
            continue
        xfrm = obj.find("*/"+A+"xfrm")
        if xfrm is None:
            xfrm = obj.find(P+"xfrm")
        box = None
        if xfrm is not None:
            off, ext = xfrm.find(A+"off"), xfrm.find(A+"ext")
            if off is not None and ext is not None:
                box = [int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))]
        yield {"id": nv.get("id"), "name": nv.get("name"), "kind": ET.QName(obj).localname,
               "nested": obj.getparent() != tree, "box_emu": box,
               "text": "".join(t.text or "" for t in obj.iter(A+"t"))[:120]}


def summarize(root):
    effects = []
    for node in root.iter(P+"cTn"):
        if node.get("presetID") is None:
            continue
        cond = node.find(P+"stCondLst/"+P+"cond")
        effects.append({"type": node.get("nodeType"), "class": node.get("presetClass"),
                        "preset": node.get("presetID"), "subtype": node.get("presetSubtype"),
                        "delay": cond.get("delay") if cond is not None else None,
                        "targets": sorted(set(t.get("spid") for t in node.iter(P+"spTgt"))),
                        "filters": [e.get("filter") for e in node.iter(P+"animEffect")],
                        "durations": [t.get("dur") for t in node.iter(P+"cTn") if t.get("dur")]})
    return {"objects": list(objects(root)), "effects": effects,
            "transitions": [dict(settings=dict(t.attrib), types=[ET.QName(c).localname for c in t if isinstance(c.tag, str)])
                            for t in root.iter(P+"transition")],
            "colors": list(dict.fromkeys(t.get("val") for t in root.iter(A+"srgbClr"))),
            "fonts": list(dict.fromkeys(t.get("typeface") for t in root.iter(A+"latin")))}


def inspect(z):
    size = parse(z.read("ppt/presentation.xml")).find(P+"sldSz")
    return {"size_emu": dict(size.attrib) if size is not None else None,
            "slides": [dict(page=i, part=p, **summarize(parse(z.read(p)))) for i, p in enumerate(slides(z), 1)]}


def validate(z, updates=None):
    updates = updates or {}
    names = set(z.namelist())
    errors = []
    if len(names) != len(z.namelist()):
        errors.append("Duplicate ZIP entries")
    for name in names:
        if not name.endswith((".xml", ".rels")):
            continue
        root = parse(updates[name] if name in updates else z.read(name))
        if name.endswith(".rels"):
            base = posixpath.dirname(posixpath.dirname(name))
            for rel in root:
                url = rel.get("Target", "")
                if rel.get("TargetMode") != "External" and not url.startswith("#") and part(base, url) not in names:
                    errors.append(f"{name}: missing part {url}")
    for n, path in enumerate(slides(z), 1):
        root = parse(updates[path] if path in updates else z.read(path))
        ids = [o["id"] for o in objects(root)]
        for duplicate, count in Counter(ids).items():
            if count > 1:
                errors.append(f"slide {n}: duplicate or alternate shape {duplicate}")
        for t in root.xpath(".//*[@spid]"):
            if t.get("spid") not in ids:
                errors.append(f"slide {n}: dangling target {t.get('spid')}")
        for timing in root.iter(P+"timing"):
            times = [t.get("id") for t in timing.iter(P+"cTn")]
            if len(set(times)) != len(times):
                errors.append(f"slide {n}: duplicate time node")
            for ref in timing.iter(P+"tn"):
                if ref.get("val") not in times:
                    errors.append(f"slide {n}: missing time node {ref.get('val')}")
    if errors:
        raise ValueError("\n".join(dict.fromkeys(errors)))


def add(parent, tag, **attrs):
    return ET.SubElement(parent, P+tag, **attrs)


def ms(value, minimum=0):
    if type(value) is not int or not minimum <= value <= 2147483647:
        raise ValueError(f"Invalid milliseconds {value}")
    return str(value)


def fades(page, spec):
    kinds = {o["id"]: o["kind"] for o in objects(page) if not o["nested"]}
    timing = ET.Element(P+"timing")
    root = add(add(add(timing, "tnLst"), "par"), "cTn", dur="indefinite", restart="never", nodeType="tmRoot")
    seq = add(add(root, "childTnLst"), "seq", concurrent="1", nextAc="seek")
    main = add(add(seq, "cTn", dur="indefinite", nodeType="mainSeq"), "childTnLst")
    builds = add(timing, "bldLst")
    used = set()
    groups = [(False, group) for group in spec.get("clicks", [])]
    if spec.get("auto"):
        groups.insert(0, (True, spec["auto"]))
    if not groups:
        raise ValueError("Specify at least one auto or click effect")
    for auto, group in groups:
        if not isinstance(group, list) or not group:
            raise ValueError("Expected nonempty list of targets")
        beat = add(add(main, "par"), "cTn", fill="hold")
        conds = add(beat, "stCondLst")
        add(conds, "cond", delay="indefinite")
        if auto:
            add(add(conds, "cond", evt="onBegin", delay="0"), "tn", val="2")
        shared = add(add(add(beat, "childTnLst"), "par"), "cTn", fill="hold")
        add(add(shared, "stCondLst"), "cond", delay="0")
        children = add(shared, "childTnLst")
        for i, value in enumerate(group):
            item = value if isinstance(value, dict) else {"id": value}
            target = str(item["id"])
            if target not in kinds or target in used:
                raise ValueError(f"Missing, nested or repeated target {target}")
            used.add(target)
            effect = add(add(children, "par"), "cTn", presetClass="entr", presetID="10",
                         presetSubtype="0", fill="hold", grpId="0",
                         nodeType="withEffect" if auto or i else "clickEffect")
            add(add(effect, "stCondLst"), "cond", delay=ms(item.get("delay", 0)))
            actions = add(effect, "childTnLst")
            visible = add(actions, "set")
            behavior = add(visible, "cBhvr")
            add(add(add(behavior, "cTn", dur="1", fill="hold"), "stCondLst"), "cond", delay="0")
            add(add(behavior, "tgtEl"), "spTgt", spid=target)
            add(add(behavior, "attrNameLst"), "attrName").text = "style.visibility"
            add(add(visible, "to"), "strVal", val="visible")
            behavior = add(add(actions, "animEffect", transition="in", filter="fade"), "cBhvr")
            add(behavior, "cTn", dur=ms(item.get("duration", spec.get("duration", 350)), 1))
            add(add(behavior, "tgtEl"), "spTgt", spid=target)
            if kinds[target] == "graphicFrame":
                add(add(builds, "bldGraphic", spid=target, grpId="0"), "bldAsOne")
            else:
                add(builds, "bldP", spid=target, grpId="0", animBg="1")
    for label in ("Prev", "Next"):
        cond = add(add(seq, label.lower()+"CondLst"), "cond", evt="on"+label, delay="0")
        add(add(cond, "tgtEl"), "sldTgt")
    for i, node in enumerate(timing.iter(P+"cTn"), 1):
        node.set("id", str(i))
    return timing


def replace(page, tag, new):
    for wrapper in page.findall(MC+"AlternateContent"):
        if wrapper.find(".//"+P+tag) is not None:
            raise ValueError(f"AlternateContent for {tag} needs native editing")
    for old in page.findall(P+tag):
        page.remove(old)
    if new is not None:
        before = [P+"extLst"]
        if tag == "transition":
            before.append(P+"timing")
        index = next((i for i, x in enumerate(page) if x.tag in before), len(page))
        page.insert(index, new)


def page_path(paths, number):
    if type(number) is not int or not 1 <= number <= len(paths):
        raise ValueError(f"Invalid slide number {number}")
    return paths[number-1]


def remap(page, source, spec):
    mapping = {str(k): str(v) for k, v in spec["map"].items()}
    dest = {o["id"]: o["kind"] for o in objects(page)}
    origin = {o["id"]: o["kind"] for o in objects(source)}
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("Map each source shape to a distinct target")
    for old, new in mapping.items():
        if old not in origin or origin[old] != dest.get(new):
            raise ValueError(f"Incompatible mapping {old} -> {new}")
    tags = ["timing"]
    if spec.get("copy_transition"):
        tags.append("transition")
    for tag in tags:
        if any(w.find(".//"+P+tag) is not None for w in source.findall(MC+"AlternateContent")):
            raise ValueError("AlternateContent needs native editing")
        element = deepcopy(source.find(P+tag))
        if element is None and tag == "timing":
            raise ValueError("No timing in reference")
        if element is not None:
            for node in element.iter():
                if any(k.startswith(R) for k in node.attrib):
                    raise ValueError("Effect depends on media or relationships. Edit the original deck.")
                if "spid" in node.attrib:
                    old = node.get("spid")
                    if old not in mapping:
                        raise ValueError(f"Missing mapping for {old}")
                    node.set("spid", mapping[old])
        replace(page, tag, element)


def apply(z, plan, output, reference=None):
    paths, changes = slides(z), {}
    if not plan.get("slides"):
        raise ValueError("Empty motion plan")
    for spec in plan["slides"]:
        path = page_path(paths, spec["page"])
        if path in changes:
            raise ValueError(f"Repeated page {path}")
        page = parse(z.read(path))
        if "from" in spec:
            if reference is None or any(k in spec for k in ("auto", "clicks", "transition")):
                raise ValueError("Use --reference and a separate copy plan")
            source = parse(reference.read(page_path(slides(reference), spec["from"])))
            remap(page, source, spec)
        else:
            replace(page, "timing", fades(page, spec))
            if "transition" in spec:
                if spec["transition"] != "fade":
                    raise ValueError("Only fade transition can be generated")
                transition = ET.Element(P+"transition", spd="fast", advClick="1")
                add(transition, "fade")
                replace(page, "transition", transition)
        changes[path] = ET.tostring(page, encoding="UTF-8", xml_declaration=True, standalone=True)
    validate(z, changes)
    with ZipFile(output, "x") as out:
        for info in z.infolist():
            name = info.filename
            out.writestr(deepcopy(info), changes[name] if name in changes else z.read(name))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    for cmd in ("inspect", "check", "apply"):
        p = commands.add_parser(cmd)
        p.add_argument("deck", type=Path)
        if cmd == "inspect":
            p.add_argument("report", type=Path)
        if cmd == "apply":
            p.add_argument("plan", type=Path)
            p.add_argument("output", type=Path)
            p.add_argument("--reference", type=Path)
    args = parser.parse_args()
    with ZipFile(args.deck) as z:
        if args.cmd == "inspect":
            data = inspect(z)
            with args.report.open("x", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
        elif args.cmd == "check":
            validate(z)
            print(f"OK: {len(slides(z))} slides. XML, parts and shape/time references checked.")
        else:
            plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
            if args.reference:
                with ZipFile(args.reference) as ref:
                    apply(z, plan, args.output, ref)
            else:
                apply(z, plan, args.output)


if __name__ == "__main__":
    main()
