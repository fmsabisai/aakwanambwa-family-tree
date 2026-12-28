// In-memory stand-in for the Firebase modules the app imports. Used only by guide/shots.py (screenshots and checks).
// Everybody in here is invented. window.__role picks who is signed in: null | 'member' | 'admin'.
const store = new Map(); let serial = 0; const subs = new Set();
export class Timestamp { constructor(ms) { this.ms = ms; this.seconds = Math.floor(ms / 1000); } toMillis() { return this.ms; } toDate() { return new Date(this.ms); } static now() { return new Timestamp(Date.now()); } static fromMillis(m) { return new Timestamp(m); } static fromDate(d) { return new Timestamp(+d); } valueOf() { return this.ms; } }
const col = p => { if (!store.has(p)) store.set(p, new Map()); return store.get(p); };
const put = (p, id, d) => col(p).set(id, d);
export const initializeApp = () => ({}), initializeFirestore = () => ({}), persistentLocalCache = () => ({}), persistentMultipleTabManager = () => ({});
export const collection = (_, ...p) => ({ t: 'c', p: p.join('/') });
export const doc = (a, ...p) => { if (a?.t === 'c') return { t: 'd', p: a.p, id: p[0] || 'x' + (++serial) }; const s = p.join('/').split('/'), id = s.pop(); return { t: 'd', p: s.join('/'), id }; };
export const where = (f, o, v) => ({ k: 'w', f, o, v }), orderBy = (f, d = 'asc') => ({ k: 'o', f, d }), limit = n => ({ k: 'l', n }), limitToLast = n => ({ k: 'll', n });
export const query = (c, ...q) => ({ t: 'q', p: c.p, q: [...(c.q || []), ...q] });
const S_TS = { __ts: 1 }, DEL = { __del: 1 }; export const serverTimestamp = () => S_TS, deleteField = () => DEL, arrayUnion = (...v) => ({ __u: v }), arrayRemove = (...v) => ({ __r: v });
const isObj = v => v && typeof v === 'object' && !Array.isArray(v) && !(v instanceof Timestamp);
function apply(old, d, merge) { const o = merge ? { ...old } : {}; for (const [k, v] of Object.entries(d)) { if (v === S_TS) o[k] = Timestamp.now(); else if (v === DEL) delete o[k]; else if (v?.__u) o[k] = [...new Set([...(old?.[k] || []), ...v.__u])]; else if (v?.__r) o[k] = (old?.[k] || []).filter(x => !v.__r.includes(x)); else if (isObj(v)) o[k] = apply(old?.[k] || {}, v, merge); else o[k] = v; } return o; }
const snapDoc = (p, id) => { const d = col(p).get(id); return { id, ref: { t: 'd', p, id }, exists: () => !!d, data: () => d && { ...d }, metadata: { hasPendingWrites: false, fromCache: false } }; };
function run(r) {
  let ids = [...col(r.p).keys()]; const g = (id, f) => col(r.p).get(id)[f], n = v => v instanceof Timestamp ? v.ms : v;
  for (const c of r.q || []) {
    if (c.k === 'w') ids = ids.filter(id => { const v = n(g(id, c.f)), w = n(c.v); return c.o === '==' ? v === w : c.o === 'array-contains' ? (v || []).includes(w) : v === undefined ? false : c.o === '>' ? v > w : c.o === '>=' ? v >= w : c.o === '<=' ? v <= w : c.o === '<' ? v < w : c.o === 'in' ? w.includes(v) : false; });
    if (c.k === 'o') ids.sort((a, b) => (n(g(a, c.f)) > n(g(b, c.f)) ? 1 : -1) * (c.d === 'desc' ? -1 : 1));
    if (c.k === 'l') ids = ids.slice(0, c.n); if (c.k === 'll') ids = ids.slice(-c.n);
  }
  const docs = ids.map(id => snapDoc(r.p, id)); return { docs, size: docs.length, empty: !docs.length, forEach: f => docs.forEach(f), docChanges: () => docs.map(d => ({ type: 'added', doc: d })), metadata: { fromCache: false } };
}
export const getDoc = async r => snapDoc(r.p, r.id), getDocs = async r => run(r), getDocsFromCache = async () => ({ size: 0, forEach() {} });
export function onSnapshot(r, a, b) { const cb = typeof a === 'function' ? a : b; const s = { r, fire: () => cb(r.t === 'd' ? snapDoc(r.p, r.id) : run(r)) }; subs.add(s); setTimeout(() => subs.has(s) && s.fire(), 5); return () => subs.delete(s); }
const touch = p => setTimeout(() => [...subs].filter(s => s.r.p === p).forEach(s => s.fire()), 5);
export const setDoc = async (r, d, o) => { put(r.p, r.id, apply(col(r.p).get(r.id), d, !!o?.merge)); touch(r.p); };
export const updateDoc = async (r, d) => { if (!col(r.p).has(r.id)) throw new Error('No document ' + r.p + '/' + r.id); put(r.p, r.id, apply(col(r.p).get(r.id), d, true)); touch(r.p); };
export const addDoc = async (c, d) => { const r = doc(c); await setDoc(r, d); return r; }, deleteDoc = async r => { col(r.p).delete(r.id); touch(r.p); };
export const writeBatch = () => { const q = []; return { set: (...a) => q.push(() => setDoc(...a)), update: (...a) => q.push(() => updateDoc(...a)), delete: r => q.push(() => deleteDoc(r)), commit: async () => { for (const f of q) await f(); } }; };
// ---- auth
const auth = { currentUser: null }; export const getAuth = () => auth; export class GoogleAuthProvider { addScope() {} setCustomParameters() {} static credentialFromResult() { return null; } }
const listeners = []; const me = role => role === 'admin' ? { uid: 'u-admin', email: 'admin@example.com', displayName: 'Example Admin' } : role === 'member' ? { uid: 'u1', email: 'member@example.com', displayName: 'Example Member' } : null;
export const onAuthStateChanged = (a, f) => { listeners.push(f); setTimeout(() => f(auth.currentUser = me(window.__role)), 20); return () => {}; };
export const signInWithPopup = async () => { listeners.forEach(f => f(auth.currentUser = me('member'))); return { user: auth.currentUser }; }, signInWithRedirect = signInWithPopup, getRedirectResult = async () => null, signOut = async () => listeners.forEach(f => f(auth.currentUser = null));
export const reauthenticateWithPopup = async () => ({}), signInAnonymously = async () => ({ user: {} }), updateProfile = async () => {};
export const getMessaging = () => ({}), getToken = async () => '', deleteToken = async () => {}, isSupported = async () => false;
// ---- the invented family
const day = 864e5, now = Date.now(), T = window.__family;
let first; (function walk(n, parent, i) {
  const id = parent ? 'p' + (++serial) : 'root'; first ||= id; n.id = id;
  put('persons', id, { name: n.n, parentId: parent, order: i, createdAt: new Timestamp(now - 90 * day), updatedAt: new Timestamp(now - 60 * day), ...(n.d ? { deceased: true, deathDate: n.d } : {}), ...(n.sp ? { married: true, spouse: n.sp } : {}) });
  if (n.pr) put('profiles', id, { skills: [], helpWith: [], updatedAt: new Timestamp(now), ...n.pr });
  (n.c || []).forEach((c, j) => walk(c, id, j));
})(T, null, 0);
const all = []; (function f(n) { all.push(n); (n.c || []).forEach(f); })(T); const by = s => all.find(n => n.n.startsWith(s)).id;
put('admins', 'admin@example.com', { name: 'Example Admin' });
const mem = [['member@example.com', window.__me], ['admin@example.com', window.__admin], ...window.__others.map((n, i) => [`relative${i + 1}@example.com`, n])];
for (const [e, n] of mem) { put('owners', e, { personId: by(n), personName: all.find(x => x.n.startsWith(n)).n, helps: e.startsWith('member') ? [by(window.__helps)] : [], createdAt: new Timestamp(now - 40 * day), verifiedAt: new Timestamp(now - 40 * day) }); put('presence', e, { name: all.find(x => x.n.startsWith(n)).n, personId: by(n), online: !e.endsWith('3@example.com'), lastSeen: new Timestamp(now - 20e3) }); }
const a = 'member@example.com', b = 'relative1@example.com', cid = [a, b].sort().join('__');
put('chats', cid, { members: [a, b].sort(), names: { [a]: window.__me, [b]: window.__others[0] }, lastText: 'That is what family is for.', lastAt: new Timestamp(now - 60e3), lastFrom: b, seen: { [a]: new Timestamp(now) } });
[[a, 'Hello uncle! The tap at home is leaking. Can you help?', 9], [b, 'Hello! Yes, I am coming on Saturday morning.', 6], [a, 'Thank you! Lunch is on me.', 4], [b, 'That is what family is for.', 1]].forEach(([f, t, m], i) => put(`chats/${cid}/messages`, 'm' + i, { from: f, text: t, at: new Timestamp(now - m * 60e3) }));
const iso = d => new Date(now + d * day).toISOString().slice(0, 10);
put('announcements', 'e1', { type: 'gathering', title: 'Family gathering at the homestead', date: iso(12), time: '10:00', endTime: '16:00', location: 'Example Village', details: 'Bring the children, and a story about our elders.', mapUrl: '', audienceAll: true, audienceEmails: [], createdByEmail: 'admin@example.com', createdByName: 'Example Admin', createdAt: new Timestamp(now - day), tasks: [{ id: 't1', title: 'Cooking', needed: 6 }, { id: 't2', title: 'Setting up tents', needed: 4 }, { id: 't3', title: 'Transport for elders', needed: 3 }] });
put('volunteers', 'e1__t1__' + b, { annId: 'e1', taskId: 't1', email: b, name: window.__others[0], personId: by(window.__others[0]), createdAt: new Timestamp(now) });
put('claims', 'newcomer@example.com', { personId: '', personName: '', displayName: 'Tuli Example', message: '', chain: [{ id: by(window.__admin), name: window.__admin }], joinNew: true, parentId: by(window.__admin), parentName: window.__admin, lineage: '', children: [], createdAt: new Timestamp(now - 3e6), status: 'pending' });
window.__store = store;
