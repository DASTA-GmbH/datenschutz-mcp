// DASTA GmbH · Apache-2.0. Only run this on a trusted, reviewed copy of the workflow.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const workflow = require('./DASTA-n8n-Masking.json');
const {nodes,settings,connections} = workflow;
assert.equal(workflow.active,false);
assert.equal(settings.saveManualExecutions,false);
assert.equal(settings.saveExecutionProgress,false);
for(const key of ['saveDataSuccessExecution','saveDataErrorExecution']) assert.equal(settings[key],'none');
assert.deepEqual(nodes.map(n=>n.type.split('.')[1]),['manualTrigger','code','code','code','stickyNote','stickyNote','stickyNote']);
assert(!nodes.some(n=>n.credentials || n.webhookId));
assert.deepEqual(Object.keys(connections),nodes.slice(0,3).map(n=>n.name));
for (let i=0;i<3;i++) assert.equal(connections[nodes[i].name].main[0][0].node,nodes[i+1].name);
const run=(n,items=[])=>{
  const code=nodes[n].parameters.jsCode;
  assert(!/\b(require|fetch|process|console|eval|import|XMLHttpRequest)\b/.test(code));
  return Function('$input','"use strict";\n'+code)({all:()=>items});
};
function inspect(items){
  const masked=run(2,items), rows=run(3,masked);
  assert.equal(rows.length,items.length);
  for (const [i,row] of rows.entries()){
    const x=row.json;
    assert.equal(x.approved,false);
    assert.deepEqual(Object.keys(row).sort(),['json','pairedItem']);
    assert.equal(row.pairedItem.item,i);
    assert.equal(x.message,i+1);
    assert(['HOLD','REVIEW'].includes(x.status));
    assert.deepEqual(Object.keys(x).sort(),x.status==='REVIEW'
      ? ['approved','maskedText','message','replacements','status']
      : ['approved','message','reason','status']);
    assert(!JSON.stringify(row).includes('UNRELATED_FIELD'));
  }
  return rows.map(i=>i.json);
}
const check=texts=>inspect(texts.map(text=>({json:{text,other:'UNRELATED_FIELD'},binary:{file:'UNRELATED_FIELD'}})));
assert.deepEqual(inspect(run(1)),require('./results.json'));
for(const x of check([null,false,1,{},['text'],'','  ','x'.repeat(8001),'a\x00b'])) assert.equal(x.reason,'INVALID_INPUT');
assert.equal(check(['a'.repeat(8000)])[0].reason,'NO_MATCH');
assert.throws(()=>check(Array(101).fill('a')),/100/);
assert.equal(check(Array(100).fill('a')).length,100);
const draft=t=>check([t])[0].maskedText;
assert.equal(draft('😀 sales@example.org / ops@example.org / sales@example.org'),'😀 [EMAIL_1] / [EMAIL_2] / [EMAIL_1]');
assert.equal(draft('Name: Lea Beispiel | team@example.org'),'Name: [PERSON_1] | [EMAIL_1]');
assert.equal(draft('Projekt Nordlicht und projekt bernstein'),'[CUSTOM_1] und [CUSTOM_2]');
assert.equal(draft('IP 2001:db8::17.'),'IP [IP_1].');
assert.equal(draft('Test DE00 0000 0000 0000 0000 00'),'Test [IBAN_1]');
assert.equal(draft('Call +49 30 23125 000.'),'Call [PHONE_1].');
assert.equal(draft('Freigabe durch Kim Testfall.'),undefined);
// Mixed content is a deliberate counterexample. An unlisted name can remain visible.
assert.equal(draft('Kim Testfall, team@example.org'),'Kim Testfall, [EMAIL_1]');
assert.equal(run(3,[{json:{text:'secret',reason:'secret'}}])[0].json.reason,'CHECK_FAILED');
const fixture=path.resolve(__dirname,'../../benchmark/cases.jsonl');
if (fs.existsSync(fixture)) {
  const cases=fs.readFileSync(fixture,'utf8').trim().split('\n').map(l=>JSON.parse(l));
  const results=check(cases.map(c=>c.text));
  assert.equal(results.length,30);
  assert.equal(results.filter(x=>x.status==='HOLD').length,7);
  for(const [i,c] of cases.entries())
    for(const span of c.expected)assert(!(results[i].maskedText||'').includes(span.value),c.id);
  console.log('Checked 30 benchmark cases, including held messages.');
}
console.log('Demo and edge cases passed.');
