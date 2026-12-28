// One-off import of source/aakwanambwa_family.json into Firestore (persons collection) + the overall admins.
//
// Needs no Google credentials. Run it while the temporary seeding rules are deployed:
//   FB_KEY=<web api key> node scripts/seed.js <seedSecret> <adminEmail> [<adminEmail> ...]      (add --dry to only print a summary)
// firestore.seed.rules (temporary, never committed) accepts writes only when they carry
// that one-time secret. The script writes everyone with the secret, then strips the field again.
// Afterwards, deploy the real rules:  firebase deploy --only firestore:rules
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const [secret, ...adminEmails] = process.argv.slice(2).filter(a => a !== '--dry');
if (!secret || !adminEmails.length) { console.error('usage: node scripts/seed.js <seedSecret> <adminEmail> [<adminEmail> ...]'); process.exit(1); }
const PROJECT = 'aakwanambwa-family-tree';
const KEY = process.env.FB_KEY;
const DOCS = `projects/${PROJECT}/databases/(default)/documents`;
const URL = `https://firestore.googleapis.com/v1/${DOCS}:commit?key=${KEY}`;
const data = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'source', 'aakwanambwa_family.json'), 'utf8'));

// Tidy capitals without breaking Oshiwambo names: "Vute ya Kiimba" keeps "ya",
// "Nuugwanga gwIipinge" keeps "gwIipinge", "Katuna bertita" becomes "Katuna Bertita".
const PARTICLES = new Set(['ya', 'yaa', 'gwa', 'gw', 'sha', 'na', 'ka', 'kaa', 'waa', 'wa']);
const fixWord = w => (PARTICLES.has(w.toLowerCase()) || /\p{Ll}\p{Lu}/u.test(w)) ? w : w.charAt(0).toUpperCase() + w.slice(1);
const tidy = s => s.replace(/\s*\.{2,}\s*$/, '').trim().replace(/\s+/g, ' ').split(' ').map((w, i) => i === 0 ? w.charAt(0).toUpperCase() + w.slice(1) : fixWord(w)).join(' ');

const now = new Date().toISOString();
const id = () => crypto.randomBytes(10).toString('hex');
const people = [];
function walk(node, parentId, order) {
  const pid = parentId === null ? 'root' : id();
  people.push({ pid, name: tidy(node.name), parentId, order });
  (node.children || []).forEach((c, i) => walk(c, pid, i));
}
Object.values(data).forEach((r, i) => walk(r, null, i));

const personDoc = (p, withSeed) => ({ name: `${DOCS}/persons/${p.pid}`, fields: Object.assign({
  name: { stringValue: p.name },
  parentId: p.parentId === null ? { nullValue: null } : { stringValue: p.parentId },
  order: { integerValue: String(p.order) },
  createdAt: { timestampValue: now }, updatedAt: { timestampValue: now } }, withSeed ? { _seed: { stringValue: secret } } : {}) });
const adminDoc = (email, withSeed) => ({ name: `${DOCS}/admins/${email.toLowerCase()}`, fields: Object.assign(
  { role: { stringValue: 'admin' }, createdAt: { timestampValue: now } }, withSeed ? { _seed: { stringValue: secret } } : {}) });

if (process.argv.includes('--dry')) { const raw = []; (function w(o) { raw.push(o.name); (o.children || []).forEach(w); })(Object.values(data)[0]); people.forEach((p, i) => p.name !== raw[i] && console.log(`  "${raw[i]}" -> "${p.name}"`)); console.log('people:', people.length, 'parents ok:', people.every(p => p.parentId === null || people.some(q => q.pid === p.parentId))); process.exit(0); }
async function commit(writes, label) {
  for (let i = 0; i < writes.length; i += 400) {
    const r = await fetch(URL, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ writes: writes.slice(i, i + 400) }) });
    const j = await r.json();
    if (!r.ok) { console.error(label, JSON.stringify(j).slice(0, 600)); process.exit(1); }
    console.log(`${label}: ${writes.slice(i, i + 400).length} writes ok`);
  }
}
(async () => {
  // 1. create everyone (and the overall admins), carrying the one-time secret
  await commit([...people.map(p => ({ update: personDoc(p, true), currentDocument: { exists: false } })),
                ...adminEmails.map(e => ({ update: adminDoc(e, true), currentDocument: { exists: false } }))], 'create');
  // 2. remove the secret field again
  await commit([...people.map(p => ({ update: personDoc(p, false) })), ...adminEmails.map(e => ({ update: adminDoc(e, false) }))], 'clean');
  console.log('people:', people.length, '· root:', people[0].name);
})();
