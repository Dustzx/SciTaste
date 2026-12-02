"""Synthetic offline image binding and portable-link checks; no project data."""
from pathlib import Path
import copy,hashlib,json,tempfile
from unittest.mock import patch
import rebuttal_media as media

def main():
    checks=[]
    with tempfile.TemporaryDirectory() as folder:
        web=Path(folder)/'web';root=web/'assets/rebuttal-cases/example';root.mkdir(parents=True)
        blob=b'\x89PNG\r\n\x1a\n' + b'synthetic-reviewed-raster'
        image=root/'sample.png';image.write_bytes(blob)
        source={'project_id':'example','evidence_cases':{'cases':[{
            'case_id':'sample','image_url':'/assets/rebuttal-cases/example/sample.png',
            'inspection_sha256':hashlib.sha256(blob).hexdigest(),'inspection_path':'/private/source.png',
            'prediction':'<TAG> ````` exact output','limits':'Inspected example; no general failure rate.'}]}}
        portable,members,page=media.collect(source,web)
        case=portable['evidence_cases']['cases'][0]
        assert members[case['image_url']]==blob and case['image_url'].encode() in page
        assert 'inspection_path' not in case and source['evidence_cases']['cases'][0]['inspection_path']
        assert b'``````text' in page and b'<TAG>' in page and b'no general failure rate' in page
        checks.append('byte-exact pictures, relative links, intact prediction and evidence boundary; original source unchanged')
        bad=copy.deepcopy(source);bad['evidence_cases']['cases'][0]['inspection_sha256']='0'*64
        try:media.collect(bad,web);raise AssertionError('Changed image accepted')
        except ValueError:pass
        checks.append('changed byte SHA rejected')
        for url in ['/assets/rebuttal-cases/other/sample.png','/assets/rebuttal-cases/example/../sample.png','https://example.org/sample.png']:
            bad=copy.deepcopy(source);bad['evidence_cases']['cases'][0]['image_url']=url
            try:media.collect(bad,web);raise AssertionError('Unsafe URL accepted')
            except ValueError:pass
        checks.append('cross-project, traversal and network sources rejected')
        outside=Path(folder)/'outside.png';outside.write_bytes(blob);image.unlink();image.symlink_to(outside)
        try:media.collect(source,web);raise AssertionError('Symlink escape accepted')
        except ValueError:pass
        checks.append('symlink escape rejected')
        image.unlink();image.write_bytes(blob)
        with patch.object(media,'MAX_FILE',8):
            try:media.collect(source,web);raise AssertionError('Oversized image accepted')
            except ValueError:pass
        checks.append('per-file bound enforced')
        with patch.object(media,'MAX_TOTAL',8):
            try:media.collect(source,web);raise AssertionError('Combined limit ignored')
            except ValueError:pass
        checks.append('combined media bound enforced')
        figure=web/'assets/rebuttal-figures/example';figure.mkdir(parents=True);(figure/'result.png').write_bytes(blob)
        body={'project_id':'example','evidence_tables':[{'title':'Fixed result','columns':['Model','Score'],'rows':[['A',3.5]],'note':'Single fixed setting only.','figure_url':'/assets/rebuttal-figures/example/result.png','figure_sha256':hashlib.sha256(blob).hexdigest()}]}
        converted,files,page=media.collect(body,web)
        assert files[converted['evidence_tables'][0]['figure_url']]==blob and b'3.5' in page and b'Single fixed setting only.' in page
        checks.append('measured figure and table retain the same numeric values and scope')
    print(json.dumps({'passed_checks':len(checks),'checks':checks,'remote_calls':0,'model_calls':0}))

if __name__=='__main__':main()
