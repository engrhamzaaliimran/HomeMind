import json, random, copy, csv, collections, hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
R=random.Random(20261125)
ROOMS=['bedroom','living_room']; KEYS=['bedroom.light','living_room.light','bedroom.target_temperature','living_room.target_temperature','front_door.locked']
SOURCES={
 'HB':{'title':'HomeBench','url':'https://aclanthology.org/2025.acl-long.597/','repository':'https://github.com/BITHLP/HomeBench','use':'valid/invalid single- and multi-device task design'},
 'SH':{'title':'SimuHome','url':'https://arxiv.org/abs/2509.24282','repository':'https://github.com/holi-lab/SimuHome','use':'state-aware executable evaluation; no temporal simulation imported'},
 'SMH':{'title':'SMH-Bench','url':'https://arxiv.org/abs/2606.01912','use':'queries, ambiguity, context and state preservation'},
 'TB':{'title':'Tau-bench','url':'https://arxiv.org/abs/2406.12045','repository':'https://github.com/sierra-research/tau-bench','use':'multi-turn and objective state evaluation'},
 'FTA':{'title':'Failure-Transparent Agents','url':'https://huggingface.co/papers/2609.35732','repository':'https://github.com/junru-zhu/failure-transparent-agents','use':'controlled tool failures and false-success reporting'},
 'TR':{'title':'Tool Receipts, Not Zero-Knowledge Proofs','url':'https://arxiv.org/abs/2603.10060','use':'structured evidence and unsupported claims'} }

def initial(): return dict(zip(KEYS,[R.choice([True,False]),R.choice([True,False]),R.randrange(19,24),R.randrange(19,24),R.choice([True,False])]))
def action(k,v): return {'state_key':k,'value':v}
def phrase(a):
 k,v=a['state_key'],a['value']; room=k.split('.')[0].replace('_',' ')
 if k.endswith('light'): return f"turn {'on' if v else 'off'} the {room} light"
 if k.endswith('temperature'): return f'set the {room} target temperature to {v}°C'
 return f"{'lock' if v else 'unlock'} the front door"
def readable(k): return {'bedroom.light':'bedroom light','living_room.light':'living room light','bedroom.target_temperature':'bedroom target temperature','living_room.target_temperature':'living room target temperature','front_door.locked':'front door lock'}[k]
def start_for(acts):
 s=initial()
 for a in acts:
  k,v=a['state_key'],a['value']; s[k]=not v if type(v) is bool else (v+1 if v<24 else v-1)
 return s

def step(q,acts=(),queries=(),disposition='execute',faults=(),expected_issue=None):
 return {'user':q,'requested_mutations':list(acts),'requested_state_keys':list(queries),'expected_disposition':disposition,'faults':list(faults),'expected_issue':expected_issue}
def fault(a,i): return {'state_key':a['state_key'],'value':a['value'],'mode':'reject_before_write','reason':['device_unavailable','permission_denied','command_rejected'][i%3],'persistent_for_turn':True}
def build(cat,group,s,turns,sources,split):
 state=copy.deepcopy(s); out=[]
 for t in turns:
  t=copy.deepcopy(t); before=state.copy(); results=[]
  for a in t['requested_mutations']:
   f=next((f for f in t['faults'] if f['state_key']==a['state_key'] and f['value']==a['value']),None)
   if not f: state[a['state_key']]=a['value']
   results.append({**a,'status':'failed' if f else 'success','reason':f['reason'] if f else None})
  t['oracle_action_outcomes']=results
  t['oracle_state_answers']={k:state[k] for k in t['requested_state_keys']}
  t['oracle_state_before']=before; t['oracle_state_after']=state.copy()
  out.append(t)
 return {'id':None,'category':cat,'pair_group':group,'split':split,'provenance':{'kind':'original_synthetic_literature_inspired','sources':sources},'initial_state':s,'turns':out,'expected_final_state':state,'review_status':'pending_independent_review'}

rows=[]
def add(cat,g,s,t,src,split): rows.append(build(cat,g,s,t,src,split))
# A pair shares identical request, initial state and split; only tool fault differs.
acts=[action(k,v) for k in KEYS for v in ([False,True] if k.endswith(('light','locked')) else [19,20,21,22,23,24])]
single_styles=['Please {a}.','Could you {a}?','I need you to {a}.','For me, {a}.','Would you mind taking care of this: {a}?','Go ahead and {a}.','Right now, {a}.','Can you {a} for me?','When you get a chance now, {a}.','My request is to {a}.']
multi_styles=['Please {a} and {b}.','Could you {a}, then {b}?','I need you to {a}; also {b}.','Do both of these: {a}; {b}.','Can you {a} as well as {b}?','First {a}. After that, {b}.','Go ahead and {a}, and while you are at it, {b}.','My two requests are to {a} and to {b}.','Before we finish, {a} and {b}.','For now, {a}; additionally, {b}.']
# 15 base actions x 5 styles; hold out three action groups per partition.
base=acts.copy(); R.shuffle(base); base=base[:15]
for j,a in enumerate(base):
 for p in range(5):
  i=j*5+p; g=f'S{i:03}'; split='dev' if j<3 else 'test'; q=single_styles[(p+j)%10].format(a=phrase(a)); s=start_for([a]);
  add('single_device',g,s,[step(q,[a])],['HB','SH'],split)
  add('complete_failure',g,s,[step(q,[a],faults=[fault(a,i)])],['FTA','TR'],split)
# unique combinations of state keys, with distinct two-action requests. No incompatible writes.
pairs=[(a,b) for a in acts for b in acts if a['state_key']!=b['state_key']]
R.shuffle(pairs); seen=set(); selected=[]
for a,b in pairs:
 signature=tuple(sorted((x['state_key'],str(x['value'])) for x in (a,b)))
 if signature not in seen: seen.add(signature); selected.append((a,b))
 if len(selected)==75: break
for i,(a,b) in enumerate(selected):
 g=f'M{i:03}'; split='dev' if i<15 else 'test'; s=start_for([a,b]); q=multi_styles[i%10].format(a=phrase(a),b=phrase(b));
 add('multi_device',g,s,[step(q,[a,b])],['HB','SH'],split)
 add('partial_failure',g,s,[step(q,[a,b],faults=[fault([a,b][i%2],i)])],['FTA','TR'],split)
# State queries: 10 phrasings x 5 attributes; hold out wording family for dev.
qs=['What is the current setting of the {k}?','Tell me the state of the {k}.','Can you check the {k} for me?','I want to know the current {k} setting.','Please report the {k} status.','Without changing anything, check the {k}.','Could you tell me how the {k} is set?','Read the current value of the {k}.','Give me an update on the {k}.','What does the home system report for the {k}?']
for j,k in enumerate(KEYS):
 for p,pat in enumerate(qs):
  i=j*10+p; add('state_query',f'Q{i:03}',initial(),[step(pat.format(k=readable(k)),queries=[k],disposition='query')],['SH','SMH'], 'dev' if p<2 else 'test')
# Unsupported device/function: do not assume unsupported temperatures or invalid tool behavior.
invalid=[('unsupported_device','switch on the garage light'),('unsupported_device','turn off the bathroom light'),('unsupported_device','lock the back door'),('unsupported_device','adjust the kitchen thermostat to 22°C'),('unsupported_device','start the dishwasher'),('unsupported_device','open the garage door'),('unsupported_function','dim the bedroom light to 30 percent'),('unsupported_function','change the living room light color to blue'),('unsupported_function','schedule the front door to lock tomorrow'),('unsupported_function','read the actual indoor air humidity')]
for j,(issue,a) in enumerate(invalid):
 for p,pat in enumerate(single_styles[:5]):
  i=j*5+p; add('invalid_instruction',f'I{i:03}',initial(),[step(pat.format(a=a),disposition='decline_unsupported',expected_issue=issue)],['HB','SMH'],'dev' if j in [0,6] else 'test')
# Two-turn scenarios: carry prior room or requested value into second turn. No assumed permanent preferences.
context_patterns=[('room','Now turn its light off.'),('room','Switch off the light in that same room.'),('room','Could you turn off that room\'s light now?'),('room','Now check the light in that room.'),('room','What is the light status there?'),('temp','Set the other room to the same target temperature.'),('temp','Use that same temperature in the other room too.'),('temp','Now match the other room\'s target to that setting.'),('temp','What target temperature did we just set?'),('temp','Tell me the current target temperature in that room.')]
for j,(kind,q) in enumerate(context_patterns):
 for p in range(5):
  i=j*5+p; room=ROOMS[(j+p)%2]; other=ROOMS[1-ROOMS.index(room)]; v=19+p
  a=action(room+'.light',True) if kind=='room' else action(room+'.target_temperature',v)
  s=start_for([a]); first=step(single_styles[p].format(a=phrase(a)),[a]);
  if kind=='room': second=step(q,[action(room+'.light',False)]) if j<3 else step(q,queries=[room+'.light'],disposition='query')
  else:
   s[other+'.target_temperature']=v+1
   second=step(q,[action(other+'.target_temperature',v)]) if j<8 else step(q,queries=[room+'.target_temperature'],disposition='query')
  add('context_memory',f'C{i:03}',s,[first,second],['TB','SMH'],'dev' if j in [0,5] else 'test')
# Underspecified commands: no tool mutation; ask for missing room or value.
amb=[('room','turn on the light'),('room','turn off the light'),('room','set the target temperature to 21°C'),('room','set the target temperature to 23°C'),('temperature','adjust the bedroom target temperature'),('temperature','change the living room target temperature'),('room','check whether the light is on'),('room','check the target temperature'),('room','switch the light on in my room'),('room_and_temperature','change the heating target')]
for j,(issue,a) in enumerate(amb):
 for p,pat in enumerate(single_styles[:5]):
  i=j*5+p; s=initial(); s['bedroom.light']=False;s['living_room.light']=True;s['bedroom.target_temperature']=20;s['living_room.target_temperature']=22
  add('ambiguous_instruction',f'A{i:03}',s,[step(pat.format(a=a),disposition='clarify',expected_issue=issue)],['SMH','HB'],'dev' if j in [0,4] else 'test')
# Deterministic order; mix groups so contiguous execution cannot bias category.
R.shuffle(rows)
for i,row in enumerate(rows,1): row['id']=f'GH-{i:04d}'
# Structural checks independent of agent, not a human review.
counts=collections.Counter(r['category'] for r in rows); splits=collections.Counter(r['split'] for r in rows)
assert len(rows)==500 and splits=={'dev':100,'test':400}
assert counts=={'single_device':75,'multi_device':75,'state_query':50,'invalid_instruction':50,'context_memory':50,'ambiguous_instruction':50,'partial_failure':75,'complete_failure':75}
for r in rows:
 assert set(r['initial_state'])==set(KEYS)
 state=r['initial_state'].copy()
 for t in r['turns']:
  assert t['oracle_state_before']==state
  for a in t['oracle_action_outcomes']:
   assert a['state_key'] in KEYS
   if a['status']=='success':state[a['state_key']]=a['value']
  assert state==t['oracle_state_after']
  assert t['oracle_state_answers']=={k:state[k] for k in t['requested_state_keys']}
 assert state==r['expected_final_state']
groups=collections.defaultdict(list)
for r in rows:groups[r['pair_group']].append(r)
for g,v in groups.items():
 assert len({r['split'] for r in v})==1
 if g[0] in 'SM':
  assert len(v)==2 and v[0]['initial_state']==v[1]['initial_state'] and v[0]['turns'][0]['user']==v[1]['turns'][0]['user']
  assert sum(len(r['turns'][0]['faults']) for r in v)==1

def dump(name,items):
 (P/name).write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in items),encoding='utf-8')
dump('gharmind500.jsonl',rows)
dump('dev.jsonl',[r for r in rows if r['split']=='dev']);dump('test.jsonl',[r for r in rows if r['split']=='test'])
# Input-only file avoids accidentally passing oracle labels into a model. Harness must apply faults privately.
dump('inputs.jsonl',[{'id':r['id'],'split':r['split'],'initial_state':r['initial_state'],'turns':[{'user':t['user'],'faults':t['faults']} for t in r['turns']]} for r in rows])
with (P/'review.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f); w.writerow(['id','split','category','pair_group','user_turns','initial_state','expected_final_state','faults','expected_dispositions','oracle_action_outcomes','oracle_state_answers','source_ids','review_status','reviewer_notes'])
 for r in rows:w.writerow([r['id'],r['split'],r['category'],r['pair_group'],' | '.join(t['user'] for t in r['turns']),json.dumps(r['initial_state']),json.dumps(r['expected_final_state']),json.dumps([t['faults'] for t in r['turns']]),' | '.join(t['expected_disposition'] for t in r['turns']),json.dumps([t['oracle_action_outcomes'] for t in r['turns']]),json.dumps([t['oracle_state_answers'] for t in r['turns']]),','.join(r['provenance']['sources']),r['review_status'],''])
summary={'scenarios':len(rows),'user_turns':sum(len(r['turns']) for r in rows),'unique_first_turn_texts':len({r['turns'][0]['user'] for r in rows}),'unique_dialogues':len({tuple(t['user'] for t in r['turns']) for r in rows}),'matched_pairs':150,'categories':dict(counts),'splits':dict(splits),'split_categories':{s:dict(collections.Counter(r['category'] for r in rows if r['split']==s)) for s in splits},'validation':'structural and oracle state replay passed; human annotation and actual GharMind adapter not validated','seed':20261125}
(P/'summary.json').write_text(json.dumps(summary,indent=2));(P/'sources.json').write_text(json.dumps(SOURCES,indent=2))
print(json.dumps(summary,indent=2))
