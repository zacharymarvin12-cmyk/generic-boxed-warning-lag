import csv,sys,re
R=list(csv.DictReader(open('BLIND_INPUT_f1.tsv'),delimiter='\t'))
ev=sys.argv[1]; kws=sys.argv[2].split('|'); w=int(sys.argv[3]) if len(sys.argv)>3 else 300
for r in R:
    if r['event']!=ev: continue
    g=r['generic_bw']
    print('--',r['group'],'n',r['n_spl'],'dist',r['n_distinct_generic_bw'],'len',len(g),'| head:',g[:150])
    if g=='NO BW': print('CTX:',r['generic_phrase_context']); continue
    for k in kws:
        i=[m.start() for m in re.finditer(re.escape(k),g)]
        print(f'  [{k}] hits={len(i)}', ('>> '+g[max(0,i[0]-w//3):i[0]+w]) if i else '')
