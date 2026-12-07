"""PREREG s1 draw: random.Random(20261207).shuffle(eligible list sorted by (generic name, approval date))."""
import csv, random, hashlib, json
fr = list(csv.DictReader(open('frame_eligible.tsv'), delimiter='\t'))
order = [r['generic_name'] for r in fr]
random.Random(20261207).shuffle(order)
open('draw_order.txt', 'w').write('\n'.join(order) + '\n')
print(hashlib.sha256(open('frame_eligible.tsv', 'rb').read()).hexdigest(), 'frame_eligible.tsv')
print(order[:12])
