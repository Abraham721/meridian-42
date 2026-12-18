"""Check the shipped outputs using only the Python standard library."""
import csv, json, math, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
root = Path(__file__).parent
out = root / 'R4' / 'Out'

def rows(file):
    with (out / (file + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

with zipfile.ZipFile(out / 'M42_R4.FCStd') as z:
    assert z.testzip() is None
    doc = ET.fromstring(z.read('Document.xml'))
props = [{p.get('name'):p[0].get('value') for p in obj.findall('Properties/Property') if len(p)} for obj in doc.findall('ObjectData/Object')]
parts = {p['PartID']:p for p in props if p.get('PartID')}
assert len(parts)==207
assert set(parts)=={p['PartID'] for p in rows('BOM_R4')}
checks=rows('CAD_checks')
assert len(checks)==28 and all(abs(float(p['overlap_mm3'])) < 1e-8 for p in checks)
print('207 CAD part IDs matched the BOM. No overlap above 1e-8 mm^3 in the 28 recorded checks.')
beats=rows('direct_60s')
assert len(beats)==360
for i,b in enumerate(beats,1):
    assert int(b['beat'])==i and abs(float(b['escape_deg'])-12*i)<1e-5
    assert abs(float(b['fork_deg'])-4*(-1)**i)<1e-5
assert float(beats[-1]['time_s'])<=60
print('360 alternating steps. Net wheel angle 4320 degrees.')
for name,run in [('continuous','long'),('fine','fine')]:
    last=rows(name)[-1]
    log=json.loads((out.parent/(run+'.json')).read_text())
    assert int(last['beat'])==log['last'][0]==259196
    assert float(last['elapsed_s'])<=43200<log['next_time']
    assert math.isclose(float(last['escape_deg']),12*int(last['beat']))
    print(f"{name} / 12 h / {last['beat']} advances / last amplitude {float(last['peak_deg']):.2f} deg")

