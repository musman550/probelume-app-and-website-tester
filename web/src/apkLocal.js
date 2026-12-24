// In-browser APK analyzer: runs fully offline, no server. Reads the zip, decodes the binary manifest,
// and runs the same kind of static checks as the server scan. Nothing is uploaded anywhere.
const DANGEROUS = new Set(['READ_CALENDAR','WRITE_CALENDAR','CAMERA','READ_CONTACTS','WRITE_CONTACTS','GET_ACCOUNTS','ACCESS_FINE_LOCATION','ACCESS_COARSE_LOCATION','ACCESS_BACKGROUND_LOCATION','RECORD_AUDIO','READ_PHONE_STATE','READ_PHONE_NUMBERS','CALL_PHONE','ANSWER_PHONE_CALLS','READ_CALL_LOG','WRITE_CALL_LOG','ADD_VOICEMAIL','USE_SIP','PROCESS_OUTGOING_CALLS','BODY_SENSORS','SEND_SMS','RECEIVE_SMS','READ_SMS','RECEIVE_WAP_PUSH','RECEIVE_MMS','READ_EXTERNAL_STORAGE','WRITE_EXTERNAL_STORAGE','READ_MEDIA_IMAGES','READ_MEDIA_VIDEO','READ_MEDIA_AUDIO','POST_NOTIFICATIONS','ACTIVITY_RECOGNITION','BLUETOOTH_CONNECT','BLUETOOTH_SCAN','NEARBY_WIFI_DEVICES','MANAGE_EXTERNAL_STORAGE','SYSTEM_ALERT_WINDOW','REQUEST_INSTALL_PACKAGES']);
const SECRETS = [['Google API key', /AIza[0-9A-Za-z_\-]{35}/g], ['AWS access key', /AKIA[0-9A-Z]{16}/g], ['Private key block', /-----BEGIN (?:RSA |EC )?PRIVATE KEY-----/g], ['GitHub token', /ghp_[0-9A-Za-z]{36}/g], ['Stripe live key', /sk_live_[0-9A-Za-z]{20,}/g]];
// Short list of class-path prefixes of well-known analytics / ads SDKs (not the full Exodus database). Same list as the server scan.
const TRACKERS = [['Google Analytics / Firebase Analytics','Lcom/google/firebase/analytics/'],['Google AdMob / Ads','Lcom/google/android/gms/ads/'],['Facebook SDK / Audience Network','Lcom/facebook/ads/'],['AppsFlyer','Lcom/appsflyer/'],['Adjust','Lcom/adjust/sdk/'],['Branch','Lio/branch/'],['Mixpanel','Lcom/mixpanel/android/'],['Flurry','Lcom/flurry/'],['OneSignal','Lcom/onesignal/'],['AppLovin','Lcom/applovin/'],['Unity Ads','Lcom/unity3d/ads/'],['Segment','Lcom/segment/analytics/'],['Amplitude','Lcom/amplitude/']];
const PAGE = 16384, ABI64 = ['arm64-v8a', 'x86_64'];
const MAX_ENTRY = 60 * 1024 * 1024;

const u16 = (d, o) => d.getUint16(o, true), u32 = (d, o) => d.getUint32(o, true);

async function inflate(bytes) {
  if (typeof DecompressionStream !== 'function') throw new Error('Ye browser purana hai (DecompressionStream nahi). Chrome, Edge ya Firefox ka naya version use karo.');
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}

// blob: File or Blob. Returns { entries: Map(name -> entry), read(name) }
export async function openZip(blob) {
  const tailLen = Math.min(blob.size, 66000);
  const tail = new DataView(await blob.slice(blob.size - tailLen).arrayBuffer());
  let eocd = -1;
  for (let i = tailLen - 22; i >= 0; i--) if (u32(tail, i) === 0x06054b50) { eocd = i; break; }
  if (eocd < 0) throw new Error('Ye valid zip/APK file nahi lagti (end record nahi mila). File poori download hui?');
  const count = u16(tail, eocd + 10), cdSize = u32(tail, eocd + 12), cdOff = u32(tail, eocd + 16);
  if (count === 0xffff || cdOff === 0xffffffff) throw new Error('Zip64 files browser mein check nahi hoti. Server se test karo.');
  const cd = new DataView(await blob.slice(cdOff, cdOff + cdSize).arrayBuffer());
  const entries = new Map(); let p = 0;
  for (let n = 0; n < count && p + 46 <= cd.byteLength; n++) {
    if (u32(cd, p) !== 0x02014b50) break;
    const method = u16(cd, p + 10), csize = u32(cd, p + 20), usize = u32(cd, p + 24);
    const nl = u16(cd, p + 28), el = u16(cd, p + 30), cl = u16(cd, p + 32), off = u32(cd, p + 42);
    const name = new TextDecoder().decode(new Uint8Array(cd.buffer, p + 46, nl));
    entries.set(name, { name, method, csize, usize, off });
    p += 46 + nl + el + cl;
  }
  const read = async name => {
    const e = entries.get(name); if (!e) return null;
    if (e.usize > MAX_ENTRY) return null;
    const lh = new DataView(await blob.slice(e.off, e.off + 30).arrayBuffer());
    const start = e.off + 30 + u16(lh, 26) + u16(lh, 28);
    const raw = new Uint8Array(await blob.slice(start, start + e.csize).arrayBuffer());
    return e.method === 0 ? raw : e.method === 8 ? inflate(raw) : null;
  };
  const dataOffset = async name => { const e = entries.get(name); const lh = new DataView(await blob.slice(e.off, e.off + 30).arrayBuffer()); return e.off + 30 + u16(lh, 26) + u16(lh, 28); };
  return { entries, read, blob, dataOffset };
}

// Android binary XML -> tree { tag, attrs, children }
export function parseAxml(buf) {
  const d = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
  if (u16(d, 0) !== 0x0003) throw new Error('AndroidManifest.xml binary format nahi hai');
  let strings = []; const root = { tag: '#root', attrs: {}, children: [] }; const stack = [root];
  let p = 8;
  while (p + 8 <= d.byteLength) {
    const type = u16(d, p), hs = u16(d, p + 2), size = u32(d, p + 4);
    if (size < 8) break;
    if (type === 0x0001) {
      const n = u32(d, p + 8), flags = u32(d, p + 16), sStart = u32(d, p + 20), utf8 = (flags & 0x100) !== 0;
      for (let i = 0; i < n; i++) {
        let o = p + sStart + u32(d, p + hs + i * 4);
        if (utf8) {
          let l = d.getUint8(o++); if (l & 0x80) l = ((l & 0x7f) << 8) | d.getUint8(o++);
          let bl = d.getUint8(o++); if (bl & 0x80) bl = ((bl & 0x7f) << 8) | d.getUint8(o++);
          strings.push(new TextDecoder().decode(new Uint8Array(d.buffer, d.byteOffset + o, bl)));
        } else {
          let l = u16(d, o); o += 2; if (l & 0x8000) { l = ((l & 0x7fff) << 16) | u16(d, o); o += 2; }
          strings.push(new TextDecoder('utf-16le').decode(new Uint8Array(d.buffer, d.byteOffset + o, l * 2)));
        }
      }
    } else if (type === 0x0102) {
      const name = strings[u32(d, p + 20)], cnt = u16(d, p + 28), at = p + 16 + u16(d, p + 24);
      const attrs = {};
      for (let i = 0; i < cnt; i++) {
        const a = at + i * 20, an = strings[u32(d, a + 4)], raw = u32(d, a + 8), dt = d.getUint8(a + 15), data = u32(d, a + 16);
        attrs[an] = raw !== 0xffffffff ? strings[raw] : dt === 0x12 ? data !== 0 : dt === 0x10 || dt === 0x11 ? (data | 0) : dt === 0x01 ? '@ref:' + data.toString(16) : data;
      }
      const el = { tag: name, attrs, children: [] }; stack[stack.length - 1].children.push(el); stack.push(el);
    } else if (type === 0x0103) { if (stack.length > 1) stack.pop(); }
    p += size;
  }
  return root.children[0];
}

// Smallest p_align over PT_LOAD segments of an ELF file; null when it is not a readable ELF.
export function elfMinAlign(b) {
  if (b.length < 64 || b[0] !== 0x7f || b[1] !== 0x45 || b[2] !== 0x4c || b[3] !== 0x46) return null;
  const d = new DataView(b.buffer, b.byteOffset, b.byteLength), is64 = b[4] === 2, le = b[5] === 1;
  try {
    const phoff = is64 ? Number(d.getBigUint64(32, le)) : d.getUint32(28, le), sz = d.getUint16(is64 ? 54 : 42, le), n = d.getUint16(is64 ? 56 : 44, le), al = [];
    for (let i = 0; i < n; i++) {
      const o = phoff + i * sz; if (d.getUint32(o, le) !== 1) continue;
      al.push(is64 ? Number(d.getBigUint64(o + 48, le)) : d.getUint32(o + 28, le));
    }
    return al.length ? Math.min(...al) : null;
  } catch { return null; }
}
const find = (el, tag) => (el ? el.children.filter(c => c.tag === tag) : []);
async function sha256(blob) {
  if (blob.size > 400 * 1024 * 1024 || !crypto.subtle) return '';
  const h = await crypto.subtle.digest('SHA-256', await blob.arrayBuffer());
  return [...new Uint8Array(h)].map(b => b.toString(16).padStart(2, '0')).join('');
}

export async function analyzeApk(file, onStep = () => {}) {
  onStep('Zip padh raha hun');
  let zip = await openZip(file), container = null, innerNames = [];
  if (!zip.entries.has('AndroidManifest.xml')) {
    const apks = [...zip.entries.values()].filter(e => /\.apk$/i.test(e.name));
    if (!apks.length) throw new Error('Is file mein AndroidManifest.xml ya koi .apk nahi mila. Ye Android app file nahi lagti.');
    const base = apks.find(e => /(^|\/)base\.apk$/i.test(e.name)) || apks.sort((a, b) => b.usize - a.usize)[0];
    onStep('Bundle ke andar base APK khol raha hun');
    const bytes = await zip.read(base.name); if (!bytes) throw new Error('Base APK padh nahi saka');
    container = zip; innerNames = apks.map(e => e.name);
    zip = await openZip(new Blob([bytes]));
  }
  onStep('Manifest decode kar raha hun');
  const mb = await zip.read('AndroidManifest.xml'); if (!mb) throw new Error('AndroidManifest.xml padhi nahi ja saki');
  const m = parseAxml(mb); if (!m || m.tag !== 'manifest') throw new Error('Manifest samajh nahi aaya');
  const app = find(m, 'application')[0], sdk = find(m, 'uses-sdk')[0];
  const perms = [...new Set([...find(m, 'uses-permission'), ...find(m, 'uses-permission-sdk-23')].map(x => x.attrs.name).filter(Boolean))].sort();
  const comps = [];
  for (const kind of ['activity', 'activity-alias', 'service', 'receiver', 'provider'])
    for (const c of find(app, kind)) {
      const launcher = find(c, 'intent-filter').some(f => find(f, 'category').some(x => x.attrs.name === 'android.intent.category.LAUNCHER'));
      comps.push({ kind, name: c.attrs.name, exported: c.attrs.exported === true, permission: c.attrs.permission, launcher });
    }
  const names = [...zip.entries.keys()];
  const abis = [...new Set(names.map(n => /^lib\/([^/]+)\//.exec(n)).filter(Boolean).map(x => x[1]))];
  const findings = [];
  const add = (severity, title, fix) => findings.push({ severity, title, fix });
  if (app?.attrs.debuggable === true) add('critical', 'App is debuggable', 'Ship a release build with debuggable=false');
  if (app?.attrs.usesCleartextTraffic === true) add('high', 'Cleartext HTTP traffic is allowed', 'Set usesCleartextTraffic=false and use HTTPS');
  if (app?.attrs.allowBackup !== false) add('medium', 'allowBackup is not disabled', 'Set allowBackup=false or define backup rules');
  for (const c of comps) if (c.exported && !c.permission && !c.launcher) add('medium', `Exported ${c.kind} without permission: ${c.name}`, 'Set exported=false or protect it with a permission');
  const target = sdk?.attrs.targetSdkVersion;
  if (typeof target === 'number' && target < 35) add('medium', `targetSdk ${target} is old`, 'Raise targetSdk; Google Play enforces a recent level');
  const risky = perms.filter(p => DANGEROUS.has(p.split('.').pop()));
  // v3.2: 64-bit support and 16 KB page-size checks for native libraries
  const bad16 = [], badZip = [];
  for (const n of names) {
    const mm = /^lib\/([^/]+)\/[^/]+\.so$/.exec(n); if (!mm || !ABI64.includes(mm[1])) continue;
    if (zip.entries.get(n).method === 0 && (await zip.dataOffset(n)) % PAGE) badZip.push(n);
    const bytes = await zip.read(n), al = bytes ? elfMinAlign(bytes) : null;
    if (al !== null && al < PAGE) bad16.push(`${n} (p_align ${al})`);
  }
  if (abis.length && !abis.some(a => ABI64.includes(a)) && abis.includes('armeabi-v7a')) add('high', 'Only 32-bit native libraries (no arm64-v8a)', 'Ship arm64-v8a libraries: Google Play requires 64-bit support');
  if (bad16.length) add('medium', `${bad16.length} native libs not 16 KB aligned: ` + bad16.slice(0, 4).join(', '), "Rebuild with NDK r28+ (or add -Wl,-z,max-page-size=16384). Google's page-size guide (checked Dec 2026) says Play will block updates that do not support 16 KB pages from 1 Feb 2027 for apps targeting Android 15+");
  if (badZip.length) add('medium', `${badZip.length} uncompressed native libs are not 16 KB aligned inside the zip: ` + badZip.slice(0, 3).join(', '), 'Rebuild with AGP 8.5.1+ or run zipalign -P 16');
  // deep links
  const links = new Map();
  for (const kind of ['activity', 'activity-alias']) for (const c of find(app, kind)) for (const f of find(c, 'intent-filter')) {
    if (!find(f, 'action').some(a => a.attrs.name === 'android.intent.action.VIEW')) continue;
    for (const dt of find(f, 'data')) { const sch = dt.attrs.scheme; if (sch && sch !== 'content' && sch !== 'file') links.set(`${sch}://${dt.attrs.host || '*'}`, f.attrs.autoVerify === true); }
  }
  const deepLinks = [...links].map(([url, autoVerify]) => ({ url, autoVerify })).sort((a, b) => a.url.localeCompare(b.url));
  if (deepLinks.some(l => l.url.startsWith('http://'))) add('medium', 'Deep link accepts plain http://', 'Use https:// app links');
  const unverified = deepLinks.filter(l => /^https?:/.test(l.url) && !l.autoVerify);
  if (unverified.length) add('low', `${unverified.length} web deep links without autoVerify`, 'Add android:autoVerify="true" and publish /.well-known/assetlinks.json so links open the app without a chooser');
  onStep('Secrets dhoond raha hun');
  let scanned = 0; const trackers = new Set();
  for (const n of names) {
    if (!/\.(dex|json|xml|properties|js)$/.test(n)) continue;
    const bytes = await zip.read(n); if (!bytes) continue; scanned++;
    const text = new TextDecoder('latin1').decode(bytes);   // ASCII key patterns only need a byte-per-char view
    if (n.endsWith('.dex')) for (const [label, sig] of TRACKERS) if (text.includes(sig)) trackers.add(label);
    for (const [label, rx] of SECRETS) for (const hit of new Set(text.match(rx) || [])) add('high', `Possible ${label} in ${n}: ${hit.slice(0, 6)}...`, 'Revoke the key and move it server-side');
  }
  onStep('Hash bana raha hun');
  return {
    file: file.name, size: file.size, sha256: await sha256(file), bundle: container ? { parts: innerNames } : null,
    package: m.attrs.package, versionName: m.attrs.versionName, versionCode: m.attrs.versionCode,
    minSdk: sdk?.attrs.minSdkVersion, targetSdk: target, permissions: perms, dangerous: risky,
    components: comps.length, exported: comps.filter(c => c.exported && !c.launcher).length,
    dex: names.filter(n => /^classes\d*\.dex$/.test(n)).length, abis, filesScanned: scanned, findings, trackers: [...trackers].sort(), deepLinks,
  };
}
