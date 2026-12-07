import csv,sys,re
from itertools import groupby
R=list(csv.DictReader(open('BLIND_INPUT_f1.tsv'),delimiter='\t'))
evs=sys.argv[1:]
cap=int(1100)
seen=set()
for r in R:
    if r['event'] not in evs: continue
    if r['event'] not in seen:
        seen.add(r['event'])
        b=r['brand_current_bw']
        print('='*10,r['event'],'\nPHRASE1:',r['change_phrase1'],'\nPHRASE2:',r['change_phrase2'],'\nBRAND len',len(b))
        if len(b)>3500:
            i=b.find(r['change_phrase1'].lower())
            print('BRAND(head):',b[:700],'\n...CONTEXT@p1(%d):'%i,b[max(0,i-700):i+900] if i>=0 else '(p1 not found)')
        else: print('BRAND:',b)
    g=r['generic_bw']
    print('--',r['group'],'n_spl',r['n_spl'],'distinct',r['n_distinct_generic_bw'],'len',len(g))
    print(g[:cap]+('...[cut]' if len(g)>cap else ''))
    if r['generic_phrase_context']: print('CTX:',r['generic_phrase_context'])
