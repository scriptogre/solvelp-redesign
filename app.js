/* Prototype only. Scenario switches: ?import (import link), ?staff=0 (hide memory).
   Start and Open are separate here. Real get_app starts and redirects in one step,
   so solve-lp would need a separate start operation for this flow. */
const Q = new URLSearchParams(location.search);
const ME = { email: 'chris@example.com', staff: Q.get('staff') !== '0' };
const IMPORT = Q.has('import')
  ? Q.get('import') || 'https://example.com/share/lesson-7.ipynb'
  : null;
const OWNERS = {
  me: { c: '#8DB2EC', d: '#6A95DB', s: '#E3ECFB', init: 'CT', e: ME.email, status: 'ok' },
  'Jeremy Howard': {
    c: '#F4C08E',
    d: '#E5A468',
    s: '#FCEEDF',
    init: 'JH',
    e: 'jeremy@example.com',
    status: 'ok',
  },
  'Maya Chen': {
    c: '#A3D7BA',
    d: '#79C29A',
    s: '#E3F3EA',
    init: 'MC',
    e: 'maya@example.com',
    status: 'overdrawn',
  },
  'Ola Berg': {
    c: '#EDAEC0',
    d: '#DB8CA4',
    s: '#FBE9EE',
    init: 'OB',
    e: 'ola@example.com',
    status: 'ok',
  },
  'Sam Ruiz': {
    c: '#C9C1EE',
    d: '#A99CE0',
    s: '#EEEBFB',
    init: 'SR',
    e: 'sam@example.com',
    status: 'ok',
  },
};
const RAM_OPTS = [2, 4, 8, 16],
  MAX_MAPS = 10,
  PUB = 'solveit.pub',
  TLD = '.' + PUB;
const RESERVED = [
  'auth',
  'www',
  'api',
  'admin',
  'dev',
  'test',
  'staging',
  'prod',
  'answerai',
  'plash',
  'personal',
  'solveit',
  'share',
];
const WORDS = [
  'quiet',
  'river',
  'builds',
  'amber',
  'falcon',
  'sketches',
  'bright',
  'meadow',
  'solves',
];
let pid = 1;
const clone = (p) => ({ id: p.id, sub: p.sub, port: p.port });
function env(id, name, owner, state, used, ram, ports, people, guests) {
  ports = ports.map((p) => ({ id: pid++, sub: p[0], port: p[1] }));
  return {
    id,
    name,
    owner,
    state,
    used,
    ram: { a: ram, d: ram },
    ports: { a: ports.map(clone), d: ports.map(clone) },
    people,
    guests: { a: guests, d: guests },
  };
}
let envs = [
  env(
    1,
    'thesis-analysis',
    'me',
    'running',
    '12 min ago',
    4,
    [
      ['eager-grove-discovers-csppkf', 6000],
      ['thesis.example.org', 8080],
    ],
    ['Maya Chen'],
    false,
  ),
  env(2, 'personal', 'me', 'stopped', 'yesterday', 4, [], [], false),
  env(
    3,
    'ml-course-fastai-lesson-7-experiments-long-name',
    'me',
    'stopped',
    '3 days ago',
    8,
    [],
    ['Ola Berg', 'Jeremy Howard'],
    true,
  ),
  env(4, 'answerai-onboarding', 'Jeremy Howard', 'running', '1 h ago', 4, [], [], false),
  env(5, 'stats-homework', 'Maya Chen', 'stopped', 'Oct 2', 2, [], [], false),
];

const $ = (s, el = document) => el.querySelector(s);
const esc = (s) =>
  String(s).replace(
    /[&<>"]/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c],
  );
const STATE = {
  running: 'Running',
  stopped: 'Stopped',
  starting: 'Starting',
  restarting: 'Restarting',
  creating: 'Creating',
};
const inCredit = (o) => ['ok', 'low'].includes(OWNERS[o].status);
/* Mirrors instance_btns in ui.py: each gate is separate. */
function can(e) {
  const own = e.owner === 'me',
    credit = inCredit(e.owner),
    personal = e.name === 'personal';
  return {
    own,
    open: credit,
    manage: own && credit,
    download: OWNERS[e.owner].status !== 'delinquent',
    del: own && !personal,
    rename: own && !personal,
  };
}

function brick(owner, w) {
  const o = OWNERS[owner] || OWNERS.me;
  return (
    '<svg width="' +
    w +
    '" height="' +
    Math.round((w * 36) / 44) +
    '" viewBox="0 0 44 36" aria-hidden="true">' +
    '<rect x="11" y="6" width="8" height="8" rx="2" fill="' +
    o.d +
    '"/><rect x="11" y="6" width="8" height="4" rx="2" fill="' +
    o.c +
    '"/>' +
    '<rect x="25" y="6" width="8" height="8" rx="2" fill="' +
    o.d +
    '"/><rect x="25" y="6" width="8" height="4" rx="2" fill="' +
    o.c +
    '"/>' +
    '<rect x="4" y="14" width="36" height="18" rx="5" fill="' +
    o.d +
    '"/><rect x="4" y="12" width="36" height="18" rx="5" fill="' +
    o.c +
    '"/></svg>'
  );
}
const I = (w, d, extra) =>
  '<svg width="' +
  w +
  '" height="' +
  w +
  '" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"' +
  (extra || '') +
  '>' +
  d +
  '</svg>';
const DOTS =
  '<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><circle cx="4" cy="9" r="1.7" fill="currentColor"/><circle cx="9" cy="9" r="1.7" fill="currentColor"/><circle cx="14" cy="9" r="1.7" fill="currentColor"/></svg>';
const ARROW = I(14, '<path d="M6 3h7v7M13 3 4 12"/>');
const PENCIL = I(16, '<path d="M10.5 2.5l3 3L6 13H3v-3z"/>');
const CLOSE = I(16, '<path d="M3 3l10 10M13 3 3 13"/>');
const PLUS = I(13, '<path d="M8 2v12M2 8h12"/>', ' stroke-width="2"');
const DOWN = I(14, '<path d="M8 2.5V11M4.5 7.5 8 11l3.5-3.5M2.5 13.5h11"/>');
const GLOBE = I(
  16,
  '<circle cx="8" cy="8" r="6.2"/><path d="M1.8 8h12.4M8 1.8c1.8 1.9 2.6 4 2.6 6.2S9.8 12.3 8 14.2C6.2 12.3 5.4 10.2 5.4 8S6.2 3.7 8 1.8z"/>',
  ' stroke-width="1.4"',
);
const LOCK = I(
  16,
  '<rect x="3" y="7" width="10" height="7.5" rx="2"/><path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2"/>',
  ' stroke-width="1.4"',
);
const PLAY =
  '<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 1.8v8.4a.6.6 0 0 0 .9.5l6.6-4.2a.6.6 0 0 0 0-1L3.9 1.3a.6.6 0 0 0-.9.5z" fill="currentColor"/></svg>';
const STOP = I(14, '<rect x="3.5" y="3.5" width="9" height="9" rx="2"/>');
const UP = I(18, '<path d="M8 11V2.5M4.5 6 8 2.5 11.5 6M2.5 11v2.5h11V11"/>');
const TRASH = I(
  16,
  '<path d="M2.5 4.5h11M6.5 4.5V3a1 1 0 0 1 1-1h1a1 1 0 0 1 1 1v1.5M4 4.5l.7 8.6a1 1 0 0 0 1 .9h4.6a1 1 0 0 0 1-.9l.7-8.6"/>',
);
const UNDO = I(16, '<path d="M3.5 6.5h6.5a3.5 3.5 0 0 1 0 7H7M6 3.5l-3 3 3 3"/>');
const CHECK = I(16, '<path d="M3 8.5l3.2 3.2L13 4.5"/>', ' stroke-width="2"');
const POWER = I(18, '<path d="M8 2v5.5"/><path d="M4.6 4.3a5 5 0 1 0 6.8 0"/>');
const ENTER = I(
  16,
  '<path d="M9.5 2.5h2.5a1.5 1.5 0 0 1 1.5 1.5v8a1.5 1.5 0 0 1-1.5 1.5H9.5"/><path d="M2.5 8h7.5M7 5l3 3-3 3"/>',
  ' stroke-width="1.8"',
);
const TUNE = I(
  14,
  '<path d="M2.5 4.5h6M12 4.5h1.5M2.5 11.5H4M7.5 11.5h6"/><circle cx="10.2" cy="4.5" r="1.7"/><circle cx="5.8" cy="11.5" r="1.7"/>',
  ' stroke-width="1.5"',
);
const CHEV = I(16, '<path d="M6 3.5 10.5 8 6 12.5"/>');
const COPY = I(
  16,
  '<rect x="5.5" y="5.5" width="8" height="8" rx="2"/><path d="M10.5 5.5V3.5a1 1 0 0 0-1-1h-6a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2"/>',
);
const BOX =
  '<svg width="22" height="22" viewBox="0 0 30 30" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M5 10.5 15 6l10 4.5v10L15 25 5 20.5z"/><path d="M5 10.5 15 15l10-4.5M15 15v10"/></svg>';
const PEOPLE = I(
  16,
  '<circle cx="6" cy="5.5" r="2.3"/><path d="M1.8 13c.5-2.3 2.2-3.6 4.2-3.6s3.7 1.3 4.2 3.6M10.5 3.4a2.2 2.2 0 0 1 0 4.2M12 9.6c1.2.5 2 1.7 2.2 3.4"/>',
);
const LINK = I(
  16,
  '<path d="M6.8 9.2a3 3 0 0 0 4.2 0l2-2a3 3 0 0 0-4.2-4.2l-.9.9M9.2 6.8a3 3 0 0 0-4.2 0l-2 2a3 3 0 0 0 4.2 4.2l.9-.9"/>',
);
const CHIP = I(
  16,
  '<rect x="4" y="4" width="8" height="8" rx="1.5"/><path d="M6.5 1.8V4M9.5 1.8V4M6.5 12v2.2M9.5 12v2.2M1.8 6.5H4M1.8 9.5H4M12 6.5h2.2M12 9.5h2.2"/>',
);
const PLUG = I(18, '<path d="M6 1.8v3M10 1.8v3M4 4.8h8v2.6a4 4 0 0 1-8 0zM8 11.4v2.8"/>');
const SH = (id, icon, label) =>
  '<h3 id="' + id + '"><span class="hi" aria-hidden="true">' + icon + '</span>' + label + '</h3>';
const B = (cls, inner, attrs) =>
  '<button class="btn' +
  (cls ? ' ' + cls : '') +
  '"' +
  (attrs || '') +
  '><span class="f">' +
  inner +
  '</span></button>';

function planBrick(w, col) {
  const d =
    'fill="none" stroke="' + (col || '#2F6FDB') + '" stroke-width="1.3" stroke-dasharray="3 2.4"';
  return (
    '<svg width="' +
    w +
    '" height="' +
    Math.round((w * 36) / 44) +
    '" viewBox="0 0 44 36" aria-hidden="true"><rect x="11.6" y="6.6" width="6.8" height="6" rx="2" ' +
    d +
    '/><rect x="25.6" y="6.6" width="6.8" height="6" rx="2" ' +
    d +
    '/><rect x="4.7" y="12.7" width="34.6" height="17.6" rx="5" ' +
    d +
    '/></svg>'
  );
}
function powerKey(e, c, mini) {
  const run = e.state === 'running',
    busy = e.state === 'starting' || e.state === 'restarting',
    off = e.state === 'creating' || !c.open;
  const label = busy ? 'Starting' : run ? 'Turn off' : 'Turn on';
  const why = !c.open
    ? c.own
      ? 'Top up credits to use it'
      : 'Owner needs to top up credits'
    : label;
  return (
    '<button class="pwr' +
    (mini ? ' mini' : '') +
    '"' +
    (mini ? '' : ' id="pw"') +
    ' data-power aria-label="' +
    label +
    (mini ? ' ' + esc(e.name) : '') +
    '" title="' +
    why +
    '" aria-pressed="' +
    (run || busy) +
    '"' +
    (busy ? ' aria-busy="true"' : '') +
    (off ? ' disabled' : '') +
    '><i><b class="led"></b>' +
    POWER +
    '</i></button>'
  );
}
const isBusy = (e) => e.state === 'starting' || e.state === 'restarting';
function face(e, w) {
  if (e.state === 'creating') return planBrick(w);
  return e.state === 'stopped' ? planBrick(w, OWNERS[e.owner].d) : brick(e.owner, w);
}
/* One slot per row. Turn on swaps the power key for a dashed Enter plan that
   fills while starting, then rises into the built Enter key. */
let rowSeen = {};


/* pending = draft differs from what is running; all of it applies on start */
function diff(e) {
  const A = new Map(e.ports.a.map((p) => [p.id, p])),
    D = new Set(e.ports.d.map((p) => p.id));
  const rows = [];
  let n = 0;
  e.ports.d.forEach((p) => {
    const o = A.get(p.id);
    if (!o) {
      rows.push({ p, kind: 'added' });
      n++;
    } else if (o.sub !== p.sub || o.port !== p.port) {
      rows.push({ p, o, kind: 'changed' });
      n++;
    } else rows.push({ p, kind: 'active' });
  });
  e.ports.a.forEach((o) => {
    if (!D.has(o.id)) {
      rows.push({ p: o, kind: 'removed' });
      n++;
    }
  });
  if (e.ram.a !== e.ram.d) n++;
  if (e.guests.a !== e.guests.d) n++;
  return { rows, n };
}
function apply(e) {
  e.ports.a = e.ports.d.map(clone);
  e.ram.a = e.ram.d;
  e.guests.a = e.guests.d;
}
function discard(e) {
  e.ports.d = e.ports.a.map(clone);
  e.ram.d = e.ram.a;
  e.guests.d = e.guests.a;
}
const isCustom = (s) => s.includes('.');
const addr = (s) => (isCustom(s) ? s : s + TLD);
const urlHTML = (s) => (isCustom(s) ? esc(s) : esc(s) + '<span class="tld">' + TLD + '</span>');
const dnsHTML = '<p class="dns" id="m-dns">Needs a DNS CNAME to <code>' + PUB + '</code></p>';

let dnsOpen = null,
  cur = null,
  confirmOpen = false,
  renaming = false,
  edit = null,
  invite = { v: '', err: '' };
const panel = $('#panel'),
  scrim = $('#scrim');

function statusHTML(e, c) {
  const owner = c.own ? '' : '<span aria-hidden="true">·</span><span>' + esc(e.owner) + '</span>';
  return (
    '<div class="pstat"><span class="lamp ' +
    e.state +
    '">' +
    STATE[e.state] +
    '</span>' +
    owner +
    '</div>'
  );
}
let shown = {};
/* Header circuit: power key, wire, the instance brick, wire, Enter key. */
/* Quiet line under the name: owner (if shared) and when it was last used. */
function metaHTML(e, c) {
  const bits = [];
  if (!c.own) bits.push('<span>Shared by ' + esc(e.owner) + '</span>');
  bits.push(
    '<span>' + (e.used === 'never' ? 'Never used' : 'Last used ' + esc(e.used)) + '</span>',
  );
  return '<p class="pown">' + bits.join('<span class="dot" aria-hidden="true">·</span>') + '</p>';
}
function rigHTML(e, c) {
  const run = e.state === 'running',
    busy = e.state === 'starting' || e.state === 'restarting';
  const prev = shown[e.id];
  shown[e.id] = e.state;
  const fx =
    prev === 'running' && e.state === 'stopped'
      ? ' drain'
      : run && (prev === 'starting' || prev === 'restarting')
        ? ' built'
        : '';
  const live = run && c.open;
  const okey =
    '<button id="ok" class="okey life' +
    (live ? '' : ' plan') +
    (busy ? ' wait' : '') +
    '"' +
    (live
      ? ' data-open aria-label="Open ' + esc(e.name) + '"'
      : busy
        ? ' aria-disabled="true" aria-label="Starting"'
        : ' disabled title="Turn it on first" aria-label="Open (turn it on first)"') +
    '><i><span class="fill"></span>' +
    ENTER +
    '</i></button>';
  return (
    '<section class="rig' +
    fx +
    '" data-state="' +
    e.state +
    '" aria-label="Power and open">' +
    '<span class="pctl">' +
    powerKey(e, c, false) +
    '<label class="pcap" for="pw" aria-hidden="true">' +
    (busy ? 'Starting…' : run ? 'Turn off' : 'Turn on') +
    '</label></span>' +
    '<span class="cable"><span class="lamp wlab ' +
    e.state +
    '" role="status">' +
    STATE[e.state] +
    '</span><i aria-hidden="true"></i></span>' +
    '<span class="pctl go">' +
    okey +
    '<label class="pcap ocap" for="ok" aria-hidden="true">Open</label></span></section>'
  );
}
function heroHTML(e, c) {
  if (!c.open)
    return (
      '<p class="block">' +
      (c.own
        ? 'Top up your credits to use it again.'
        : esc(e.owner) + ' needs to top up credits before it can start.') +
      '</p>'
    );
  if (IMPORT && e.state === 'running')
    return (
      '<a class="importlink" href="#" data-import>' +
      UP +
      '<span>Import <b>' +
      esc(IMPORT.split('/').pop()) +
      '</b></span></a>'
    );
  return '';
}
function personHTML(name, sub, end, owner) {
  const o = OWNERS[name];
  return (
    '<li class="person"><span class="pav" style="background:' +
    o.c +
    '">' +
    o.init +
    '</span><span class="who"><span class="nm">' +
    (name === 'me' ? 'You' : esc(name)) +
    (owner ? '<span class="role">· Owner</span>' : '') +
    '</span><small>' +
    esc(sub) +
    '</small></span>' +
    (end || '') +
    '</li>'
  );
}
/* IS_INSECURE skips sign-in in SolveIt. Named people still see it on their
   dashboard and can start, stop and download it, so the list stays. */
function accessHTML(e, c) {
  if (!c.manage)
    return (
      '<section class="psec" aria-labelledby="ac-h"><div class="sh">' +
      SH('ac-h', PEOPLE, 'Owner') +
      '</div><ul class="people">' +
      personHTML(e.owner, c.own ? ME.email : 'Pays for usage and manages access', '', true) +
      '</ul></section>'
    );
  /* Named access (user_instance) and guest access (IS_INSECURE) are independent. */
  const pub = e.guests.d;
  return (
    '<section class="psec" aria-labelledby="ac-h"><div class="sh">' +
    SH('ac-h', PEOPLE, 'Access') +
    '</div><p class="lead">People you add can open, start and stop it.</p>' +
    '<ul class="people">' +
    personHTML('me', ME.email, '', true) +
    e.people
      .map((n, i) =>
        personHTML(
          n,
          OWNERS[n].e,
          B(
            'sm ghost tert warn rmv',
            'Remove',
            ' data-remove="' + i + '" aria-label="Remove ' + esc(n) + '"',
          ),
        ),
      )
      .join('') +
    '</ul>' +
    '<form class="invite" data-invite novalidate><label class="sr" for="inv">Add people by email</label><input id="inv" type="email" value="' +
    esc(invite.v) +
    '" placeholder="Add people by email" autocomplete="off"' +
    (invite.err ? ' aria-invalid="true" aria-describedby="inv-e"' : '') +
    '>' +
    B('sm blue', 'Add', '') +
    '</form>' +
    (invite.err ? '<p class="err" id="inv-e" role="alert">' + esc(invite.err) + '</p>' : '') +
    '<div class="guest' +
    (pub ? ' pub' : '') +
    '"><span class="pav">' +
    GLOBE +
    '</span><label class="who" for="ga">Guest link<small id="ga-d">' +
    (pub ? 'Anyone with the link can open it' : 'Only the people above') +
    '</small></label>' +
    '<span class="sw"><input type="checkbox" role="switch" class="switch" id="ga" aria-describedby="ga-d"' +
    (pub ? ' checked' : '') +
    '><i><b></b></i></span></div></section>'
  );
}
function portsHTML(e) {
  const { rows } = diff(e),
    isNew = edit && edit.id === 'new';
  /* SolveIT always listens on 5001 (solve_lp core.py). Shown first, fixed. */
  const solve =
    '<li class="map solve"><span class="pport lit" aria-hidden="true">5001</span><span class="wire" aria-hidden="true"></span>' +
    '<span class="url"><b class="who-app">Solveit</b><span class="addr">' +
    esc(slug(e.name)) +
    '.solve.it.com</span><span class="sr">, port 5001, always on</span></span>' +
    '<span class="macts"><span class="lockd" title="Solveit always uses port 5001">' +
    LOCK +
    '</span></span></li>';
  const items = rows
    .map((r) => {
      const p = r.p;
      if (edit && edit.id === p.id) return '<li class="map editing">' + formHTML() + '</li>';
      const a = esc(addr(p.sub)),
        rm = r.kind === 'removed';
      const act = rm
        ? '<button class="tert icon" data-undo="' +
          p.id +
          '" aria-label="Undo remove ' +
          a +
          '">' +
          UNDO +
          '</button>'
        : '<button class="tert icon" data-edit="' +
          p.id +
          '" aria-label="Edit ' +
          a +
          '">' +
          PENCIL +
          '</button><button class="tert warn icon del" data-rmmap="' +
          p.id +
          '" aria-label="Remove ' +
          a +
          '">' +
          TRASH +
          '</button>';
      const st = r.kind === 'active' ? '' : ', ' + r.kind + ', applies on restart';
      return (
        '<li class="map ' +
        r.kind +
        '" data-map="' +
        p.id +
        '"><span class="pport mport"><span class="sr">port </span>' +
        p.port +
        '</span><span class="wire" aria-hidden="true"></span>' +
        '<span class="url" title="' +
        a +
        '"><a href="https://' +
        a +
        '" target="_blank" rel="noopener" data-visit>' +
        urlHTML(p.sub) +
        '</a>' +
        (st ? '<span class="sr">' + st + '</span>' : '') +
        '</span><span class="macts">' +
        act +
        '</span></li>'
      );
    })
    .join('');
  let h =
    '<div class="mhd" aria-hidden="true"><span>Port</span><span></span><span>Web address</span></div><ul class="maps">' +
    solve +
    items +
    (isNew ? '<li class="map editing">' + formHTML() + '</li>' : '') +
    '</ul>';
  if (!edit)
    h += B(
      'sm ghost tert addmap',
      PLUS + 'Publish an app',
      ' data-addmap' + (e.ports.d.length >= MAX_MAPS ? ' disabled' : ''),
    );
  return h;
}
function formHTML() {
  const f = edit.field,
    cu = isCustom(edit.sub);
  return (
    '<form class="mrow mapform" data-mapform novalidate>' +
    '<span class="field port"' +
    (f === 'port' ? ' aria-invalid="true"' : '') +
    '><label class="sr" for="m-port">Port</label><input id="m-port" value="' +
    esc(edit.port) +
    '" inputmode="numeric" placeholder="6000" autocomplete="off" aria-describedby="m-err"></span>' +
    '<span class="wire" aria-hidden="true"></span>' +
    '<span class="field"' +
    (f === 'sub' ? ' aria-invalid="true"' : '') +
    '><label class="sr" for="m-sub">Web address</label><input id="m-sub" value="' +
    esc(edit.sub) +
    '" placeholder="my-cool-app" autocomplete="off" autocapitalize="off" spellcheck="false" aria-describedby="m-err m-dns"><span class="tld"' +
    (cu ? ' hidden' : '') +
    '>' +
    TLD +
    '</span></span>' +
    '<span class="macts"><button class="tert icon" type="button" data-cancelmap aria-label="Cancel">' +
    CLOSE +
    '</button><button class="tert icon ok" aria-label="Save">' +
    CHECK +
    '</button></span>' +
    (edit.err ? '<p class="err" id="m-err" role="alert">' + esc(edit.err) + '</p>' : '') +
    '<p class="dns" id="m-dns"' +
    (cu ? '' : ' hidden') +
    '>Point a CNAME record to <code>' +
    PUB +
    '</code></p></form>'
  );
}
const slug = (s) =>
  s
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');

/* Native radios provide keyboard selection. */
function ramHTML(e) {
  const moving = e.ram.a !== e.ram.d;
  return (
    '<fieldset class="ram" aria-labelledby="ram-h">' +
    RAM_OPTS.map((v) => {
      const k = moving ? (v === e.ram.d ? ' next' : v === e.ram.a ? ' was' : '') : '';
      return (
        '<label class="rk' +
        k +
        '"><input type="radio" name="ram" value="' +
        v +
        '"' +
        (e.ram.d === v ? ' checked' : '') +
        '>' +
        '<span class="rkf"><span class="num">' +
        v +
        '<small>GB</small></span></span></label>'
      );
    }).join('') +
    '</fieldset>'
  );
}
function settingsHTML(e) {
  const n = e.ports.d.length;
  let h =
    '<section class="psec" aria-labelledby="pt-h"><div class="sh">' +
    SH('pt-h', LINK, 'Published apps') +
    '' +
    (n >= MAX_MAPS - 2 ? '<span class="v">' + n + ' of ' + MAX_MAPS + '</span>' : '') +
    '</div>' +
    '<p class="lead">Give apps on ports 6000–9999 a web address.</p>' +
    portsHTML(e) +
    '</section>';
  if (ME.staff)
    h +=
      '<section class="psec" aria-labelledby="ram-h"><div class="sh">' +
      SH('ram-h', CHIP, 'Memory') +
      '' +
      (e.ram.a !== e.ram.d
        ? '<span class="v">' + e.ram.a + ' GB → <b>' + e.ram.d + ' GB</b></span>'
        : '') +
      '</div><p class="lead">Changes apply when the instance restarts.</p>' +
      ramHTML(e) +
      '</section>';
  return h;
}

function pendingHTML(e, c, d) {
  if (!c.manage || !d.n || e.state === 'restarting' || e.state === 'starting') return '';
  const running = e.state === 'running';
  return (
    '<div class="pending"><div class="pending-summary" role="status"><b>' +
    d.n +
    ' change' +
    (d.n > 1 ? 's' : '') +
    '</b><small>' +
    (running ? 'Applies on restart' : 'Applies on start') +
    '</small></div>' +
    '<div class="pending-actions">' +
    B('sm', 'Discard', ' data-discard') +
    B(
      'sm primary',
      running ? 'Restart &amp; Apply' : 'Start &amp; Apply',
      running ? ' data-restart' : ' data-start',
    ) +
    '</div></div>'
  );
}
function syncPending() {
  const e = cur,
    h = pendingHTML(e, can(e), diff(e)),
    old = $('.pending', panel);
  if (old) {
    if (h) old.outerHTML = h;
    else old.remove();
  } else if (h) panel.insertAdjacentHTML('beforeend', h);
}
function syncRam() {
  const e = cur,
    mv = e.ram.a !== e.ram.d;
  panel.querySelectorAll('.rk').forEach((l) => {
    const v = +$('input', l).value;
    l.classList.toggle('next', mv && v === e.ram.d);
    l.classList.toggle('was', mv && v === e.ram.a);
  });
  const sh = $('#ram-h', panel).parentNode;
  let v = $('.v', sh);
  if (mv) {
    if (!v) {
      v = document.createElement('span');
      v.className = 'v';
      sh.append(v);
    }
    v.innerHTML = e.ram.a + ' GB → <b>' + e.ram.d + ' GB</b>';
  } else if (v) v.remove();
}
function drawPanel(focus) {
  const e = cur,
    c = can(e),
    o = OWNERS[e.owner],
    d = diff(e);
  const sc = $('.pbody', panel) ? $('.pbody', panel).scrollTop : 0;
  const title = renaming
    ? '<label class="sr" for="rn">Instance name</label><input id="rn" value="' +
      esc(e.name) +
      '" maxlength="60">'
    : '<h2 id="p-name" title="' +
      esc(e.name) +
      '">' +
      esc(e.name) +
      '</h2>' +
      (c.rename
        ? '<button class="tert icon sm" data-rename aria-label="Rename">' + PENCIL + '</button>'
        : '');
  panel.style.setProperty('--c', o.c);
  panel.style.setProperty('--cd', o.d);
  panel.style.setProperty('--cs', o.s);
  panel.innerHTML =
    '<div class="phead head-plate" data-state="' +
    e.state +
    '"><span class="hbrick" aria-hidden="true">' +
    face(e, 40) +
    '</span><div class="ptitle">' +
    title +
    '</div><button class="tert icon" data-close aria-label="Close">' +
    CLOSE +
    '</button>' +
    metaHTML(e, c) +
    rigHTML(e, c) +
    '</div>' +
    '<div class="pbody">' +
    heroHTML(e, c) +
    accessHTML(e, c) +
    (c.manage ? settingsHTML(e) : '') +
    (c.download || c.del
      ? '<section class="zone" aria-label="Instance actions">' +
        (c.download
          ? B(
              'ghost full dlbtn',
              DOWN +
                '<span class="download-text">Download instance</span><span class="bar"></span>',
              ' data-dl title="' +
                esc(e.name) +
                '.tar.gz" aria-label="Download ' +
                esc(e.name) +
                '.tar.gz"',
            )
          : '') +
        (c.del
          ? '<div>' +
            (confirmOpen
              ? '<div class="confirm" role="group" aria-labelledby="dc-h"><div class="ch"><span class="cic">' +
                TRASH +
                '</span><div><h3 id="dc-h">Delete this instance?</h3><p>Its files are removed for everyone. This can\'t be undone.</p></div></div>' +
                '<div class="cfield"><label for="dc">Type <code>' +
                esc(e.name) +
                '</code> to confirm</label><input id="dc" autocomplete="off" spellcheck="false" autocapitalize="off"></div>' +
                '<div class="cacts">' +
                B('', 'Cancel', ' data-delcancel') +
                B('destroy', TRASH + 'Delete forever', ' data-delgo disabled') +
                '</div></div>'
              : B(
                  'ghost red full',
                  TRASH + 'Delete instance…',
                  ' data-del aria-expanded="false"',
                )) +
            '</div>'
          : '') +
        '</section>'
      : '') +
    '</div>' +
    pendingHTML(e, c, d);
  $('.pbody', panel).scrollTop = sc;
  if (renaming) {
    const i = $('#rn');
    i.focus();
    i.select();
  } else if (focus) {
    const f = $(focus, panel);
    f && f.focus();
  }
}
const focusHome = () =>
  (
    $('.go .life:not([aria-disabled],:disabled)', panel) ||
    $('#pw:not(:disabled)', panel) ||
    $('[data-close]', panel)
  ).focus();
function openPanel(id) {
  cur = envs.find((e) => e.id == id);
  shown[cur.id] = cur.state;
  confirmOpen = false;
  renaming = false;
  edit = null;
  invite = { v: '', err: '' };
  panel.hidden = false;
  drawPanel();
  $('.pbody', panel).scrollTop = 0;
  requestAnimationFrame(() => {
    panel.classList.add('open');
    scrim.classList.add('open');
    focusHome();
  });
}
function hidePanel() {
  panel.classList.remove('open');
  scrim.classList.remove('open');
  setTimeout(() => {
    if (!cur) panel.hidden = true;
  }, 230);
}
function closePanel() {
  const id = cur && cur.id;
  cur = null;
  hidePanel();
  const b = id && document.querySelector('.row[data-id="' + id + '"] [data-manage]');
  b && b.focus();
}
/* New instance: a dashed row in Yours, built in place */
let draft = null,
  justMade = null,
  placed = null;
function say(m) {
  const l = $('#live');
  l.textContent = '';
  setTimeout(() => (l.textContent = m), 30);
}
function drawMsg() {
  const i = $('#nn'),
    m = $('#nn-m'),
    n = draft.name.trim();
  const dup = n && envs.some((e) => e.owner === 'me' && e.name === n);
  m.textContent = draft.err || (dup ? 'You already have one with this name.' : '');
  m.className = 'dmsg' + (draft.err ? ' err' : '');
  draft.err ? i.setAttribute('aria-invalid', 'true') : i.removeAttribute('aria-invalid');
}
function openDraft() {
  justMade = null;
  if (!draft) {
    draft = { name: '', err: '' };
  }
  const i = $('#nn');
  i.focus();
  i.scrollIntoView({ block: 'nearest' });
}
function cancelDraft() {
  draft = null;
  $('[data-new]').focus();
}
function submitCreate() {
  const n = $('#nn').value.trim();
  if (!n) {
    draft.name = '';
    draft.err = 'Give it a name first.';
    drawMsg();
    $('#nn').focus();
    return;
  }
  const id = Math.max(0, ...envs.map((e) => e.id)) + 1,
    e = env(id, n, 'me', 'creating', 'never', 4, [], [], false);
  envs.unshift(e);
  draft = null;
  document.querySelector('.row[data-id="' + id + '"]').focus();
  say('Creating ' + n);
  setTimeout(() => {
    if (!envs.includes(e)) return;
    e.state = 'stopped';
    justMade = id;
    placed = id;
    placed = null;
    const o = document.querySelector('.row[data-id="' + id + '"] .life');
    if (
      !cur &&
      (!document.activeElement ||
        document.activeElement === document.body ||
        document.activeElement.matches('.row[data-id="' + id + '"]'))
    )
      o && o.focus();
    say('Created ' + n + '. Start it when you are ready.');
  }, 1600);
}
function toast(m) {
  const t = $('#toast');
  t.textContent = m;
  t.classList.add('show');
  clearTimeout(t._t);
  t._t = setTimeout(() => t.classList.remove('show'), 2000);
}
function commitRename() {
  const v = $('#rn').value.trim();
  if (v) cur.name = v;
  renaming = false;
  drawPanel('[data-rename]');
}
/* Keeps focus on the lifecycle button while its label changes. */
function refresh(focus) {
  if (cur) drawPanel(focus);
}
function suggestSub() {
  const w = () => WORDS[Math.floor(Math.random() * WORDS.length)];
  return w() + '-' + w() + '-' + Math.random().toString(36).slice(2, 8);
}

/* Mirrors validate_port_mapping in ui.py. */
function validate(e) {
  const sub = $('#m-sub').value.trim().toLowerCase().replace(/\.$/, '').replace(TLD, ''),
    ps = $('#m-port').value.trim();
  edit.sub = sub;
  edit.port = ps;
  if (isCustom(sub)) {
    if (!/^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+$/.test(sub))
      return ['sub', 'Use a full domain, like mycoolsite.com.'];
    if (sub === PUB || sub.endsWith(TLD)) return ['sub', 'Domains under ' + PUB + ' are reserved.'];
  } else {
    if (RESERVED.includes(sub)) return ['sub', '"' + sub + '" is reserved.'];
    if (!/^[a-z][a-z0-9]{0,14}(-[a-z0-9]{1,15}){2,3}$/.test(sub))
      return ['sub', 'Use 3 or 4 words joined by hyphens, like my-cool-app.'];
  }
  if (!/^\d+$/.test(ps) || +ps < 6000 || +ps > 9999)
    return ['port', 'Choose a port from 6000 to 9999.'];
  if (envs.some((x) => x.ports.a.concat(x.ports.d).some((p) => p.sub === sub && p.id !== edit.id)))
    return ['sub', 'That address is already taken.'];
  if (e.ports.d.some((p) => p.port === +ps && p.id !== edit.id))
    return ['port', 'Port ' + ps + ' already has an address here.'];
  if (edit.id === 'new' && e.ports.d.length >= MAX_MAPS)
    return ['sub', 'You can add up to ' + MAX_MAPS + ' addresses.'];
  return null;
}
function copyText(s) {
  (navigator.clipboard ? navigator.clipboard.writeText(s) : Promise.reject())
    .catch(() => {})
    .finally(() => toast('Copied ' + s));
}

document.addEventListener('click', (ev) => {
  const t = ev.target.closest('button,a,.scrim');
  if (!t) return;
  const rowEl = t.closest('.row'),
    target = rowEl ? envs.find((x) => x.id == rowEl.dataset.id) : cur;
  if (t.matches('[data-manage]')) return openPanel(rowEl.dataset.id);
  if (t.matches('[data-new]')) return openDraft();
  if (t.matches('[data-dcancel]')) return cancelDraft();
  if (t.matches('[data-dcreate]')) return submitCreate();
  if (t === scrim || t.matches('[data-close]')) return closePanel();
  if (!cur) return;
  const e = cur;
  if (t.matches('[data-import]')) {
    ev.preventDefault();
    toast('Importing ' + IMPORT.split('/').pop() + ' into ' + e.name);
    return;
  }
  if (t.matches('[data-rename]')) {
    renaming = true;
    return drawPanel();
  }
  if (t.matches('[data-stop]')) {
    e.state = 'stopped';
    refresh('.go .life');
    toast('Stopped ' + e.name);
    return;
  }
  if (t.matches('[data-copy]')) return copyText(t.dataset.copy);
  if (t.matches('[data-dns]')) {
    const id = t.dataset.dns;
    dnsOpen = dnsOpen === id ? null : id;
    return drawPanel('[data-dns="' + id + '"]');
  }
  if (t.matches('[data-edit]')) {
    const p = e.ports.d.find((x) => x.id == t.dataset.edit);
    edit = { id: p.id, sub: p.sub, port: String(p.port) };
    return drawPanel('#m-sub');
  }
  if (t.matches('[data-addmap]')) {
    edit = { id: 'new', sub: suggestSub(), port: '' };
    return drawPanel('#m-port');
  }
  if (t.matches('[data-cancelmap]')) {
    const id = edit.id;
    edit = null;
    return drawPanel(id === 'new' ? '[data-addmap]' : '[data-edit="' + id + '"]');
  }
  if (t.matches('[data-visit]')) {
    ev.preventDefault();
    toast('Opening ' + t.textContent);
    return;
  }
  if (t.matches('[data-rmmap]')) {
    const id = +t.dataset.rmmap;
    e.ports.d = e.ports.d.filter((p) => p.id !== id);
    edit = null;
    return refresh(
      e.ports.a.some((p) => p.id === id) ? '[data-undo="' + id + '"]' : '[data-addmap]',
    );
  }
  if (t.matches('[data-undo]')) {
    const o = e.ports.a.find((p) => p.id == t.dataset.undo);
    e.ports.d.push(clone(o));
    return refresh('[data-edit="' + o.id + '"]');
  }
  if (t.matches('[data-discard]')) {
    discard(e);
    edit = null;
    return drawPanel('.go .life');
  }
  if (t.matches('[data-restart]')) {
    e.state = 'restarting';
    edit = null;
    refresh('.go .life');
    setTimeout(() => {
      apply(e);
      e.state = 'running';
      refresh(cur === e && !panel.contains(document.activeElement) ? '.go .life' : null);
      toast('Restarted ' + e.name);
    }, 1400);
    return;
  }
  if (t.matches('[data-dl]')) {
    if (t.classList.contains('busy')) return;
    if (!inCredit(e.owner)) return toast('Owner needs to top up their account.');
    const l = $('.download-text', t);
    t.classList.add('busy');
    t.setAttribute('aria-busy', 'true');
    l.textContent = 'Preparing…';
    setTimeout(() => {
      t.classList.remove('busy');
      t.removeAttribute('aria-busy');
      l.textContent = 'Download instance';
    }, 1700);
    return;
  }
  if (t.matches('[data-remove]')) {
    const n = e.people.splice(+t.dataset.remove, 1)[0];
    invite = { v: '', err: '' };
    drawPanel('#inv');
    toast('Removed ' + n);
    return;
  }
  if (t.matches('[data-del]')) {
    confirmOpen = !confirmOpen;
    return drawPanel(confirmOpen ? '#dc' : '[data-del]');
  }
  if (t.matches('[data-delcancel]')) {
    confirmOpen = false;
    return drawPanel('[data-del]');
  }
  if (t.matches('[data-delgo]')) {
    const n = e.name;
    envs = envs.filter((x) => x !== e);
    cur = null;
    hidePanel();
    $('main h1').focus();
    toast('Deleted ' + n);
    return;
  }
});
document.addEventListener('change', (ev) => {
  if (!cur) return;
  if (ev.target.name === 'ram') {
    cur.ram.d = +ev.target.value;
    syncRam();
    return syncPending();
  }
  if (ev.target.id === 'ga') {
    cur.guests.d = ev.target.checked;
    ev.target.closest('.guest').classList.toggle('pub', cur.guests.d);
    $('#ga-d').textContent = cur.guests.d
      ? 'Anyone with the link can open it'
      : 'Only the people above';
    return syncPending();
  }
});
document.addEventListener('submit', (ev) => {
  ev.preventDefault();
  if (ev.target.matches('[data-invite]')) {
    const v = $('#inv').value.trim().toLowerCase(),
      name = Object.keys(OWNERS).find((k) => OWNERS[k].e === v);
    invite = { v, err: '' };
    if (!v) invite.err = 'Type an email address.';
    else if (!name) invite.err = 'No Solveit account uses this email.';
    else if (name === 'me' || cur.people.includes(name)) invite.err = 'They already have access.';
    if (invite.err) return drawPanel('#inv');
    cur.people.push(name);
    invite = { v: '', err: '' };
    drawPanel('#inv');
    toast('Added ' + name);
    return;
  }
  if (ev.target.matches('[data-mapform]')) {
    const e = cur,
      bad = validate(e);
    if (bad) {
      edit.field = bad[0];
      edit.err = bad[1];
      return drawPanel(bad[0] === 'sub' ? '#m-sub' : '#m-port');
    }
    let id = edit.id;
    if (id === 'new') {
      id = pid++;
      e.ports.d.push({ id, sub: edit.sub, port: +edit.port });
    } else {
      const p = e.ports.d.find((x) => x.id === id);
      p.sub = edit.sub;
      p.port = +edit.port;
    }
    edit = null;
    refresh('[data-edit="' + id + '"]');
  }
});
document.addEventListener('input', (ev) => {
  const id = ev.target.id;
  if (id === 'nn' && draft) {
    draft.name = ev.target.value;
    draft.err = '';
    drawMsg();
    return;
  }
  if (id === 'dc') $('[data-delgo]', panel).disabled = ev.target.value.trim() !== cur.name;
  if (id === 'inv') invite.v = ev.target.value;
  if ((id === 'm-sub' || id === 'm-port') && edit && edit.err) {
    edit.err = '';
    edit.field = null;
    $('#m-err') && $('#m-err').remove();
    panel
      .querySelectorAll('.mapform [aria-invalid]')
      .forEach((x) => x.removeAttribute('aria-invalid'));
  }
  if (id === 'm-sub') {
    const cu = isCustom(ev.target.value.trim().replace(/\.$/, ''));
    $('.mapform .tld').hidden = cu;
    $('#m-dns').hidden = !cu;
  }
});
/* Account menu: avatar button toggles it; arrows move, Escape closes. */
const acct = $('#acct'),
  menu = $('#acctmenu'),
  items = () => [...menu.querySelectorAll('[role=menuitem]')];
function setMenu(open, focusFirst) {
  menu.hidden = !open;
  acct.setAttribute('aria-expanded', open);
  if (open && focusFirst) items()[0].focus();
}
acct.addEventListener('click', () => setMenu(menu.hidden, true));
document.addEventListener('pointerdown', (ev) => {
  if (!menu.hidden && !ev.target.closest('.acctwrap')) setMenu(false);
});
document.addEventListener(
  'keydown',
  (ev) => {
    if (menu.hidden) return;
    const l = items(),
      i = l.indexOf(document.activeElement);
    if (ev.key === 'Escape') {
      ev.preventDefault();
      ev.stopImmediatePropagation();
      setMenu(false);
      acct.focus();
    } else if (ev.key === 'ArrowDown') {
      ev.preventDefault();
      l[(i + 1) % l.length].focus();
    } else if (ev.key === 'ArrowUp') {
      ev.preventDefault();
      l[(i - 1 + l.length) % l.length].focus();
    } else if (ev.key === 'Home') {
      ev.preventDefault();
      l[0].focus();
    } else if (ev.key === 'End') {
      ev.preventDefault();
      l.at(-1).focus();
    } else if (ev.key === 'Tab') setMenu(false);
  },
  true,
);
document.addEventListener('keydown', (ev) => {
  if (ev.target.id === 'rn') {
    if (ev.key === 'Enter') {
      ev.preventDefault();
      commitRename();
    }
    if (ev.key === 'Escape') {
      renaming = false;
      drawPanel('[data-rename]');
    }
    return;
  }
  if (ev.key === 'Escape' && edit && ev.target.closest('.mapform')) {
    const id = edit.id;
    edit = null;
    return drawPanel(id === 'new' ? '[data-addmap]' : '[data-edit="' + id + '"]');
  }
  if (ev.target.id === 'nn') {
    if (ev.key === 'Enter') {
      ev.preventDefault();
      submitCreate();
    }
    if (ev.key === 'Escape') {
      ev.preventDefault();
      cancelDraft();
    }
    return;
  }
  if (ev.key === 'Escape' && cur) return closePanel();
  if (ev.key === 'Tab' && cur) {
    const f = [...panel.querySelectorAll('button:not(:disabled),a,input,select')].filter(
      (x) => x.getClientRects().length && x.tabIndex >= 0 && !(x.type === 'radio' && !x.checked),
    );
    if (!f.length) return;
    if (ev.shiftKey && document.activeElement === f[0]) {
      ev.preventDefault();
      f.at(-1).focus();
    } else if (!ev.shiftKey && document.activeElement === f.at(-1)) {
      ev.preventDefault();
      f[0].focus();
    }
  }
});
document.addEventListener('focusout', (ev) => {
  if (ev.target.id === 'rn')
    setTimeout(() => {
      if (renaming && document.activeElement && document.activeElement.id !== 'rn') commitRename();
    }, 0);
});

/* Billing. Limits mirror the backend: one-off $10-100, trigger $1-100,
   auto amount $5-500, monthly cap $5-1000 or none. */
const BILL = {
  bal: 24.6,
  auto: { on: true, below: 5, add: 20, cap: '' },
  hist: [
    { d: 'Oct 14', m: 'Auto top-up', a: 20 },
    { d: 'Sep 30', m: 'Added credits', a: 25 },
    { d: 'Sep 21', m: 'Auto top-up', a: 20 },
    { d: 'Sep 3', m: 'Welcome credit', a: 3 },
  ],
};
const money = (v) => '$' + v.toFixed(2);
const AUTO = {
  'au-t': ['below', 1, 100, 'Pick a trigger from $1 to $100.'],
  'au-a': ['add', 5, 500, 'Add between $5 and $500 each time.'],
  'au-c': ['cap', 5, 1000, 'Set a monthly limit from $5 to $1000, or leave it as any.'],
};
function tankMax() {
  const m = Math.ceil((BILL.bal + 100) / 50) * 50,
    step = m <= 200 ? 50 : 100;
  return { m: Math.ceil(m / step) * step, step };
}
function spendRate() {
  const m = usageData().days.filter((x) => x.d.getMonth() === 9);
  return m.reduce((t, x) => t + x.v.compute + x.v.ai + x.v.storage, 0) / m.length;
}
function drawTank() {
  const { m, step } = tankMax(),
    t = $('#tank'),
    add = +$('#amt').value;
  t.style.setProperty('--b', Math.min(1, BILL.bal / m));
  t.style.setProperty('--g', Math.min(1, (BILL.bal + add) / m));
  t.style.setProperty('--t', Math.min(1, BILL.auto.below / m));
  t.classList.toggle('auto-off', !BILL.auto.on);
  $('#t-at').textContent = '$' + BILL.auto.below;
  const sc = $('#t-scale'),
    labs = [];
  for (let v = 0; v <= m; v += step) labs.push('<span>$' + v + '</span>');
  sc.style.setProperty('--n', m / 10);
  sc.innerHTML = labs.join('');
  $('#w-bal').textContent = money(BILL.bal);
  const r = spendRate();
  $('#w-days').textContent = '≈ ' + Math.floor(BILL.bal / r) + ' days at ' + money(r) + '/day';
}
function drawDial() {
  const i = $('#amt'),
    v = +i.value;
  i.style.setProperty('--p', (v - 10) / 90);
  $('#d-amt').textContent = '$' + v;
  $('#d-bal').textContent = money(BILL.bal);
  $('#d-after').textContent = money(BILL.bal + v);
  $('[data-add]:not([aria-busy]) .f span').textContent = 'Add $' + v;
  drawTank();
}
function drawHist() {
  $('#hist').innerHTML = BILL.hist
    .map(
      (h) =>
        '<li' +
        (h.fresh ? ' class="fresh"' : '') +
        '><span class="hd">' +
        h.d +
        '</span><span>' +
        h.m +
        '</span><span class="ha">+' +
        money(h.a) +
        '</span></li>',
    )
    .join('');
  $('#h-n').textContent = BILL.hist.length;
  BILL.hist.forEach((h) => (h.fresh = false));
}
function fitSlot(i) {
  i.style.width = Math.max(1, (i.value || i.placeholder).length) + 0.5 + 'ch';
}
function drawAuto() {
  for (const id in AUTO) {
    const i = $('#' + id);
    i.value = BILL.auto[AUTO[id][0]];
    fitSlot(i);
    i.disabled = !BILL.auto.on;
  }
  $('#auto').classList.toggle('off', !BILL.auto.on);
}
function syncBalance() {
  const v = money(BILL.bal);
  $('#acct b').textContent = v;
  $('#acct').setAttribute('aria-label', 'Account menu, balance ' + v);
  $('.mhead small b').textContent = v;
}
let savedT;
function flashSaved() {
  const k = $('#au-ok');
  k.innerHTML = CHECK + 'Saved';
  k.classList.add('show');
  clearTimeout(savedT);
  savedT = setTimeout(() => k.classList.remove('show'), 1400);
}
function checkSlot(i) {
  const [key, lo, hi, msg] = AUTO[i.id],
    raw = i.value.trim().replace(/^\$/, ''),
    n = +raw;
  const ok = (key === 'cap' && raw === '') || (/^\d+(\.\d{1,2})?$/.test(raw) && n >= lo && n <= hi);
  i.closest('.slot').classList.toggle('bad', !ok);
  i.toggleAttribute('aria-invalid', !ok);
  const e = $('#au-e');
  e.hidden = ok;
  e.textContent = ok ? '' : msg;
  if (ok) BILL.auto[key] = key === 'cap' && raw === '' ? '' : n;
  return ok;
}
$('#billing')?.addEventListener('input', (ev) => {
  const i = ev.target;
  if (i.id === 'amt') return drawDial();
  if (AUTO[i.id]) {
    fitSlot(i);
    if (checkSlot(i) && i.id === 'au-t') drawTank();
  }
});
$('#billing')?.addEventListener('change', (ev) => {
  const i = ev.target;
  if (i.id === 'au') {
    BILL.auto.on = i.checked;
    drawAuto();
    drawTank();
    flashSaved();
    return;
  }
  if (AUTO[i.id] && checkSlot(i)) flashSaved();
});
$('#billing')?.addEventListener('click', (ev) => {
  const b = ev.target.closest('button');
  if (!b) return;
  if (b.matches('[data-replace]')) return toast('Opens the secure card form');
  if (b.matches('[data-add]')) {
    if (b.hasAttribute('aria-busy')) return;
    const v = +$('#amt').value;
    b.setAttribute('aria-busy', 'true');
    b.classList.add('wait');
    $('.f span', b).textContent = 'Adding…';
    setTimeout(() => {
      BILL.bal += v;
      BILL.hist.unshift({ d: 'Today', m: 'Added credits', a: v, fresh: true });
      b.removeAttribute('aria-busy');
      b.classList.remove('wait');
      syncBalance();
      drawHist();
      drawDial();
      toast('Added $' + v + ' to your balance');
    }, 900);
  }
});
/* Usage is rendered once from data; the filter is pure CSS. */
const RES = ['compute', 'ai', 'storage'],
  RNAME = { compute: 'Compute', ai: 'AI', storage: 'Storage' };
function usageData() {
  let x = 7;
  const rnd = () => (x = (x * 16807) % 2147483647) / 2147483647;
  const now = new Date(2026, 9, 19),
    days = [];
  for (let i = 29; i >= 0; i--) {
    const d = new Date(now);
    d.setDate(d.getDate() - i);
    const wk = d.getDay() % 6 === 0;
    days.push({
      d,
      v: {
        compute: +((wk ? 0.12 : 0.35) + rnd() * 0.5).toFixed(2),
        ai: +(rnd() * (wk ? 0.08 : 0.3)).toFixed(2),
        storage: 0.03,
      },
    });
  }
  const inst = [
    ['thesis-analysis', { compute: 7.4, ai: 3.1, storage: 0.4 }],
    ['ml-course-fastai-lesson-7-experiments-long-name', { compute: 3.2, ai: 0.6, storage: 0.3 }],
    ['personal', { compute: 1.1, ai: 0.3, storage: 0.2 }],
  ];
  return { days, inst };
}
function drawUsage() {
  const { days, inst } = usageData(),
    fmt = (d) => d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  const sum = (o) => RES.reduce((t, r) => t + o[r], 0),
    month = days.filter((x) => x.d.getMonth() === 9);
  const tot = month.reduce((t, x) => t + sum(x.v), 0),
    avg = tot / month.length,
    max = Math.max(...days.map((x) => sum(x.v)));
  $('#u-tot').textContent = money(tot);
  $('#u-avg').textContent = money(tot) + ' ÷ ' + month.length + ' days = ' + money(avg) + '/day';
  const al = $('#u-avgl');
  al.style.setProperty('--a', (avg / max).toFixed(3));
  al.firstChild.textContent = 'avg ' + money(avg);
  RES.forEach((r) => ($('#t-' + r).textContent = money(days.reduce((t, x) => t + x.v[r], 0))));
  $('#u-days').innerHTML = days
    .map((x, i) => {
      const t = sum(x.v),
        today = i === days.length - 1;
      return (
        '<li tabindex="0" class="' +
        (today ? 'today' : '') +
        '" style="height:' +
        ((t / max) * 100).toFixed(1) +
        '%" aria-label="' +
        fmt(x.d) +
        (today ? ' so far' : '') +
        ': ' +
        money(t) +
        '">' +
        RES.map((r) => '<i class="seg ' + r + '" style="flex:' + x.v[r] + '"></i>').join('') +
        '<span class="tip" aria-hidden="true"><b>' +
        (today ? 'Today so far' : fmt(x.d)) +
        '</b>' +
        RES.map(
          (r) => '<span class="ia ' + r + '">' + RNAME[r] + ' ' + money(x.v[r]) + '</span>',
        ).join('') +
        '</span></li>'
      );
    })
    .join('');
  const imax = Math.max(...inst.map(([, v]) => sum(v)));
  const itot = inst.reduce((t, [, v]) => t + sum(v), 0);
  $('#u-inst').innerHTML = inst
    .map(([n, v]) => {
      const t = sum(v);
      return (
        '<li><span class="rb">' +
        brick('me', 32) +
        '</span><div style="min-width:0"><span class="pn" title="' +
        esc(n) +
        '">' +
        esc(n) +
        '</span>' +
        '<div class="plate" style="width:' +
        ((t / imax) * 100).toFixed(1) +
        '%" aria-hidden="true">' +
        RES.map((r) => '<i class="' + r + '" style="flex:' + v[r] + '"></i>').join('') +
        '</div></div>' +
        '<span class="pv">' +
        money(t) +
        '<small>' +
        Math.round((t / itot) * 100) +
        '%</small></span></li>'
      );
    })
    .join('');
  const lead = Math.max(0, Math.floor((BILL.bal - BILL.auto.below) / avg)),
    end = new Date(2026, 9, 19 + Math.floor(BILL.bal / avg));
  const dm = $('#u-dim');
  dm.hidden = !BILL.auto.on;
  dm.style.setProperty('--l', Math.max(1, lead));
  dm.firstChild.textContent = lead + ' days';
  $('#u-run').innerHTML = BILL.auto.on
    ? 'Auto top-up adds <b>$' +
      BILL.auto.add +
      '</b> around <b>' +
      fmt(new Date(2026, 9, 19 + lead)) +
      '</b>.'
    : 'Your balance lasts about <b>' + Math.floor(BILL.bal / avg) + ' days</b>.';
  const n = Math.min(45, Math.floor(BILL.bal / avg));
  $('#u-ways').innerHTML = Array.from(
    { length: 45 },
    (_, i) =>
      '<li class="' +
      [i === 0 ? 'today' : '', i >= n ? 'after' : '', BILL.auto.on && i === lead ? 'top' : '']
        .join(' ')
        .trim() +
      '"></li>',
  ).join('');
  $('#u-end').textContent = BILL.auto.on
    ? 'Top-up ≈ ' + fmt(new Date(2026, 9, 19 + lead))
    : 'Runs out ≈ ' + fmt(end);
}
/* AI plans. Mirrors /subscriptions: one sign-in per vendor; pasted secrets are never shown again. */
const CLAUDE =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#D97757" d="m4.7144 15.9555 4.7174-2.6471.079-.2307-.079-.1275h-.2307l-.7893-.0486-2.6956-.0729-2.3375-.0971-2.2646-.1214-.5707-.1215-.5343-.7042.0546-.3522.4797-.3218.686.0608 1.5179.1032 2.2767.1578 1.6514.0972 2.4468.255h.3886l.0546-.1579-.1336-.0971-.1032-.0972L6.973 9.8356l-2.55-1.6879-1.3356-.9714-.7225-.4918-.3643-.4614-.1578-1.0078.6557-.7225.8803.0607.2246.0607.8925.686 1.9064 1.4754 2.4893 1.8336.3643.3035.1457-.1032.0182-.0728-.164-.2733-1.3539-2.4467-1.445-2.4893-.6435-1.032-.17-.6194c-.0607-.255-.1032-.4674-.1032-.7285L6.287.1335 6.6997 0l.9957.1336.419.3642.6192 1.4147 1.0018 2.2282 1.5543 3.0296.4553.8985.2429.8318.091.255h.1579v-.1457l.1275-1.706.2368-2.0947.2307-2.6957.0789-.7589.3764-.9107.7468-.4918.5828.2793.4797.686-.0668.4433-.2853 1.8517-.5586 2.9021-.3643 1.9429h.2125l.2429-.2429.9835-1.3053 1.6514-2.0643.7286-.8196.85-.9046.5464-.4311h1.0321l.759 1.1293-.34 1.1657-1.0625 1.3478-.8804 1.1414-1.2628 1.7-.7893 1.36.0729.1093.1882-.0183 2.8535-.607 1.5421-.2794 1.8396-.3157.8318.3886.091.3946-.3278.8075-1.967.4857-2.3072.4614-3.4364.8136-.0425.0304.0486.0607 1.5482.1457.6618.0364h1.621l3.0175.2247.7892.522.4736.6376-.079.4857-1.2142.6193-1.6393-.3886-3.825-.9107-1.3113-.3279h-.1822v.1093l1.0929 1.0686 2.0035 1.8092 2.5075 2.3314.1275.5768-.3218.4554-.34-.0486-2.2039-1.6575-.85-.7468-1.9246-1.621h-.1275v.17l.4432.6496 2.3436 3.5214.1214 1.0807-.17.3521-.6071.2125-.6679-.1214-1.3721-1.9246L14.38 17.959l-1.1414-1.9428-.1397.079-.674 7.2552-.3156.3703-.7286.2793-.6071-.4614-.3218-.7468.3218-1.4753.3886-1.9246.3157-1.53.2853-1.9004.17-.6314-.0121-.0425-.1397.0182-1.4328 1.9672-2.1796 2.9446-1.7243 1.8456-.4128.164-.7164-.3704.0667-.6618.4008-.5889 2.386-3.0357 1.4389-1.882.929-1.0868-.0062-.1579h-.0546l-6.3385 4.1164-1.1293.1457-.4857-.4554.0608-.7467.2307-.2429 1.9064-1.3114Z"/></svg>';
const OPENAI =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#0D0D0D" d="M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1686a.071.071 0 0 1 .038.052v5.5826a4.504 4.504 0 0 1-4.4945 4.4944zm-9.6607-4.1254a4.4708 4.4708 0 0 1-.5346-3.0137l.142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1408-1.6464zM2.3408 7.8956a4.485 4.485 0 0 1 2.3655-1.9728V11.6a.7664.7664 0 0 0 .3879.6765l5.8144 3.3543-2.0201 1.1685a.0757.0757 0 0 1-.071 0l-4.8303-2.7865A4.504 4.504 0 0 1 2.3408 7.872zm16.5963 3.8558L13.1038 8.364 15.1192 7.2a.0757.0757 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 8.1042v-5.6772a.79.79 0 0 0-.407-.667zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.7759.7759 0 0 0-.7854 0L9.409 9.2297V6.8974a.0662.0662 0 0 1 .0284-.0615l4.8303-2.7866a4.4992 4.4992 0 0 1 6.6802 4.66zM8.3065 12.863l-2.02-1.1638a.0804.0804 0 0 1-.038-.0567V6.0742a4.4992 4.4992 0 0 1 7.3757-3.4537l-.142.0805L8.704 5.459a.7948.7948 0 0 0-.3927.6813zm1.0976-2.3654l2.602-1.4998 2.6069 1.4998v2.9994l-2.5974 1.4997-2.6067-1.4997Z"/></svg>';
const REFRESH = I(16, '<path d="M13.3 8a5.3 5.3 0 1 1-1.6-3.8M13.3 2.6v3h-3"/>');
const MAC = /Mac|iPhone|iPad/.test(navigator.userAgent);
const COPYI = I(
  16,
  '<rect x="5.5" y="5.5" width="8" height="8" rx="1.8"/><path d="M10.5 5.5V4a1.5 1.5 0 0 0-1.5-1.5H4A1.5 1.5 0 0 0 2.5 4v5A1.5 1.5 0 0 0 4 10.5h1.5"/>',
);
const SUBS = [
  {
    k: 'claude_code',
    name: 'Claude Code',
    logo: CLAUDE,
    hint: 'Paste the token from claude setup-token',
    on: true,
    plan: 'Max plan',
    cmd: 'claude setup-token',
    paste: 'Paste the token it prints',
    ph: 'sk-ant-oat01-…',
  },
  {
    k: 'codex',
    name: 'Codex',
    logo: OPENAI,
    hint: 'Paste your ~/.codex/auth.json',
    on: false,
    cmd: MAC
      ? 'codex login && pbcopy < ~/.codex/auth.json'
      : 'codex login && cat ~/.codex/auth.json',
    paste: MAC ? 'Paste it here. It is already copied.' : 'Paste what it prints',
    ph: '{ "tokens": … }',
  },
];
var subEdit = null,
  subRm = null,
  subErr = '',
  subVal = '',
  subStep = 1,
  subJust = null;
function sockHTML(s) {
  const id = 'sx-' + s.k,
    n = esc(s.name),
    busy = subEdit === s.k || subRm === s.k;
  const st = !s.on ? 'Not connected' : s.err ? 'Sign in again' : s.plan;
  const acts = busy
    ? ''
    : !s.on
      ? B('sm', PLUS + 'Connect', ' data-sub-edit="' + s.k + '"')
      : '<button class="tert icon" data-sub-edit="' +
        s.k +
        '" title="Replace sign-in" aria-label="Replace ' +
        n +
        ' sign-in">' +
        REFRESH +
        '</button>' +
        '<button class="tert warn icon" data-sub-rm="' +
        s.k +
        '" title="Disconnect" aria-label="Disconnect ' +
        n +
        '">' +
        TRASH +
        '</button>';
  let x = '';
  if (subEdit === s.k) x = guideHTML(s);
  else if (subRm === s.k)
    x =
      '<div class="sx"><div class="sxa"><p>Disconnect?</p>' +
      B('sm ghost tert', 'Cancel', ' data-sub-keep="' + s.k + '"') +
      B('sm ghost red', 'Disconnect', ' data-sub-go="' + s.k + '"') +
      '</div></div>';
  return (
    '<li class="sock ' +
    (!s.on ? 'off' : s.err ? 'on bad' : 'on') +
    (subJust === s.k ? ' just' : '') +
    '" data-sub="' +
    s.k +
    '"><span class="vlogo" aria-hidden="true">' +
    s.logo +
    '</span>' +
    '<div class="sinfo"><b>' +
    n +
    '</b><span class="sst">' +
    st +
    '</span></div><div class="sa">' +
    acts +
    '</div>' +
    x +
    '</li>'
  );
}
function drawSubs(focus) {
  $('#socks').innerHTML = SUBS.map(sockHTML).join('');
  subJust = null;
  if (focus) $('#socks').querySelector(focus)?.focus();
}
function checkSub(k, v) {
  if (!v) return 'Paste it here first.';
  if (k === 'claude_code')
    return v.startsWith('sk-ant-oat') ? '' : 'Expected a token starting with sk-ant-oat.';
  try {
    return JSON.parse(v).tokens ? '' : 'No tokens found. Paste the whole file.';
  } catch {
    return 'Not valid JSON. Paste the whole file.';
  }
}
$('#socks')?.addEventListener('click', (ev) => {
  const t = ev.target.closest('button');
  if (!t) return;
  const d = t.dataset,
    k = d.subEdit || d.subRm || d.subKeep || d.subGo || t.closest('[data-sub]')?.dataset.sub,
    s = SUBS.find((x) => x.k === k);
  if ('subEdit' in d) {
    subEdit = k;
    subRm = null;
    subStep = 1;
    return drawSubs('[data-copy="' + k + '"]');
  }
  if ('subCancel' in d) {
    subEdit = null;
    subErr = '';
    return drawSubs('[data-sub-edit="' + k + '"]');
  }
  if ('subRm' in d) {
    subRm = k;
    return drawSubs('[data-sub-keep="' + k + '"]');
  }
  if ('subKeep' in d) {
    subRm = null;
    return drawSubs('[data-sub-rm="' + k + '"]');
  }
  if ('subGo' in d) {
    s.on = false;
    s.err = false;
    subRm = null;
    drawSubs('[data-sub-edit="' + k + '"]');
    say(s.name + ' disconnected');
  }
});
$('#socks')?.addEventListener('submit', (ev) => {
  ev.preventDefault();
  const k = ev.target.dataset.subform,
    s = SUBS.find((x) => x.k === k),
    v = $('textarea', ev.target).value.trim();
  subErr = checkSub(k, v);
  subVal = v;
  if (subErr) return drawSubs('#sx-' + k);
  Object.assign(s, {
    on: true,
    err: false,
    plan: k === 'claude_code' ? 'Max plan' : 'ChatGPT Plus',
    at: 'today',
  });
  subEdit = null;
  subVal = '';
  drawSubs('[data-sub-edit="' + k + '"]');
  say(s.name + ' connected');
});
$('#socks')?.addEventListener('keydown', (ev) => {
  if (ev.key === 'Escape' && subEdit) $('[data-sub-cancel]').click();
});
function guideHTML(s) {
  const id = 'sx-' + s.k,
    st = (i) => (i < subStep ? 'done' : i === subStep ? 'now' : '');
  const step = (i, body) =>
    '<li class="' +
    st(i) +
    '"><span class="sn" aria-hidden="true">' +
    (i < subStep ? CHECK : i) +
    '</span><div class="sb">' +
    body +
    '</div></li>';
  return (
    '<div class="sx guide"><ol class="steps">' +
    step(
      1,
      '<span class="t">Run this in a terminal</span><div class="cmd"><code>' +
        esc(s.cmd) +
        '</code><button class="tert icon" type="button" data-copy="' +
        s.k +
        '" aria-label="Copy command">' +
        COPYI +
        '</button></div>',
    ) +
    step(2, '<span class="t">Sign in when your browser opens</span>') +
    step(
      3,
      '<label class="t" for="' +
        id +
        '">' +
        esc(s.paste) +
        '</label><textarea id="' +
        id +
        '" rows="2" spellcheck="false" autocapitalize="off" autocomplete="off" placeholder="' +
        esc(s.ph) +
        '" aria-describedby="' +
        id +
        '-e"></textarea><p class="err" id="' +
        id +
        '-e" role="alert" hidden></p>',
    ) +
    '</ol><div class="sxa">' +
    B('sm ghost tert', 'Cancel', ' type="button" data-sub-cancel') +
    B('sm primary', 'Paste', ' type="button" data-clip="' + s.k + '"') +
    '</div></div>'
  );
}
function setStep(k, n) {
  subStep = Math.max(subStep, n);
  [...$('[data-sub="' + k + '"] .steps').children].forEach((li, i) => {
    li.className = i + 1 < subStep ? 'done' : i + 1 === subStep ? 'now' : '';
    $('.sn', li).innerHTML = i + 1 < subStep ? CHECK : i + 1;
  });
}
/* Links the moment a valid paste lands. Errors show only for pastes, not mid-typing. */
function trySub(k, v, loud) {
  const s = SUBS.find((x) => x.k === k),
    t = $('#sx-' + k),
    e = $('#sx-' + k + '-e'),
    err = v.trim() ? checkSub(k, v.trim()) : '';
  if (v.trim() && !err) {
    Object.assign(s, {
      on: true,
      err: false,
      plan: k === 'claude_code' ? 'Max plan' : 'ChatGPT Plus',
    });
    subEdit = null;
    subJust = k;
    drawSubs('[data-sub-edit="' + k + '"]');
    return say(s.name + ' linked');
  }
  e.hidden = !(err && loud);
  e.textContent = loud ? err : '';
  err && loud ? t.setAttribute('aria-invalid', 'true') : t.removeAttribute('aria-invalid');
}
$('#socks')?.addEventListener('click', async (ev) => {
  const cp = ev.target.closest('[data-copy]'),
    cl = ev.target.closest('[data-clip]');
  if (cp) {
    const s = SUBS.find((x) => x.k === cp.dataset.copy);
    try {
      await navigator.clipboard.writeText(s.cmd);
    } catch {}
    cp.innerHTML = CHECK;
    cp.classList.add('ok');
    setStep(s.k, 2);
  }
  if (cl) {
    const k = cl.dataset.clip,
      t = $('#sx-' + k);
    setStep(k, 3);
    try {
      t.value = await navigator.clipboard.readText();
      trySub(k, t.value, true);
    } catch {
      t.focus();
    }
  }
});
$('#socks')?.addEventListener('focusin', (ev) => {
  if (ev.target.matches('.guide textarea')) setStep(ev.target.closest('[data-sub]').dataset.sub, 3);
});
$('#socks')?.addEventListener('input', (ev) => {
  const t = ev.target;
  if (t.matches('.guide textarea'))
    trySub(t.closest('[data-sub]').dataset.sub, t.value, ev.inputType === 'insertFromPaste');
});
if ($('#billing')) {
  drawAuto();
  drawHist();
  drawDial();
  drawSubs();
}
if ($('#usage')) drawUsage();
