"""Restore original chart data workbooks lost during a PPTX import/export round trip."""
from pathlib import Path, PurePosixPath
import sys, zipfile, posixpath, json
import xml.etree.ElementTree as ET
from io import BytesIO
from copy import copy
from openpyxl import load_workbook

C='http://schemas.openxmlformats.org/drawingml/2006/chart'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P='http://schemas.openxmlformats.org/package/2006/relationships'
T='http://schemas.openxmlformats.org/package/2006/content-types'
NS={'c':C,'r':R}

def target(owner, value):
    if value.startswith('/'):return value.lstrip('/')
    return posixpath.normpath(posixpath.join(posixpath.dirname(owner),value))

def relpart(owner):
    p=PurePosixPath(owner)
    return str(p.parent/'_rels'/(p.name+'.rels'))

def chart_for_slide(files,number):
    owner=f'ppt/slides/slide{number}.xml'
    rid=ET.fromstring(files[owner]).find('.//c:chart',NS).get('{'+R+'}id')
    rels=ET.fromstring(files[relpart(owner)])
    return target(owner,next(r.get('Target') for r in rels if r.get('Id')==rid))

def cached_data(xml):
    tree=ET.fromstring(xml)
    return [[v.text for v in series.findall('.//c:v',NS)] for series in tree.findall('.//c:ser',NS)]

def main():
    source,draft,out=map(Path,sys.argv[1:4])
    mapping=json.loads(sys.argv[4]) if len(sys.argv)>4 else {'6':6,'8':8,'9':9}
    with zipfile.ZipFile(source) as z:original={n:z.read(n) for n in z.namelist()}
    with zipfile.ZipFile(draft) as z:edited={n:z.read(n) for n in z.namelist()}
    for previous,number in mapping.items():
        old=chart_for_slide(original,int(previous));new=chart_for_slide(edited,number)
        assert cached_data(original[old])==cached_data(edited[new]),f'Chart data changed on slide {number}'
        oldtree=ET.fromstring(original[old]);external=oldtree.find('c:externalData',NS)
        assert external is not None
        rid=external.get('{'+R+'}id')
        oldrels=ET.fromstring(original[relpart(old)])
        relation=next(r for r in oldrels if r.get('Id')==rid)
        workbook=target(old,relation.get('Target'))
        restored=f'ppt/embeddings/nasdaq-original-slide-{number}.xlsx'
        # Older source workbooks omit styles. Preserve values/formulas and add
        # explicit fonts to every used cell for Chinese PowerPoint compatibility.
        wb=load_workbook(BytesIO(original[workbook]))
        before=[[[c.value for c in row] for row in sheet] for sheet in wb]
        for sheet in wb:
            for row in sheet:
                for cell in row:
                    if cell.value is not None:
                        font=copy(cell.font);font.name='Microsoft YaHei';font.scheme=None;cell.font=font
        for font in wb._fonts:
            font.name='Microsoft YaHei';font.scheme=None
        generated=BytesIO();wb.save(generated)
        # Keep literal numeric XML exactly as supplied by the source workbook.
        # Re-serializing through binary float would otherwise introduce tails.
        with zipfile.ZipFile(BytesIO(original[workbook])) as oldbook, zipfile.ZipFile(BytesIO(generated.getvalue())) as newbook:
            parts={name:newbook.read(name) for name in newbook.namelist()}
            for name in oldbook.namelist():
                if name.startswith('xl/worksheets/') and name.endswith('.xml'):
                    parts[name]=oldbook.read(name)
        output=BytesIO()
        with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as package:
            for name,blob in parts.items():package.writestr(name,blob)
        check=load_workbook(BytesIO(output.getvalue()))
        assert before==[[[c.value for c in row] for row in sheet] for sheet in check]
        edited[restored]=output.getvalue()
        newrels=ET.fromstring(edited[relpart(new)]) if relpart(new) in edited else ET.Element('{'+P+'}Relationships')
        newrid='rIdOriginalWorkbook'
        assert not any(r.get('Id')==newrid for r in newrels)
        ET.SubElement(newrels,'{'+P+'}Relationship',Id=newrid,Type=relation.get('Type'),Target=posixpath.relpath(restored,posixpath.dirname(new)))
        newtree=ET.fromstring(edited[new]);current=newtree.find('c:externalData',NS)
        if current is not None:newtree.remove(current)
        reference=ET.SubElement(newtree,'{'+C+'}externalData',{'{'+R+'}id':newrid})
        ET.SubElement(reference,'{'+C+'}autoUpdate',val='0')
        edited[new]=ET.tostring(newtree,encoding='utf-8',xml_declaration=True)
        edited[relpart(new)]=ET.tostring(newrels,encoding='utf-8',xml_declaration=True)
    types=ET.fromstring(edited['[Content_Types].xml'])
    if not any(e.get('Extension')=='xlsx' for e in types):
        ET.SubElement(types,'{'+T+'}Default',Extension='xlsx',ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    ET.register_namespace('',T)
    edited['[Content_Types].xml']=ET.tostring(types,encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for name,blob in edited.items():z.writestr(name,blob)
    print('Preserved 3 original workbook values/formulas, set explicit fonts; cached chart values unchanged')

if __name__=='__main__':main()
