// DASTA GmbH · Apache-2.0 · Extract of the local browser check, 2026-12-21.
const labels = {
  PERSON: /\b(?:name|full name|vorname|nachname|ansprechpartner(?:in)?|contact person|kontaktperson|mitarbeiter(?:in)?)\b/gi,
  ADDRESS: /\b(?:anschrift|adresse|straße|strasse|address|street)\b/gi,
  BIRTH: /\b(?:geburtsdatum|geboren am|date of birth|dob)\b/gi,
  ID: /\b(?:kunden(?:nummer|[- ]?nr\.?)|personalnummer|customer[ -]?(?:id|number)|employee[ -]?id|steuer[- ]?id|tax id|versicherungsnummer)(?!\w)/gi
};
// Limit address segments and separators to keep scanning predictable.
const rules = {
  EMAIL: /[\p{L}\p{M}\d.!#$%&'*+/=?^_\x60{|}~-]{1,128}@[\p{L}\p{M}\d_-]+(?:\.[\p{L}\p{M}\d_-]+)+/gu,
  IBAN: /\b(?:DE(?:[ -]?\d){20}|AT(?:[ -]?\d){18}|CH(?:[ -]?\d){7}(?:[ -]?[A-Z0-9]){12})(?!\w)/gi,
  IP: /\b(?:\d{1,3}\.){3}\d{1,3}\b/g,
  PHONE: /(?<![\w.])(?!0[1-9][.\/-](?:0[1-9]|1[0-2])[.\/-]\d{4}\b)(?:\+|00|0|\(0)(?:[\t ()./\-]{0,4}\d){6,20}(?!\d)/g
};

function find(text, extra) {
  const ranges = [];
  const add = (start,end,type) => ranges.push({start,end,type});
  for (const [type,label] of Object.entries(labels)) {
    const field = new RegExp(label.source + '[ \\t]*[:=][ \\t]*([^;|\\r\\n]+)', 'gi');
    for (const m of text.matchAll(field)) {
      const end = m.index + m[0].length;
      if (m[1].trim()) add(end-m[1].length,end,type);
    }
  }
  for (const [type,rule] of Object.entries(rules)) {
    for (const m of text.matchAll(rule)) {
      if (type==='IP' && m[0].split('.').some(x=>Number(x)>255)) continue;
      add(m.index,m.index+m[0].length,type);
    }
  }
  // URL parsing validates IPv6 literals locally without a DNS lookup.
  for (const m of text.matchAll(/[a-f0-9:.]{2,}/gi)) {
    const ip=m[0].replace(/\.+$/,'');
    if (ip.length>45 || ip.split(':').length<3) continue;
    try { new URL('http://['+ip+']/'); } catch { continue; }
    add(m.index,m.index+ip.length,'IP');
  }
  for (const term of new Set(extra)) {
    const escaped=term.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
    const literal=new RegExp(escaped,'giu');
    let match;
    while ((match=literal.exec(text))) {
      add(match.index,match.index+match[0].length,'CUSTOM');
      // Keep overlapping hits, including at a Unicode code point boundary.
      literal.lastIndex=match.index+(match[0].codePointAt(0)>65535?2:1);
      if (ranges.length>30000) throw new RangeError();
    }
  }
  const spans=[];
  for (const hit of ranges.sort((a,b)=>a.start-b.start||b.end-a.end)) {
    const last=spans.at(-1);
    if (!last || hit.start>=last.end) spans.push(hit);
    else if (hit.end>last.end) {
      last.end=hit.end;
      last.type='COMBINED';
    }
  }
  if (spans.length>2500) throw new RangeError();
  return spans;
}


const fs = require('node:fs');
const terms = JSON.parse(fs.readFileSync('terms.json','utf8'));
const cases = fs.readFileSync('cases.jsonl','utf8').trim().split('\n').map(s=>JSON.parse(s));
console.log(JSON.stringify([[],terms].map(t=>cases.map(c=>find(c.text,t).map(x=>[x.start,x.end])))));
