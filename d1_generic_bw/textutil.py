import re, html, io, zipfile
import xml.etree.ElementTree as ET
DASH = '\u2010\u2011\u2012\u2013\u2014\u2015\u2212-'
def norm(s):
    s = html.unescape(s or '')
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"').replace('\xa0', ' ')
    s = re.sub('[' + re.escape(DASH) + ']', ' ', s)
    s = re.sub('[\u00ae\u2122]', '', s)
    return re.sub(r'\s+', ' ', s).strip().lower()
def strip_ends(p):
    return re.sub(r'^[^\w(]+|[^\w)%]+$', '', p)
def has(phrase, text):
    return norm(phrase) in norm(text)
NS = '{urn:hl7-org:v3}'
def bw_sections_xml(xml_bytes):
    """Texts of all LOINC 34066-1 sections (with nested subsections)."""
    root = ET.fromstring(xml_bytes)
    out = []
    for sec in root.iter(NS + 'section'):
        c = sec.find(NS + 'code')
        if c is not None and c.get('code') == '34066-1':
            out.append(' '.join(sec.itertext()))
    return out
def all_text_xml(xml_bytes):
    return ' '.join(ET.fromstring(xml_bytes).itertext())
def xml_from_zip(b):
    z = zipfile.ZipFile(io.BytesIO(b)); xs = [n for n in z.namelist() if n.endswith('.xml')]
    return z.read(xs[0])
def tokens(s):
    return [t for t in re.sub(r'\s+', ' ', html.unescape(s)).split(' ') if t and re.search(r'\w', t)]
