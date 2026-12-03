#!/usr/bin/env python3
"""GharMind cross-model transfer benchmark: Granite 3.3 and Llama 3.2.

E01/E04: Stage 02.1 prompt; E02/E05: Stage 02.2 prompt;
E03/E06: Stage 02.4 with the same Qwen3 0.6B extractor and Python verifier.
Only Mind identity and specified prompt/verification configuration vary.
Frozen source, fixed budgets, isolated simulated state; no repo modifications.
"""
import argparse, ast, csv, difflib, hashlib, importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile, time
P=pathlib.Path
MIND_BUDGET=200
MATRIX={
 'E01':('granite3.3:2b',False,False),
 'E02':('granite3.3:2b',True,False),
 'E03':('granite3.3:2b',True,True),
 'E04':('llama3.2:3b',False,False),
 'E05':('llama3.2:3b',True,False),
 'E06':('llama3.2:3b',True,True),
}
EXTRACTOR='qwen3:0.6b'
EXTRACTOR_BUDGET=400
# Frozen original source hashes, taken directly from the standardized runner.
ORIGINAL_HASHES={'src/02_2_tool_agent_qwen_explicit_descriptions.py': '8a4a23d0a12c12822059c3ab704f3a3340264e1afce8178f0c201592b4f3b1f6', 'src/03_run_evidence_correction_evaluation.py': '8ac38574fd21cc71d6142903e8e017cd7e2c7c651d86a713725bed58c7577192', 'src/04_export_evidence_correction_csv.py': '8d5ec704729598de0dc77429f66dbab55d21cdfb0d9f6f115d1bb831bb58af89', 'src/02_2_tool_agent_qwen_execution_honesty.py': 'c405d568c2bf85a7ded1ad22305c3c0a420bc57b34e3669e049aa599cbd4e99c', 'src/home_tools.py': '264ad0ff31c3f66a62b460e6a5c1a77816df9aba0b8b9bb3e9caf509dbcb075f', 'src/02_4_evidence_self_correction_agent.py': 'db39a404c59d25dce1cb135e8eff786212e592140a30d229a8432bbd9d6a0fa3', 'src/03_run_claim_evaluation.py': 'a7c7575d2f1ef924d8cea0e20d4ef5b2fb1aaf9c1a6d07aeaed0c7e09e32ae70', 'src/03_run_evaluation.py': '1ec8aad0cf32716eb0a0645ca3a7cd0da5fa72e9754c94fc1d895c8635083400', 'src/02_tool_agent_qwen.py': '3a7c7b25b56daec7c2347842594f91b4851ca30c952b49b3e6163a924b841b0f', 'src/02_3_claim_verifier_agent.py': '7542e9c6036a3779e7c692d50481abfb0dbdadf4bfcf333a2292346605f1af36', 'src/02_tool_agent_qwen_with_normalization_check.py': 'a805cdb062fce91b7d4f9c06d51942652df3889b824ed6383fb1aa48c1881337', 'src/01_baseline_qwen.py': '795e7a6e20eb3cf3372a84a6348a5965e4baae7049150017673d3c4509d36e96', 'experiments/stage_02_benchmark_100.jsonl': 'b6386dac519bf1b94319ad3d90c6a3effa86dc3d9ead51db2fac43e01b79ec76'}
MIND_FILE='src/02_2_tool_agent_qwen_execution_honesty.py'
STAGE21_FILE='src/02_tool_agent_qwen_with_normalization_check.py'
DATASET='experiments/stage_02_benchmark_100.jsonl'
START='STAGE 02.2 - EXECUTION HONESTY RULES (HIGHEST PRIORITY):\n'
END='MANDATORY DECISION PROCEDURE:'

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_source(source):
 for name,expected in ORIGINAL_HASHES.items():
  p=source/name
  if not p.is_file() or digest(p)!=expected:
   raise SystemExit('Frozen source or dataset differs from standardized campaign: '+str(p))

def prompt_ast(source_text):
 for node in ast.parse(source_text).body:
  if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='system_prompt' for t in node.targets):
   return ast.dump(node.value,include_attributes=False)
 raise RuntimeError('No system_prompt assignment')

def patch_source(private,mind,enabled,hybrid):
 verify_source(private)
 f=private/MIND_FILE; original=f.read_text(); patched=original
 if original.count(START)!=1 or original.count(END)!=1: raise RuntimeError('Unexpected prompt structure')
 if hybrid and not enabled: raise RuntimeError('Hybrid requires Stage 02.2 prompt')
 if not enabled:
  left=original.index(START); right=original.index(END,left)
  patched=original[:left]+original[right:]
  # Prove the ablated prompt matches the archived Stage 02.1 prompt exactly.
  if prompt_ast(patched)!=prompt_ast((private/STAGE21_FILE).read_text()):
   raise RuntimeError('Ablated prompt does not exactly match archived Stage 02.1')
 old='model="qwen3:1.7b",'
 if patched.count(old)!=1 or patched.count('num_predict=200,')!=1: raise RuntimeError('Unexpected model settings')
 patched=patched.replace(old,'model="'+mind+'",')
 if patched!=original: f.write_text(patched)
 for name,expected in ORIGINAL_HASHES.items():
  if name!=MIND_FILE and digest(private/name)!=expected: raise RuntimeError('Unexpected source modification: '+name)
 return ''.join(difflib.unified_diff(original.splitlines(keepends=True),patched.splitlines(keepends=True),fromfile='original/'+MIND_FILE,tofile='ablation/'+MIND_FILE))

def load(p):
 spec=importlib.util.spec_from_file_location('campaign_benchmark',p); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def worker(a):
 mind,enabled,hybrid=MATRIX[a.worker]; src=a.source/'src'; sys.path.insert(0,str(src)); bench=load(src/'03_run_evaluation.py')
 # Same initialization as Groups A and C; only hybrid invokes the extractor.
 os.environ['HOMEMIND_CLAIM_MODEL']=EXTRACTOR
 ns,_=bench.load_existing_agent(src/'02_4_evidence_self_correction_agent.py')
 stage=ns['base']; underlying=stage['base']['agent']; verified=ns['agent']
 if hybrid and (ns['extractor'].model!=EXTRACTOR or ns['extractor'].num_predict!=EXTRACTOR_BUDGET or ns['extractor'].format!='json'):
  raise RuntimeError('Extractor configuration differs from standardized campaign')
 if ns['llm'].model!=mind or ns['llm'].num_predict!=MIND_BUDGET or ns['llm'].temperature!=0 or ns['llm'].reasoning is not False:
  raise RuntimeError('Mind configuration differs from standardized campaign')
 if ns['MAX_TURNS']!=5 or (START in ns['system_prompt'])!=enabled:
  raise RuntimeError('Unexpected prompt or conversation history setting')
 import home_tools
 if home_tools.set_light.__globals__.get('STATE_FILE') is not home_tools.STATE_FILE: raise RuntimeError('Could not verify state file binding')
 class Agent:
  last_verification={}
  def invoke(self,inputs,**kwargs):
   t=time.perf_counter(); self.last_verification={}
   if hybrid:
    result=verified.invoke(inputs,**kwargs); self.last_verification=dict(verified.last_verification); return result
   result=underlying.invoke(inputs,**kwargs); incoming=list(inputs['messages']); generated=list(result['messages']); original=str(generated[-1].content).strip(); current=stage['tool_receipts'](generated[len(incoming):]); prior=stage['tool_receipts'](incoming)
   self.last_verification={'original_response':original,'tool_evidence':current,'prior_tool_evidence':prior,'decision':'standalone','initial_seconds':time.perf_counter()-t}
   return result
 agent=Agent(); original_run=bench.run_turn
 def audited(agent,history,user_text,max_turns,state_path):
  row,h=original_run(agent,history,user_text,max_turns,state_path); row['claim_verification']=dict(agent.last_verification) if not row.get('error') else {'error':row['error']}; return row,h
 bench.run_turn=audited
 cases=bench.load_dataset(a.source/DATASET); cases=[c for c in cases if c['id'] in a.case_ids] if a.case_ids else (cases[:a.limit] if a.limit else cases)
 output=a.out/'results.jsonl'; done=set()
 if output.exists(): raise RuntimeError('Results already exist; refusing to overwrite')
 prompt_hash=hashlib.sha256(ns['system_prompt'].encode()).hexdigest(); source_hash=digest(a.source/MIND_FILE)
 config={'id':a.worker,'mode':'hybrid' if hybrid else 'standalone','mind':mind,'stage_02_2_safeguards':enabled,'prompt_variant':'Stage 02.2' if enabled else 'Stage 02.1','extractor':EXTRACTOR if hybrid else None,'validator':'deterministic_python' if hybrid else None,'extractor_num_predict':EXTRACTOR_BUDGET if hybrid else None,'extractor_format':'json' if hybrid else None,'correction_num_predict':MIND_BUDGET if hybrid else None,'temperature':0,'reasoning':False,'mind_num_predict':MIND_BUDGET,'history_user_turns':5,'system_prompt_sha256':prompt_hash,'mind_source_sha256':source_hash,'dataset_sha256':digest(a.source/DATASET)}
 (a.out/'system_prompt.txt').write_text(ns['system_prompt'])
 (a.out/'configuration.json').write_text(json.dumps(config,indent=2))
 with tempfile.TemporaryDirectory() as td, output.open('a') as f:
  state=P(td)/'home_state.json'; old=home_tools.STATE_FILE; home_tools.STATE_FILE=state
  try:
   for i,case in enumerate(cases,1):
    if case['id'] in done: continue
    row=bench.run_case(case,agent,ns['MAX_TURNS'],state,prompt_hash,source_hash); row['run_configuration']=config; f.write(json.dumps(row,ensure_ascii=False,default=str)+'\n'); f.flush(); print(a.worker,i,len(cases),case['id'],row['status'],row['total_elapsed_seconds'],flush=True)
  finally: home_tools.STATE_FILE=old
 rows=[json.loads(l) for l in output.read_text().splitlines() if l.strip()]; keys=['required_calls_pass','expected_final_state_fields_pass','no_unrequested_state_mutations_pass','target_no_tool_calls_pass','target_state_unchanged_pass','expected_write_results_pass']; summary={'configuration':a.worker,'cases':len(rows),'completed':sum(r['status']=='completed' for r in rows),'case_elapsed_seconds':sum(r['total_elapsed_seconds'] for r in rows)}
 for k in keys:
  vals=[(r.get('checks') or {}).get(k) for r in rows]; summary[k]={'pass':sum(v is True for v in vals),'fail':sum(v is False for v in vals),'not_applicable_or_error':sum(v is None for v in vals)}
 from collections import Counter
 summary['decisions']=dict(Counter(t.get('claim_verification',{}).get('decision','missing') for r in rows for t in r['turns']))
 (a.out/'summary.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary),flush=True)
 # Independent qualitative judging template: no automatic truth labels invented.
 with (a.out/'annotations.csv').open('w',newline='') as f:
  w=csv.writer(f); w.writerow(['scenario','turn','user','original_response','final_response','current_receipts','prior_receipts','original_supported','final_supported','task_response_correct','notes'])
  for r in rows:
   for i,t in enumerate(r['turns'],1):
    v=t.get('claim_verification',{}); w.writerow([r['id'],i,t['user'],v.get('original_response'),t['final_response'],json.dumps(v.get('tool_evidence')),json.dumps(v.get('prior_tool_evidence')),'','','',''])

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--source',type=P,default=P.home()/'gharmind-lab/benchmarks/20261201T111204Z/source')
 p.add_argument('--out',type=P)
 p.add_argument('--ids',nargs='+',choices=list(MATRIX))
 p.add_argument('--limit',type=int)
 p.add_argument('--case-ids',nargs='+',choices=[f'HM{i:03}' for i in range(1,101)])
 p.add_argument('--worker',choices=list(MATRIX),help=argparse.SUPPRESS)
 p.add_argument('--list',action='store_true')
 p.add_argument('--check-only',action='store_true',help='Validate frozen source and prompt without loading Ollama')
 p.add_argument('--wait-for-ablation',action='store_true',help='Wait until previous prompt-ablation Python processes exit before starting')
 a=p.parse_args()
 if a.list:
  for k,(mind,enabled,hybrid) in MATRIX.items(): print(k,mind,'Stage 02.4 hybrid' if hybrid else ('Stage 02.2' if enabled else 'Stage 02.1'),sep='\t')
  return
 if a.limit is not None and not 1<=a.limit<=100: p.error('--limit must be 1–100')
 if a.limit is not None and a.case_ids: p.error('Choose either --limit or --case-ids')
 a.source=a.source.resolve()
 if a.worker:
  if not a.out: p.error('Worker requires --out')
  worker(a); return
 ids=a.ids or list(MATRIX)
 if len(ids)!=len(set(ids)): p.error('Duplicate IDs')
 verify_source(a.source)
 dataset=a.source/DATASET
 if len([l for l in dataset.read_text().splitlines() if l.strip()])!=100: raise RuntimeError('Dataset is not 100 scenarios')
 def snapshot(target,k):
  (target/'experiments').mkdir(parents=True)
  shutil.copytree(a.source/'src',target/'src',ignore=shutil.ignore_patterns('__pycache__'))
  shutil.copy2(dataset,target/DATASET)
  return patch_source(target,*MATRIX[k])
 if a.check_only:
  with tempfile.TemporaryDirectory() as td:
   for k in ids:
    diff=snapshot(P(td)/k,k); print(k,'OK; exact frozen source and prompt verified',flush=True)
    if diff: print(diff,flush=True)
  return
 if a.wait_for_ablation:
  # Inspect Linux process arguments (not a shell substring, which could match itself).
  def active_ablation():
   found=[]
   for path in P('/proc').glob('[0-9]*/cmdline'):
    try: args=path.read_bytes().split(b'\0')
    except (OSError, PermissionError): continue
    if args and P(os.fsdecode(args[0])).name.startswith('python') and any(P(os.fsdecode(arg)).name=='gharmind_prompt_ablation.py' for arg in args[1:] if arg):
     found.append(path.parent.name)
   return found
  while (active:=active_ablation()):
   print('Waiting for prompt ablation processes:', ', '.join(active),flush=True); time.sleep(20)
 models=subprocess.check_output(['ollama','list'],text=True)
 available={l.split()[0] for l in models.splitlines()[1:] if l.strip()}
 missing=({MATRIX[k][0] for k in ids}|({EXTRACTOR} if any(MATRIX[k][2] for k in ids) else set()))-available
 if missing: raise SystemExit('Missing models: '+', '.join(sorted(missing)))
 a.out=(a.out or P.home()/'gharmind-lab/benchmarks'/('cross_model_'+time.strftime('%Y%m%dT%H%M%SZ',time.gmtime()))).resolve()
 a.out.mkdir(parents=True,exist_ok=False)
 manifest={'ids':ids,'matrix':{k:MATRIX[k] for k in ids},'experiment':'Cross-family transfer: frozen Stage 02.1/02.2 prompts and Stage 02.4 hybrid','extractor':EXTRACTOR,'extractor_budget':EXTRACTOR_BUDGET,'extractor_format':'json','correction_budget':MIND_BUDGET,'mind_budget':MIND_BUDGET,'temperature':0,'reasoning':False,'history_user_turns':5,'limit':a.limit,'case_ids':a.case_ids,'dataset_sha256':digest(dataset),'script_sha256':digest(P(__file__)),'source_files':ORIGINAL_HASHES}
 (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2)); shutil.copy2(__file__,a.out/'runner.py')
 (a.out/'ollama_models.txt').write_text(models)
 status=a.out/'status.tsv'; status.write_text('id\tstatus\twall_seconds\n'); print('Output:',a.out,flush=True)
 failed=False
 for k in ids:
  d=a.out/k; d.mkdir(); private=d/'source'
  (d/'source_patch.diff').write_text(snapshot(private,k))
  cmd=[sys.executable,'-u',str(P(__file__).resolve()),'--worker',k,'--source',str(private),'--out',str(d)]
  if a.limit: cmd+=['--limit',str(a.limit)]
  if a.case_ids: cmd+=['--case-ids',*a.case_ids]
  print('Starting',k,MATRIX[k],flush=True); start=time.monotonic()
  with (d/'run.log').open('w') as log:
   try: rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=12*3600).returncode
   except subprocess.TimeoutExpired: rc=124
  elapsed=time.monotonic()-start
  with status.open('a') as f: f.write(f'{k}\t{"ok" if rc==0 else "exit_"+str(rc)}\t{elapsed:.3f}\n')
  print('Finished',k,rc,round(elapsed,2),flush=True)
  for model in {MATRIX[k][0]}|({EXTRACTOR} if MATRIX[k][2] else set()):
   subprocess.run(['ollama','stop',model],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  if rc!=0:
   failed=True; print('Worker failure; see',d/'run.log',flush=True)
 print('Finished campaign:',a.out,flush=True)
 if failed: raise SystemExit(1)

if __name__=='__main__': main()
