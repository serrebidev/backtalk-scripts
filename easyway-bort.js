// Port of shpak's EasyWay script, under the Apache License 2.0.
// https://github.com/shpak1704/sandfly-scripts/blob/main/easyway-bort.lua
export const manifest = {
  id: 'easyway-bort',
  name: 'EasyWay board numbers and map',
  version: '1.1.1',
  author: 'shpak',
  description: 'Reads the route, vehicle number and destination on one swipe, then the arrival time and next vehicle on the next. Skips map markers and can hide the map',
  minBuild: 395,
  apps: ['com.eway'],
  permissions: ['screen', 'speech'],
  settings: [{
    key: 'hideMap',
    type: 'switch',
    title: 'Hide the map',
    summary: 'When off, the map is one swipe stop',
    default: false,
  }],
  rules: [
    { match: { contentDescription: 'Маркер на карті' }, hide: true },
    { match: { className: 'View', inside: { className: 'TextureView', contentDescription: 'Карта Google' } }, hide: true },
  ],
};

let mapRules = [];
function applyMapSetting(hide) {
  for (const id of mapRules) backtalk.rules.remove(id);
  mapRules = hide ? ['TextureView', 'SurfaceView'].map((className) =>
    backtalk.rules.add({ match: { className, contentDescription: 'Карта Google' }, hide: 'all' })) : [];
}

applyMapSetting(backtalk.settings.get('hideMap') === true);
backtalk.onSettingChange((key, value) => {
  if (key === 'hideMap') applyMapSetting(value === true);
});

const shortId = (item) => (item?.id || '').split('/').pop();
const trim = (text) => (text || '').trim();

function describe(item, kind, fallback) {
  const fields = new Map();
  for (let index = 0; index < item.childCount; index++) {
    const child = item.child(index);
    const id = shortId(child);
    const value = trim(child?.text || child?.contentDescription);
    if (id && value && !fields.has(id)) fields.set(id, value);
  }
  let text = trim(item.contentDescription || fallback);
  if (kind === 'main') {
    const next = fields.get('nextArrival');
    if (next) text = text.replace(next, '').replace(/\.\s*\./g, '.').replace(/\s{2,}/g, ' ').trim();
    const number = fields.get('number');
    if (!number) return text;
    const board = 'vehicle ' + number.replace(/([A-Za-zА-Яа-яІіЇїЄєҐґ])(?=\d)|(\d)(?=[A-Za-zА-Яа-яІіЇїЄєҐґ])/g, '$& ');
    const period = text.indexOf('.');
    return period < 0 ? [text, board].filter(Boolean).join(', ')
      : text.slice(0, period) + ', ' + board + '. ' + text.slice(period + 1).trimStart();
  }
  if (text.endsWith('кожні') && fields.has('time')) {
    text += ' ' + fields.get('time') + ' ' + (fields.get('timeUnit') || 'хв');
  }
  const next = trim(item.parent?.find('main')?.find('nextArrival')?.text);
  return [text, next].filter(Boolean).join('. ');
}

let focusCount = 0;
backtalk.onFocus((item, fallback) => {
  const count = ++focusCount;
  const kind = shortId(item);
  if (kind !== 'main' && kind !== 'arrival') return undefined;
  // Read child nodes after the speech hook returns.
  setTimeout(() => {
    if (count !== focusCount) return;
    let text = fallback;
    try {
      text = describe(item, kind, fallback) || fallback;
    } catch (error) {
      console.warn('EasyWay: ' + String(error));
    }
    if (count === focusCount && text) backtalk.speak(text, { interrupt: true });
  }, 0);
  return false;
});
