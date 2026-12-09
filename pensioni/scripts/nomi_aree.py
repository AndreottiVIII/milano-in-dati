"""Estrae dal file di struttura ISTAT i nomi italiani dei territori (CL_ITTER107). Il file e' un dato scaricato: si legge soltanto."""
import xml.etree.ElementTree as ET, json, sys
src = sys.argv[1]; out = sys.argv[2]
names = {}
XL = '{http://www.w3.org/XML/1998/namespace}lang'
root = ET.parse(src).getroot()
for cl in root.iter():
    if cl.tag.endswith('}Codelist') and cl.get('id') == 'CL_ITTER107':
        for c in cl:
            if c.tag.endswith('}Code'):
                for n in c:
                    if n.tag.endswith('}Name') and n.get(XL) == 'it':
                        names[c.get('id')] = n.text
json.dump(names, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(names))
