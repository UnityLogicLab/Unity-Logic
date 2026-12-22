#!/usr/bin/env python3
"""Generate or check the UE navigation, without executing research files."""
import argparse, csv, hashlib, io, json, os, posixpath, re, stat, sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

SECTION = "04_Research"
ID = re.compile(r"UE-(?:ORG-)?\d{3}(?:[ABV])?")
PATH = re.compile(r"[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*")
FIELDS = ("analysis", "report", "methods", "evidence", "code", "inputs", "results", "revisions", "reproduction")
LABELS = ("Полный анализ", "Научный отчёт", "Методика", "Доказательный комплект", "Код", "Исходные данные", "Результаты и выводы", "Ревизии", "Воспроизведение")
STATUS = {"present", "in_report", "shared", "partial", "not_located", "not_applicable", "role_unconfirmed"}
BEGIN = "<!-- BEGIN GENERATED RESEARCH REGISTER -->"
END = "<!-- END GENERATED RESEARCH REGISTER -->"
MD = SECTION + "/README.md"
CSV = SECTION + "/Research_Completeness.csv"
META = SECTION + "/Research_Passports.json"

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def read_text(path):
    return path.read_text(encoding="utf-8")

def clean_string(value):
    return isinstance(value,str) and bool(value.strip()) and not any(c in value for c in "\r\n\0")

def path_ok(name):
    return isinstance(name,str) and bool(PATH.fullmatch(name)) and all(s not in (".","..") for s in name.split("/"))

def load_inventory(root, tree_json):
    if tree_json:
        t=json.loads(read_text(tree_json))
        require(t.get("truncated") is False and isinstance(t.get("tree"),list),"incomplete repository tree")
        known={n["path"]:n["sha"] for n in t["tree"] if n["type"]=="blob" and n.get("mode")!="120000"}
        files=set(known)
        get_blob=known.get
    else:
        files=set()
        for d,dirs,names in os.walk(root,followlinks=False):
            dirs[:]=[k for k in dirs if k!=".git" and not (Path(d)/k).is_symlink()]
            for v in names:
                p=Path(d)/v
                if stat.S_ISREG(p.lstat().st_mode):files.add(p.relative_to(root).as_posix())
        def get_blob(p):
            if p not in files:return None
            b=(root/p).read_bytes()
            return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
    dirs={posixpath.dirname(p) for p in files}
    for p in tuple(dirs):
        while p:
            p=posixpath.dirname(p)
            dirs.add(p)
    return files,dirs,get_blob

def research_context(path):
    if not path.startswith(SECTION+"/"):return None
    seg=path.split("/")
    if len(seg)==2:
        m=re.fullmatch(r"(UE-ORG-\d{3})_Article\.(?:docx|pdf|md)",seg[1])
        if m:return m[1]
    if len(seg)>3 and seg[2]=="studies" and ID.fullmatch(seg[3]):return seg[3]
    if len(seg)>2 and ID.fullmatch(seg[1]):return seg[1]
    return None

def discover(files):
    return {i for p in files if (i:=research_context(p))}

def validate(doc,files,dirs,get_blob):
    require(isinstance(doc,dict) and set(doc)=={"schema_version","studies"} and doc["schema_version"]=="1.0" and isinstance(doc["studies"],list),"invalid passport container")
    seen=set()
    for p in doc["studies"]:
        require(isinstance(p,dict) and set(p)=={"id","title_ru","summary_ru","direction_ru","scope","version","source","source_git_blob","report_git_blobs","folder","materials"},"invalid passport fields")
        i=p["id"]
        require(isinstance(i,str) and ID.fullmatch(i) and i not in seen,f"invalid or duplicate study ID: {i}")
        seen.add(i)
        require(all(clean_string(p[k]) for k in ("title_ru","summary_ru","direction_ru","scope","version","source")),f"{i}: invalid text metadata")
        expected_scope="organization" if i.startswith("UE-ORG") else "supplement" if not i[-1].isdigit() else "main"
        require(p["scope"]==expected_scope,f"{i}: incorrect series")
        require(path_ok(p["source"]) and p["source"] in files,f"{i}: missing metadata source")
        require(p["source_git_blob"]==get_blob(p["source"]),f"{i}: version source changed; verify metadata against the new revision")
        require(path_ok(p["folder"]) and p["folder"] in dirs and research_context(p["folder"]+"/report")==i,f"{i}: wrong or missing study folder")
        require(set(p["materials"])==set(FIELDS),f"{i}: incomplete material fields")
        for k,m in p["materials"].items():
            require(isinstance(m,dict) and set(m)=={"status","paths","note_ru"} and m["status"] in STATUS and isinstance(m["paths"],list) and isinstance(m["note_ru"],str),f"{i}: invalid {k} section")
            require(len(m["paths"])==len(set(m["paths"])),f"{i}: duplicate {k} target")
            for s in m["paths"]:
                require(path_ok(s) and (s in files or s in dirs),f"{i}: broken link in {k}: {s}")
                ctx=research_context(s)
                require(ctx is None or ctx==i,f"{i}: {k} incorrectly targets {ctx}")
            if m["status"] in {"present","in_report","shared","role_unconfirmed"}:
                require(bool(m["paths"]),f"{i}: {k} requires a source link")
        reports=p["materials"]["report"]["paths"]
        require(reports and set(p["report_git_blobs"])==set(reports),f"{i}: report integrity manifest is incomplete")
        for f in reports:
            require(f in files and p["report_git_blobs"][f]==get_blob(f),f"{i}: report blob changed: {f}")
    require(seen==discover(files),f"passport/inventory mismatch; no passport: {sorted(discover(files)-seen)}, no report in tree: {sorted(seen-discover(files))}")

def key(i):
    return (i.startswith("UE-ORG"),int(re.search(r"\d{3}",i)[0]),i)

def esc(s):
    return re.sub(r"([\\\[\]<>|*_\x60])",r"\\\1",s)

def link(p,label):
    rel=posixpath.relpath(p,SECTION)
    return "["+esc(label)+"]("+quote(rel,safe="/._-")+")"

def generated(doc,reader_ids=None):
    reader_ids=reader_ids or set()
    rows=sorted(doc["studies"],key=lambda p:key(p["id"]))
    out=[BEGIN,"# Навигационный реестр исследований Лаборатории Единства","",
         f"Всего **{len(rows)}** исследовательских идентификаторов. Полный анализ, аргументацию и выводы открывайте из карточки работы. Если они находятся в одном отчёте, ссылка одна. Код и архивные инструкции перечислены без заявления о воспроизводимости.",
         "", "[Таблица комплектности (CSV)](Research_Completeness.csv) · [Паспорта (JSON)](Research_Passports.json) · [Формат и проверки](Research_Passport_Format.md)","",
         "## Оглавление",""]
    groups=[("Основная серия",lambda i:not i.startswith("UE-ORG") and i[-1].isdigit()),
            ("Дополнения",lambda i:not i[-1].isdigit()),("Организационная серия UE-ORG",lambda i:i.startswith("UE-ORG"))]
    for label,cond in groups:
        out+=["**"+label+"**","",", ".join(f"[{p['id']}](#{p['id'].lower()})" for p in rows if cond(p["id"])),""]
    status_ru={"partial":"частично","not_located":"отдельно не найдено","not_applicable":"не применяется","role_unconfirmed":"назначение требует сверки","shared":"общий комплект"}
    for label,cond in groups:
        out+=["## "+label,""]
        for p in rows:
            i=p["id"]
            if not cond(i):
                continue
            out+=["### "+i,"","**"+esc(p["title_ru"])+"**","",esc(p["summary_ru"]),"",
                 "Направление: "+esc(p["direction_ru"])+". Редакция: "+esc(p["version"])+". "+link(p["folder"],"Папка")+" · "+link(p["source"],"Источник паспорта")+".",""]
            if i.lower() in reader_ids:
                out+=[f"**[Понятное описание и текст исследования](Reader/README.md#{i.lower()})**",""]
            for k,l in zip(FIELDS,LABELS):
                m=p["materials"][k]
                if k=="analysis" and m["paths"]==p["materials"]["report"]["paths"]:
                    continue
                if k=="report" and m["paths"]==p["materials"]["analysis"]["paths"]:
                    l="Полный анализ и научный отчёт"
                label_paths=m["paths"]
                # The CSV retains every path. Consolidate repeated paths with one directory link on the card.
                if len(label_paths)>4 and all(v.startswith(p["folder"]+"/") for v in label_paths):
                    common=posixpath.commonpath(label_paths)
                    label_paths=[common if common!=label_paths[0] else p["folder"]]+label_paths[:2]
                value=", ".join(link(v,posixpath.basename(v) if v!=p["folder"] else "файлы исследования") for v in label_paths)
                state=status_ru.get(m["status"],"")
                out.append("- "+l+": "+ (value or state or "см. отчёт") +("; "+state if state and value else "") +(". "+esc(m["note_ru"]) if m["note_ru"] else "."))
            out.append("")
    return "\n".join(out+[END])

def combine(old,block):
    if BEGIN in old or END in old:
        require(old.count(BEGIN)==old.count(END)==1 and old.index(BEGIN)<old.index(END),"broken generated-region markers")
        return old[:old.index(BEGIN)]+block+old[old.index(END)+len(END):]
    lines=old.splitlines()
    if lines and lines[0].startswith("# "):
        lines[0]="## Прежнее оглавление и архивные материалы"
    return block+"\n\n"+"\n".join(lines)+"\n"

def csv_text(doc):
    f=io.StringIO(newline="")
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["id","title_ru","direction_ru","scope","version","folder","metadata_source"]+[k+s for k in FIELDS for s in ("_status","_paths","_note_ru")])
    for p in sorted(doc["studies"],key=lambda p:key(p["id"])):
        w.writerow([p[k] for k in ("id","title_ru","direction_ru","scope","version","folder","source")]+[v for k in FIELDS for v in (p["materials"][k]["status"],"|".join(p["materials"][k]["paths"]),p["materials"][k]["note_ru"])])
    return f.getvalue()

def check_markdown_links(root,md,files,dirs):
    allowed=files | dirs
    counter=0
    for loc,data in [(MD,md),("README.md",read_text(root/"README.md"))]:
        anchor_list=[m.lower() for m in re.findall(r"^### (UE-[A-Z0-9-]+)\s*$",data,re.M)]
        anchors=set(anchor_list)
        require(len(anchors)==len(anchor_list),f"{loc}: duplicate study anchors")
        for target in re.findall(r"\[(?:[^\]\\]|\\.)+\]\(([^\s)]+)\)",data):
            u=urlsplit(target)
            if u.scheme or u.netloc:
                continue
            if u.path:
                target_path=posixpath.normpath(posixpath.join(posixpath.dirname(loc),unquote(u.path)))
                require(target_path in allowed,f"{loc}: broken relative link: {target}")
            elif u.fragment:
                require(u.fragment in anchors,f"{loc}: broken study anchor: {target}")
            counter+=1
    return counter

def main(args=None):
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument("--tree-json",type=Path)
    ap.add_argument("--check",action="store_true")
    ns=ap.parse_args(args); root=ns.root.resolve()
    try:
        files,dirs,get_blob=load_inventory(root,ns.tree_json)
        doc=json.loads(read_text(root/META))
        validate(doc,files,dirs,get_blob)
        old=read_text(root/MD) if (root/MD).exists() else ""
        reader_ids=set()
        reader_path=SECTION+"/Reader/README.md"
        if reader_path in files or (root/reader_path).is_file():
            require((root/reader_path).is_file(),"reader guide must be available in check workspace")
            reader_text=read_text(root/reader_path)
            markers=re.findall(r'^<a id="(ue-[a-z0-9-]+)"></a>\s*$',reader_text,re.M)
            require(len(markers)==len(set(markers)),"duplicate reader anchors")
            reader_ids=set(markers)
            require(reader_ids <= {x["id"].lower() for x in doc["studies"]},"reader guide contains unknown IDs")
        targets={MD:combine(old,generated(doc,reader_ids)),CSV:csv_text(doc)}
        newfiles={MD,CSV,META,SECTION+"/Research_Passport_Format.md"}
        newfiles={p for p in newfiles if p in targets or (root/p).is_file()}
        link_count=check_markdown_links(root,targets[MD],files|newfiles,dirs)
        for p,v in targets.items():
            f=root/p
            require(not f.is_symlink() and not f.parent.is_symlink(),f"refusing to follow symlink {p}")
            if ns.check:
                require(f.is_file() and f.read_bytes()==v.encode("utf-8"),f"generated navigation is stale: {p}")
        if not ns.check:
            for p,v in targets.items(): (root/p).write_bytes(v.encode("utf-8"))
        print(f"{len(doc['studies'])} IDs and {link_count} internal navigation links; registry and catalogued paths are consistent.")
        return 0
    except (ValueError,KeyError,TypeError,OSError) as err:
        print(f"NAVIGATION CHECK FAILED: {err}",file=sys.stderr);return 1

if __name__=="__main__":
    raise SystemExit(main())
