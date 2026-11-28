import json,glob,sys,collections
from common import connect,run_query,same_result
qid=sys.argv[1]; variant=sys.argv[2] if len(sys.argv)>2 else 'star'
q={x['id']:x for x in json.load(open('questions.json'))}[qid]
print(q['question']); print('GOLD:',q['gold'][variant])
c=connect(); g=run_query(c,variant,q['gold'][variant]); print('gold rows',len(g), g[:4])
runs=[json.loads(l) for f in glob.glob('results/*.jsonl') for l in open(f)]
seen=collections.Counter()
for r in runs:
    if r['qid']==qid and r['variant']==variant and r['status']!='correct':
        seen[(r['sql'])]+=1
for sql,n in seen.most_common(4):
    print('\n--',n,'x:',sql[:600])
    try:
        p=run_query(c,variant,sql); print('   rows',len(p),p[:4])
    except Exception as e: c.rollback(); print('  ERR',str(e)[:150])
