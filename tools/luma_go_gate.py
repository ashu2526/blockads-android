import json,sys,pathlib
s=pathlib.Path(sys.argv[1]).read_text()
decoder=json.JSONDecoder()
findings={}
config=None
while s.strip():
    s=s.lstrip()
    obj,n=decoder.raw_decode(s)
    s=s[n:]
    if 'config' in obj: config=obj['config']
    if 'finding' in obj:
        f=obj['finding']
        t=f['trace'][0]
        level=3 if t.get('function') else 2 if t.get('package') else 1
        key=f['osv']
        if level>findings.get(key,{}).get('level',0):
            findings[key]={'level':level,'module':t.get('module'),'version':t.get('version'),'fixed_version':f.get('fixed_version')}
if not config: raise SystemExit('Missing scanner configuration')
result={'config':config,'advisories':findings,'symbol_findings':sum(x['level']==3 for x in findings.values()),'total':len(findings)}
pathlib.Path(sys.argv[2]).write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
sys.exit(1 if findings else 0)
