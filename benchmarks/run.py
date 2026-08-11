import json, random, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]/'src'))
from trajscope.core import Event, attribute
random.seed(7)
hits=0; total=300
for i in range(total):
    culprit=random.randrange(1,7)
    events=[]
    for j in range(7):
        parent=f'e{j-1}' if j else None
        bad=j==culprit
        events.append(Event(f'e{j}','tool' if j%2 else 'action',not bad, 1700 if bad else random.randint(20,180), .2 if bad else .92,parent))
    if attribute(events)[0].event_id==f'e{culprit}': hits+=1
result={'traces':total,'top1_culprit_accuracy':hits/total}
Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2))
print(result)
