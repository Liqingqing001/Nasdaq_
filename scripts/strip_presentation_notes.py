"""Remove all speaker-note parts and their relationships, preserving slide content."""
from pathlib import Path
import zipfile,sys,xml.etree.ElementTree as E

P='http://schemas.openxmlformats.org/presentationml/2006/main'
R='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'

def main():
    source,out=map(Path,sys.argv[1:3])
    with zipfile.ZipFile(source) as z:parts={n:z.read(n) for n in z.namelist()}
    removed={n for n in parts if n.startswith(('ppt/notesSlides/','ppt/notesMasters/'))}
    for name in removed:del parts[name]
    for name,blob in list(parts.items()):
        if name.endswith('.rels'):
            tree=E.fromstring(blob);changed=False
            for rel in list(tree):
                if rel.get('Type','').rsplit('/',1)[-1] in ('notesSlide','notesMaster'):
                    tree.remove(rel);changed=True
            if changed:
                E.register_namespace('',R);parts[name]=E.tostring(tree,encoding='utf-8',xml_declaration=True)
    tree=E.fromstring(parts['ppt/presentation.xml'])
    for n in list(tree):
        if n.tag=='{'+P+'}notesMasterIdLst':tree.remove(n)
    E.register_namespace('p',P);parts['ppt/presentation.xml']=E.tostring(tree,encoding='utf-8',xml_declaration=True)
    types=E.fromstring(parts['[Content_Types].xml'])
    for node in list(types):
        if node.get('PartName','').lstrip('/') in removed:types.remove(node)
    E.register_namespace('',CT);parts['[Content_Types].xml']=E.tostring(types,encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for name,blob in parts.items():z.writestr(name,blob)
    with zipfile.ZipFile(source) as original:
        for name in parts:
            if name.startswith('ppt/slides/slide') and name.endswith('.xml'):
                assert parts[name]==original.read(name),f'Visible slide changed: {name}'
    assert not any('notesSlides/' in name or 'notesMasters/' in name for name in parts)
    print('Removed all speaker-note parts; visible slide XML is byte-for-byte identical')

if __name__=='__main__':main()
