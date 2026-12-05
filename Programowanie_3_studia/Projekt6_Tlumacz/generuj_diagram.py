# -*- coding: utf-8 -*-
"""Generuje diagram klas UML (Projekt 6 - tlumacz PL->EN, C#):
 .xmi (UML 1.4 / XMI 1.2 dla ArgoUML), .zargo (projekt ArgoUML), .svg (podglad)."""
import os, sys, zipfile, html, math

OUT = sys.argv[1]
NAME = "Projekt6_Tlumacz"
os.makedirs(OUT, exist_ok=True)
esc = lambda s: html.escape(s, quote=True)

# ---------------- MODEL ----------------
# atrybut: (widocznosc, nazwa, typ, static, stereotyp)
# operacja: (widocznosc, nazwa, [(param, typ)], typ_zwracany|None, static, stereotyp)
classes = {
 "Slowo": dict(attrs=[("+","Polskie","string"),("+","Angielskie","string")],
   ops=[("+","Slowo",[("polskie","string"),("angielskie","string")],None,False,"create")]),
 "Slownik": dict(attrs=[],
   ops=[("+","Slownik",[],None,False,"create"),
        ("+","Dodaj",[("slowo","Slowo")],"void",False,None),
        ("+","Zawiera",[("polskie","string")],"bool",False,None),
        ("+","Tlumacz",[("polskie","string")],"string",False,None)]),
 "Tekst": dict(attrs=[("+","Tresc","string"),("+","NazwaPliku","string"),("+","Dlugosc","int")],
   ops=[("+","Tekst",[("tresc","string"),("nazwaPliku","string")],None,False,"create"),
        ("+","PodzielNaSlowa",[],"string[]",False,None)]),
 "Klient": dict(attrs=[("+","Id","int"),("+","Imie","string"),("+","Nazwisko","string")],
   ops=[("+","Klient",[("id","int"),("imie","string"),("nazwisko","string")],None,False,"create"),
        ("+","DodajZlecenie",[("zlecenie","Zlecenie")],"void",False,None)]),
 "Zlecenie": dict(attrs=[("+","Id","int"),("+","DataZlecenia","DateTime"),("+","Status","StatusZlecenia")],
   ops=[("+","Zlecenie",[("id","int"),("klient","Klient"),("oryginal","Tekst")],None,False,"create")]),
 "Tlumacz": dict(attrs=[("+","NieznaneSlowo","EventHandler<NieznaneSlowoEventArgs>",False,"event")],
   ops=[("+","Tlumacz",[("slownik","Slownik")],None,False,"create"),
        ("+","Przetlumacz",[("zlecenie","Zlecenie")],"bool",False,None),
        ("#","OnNieznaneSlowo",[("e","NieznaneSlowoEventArgs")],"void",False,None)]),
 "NieznaneSlowoEventArgs": dict(attrs=[("+","Slowo","string"),("+","Pozycja","int"),("+","NazwaPliku","string")],
   ops=[("+","NieznaneSlowoEventArgs",[("slowo","string"),("pozycja","int"),("nazwaPliku","string")],None,False,"create")]),
 "EventArgs": dict(attrs=[], ops=[], note="System"),
 "MenedzerPlikow": dict(attrs=[],
   ops=[("+","OdczytajTekst",[("sciezka","string")],"Tekst",True,None),
        ("+","ZapiszTekst",[("sciezka","string"),("tekst","Tekst")],"void",True,None)]),
 "BiuroTlumaczen": dict(attrs=[("-","bledy","List<string>")],
   ops=[("+","BiuroTlumaczen",[("tlumacz","Tlumacz")],None,False,"create"),
        ("+","DodajKlienta",[("klient","Klient")],"void",False,None),
        ("+","PrzyjmijZlecenie",[("klient","Klient"),("sciezkaWej","string")],"Zlecenie",False,None),
        ("+","WykonajZlecenie",[("zlecenie","Zlecenie"),("sciezkaWyj","string")],"void",False,None),
        ("-","Tlumacz_NieznaneSlowo",[("sender","object"),("e","NieznaneSlowoEventArgs")],"void",False,None),
        ("+","LiczbaTekstowNaKlienta",[],"Dictionary<Klient, int>",False,None),
        ("+","SredniaDlugoscNaKlienta",[],"Dictionary<Klient, double>",False,None),
        ("+","ZleceniaKlienta",[("klient","Klient")],"IEnumerable<Zlecenie>",False,None),
        ("+","ZleceniaZBledem",[],"IEnumerable<Zlecenie>",False,None)]),
}
enums = {"StatusZlecenia": ["Nowe", "Przetlumaczone", "Blad"]}

# asocjacje: (nazwa, (klasaA, rolaA, mulA, agregA, navA), (klasaB, rolaB, mulB, agregB, navB), offset)
# agreg: none|aggregate|composite - stoi przy CALOSCI
assocs = [
 ("", ("BiuroTlumaczen","", (1,1),"aggregate",False), ("Klient","klienci",(0,-1),"none",True), 0),
 ("", ("BiuroTlumaczen","", (1,1),"composite",False), ("Zlecenie","zlecenia",(0,-1),"none",True), 0),
 ("subskrybuje NieznaneSlowo", ("BiuroTlumaczen","", (1,1),"composite",False), ("Tlumacz","tlumacz",(1,1),"none",True), 0),
 ("", ("Klient","klient",(1,1),"none",True), ("Zlecenie","zlecenia",(0,-1),"none",True), 0),
 ("", ("Zlecenie","", (1,1),"composite",False), ("Tekst","oryginal",(1,1),"none",True), -45),
 ("", ("Zlecenie","", (1,1),"composite",False), ("Tekst","tlumaczenie",(0,1),"none",True), 45),
 ("", ("Tlumacz","", (0,-1),"aggregate",False), ("Slownik","slownik",(1,1),"none",True), 0),
 ("", ("Slownik","", (1,1),"composite",False), ("Slowo","slowa",(8,8),"none",True), 0),
]
generalizations = [("NieznaneSlowoEventArgs", "EventArgs")]
dependencies = [("Tlumacz","NieznaneSlowoEventArgs","zgłasza"),
                ("BiuroTlumaczen","MenedzerPlikow","używa"),
                ("Zlecenie","StatusZlecenia","")]

# ---------------- TEKSTY / ROZMIARY ----------------
def mul_txt(m):
    lo, up = m
    if lo == up: return str(lo)
    return f"{lo}..{'*' if up == -1 else up}"

def attr_txt(a):
    st = f"«{a[4]}» " if len(a) > 4 and a[4] else ""
    return f"{a[0]}{st}{a[1]} : {a[2]}"

def op_txt(o):
    vis, n, ps, ret, static, st = o
    s = f"{vis}{'«create» ' if st=='create' else ''}{n}({', '.join(f'{p} : {t}' for p,t in ps)})"
    if ret: s += f" : {ret}"
    return s

CW, LH, HEAD = 6.6, 16, 34
def box_size(name):
    if name in enums:
        lines = enums[name]; hdr = ["«enumeration»", name]
        w = max(len(x) for x in lines + hdr) * CW + 24
        return w, 2*LH + 10 + len(lines)*LH + 8 + 8
    c = classes[name]
    lines = [attr_txt(a) for a in c["attrs"]] + [op_txt(o) for o in c["ops"]]
    w = max([len(x) for x in lines] + [len(name) + 4]) * CW + 24
    h = HEAD + (c.get("note") and 12 or 0) + max(len(c["attrs"]),0)*LH + 8 + len(c["ops"])*LH + 8
    return max(w, 120), max(h, 70)

size = {n: box_size(n) for n in list(classes) + list(enums)}

# ---------------- UKLAD ----------------
cols = {"A": ["Klient", "Zlecenie", "Tekst"], "B": ["BiuroTlumaczen", "Tlumacz", "Slownik", "Slowo"],
        "C": ["MenedzerPlikow", "NieznaneSlowoEventArgs", "EventArgs"]}
rows = [["Klient","BiuroTlumaczen","MenedzerPlikow"],
        ["Zlecenie","Tlumacz","NieznaneSlowoEventArgs"],
        ["Tekst","StatusZlecenia","Slownik","EventArgs"],
        ["Slowo"]]
colA = max(size[n][0] for n in ["Klient","Zlecenie","Tekst"])
xA = 34
xS = xA + size["Tekst"][0] + 34
xB = max(xA + colA + 89, xS + size["StatusZlecenia"][0] + 55)
colB = max(size[n][0] for n in cols["B"])
xC = xB + colB + 89
pos = {}
y = 34
for r in rows:
    hmax = max(size[n][1] for n in r)
    for n in r:
        if n == "StatusZlecenia": x = xS
        elif n in cols["A"]: x = xA
        elif n in cols["B"]: x = xB + (colB - size[n][0]) / 2
        else: x = xC
        pos[n] = (round(x), y)
    y += hmax + 89
W = round(xC + max(size[n][0] for n in cols["C"]) + 34)
H = round(y - 89 + 34 + 21)

def rect(n):
    x, y = pos[n]; w, h = size[n]; return x, y, w, h

def clip(n, px, py, qx, qy):
    """punkt przeciecia odcinka (p wewnatrz prostokata n) -> q z brzegiem n"""
    x, y, w, h = rect(n)
    dx, dy = qx - px, qy - py
    ts = []
    if dx: ts += [((x - px) / dx), ((x + w - px) / dx)]
    if dy: ts += [((y - py) / dy), ((y + h - py) / dy)]
    best = 1
    for t in ts:
        if 0 < t <= 1:
            ix, iy = px + t*dx, py + t*dy
            if x - .5 <= ix <= x + w + .5 and y - .5 <= iy <= y + h + .5:
                best = min(best, t)
    return px + best*dx, py + best*dy

def edge_pts(a, b, off=0):
    ax, ay, aw, ah = rect(a); bx, by, bw, bh = rect(b)
    p = (ax + aw/2 + off, ay + ah/2); q = (bx + bw/2 + off, by + bh/2)
    return clip(a, *p, *q), clip(b, *q, *p)

# ---------------- XMI ----------------
ids = {}
cnt = [0]
def nid(p="id"):
    cnt[0] += 1; return f"{p}{cnt[0]:04d}"
for n in classes: ids[n] = nid("cls")
for n in enums: ids[n] = nid("enm")
types = set()
for c in classes.values():
    for a in c["attrs"]: types.add(a[2])
    for o in c["ops"]:
        for _, t in o[2]: types.add(t)
        if o[3]: types.add(o[3])
dtypes = {t: nid("dt") for t in sorted(types) if t not in classes and t not in enums}
st_ids = {"create": nid("st"), "event": nid("st")}

def tref(t):
    if t in classes: return f"<UML:Class xmi.idref='{ids[t]}'/>"
    if t in enums: return f"<UML:Enumeration xmi.idref='{ids[t]}'/>"
    return f"<UML:DataType xmi.idref='{dtypes[t]}'/>"

assoc_ids = [nid("as") for _ in assocs]
gen_ids = [nid("ge") for _ in generalizations]
dep_ids = [nid("de") for _ in dependencies]
X = []
A = X.append
A("<?xml version = '1.0' encoding = 'UTF-8' ?>")
A("<XMI xmi.version = '1.2' xmlns:UML = 'org.omg.xmi.namespace.UML' timestamp = 'Sat Nov 21 12:00:00 CET 2026'>")
A("  <XMI.header><XMI.documentation><XMI.exporter>ArgoUML (using Netbeans XMI Writer version 1.0)</XMI.exporter>"
  "<XMI.exporterVersion>0.34(6) revised on $Date: 2010-01-11 22:20:14 +0100 (Mon, 11 Jan 2010) $ </XMI.exporterVersion>"
  "</XMI.documentation><XMI.metamodel xmi.name=\"UML\" xmi.version=\"1.4\"/></XMI.header>")
A("  <XMI.content>")
MODEL_ID = nid("mdl")
A(f"    <UML:Model xmi.id = '{MODEL_ID}' name = '{NAME}' isSpecification = 'false' isRoot = 'false' isLeaf = 'false' isAbstract = 'false'>")
A("      <UML:Namespace.ownedElement>")
for st, base in (("create", "BehavioralFeature"), ("event", "Attribute")):
    A(f"        <UML:Stereotype xmi.id = '{st_ids[st]}' name = '{st}' isSpecification = 'false' isRoot = 'false' isLeaf = 'false' isAbstract = 'false'>")
    A(f"          <UML:Stereotype.baseClass>{base}</UML:Stereotype.baseClass>")
    A("        </UML:Stereotype>")
for t, i in dtypes.items():
    A(f"        <UML:DataType xmi.id = '{i}' name = '{esc(t)}' isSpecification = 'false' isRoot = 'false' isLeaf = 'false' isAbstract = 'false'/>")
VIS = {"+": "public", "-": "private", "#": "protected"}
for n, c in classes.items():
    A(f"        <UML:Class xmi.id = '{ids[n]}' name = '{n}' visibility = 'public' isSpecification = 'false' isRoot = 'false' isLeaf = 'false' isAbstract = 'false' isActive = 'false'>")
    gl = [gen_ids[k] for k, (ch, _) in enumerate(generalizations) if ch == n]
    if gl:
        A("          <UML:GeneralizableElement.generalization>" + "".join(f"<UML:Generalization xmi.idref = '{g}'/>" for g in gl) + "</UML:GeneralizableElement.generalization>")
    if c["attrs"] or c["ops"]:
        A("          <UML:Classifier.feature>")
        for a in c["attrs"]:
            A(f"            <UML:Attribute xmi.id = '{nid('at')}' name = '{a[1]}' visibility = '{VIS[a[0]]}' isSpecification = 'false' ownerScope = 'instance' changeability = 'changeable' targetScope = 'instance'>")
            if len(a) > 4 and a[4]:
                A(f"              <UML:ModelElement.stereotype><UML:Stereotype xmi.idref = '{st_ids[a[4]]}'/></UML:ModelElement.stereotype>")
            A(f"              <UML:StructuralFeature.type>{tref(a[2])}</UML:StructuralFeature.type>")
            A("            </UML:Attribute>")
        for vis, on, ps, ret, static, st in c["ops"]:
            A(f"            <UML:Operation xmi.id = '{nid('op')}' name = '{on}' visibility = '{VIS[vis]}' isSpecification = 'false' ownerScope = '{'classifier' if static else 'instance'}' isQuery = 'false' concurrency = 'sequential' isRoot = 'false' isLeaf = 'false' isAbstract = 'false'>")
            if st:
                A(f"              <UML:ModelElement.stereotype><UML:Stereotype xmi.idref = '{st_ids[st]}'/></UML:ModelElement.stereotype>")
            A("              <UML:BehavioralFeature.parameter>")
            if ret:
                A(f"                <UML:Parameter xmi.id = '{nid('pa')}' name = 'return' isSpecification = 'false' kind = 'return'><UML:Parameter.type>{tref(ret)}</UML:Parameter.type></UML:Parameter>")
            for pn, pt in ps:
                A(f"                <UML:Parameter xmi.id = '{nid('pa')}' name = '{pn}' isSpecification = 'false' kind = 'in'><UML:Parameter.type>{tref(pt)}</UML:Parameter.type></UML:Parameter>")
            A("              </UML:BehavioralFeature.parameter>")
            A("            </UML:Operation>")
        A("          </UML:Classifier.feature>")
    A("        </UML:Class>")
for n, lits in enums.items():
    A(f"        <UML:Enumeration xmi.id = '{ids[n]}' name = '{n}' visibility = 'public' isSpecification = 'false' isRoot = 'false' isLeaf = 'false' isAbstract = 'false'>")
    A("          <UML:Enumeration.literal>")
    for l in lits:
        A(f"            <UML:EnumerationLiteral xmi.id = '{nid('el')}' name = '{l}' isSpecification = 'false'/>")
    A("          </UML:Enumeration.literal>")
    A("        </UML:Enumeration>")

def end_xml(cls, role, mul, agg, nav):
    lo, up = mul
    return (f"            <UML:AssociationEnd xmi.id = '{nid('ae')}' name = '{role}' visibility = 'public' isSpecification = 'false' "
            f"isNavigable = '{'true' if nav else 'false'}' ordering = 'unordered' aggregation = '{agg}' targetScope = 'instance' changeability = 'changeable'>\n"
            f"              <UML:AssociationEnd.multiplicity><UML:Multiplicity xmi.id = '{nid('mu')}'><UML:Multiplicity.range>"
            f"<UML:MultiplicityRange xmi.id = '{nid('mr')}' lower = '{lo}' upper = '{up}'/></UML:Multiplicity.range></UML:Multiplicity></UML:AssociationEnd.multiplicity>\n"
            f"              <UML:AssociationEnd.participant>{tref(cls)}</UML:AssociationEnd.participant>\n"
            f"            </UML:AssociationEnd>")
for k, (an, ea, eb, _) in enumerate(assocs):
    A(f"        <UML:Association xmi.id = '{assoc_ids[k]}' name = '{esc(an)}' isSpecification = 'false' isRoot = 'false' isLeaf = 'false' isAbstract = 'false'>")
    A("          <UML:Association.connection>")
    A(end_xml(*ea)); A(end_xml(*eb))
    A("          </UML:Association.connection>")
    A("        </UML:Association>")
for k, (ch, pa) in enumerate(generalizations):
    A(f"        <UML:Generalization xmi.id = '{gen_ids[k]}' isSpecification = 'false'>")
    A(f"          <UML:Generalization.child>{tref(ch)}</UML:Generalization.child>")
    A(f"          <UML:Generalization.parent>{tref(pa)}</UML:Generalization.parent>")
    A("        </UML:Generalization>")
for k, (cl, su, dn) in enumerate(dependencies):
    A(f"        <UML:Dependency xmi.id = '{dep_ids[k]}' name = '{esc(dn)}' isSpecification = 'false'>")
    A(f"          <UML:Dependency.client>{tref(cl)}</UML:Dependency.client>")
    A(f"          <UML:Dependency.supplier>{tref(su)}</UML:Dependency.supplier>")
    A("        </UML:Dependency>")
A("      </UML:Namespace.ownedElement>")
A("    </UML:Model>")
A("  </XMI.content>")
A("</XMI>")
xmi = "\n".join(X) + "\n"

# ---------------- PGML (diagram ArgoUML) ----------------
P = []
B = P.append
B('<?xml version="1.0" encoding="UTF-8"?>')
B('<!DOCTYPE pgml SYSTEM "pgml.dtd">')
B(f'<pgml description="org.argouml.uml.diagram.static_structure.ui.UMLClassDiagram|{MODEL_ID}"\n      name="Diagram klas - Projekt 6"\n>')
B('  <private>\n  </private>')
fig = {}
for k, n in enumerate(list(classes) + list(enums)):
    fid = f"Fig{k}"; fig[n] = fid
    x, y, w, h = map(round, rect(n))
    kind = "FigEnumeration" if n in enums else "FigClass"
    B(f'  <group name="{fid}"\n       description="org.argouml.uml.diagram.static_structure.ui.{kind}[{x}, {y}, {w}, {h}]pathVisible=false;stereotypeVisible=true;operationsVisible=true;attributesVisible=true;"\n'
      f'       href="{ids[n]}"\n       fill="1"\n       fillcolor="#ffffff"\n       stroke="1"\n       strokecolor="#000000"\n  >')
    B('    <private>\n    </private>')
    B(f'    <rectangle name="{fid}.0" x="{x}" y="{y}" width="{w}" height="{h}" fill="0" fillcolor="#ffffff" stroke="0" strokecolor="#000000" />')
    B('  </group>')
k = len(fig)
def pgml_edge(kind, href, a, b, off=0):
    global k
    (sx, sy), (dx, dy) = edge_pts(a, b, off)
    fid = f"Fig{k}"; k += 1
    B(f'  <group name="{fid}"\n       description="org.argouml.uml.diagram.ui.{kind}"\n       href="{href}"\n       stroke="1"\n       strokecolor="#000000"\n  >')
    B(f'    <private>\n      sourcePortFig="{fig[a]}.0"\n      destPortFig="{fig[b]}.0"\n      sourceFigNode="{fig[a]}"\n      destFigNode="{fig[b]}"\n    </private>')
    B(f'    <path name="{fid}.0" description="org.tigris.gef.presentation.FigPoly" fill="0" fillcolor="#ffffff" stroke="1" strokecolor="#000000">')
    B(f'      <moveto x="{round(sx)}" y="{round(sy)}" />\n      <lineto x="{round(dx)}" y="{round(dy)}" />')
    B('    </path>\n  </group>')
for i, (an, ea, eb, off) in enumerate(assocs):
    pgml_edge("FigAssociation", assoc_ids[i], ea[0], eb[0], off)
for i, (ch, pa) in enumerate(generalizations):
    pgml_edge("FigGeneralization", gen_ids[i], ch, pa)
for i, (cl, su, _) in enumerate(dependencies):
    pgml_edge("FigDependency", dep_ids[i], cl, su)
B('</pgml>')
pgml = "\n".join(P) + "\n"

argo = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE argo SYSTEM "argo.dtd" >
<argo>
  <documentation>
    <authorname></authorname>
    <authoremail></authoremail>
    <version>0.34</version>
    <description>Projekt 6 - program tlumaczacy PL-EN (C#), diagram klas</description>
  </documentation>
  <settings>
    <notationlanguage>UML 1.4</notationlanguage>
    <showvisibility>true</showvisibility>
    <showmultiplicity>true</showmultiplicity>
    <showinitialvalue>false</showinitialvalue>
    <showproperties>false</showproperties>
    <showtypes>true</showtypes>
    <showstereotypes>true</showstereotypes>
    <defaultshadowwidth>1</defaultshadowwidth>
  </settings>
  <searchpath href="PROJECT_DIR" />
  <member type="xmi" name="{NAME}.xmi" />
  <member type="pgml" name="{NAME}_Diagram klas.pgml" />
</argo>
'''

with open(os.path.join(OUT, f"{NAME}.xmi"), "w", encoding="utf-8", newline="\n") as f: f.write(xmi)
with zipfile.ZipFile(os.path.join(OUT, f"{NAME}.zargo"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(f"{NAME}.argo", argo)
    z.writestr(f"{NAME}.xmi", xmi)
    z.writestr(f"{NAME}_Diagram klas.pgml", pgml)

# ---------------- SVG (podglad) ----------------
S = []
s = S.append
s(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Arial, sans-serif" font-size="11.5">')
s('<rect width="100%" height="100%" fill="#ffffff"/>')
s('<defs>'
  '<marker id="open" markerWidth="13" markerHeight="13" refX="11" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L11,5 L0,10" fill="none" stroke="#000"/></marker>'
  '<marker id="tri" markerWidth="21" markerHeight="21" refX="15" refY="8" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L15,8 L0,16 Z" fill="#fff" stroke="#000"/></marker>'
  '<marker id="dia_c" markerWidth="21" markerHeight="13" refX="1" refY="6" orient="auto" markerUnits="userSpaceOnUse"><path d="M1,6 L10,1 L19,6 L10,11 Z" fill="#000" stroke="#000"/></marker>'
  '<marker id="dia_a" markerWidth="21" markerHeight="13" refX="1" refY="6" orient="auto" markerUnits="userSpaceOnUse"><path d="M1,6 L10,1 L19,6 L10,11 Z" fill="#fff" stroke="#000"/></marker>'
  '</defs>')
s(f'<text x="{W-21}" y="{H-8}" text-anchor="end" font-size="11" fill="#555">Projekt 6 – tłumacz PL→EN (C#) · diagram klas UML</text>')

def label_near(p, q, txt, side=1, dist=13, along=21, anchor=None):
    """etykieta przy koncu p (odcinek p->q)"""
    dx, dy = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dy) or 1
    ux, uy = dx/L, dy/L; nx, ny = -uy*side, ux*side
    x = p[0] + ux*along + nx*dist; y = p[1] + uy*along + ny*dist + 4
    a = anchor or ("start" if nx >= -0.2 else "end")
    s(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}">{esc(txt)}</text>')

for an, ea, eb, off in assocs:
    p, q = edge_pts(ea[0], eb[0], off)
    ms = ""
    if ea[3] == "composite": ms += ' marker-start="url(#dia_c)"'
    if ea[3] == "aggregate": ms += ' marker-start="url(#dia_a)"'
    if eb[4] and not ea[4]: ms += ' marker-end="url(#open)"'
    s(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#000"{ms}/>')
    label_near(p, q, mul_txt(ea[2]), side=(1 if off > 0 else -1), along=29)
    sd = -1 if off > 0 else 1
    label_near(q, p, mul_txt(eb[2]), side=sd, along=21)
    if eb[1]: label_near(q, p, eb[1], side=-sd, along=21)
    if ea[1]: label_near(p, q, ea[1], side=1, along=29)
    if an:
        mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2
        s(f'<text x="{mx+8:.1f}" y="{my:.1f}" font-style="italic">{esc(an)} ▸</text>')
for ch, pa in generalizations:
    p, q = edge_pts(ch, pa)
    s(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#000" marker-end="url(#tri)"/>')
for cl, su, dn in dependencies:
    p, q = edge_pts(cl, su)
    s(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#000" stroke-dasharray="6,4" marker-end="url(#open)"/>')
    if dn:
        mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2
        s(f'<text x="{mx:.1f}" y="{my-6:.1f}" text-anchor="middle" font-style="italic">«{esc(dn)}»</text>')

for n in list(classes) + list(enums):
    x, y, w, h = rect(n)
    s(f'<rect x="{x+3}" y="{y+3}" width="{w:.1f}" height="{h:.1f}" fill="#d9d9d9"/>')
    s(f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" fill="#fffde8" stroke="#000"/>')
    cx = x + w/2
    if n in enums:
        s(f'<text x="{cx:.1f}" y="{y+15}" text-anchor="middle">«enumeration»</text>')
        s(f'<text x="{cx:.1f}" y="{y+30}" text-anchor="middle" font-weight="bold">{n}</text>')
        yy = y + 2*LH + 10
        s(f'<line x1="{x}" y1="{yy}" x2="{x+w:.1f}" y2="{yy}" stroke="#000"/>')
        for i, l in enumerate(enums[n]):
            s(f'<text x="{x+8}" y="{yy+14+i*LH}">{l}</text>')
        continue
    c = classes[n]
    hy = y + 21
    if c.get("note"):
        s(f'<text x="{cx:.1f}" y="{y+14}" text-anchor="middle" font-size="10" fill="#444">{c["note"]}</text>'); hy += 8
    s(f'<text x="{cx:.1f}" y="{hy}" text-anchor="middle" font-weight="bold" font-size="12.5">{n}</text>')
    yy = y + HEAD + (c.get("note") and 12 or 0) - 6
    s(f'<line x1="{x}" y1="{yy}" x2="{x+w:.1f}" y2="{yy}" stroke="#000"/>')
    for i, a in enumerate(c["attrs"]):
        s(f'<text x="{x+8}" y="{yy+15+i*LH}">{esc(attr_txt(a))}</text>')
    yy += len(c["attrs"])*LH + 8
    s(f'<line x1="{x}" y1="{yy}" x2="{x+w:.1f}" y2="{yy}" stroke="#000"/>')
    for i, o in enumerate(c["ops"]):
        deco = ' text-decoration="underline"' if o[4] else ""
        s(f'<text x="{x+8}" y="{yy+15+i*LH}"{deco}>{esc(op_txt(o))}</text>')
s('</svg>')
with open(os.path.join(OUT, f"{NAME}.svg"), "w", encoding="utf-8") as f: f.write("\n".join(S))
print("OK:", OUT, W, H)
