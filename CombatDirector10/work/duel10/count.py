import json,csv,collections,pathlib
d=pathlib.Path('outputs/CombatDirector10')
r=json.loads((d/'roster.json').read_text())
race=[r['key'][i] for i in r['race_by_id']]
events=list(csv.DictReader((d/'events.csv').open()))
C=collections.Counter
a=lambda e:int(float(e['attacker']))
b=lambda e:int(float(e['defender']))
assert all(race[a(e)]!=race[b(e)] for e in events)
j=json.loads((d/'decisions.json').read_text())
assert all(race[e['attacker']]!=race[e['defender']] for e in j)
z=dict(roster=C(race),contact_participants=len({i for e in events for i in [a(e),b(e)]}),matchups=C(race[a(e)]+' -> '+race[b(e)] for e in events),types=C(int(float(e['block_type'])) for e in events),defense=C(e['defense'] for e in j),attacks=C(e['attack'] for e in j))
print(z)
(d/'counts.json').write_text(json.dumps(z,indent=2))