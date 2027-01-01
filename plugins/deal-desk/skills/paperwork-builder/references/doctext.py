"""Turn a draft or a template into plain text the checker can read.

Usage: python3 doctext.py FILE > doc.md
  FILE is a Word document (.docx), or a Google Docs read_doc result saved as .json.
Tables come out as "| a | b |" rows. Headers and footers get [HEADER] and [FOOTER] marks.
Accept or reject tracked changes in a Word file first: this reads the text as if they were accepted.
"""
import json,sys,zipfile
import xml.etree.ElementTree as ET

W="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def word_blocks(node):
    out=""
    for e in node:
        if e.tag==W+"p":
            t=""
            for x in e.iter():
                if x.tag==W+"t": t+=x.text or ""
                elif x.tag==W+"tab": t+="\t"
                elif x.tag in (W+"br",W+"cr"): t+="\n"
            out+=t+"\n"
        elif e.tag==W+"tbl":
            for r in e.iter(W+"tr"):
                cells=[word_blocks(c).strip().replace("\n"," / ") for c in r.findall(W+"tc")]
                out+="| "+" | ".join(cells)+" |\n"
        elif e.tag==W+"sdt" and e.find(W+"sdtContent") is not None:
            out+=word_blocks(e.find(W+"sdtContent"))
    return out

def word(path):
    z=zipfile.ZipFile(path)
    names=sorted(z.namelist())
    part=lambda n: word_blocks(ET.fromstring(z.read(n))).strip()
    print("### TAB Document")
    for n in names:
        if n.startswith("word/header") and part(n): print("[HEADER]",part(n))
    print(word_blocks(ET.fromstring(z.read("word/document.xml")).find(W+"body")))
    for n in names:
        if n.startswith("word/footer") and part(n): print("[FOOTER]",part(n))

def unwrap(obj):
    """Accept a read_doc result in any wrapper the connector saves it in."""
    if isinstance(obj, list):
        obj = obj[0]
    if isinstance(obj, dict) and "text" in obj and isinstance(obj["text"], str):
        obj = json.loads(obj["text"])
    if isinstance(obj, dict) and "content" in obj and isinstance(obj["content"], (dict, str)):
        obj = obj["content"]
        if isinstance(obj, str):
            obj = json.loads(obj)
    if not (isinstance(obj, dict) and ("tabs" in obj or "body" in obj)):
        raise SystemExit("No document found in this read_doc result.")
    return obj

def runs(elems):
    out=""
    for e in elems:
        if 'paragraph' in e:
            t="".join(pe.get('textRun',{}).get('content','') for pe in e['paragraph'].get('elements',[]))
            out+=t
        elif 'table' in e:
            for r in e['table']['tableRows']:
                cells=[runs(c['content']).strip().replace("\n"," / ") for c in r['tableCells']]
                out+="| "+" | ".join(cells)+" |\n"
        elif 'tableOfContents' in e:
            out+=runs(e['tableOfContents']['content'])
    return out

def google(path):
    d=unwrap(json.load(open(path)))
    for tab in d['tabs']:
        dt=tab['documentTab']
        print("### TAB",tab['tabProperties']['title'])
        for k,h in dt.get('headers',{}).items(): print("[HEADER]",runs(h['content']).strip())
        print(runs(dt['body']['content']))
        for k,h in dt.get('footers',{}).items(): print("[FOOTER]",runs(h['content']).strip())

if __name__=="__main__":
    word(sys.argv[1]) if zipfile.is_zipfile(sys.argv[1]) else google(sys.argv[1])
