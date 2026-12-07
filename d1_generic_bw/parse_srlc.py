import re, csv, sys
def parse(path):
    h = open(path, errors='replace').read()
    out = []
    for r in re.findall(r'<tr>\s*<td><a href="[^"]*DrugNameID=(\d+)".*?</tr>', h, re.S):
        pass
    for m in re.finditer(r'<tr>(.*?)</tr>', h, re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', m.group(1), re.S)
        if len(tds) != 7 or 'DrugNameID' not in tds[0]: continue
        did = re.search(r'DrugNameID=(\d+)', tds[0]).group(1)
        t = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x)).strip() for x in tds]
        mm, dd, yy = t[4].split('/')
        out.append(dict(drug_name=t[0], active=t[1], appl=t[2], appl_type=t[3], supp_date=f"{yy}-{mm}-{dd}", db_updated=t[5], drugnameid=did))
    return out
if __name__ == '__main__':
    rows = parse(sys.argv[1])
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
