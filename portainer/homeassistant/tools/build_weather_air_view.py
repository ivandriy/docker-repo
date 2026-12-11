import json, copy, sys

# Builds the merged "Повітря і погода" view (path weather) and parks the old weather and air cards.
# Usage: python3 build_weather_air_view.py <dir with dash.json>; writes dash_new.json next to it.
# Rebuild-safe: sections tagged with MARK are replaced, parked cards stay parked.
SCR = sys.argv[1].rstrip('/') + '/' if len(sys.argv) > 1 else './'
PARK = [{'condition': 'state', 'entity': 'binary_sensor.power_outage', 'state': 'classic_card_parked'}]
MARK = 'weather_air_v1'

CO2 = 'sensor.apollo_air_1_129d28_co2'
VOC = 'sensor.apollo_air_1_129d28_sen55_voc'
PM_IN = 'sensor.apollo_air_1_129d28_pm_2_5_m_weight_concentration'
PM_OUT = 'sensor.lun_misto_air_kyiv_104_pm2_5'
AQI = 'sensor.lun_misto_air_kyiv_104_air_quality_index'
WX = 'weather.pirateweather'

ROOMS = [
    ('Вітальня', 'livingroom', 'sensor.livingroom_temperature_sensor_temperature', 'sensor.livingroom_temperature_sensor_humidity', None),
    ('Спальня', 'bedroom', 'sensor.bedroom_temperature_sensor_temperature', 'sensor.bedroom_temperature_sensor_humidity', 'binary_sensor.0xa4c13858a269b68c_contact'),
    ('Дитяча', 'childroom', 'sensor.childroom_temperature_sensor_temperature', 'sensor.childroom_temperature_sensor_humidity', 'binary_sensor.childroom_window_sensor_contact'),
    ('Ванна', 'bathroom', 'sensor.bathroom_temperature_sensor_temperature_2', 'sensor.bathroom_temperature_sensor_humidity_2', None),
]

SINGLE = [{'grid-template-areas': '"x"'}, {'grid-template-columns': '1fr'}, {'grid-template-rows': '1fr'}]
FILL = [{'width': '100%'}, {'justify-self': 'stretch'}, {'align-self': 'stretch'}]

JS = r"""
const n = (e) => { const s = states[e]; const v = s ? parseFloat(s.state) : NaN; return isNaN(v) ? null : v; };
const r0 = (v) => v === null || v === undefined ? '—' : String(Math.round(v));
const f1 = (v) => v === null || v === undefined ? '—' : Number(v).toFixed(1).replace('.', ',');
const sg = (v) => v === null || v === undefined ? '—' : (Math.round(v) > 0 ? '+' : '') + Math.round(v);
"""


def heading(text, icon):
    return {'type': 'heading', 'heading': text, 'heading_style': 'title', 'icon': icon}


def bc(html_js, ents, extra=None, tap=None):
    c = {
        'type': 'custom:button-card',
        'show_name': False, 'show_icon': False, 'show_state': False,
        'triggers_update': ents,
        'tap_action': tap or {'action': 'none'},
        'styles': {'grid': SINGLE, 'card': [{'padding': '0'}, {'overflow': 'hidden'}], 'custom_fields': {'x': FILL}},
        'custom_fields': {'x': '[[[' + JS + html_js + ']]]'},
    }
    if extra:
        c.update(extra)
    return c


HERO_JS = r"""
const co2 = n('%(co2)s'), voc = n('%(voc)s'), pm = n('%(pm)s'), pmo = n('%(pmo)s'), aqi = n('%(aqi)s');
const w = states['%(wx)s'];
const a = w ? w.attributes : {};
const t = a.temperature ?? null, ta = a.apparent_temperature ?? null, wind = a.wind_speed ?? null;
const rain = !!w && ['rainy', 'pouring', 'snowy', 'snowy-rainy', 'hail', 'lightning-rainy'].includes(w.state);
const G = '#32D74B', O = '#FF9F0A', R = '#FF453A', N = '#8E8E93';
const c2 = co2 === null ? ['—', N] : co2 < 800 ? ['свіже', G] : co2 < 1200 ? ['задушливо', O] : ['дуже задушливо', R];
const vc = voc === null ? ['—', N] : voc <= 150 ? ['норма', G] : voc <= 250 ? ['підвищена', O] : ['висока', R];
const pc = pm === null ? ['—', N] : pm <= 12 ? ['чисто', G] : pm <= 35 ? ['помірно', O] : ['брудно', R];
const ac = aqi === null ? ['—', N] : aqi <= 50 ? ['чисто', G] : aqi <= 100 ? ['помірно', O] : ['брудно', R];
const dirtyOut = (pmo !== null && pmo > 35) || (aqi !== null && aqi > 100);
const airAdv = rain ? 'Провітри 5 хвилин, попри опади' : (t !== null && t < 10 ? 'Провітри 5 хвилин, надворі чисто' : 'Провітри 10–15 хвилин, надворі чисто');
let s;
if (co2 === null) s = {c: N, i: 'mdi:help-circle-outline', h: 'Датчик повітря не відповідає', d: 'Перевір Apollo AIR-1 у вітальні'};
else if (dirtyOut) s = {c: R, i: 'mdi:smog', h: 'Надворі брудно', d: 'Тримай вікна зачиненими'};
else if (co2 >= 800) s = {c: O, i: 'mdi:emoticon-sad-outline', h: co2 >= 1200 ? 'Дуже задушливо' : 'Задушливо', d: airAdv};
else if (voc !== null && voc > 250) s = {c: O, i: 'mdi:spray', h: 'Багато леткої органіки', d: airAdv};
else if (pm !== null && pm > 35) s = {c: O, i: 'mdi:blur', h: 'Пил у повітрі', d: airAdv};
else if (!rain && t !== null && t >= 15 && t <= 26) s = {c: '#0A84FF', i: 'mdi:white-balance-sunny', h: 'Надворі приємно', d: 'Вікно можна залишити відчиненим'};
else s = {c: G, i: 'mdi:emoticon-happy-outline', h: 'Свіже повітря', d: 'Нічого робити не треба'};
const cell = (label, val, unit, sub, col) => `<div style="min-width:0">
  <div style="font-size:12px;color:var(--secondary-text-color);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${label}</div>
  <div style="font-size:17px;font-weight:500;line-height:1.3;color:var(--primary-text-color);white-space:nowrap">${val}<span style="font-size:12px;font-weight:400;color:var(--secondary-text-color)"> ${unit}</span></div>
  <div style="font-size:12px;color:${col || 'var(--secondary-text-color)'};white-space:nowrap">${sub}</div></div>`;
const row = (icon, label, cells) => `<div style="display:flex;justify-content:flex-start;align-items:center;gap:6px;font-size:13px;font-weight:500;color:var(--primary-text-color);margin:16px 0 8px">
  <span style="display:inline-flex;width:16px;flex-shrink:0"><ha-icon icon="${icon}" style="--mdc-icon-size:16px;color:var(--secondary-text-color)"></ha-icon></span><span>${label}</span></div>
  <div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px">${cells.join('')}</div>`;
const inside = row('mdi:sofa-outline', 'Вдома, вітальня', [cell('CO₂', r0(co2), 'ppm', c2[0], c2[1]), cell('Летка органіка', r0(voc), '', vc[0], vc[1]), cell('Пил PM2.5', f1(pm), 'µg/m³', pc[0], pc[1])]);
const outside = row('mdi:tree-outline', 'Надворі', [cell('Температура', sg(t) + '°', '', 'відч. ' + sg(ta) + '°'), cell('Якість, AQI', r0(aqi), '', ac[0], ac[1]),
  cell('Вітер', r0(wind), 'км/год', rain ? 'опади' : 'без опадів', rain ? '#0A84FF' : null)]);
return `<div style="background:${s.c}2e;padding:16px;text-align:left;box-sizing:border-box;min-height:100%%;white-space:normal">
  <div style="display:flex;gap:16px;align-items:center">
    <div style="width:48px;height:48px;border-radius:50%%;background:${s.c}33;display:flex;align-items:center;justify-content:center;flex-shrink:0">
      <ha-icon icon="${s.i}" style="--mdc-icon-size:28px;color:${s.c}"></ha-icon></div>
    <div style="min-width:0">
      <div style="font-size:20px;font-weight:500;line-height:1.25;color:var(--primary-text-color)">${s.h}</div>
      <div style="font-size:14px;line-height:1.35;margin-top:4px;color:var(--primary-text-color);opacity:.85">${s.d}</div>
    </div></div>
  <div style="margin-top:12px;border-top:1px solid rgba(255,255,255,0.08)">${inside}${outside}</div></div>`;
""" % {'co2': CO2, 'voc': VOC, 'pm': PM_IN, 'pmo': PM_OUT, 'aqi': AQI, 'wx': WX}


H_LIV = 'sensor.livingroom_temperature_sensor_humidity'
H_BATH = 'sensor.bathroom_temperature_sensor_humidity_2'
HUM = 'humidifier.livingroom_humidifier'
DEHUM = 'humidifier.dehumidifier_in_bathroom'


def suggest(h, title, sub, btn, icon, color, dev, service, vis):
    """Action card shown only while its visibility conditions hold (all must match)."""
    js = r"""
const h = n('%(h)s');
return `<div style="display:flex;align-items:center;gap:12px;padding:12px 16px;text-align:left;white-space:normal">
  <div style="width:40px;height:40px;border-radius:50%%;background:%(color)s33;display:flex;align-items:center;justify-content:center;flex-shrink:0">
    <ha-icon icon="%(icon)s" style="--mdc-icon-size:22px;color:%(color)s"></ha-icon></div>
  <div style="flex:1;min-width:0">
    <div style="font-size:15px;font-weight:500;color:var(--primary-text-color)">%(title)s: ${r0(h)}%%</div>
    <div style="font-size:13px;color:var(--secondary-text-color)">%(sub)s</div></div>
  <div style="flex-shrink:0;min-height:36px;display:flex;align-items:center;padding:0 14px;border-radius:18px;background:%(color)s;color:#1c1c1e;font-size:14px;font-weight:500">%(btn)s</div></div>`;
""" % {'h': h, 'title': title, 'sub': sub, 'btn': btn, 'icon': icon, 'color': color}
    c = bc(js, [h, dev], extra={'grid_options': {'columns': 'full', 'rows': 'auto'}, 'visibility': vis},
           tap={'action': 'perform-action', 'perform_action': service, 'target': {'entity_id': dev},
                'confirmation': {'text': f'{btn}: {sub.lower()}?'}})
    return c


def suggestions():
    return [
        suggest(H_LIV, 'У вітальні сухо', 'Увімкни зволожувач', 'Увімкнути', 'mdi:air-humidifier', '#FF9F0A', HUM, 'humidifier.turn_on',
                [{'condition': 'numeric_state', 'entity': H_LIV, 'below': 40}, {'condition': 'state', 'entity': HUM, 'state': 'off'}]),
        suggest(H_LIV, 'У вітальні волого', 'Зволожувач можна вимкнути', 'Вимкнути', 'mdi:air-humidifier-off', '#0A84FF', HUM, 'humidifier.turn_off',
                [{'condition': 'numeric_state', 'entity': H_LIV, 'above': 60}, {'condition': 'state', 'entity': HUM, 'state': 'on'}]),
        suggest(H_BATH, 'У ванній волого', 'Увімкни осушувач', 'Увімкнути', 'mdi:water-minus', '#0A84FF', DEHUM, 'humidifier.turn_on',
                [{'condition': 'numeric_state', 'entity': H_BATH, 'above': 65}, {'condition': 'state', 'entity': DEHUM, 'state': 'off'}]),
    ]


def room_tile(name, path, t, h, win):
    js = r"""
const t = n('%(t)s'), h = n('%(h)s');
const win = %(win)s;
const hs = h === null ? ['—', '#8E8E93'] : h < 45 ? ['сухо', '#FF9F0A'] : h > 60 ? ['волого', '#0A84FF'] : ['норма', '#32D74B'];
const wo = win && states[win] && states[win].state === 'on';
const wi = !win ? '' : `<ha-icon icon="${wo ? 'mdi:window-open-variant' : 'mdi:window-closed-variant'}" title="${wo ? 'вікно відчинене' : 'вікно зачинене'}" style="--mdc-icon-size:16px;color:${wo ? '#0A84FF' : 'var(--secondary-text-color)'};opacity:${wo ? 1 : 0.6}"></ha-icon>`;
return `<div style="padding:12px;text-align:left;white-space:nowrap">
  <div style="font-size:12px;color:var(--secondary-text-color)">%(name)s</div>
  <div style="font-size:20px;font-weight:500;line-height:1.2;margin-top:4px;color:var(--primary-text-color)">${r0(h)}<span style="font-size:13px">%%</span></div>
  <div style="font-size:12px;margin-top:2px;color:${hs[1]}">${hs[0]}</div>
  <div style="display:flex;justify-content:space-between;align-items:center;font-size:12px;height:16px;color:var(--secondary-text-color)">${f1(t)}°${wi}</div></div>`;
""" % {'t': t, 'h': h, 'win': json.dumps(win), 'name': name}
    ents = [t, h] + ([win] if win else [])
    return bc(js, ents, extra={'grid_options': {'columns': 3, 'rows': 'auto'}},
              tap={'action': 'navigate', 'navigation_path': f'/lovelace/{path}'})


AIR_JS = r"""
const co2 = n('%(co2)s'), voc = n('%(voc)s'), pm = n('%(pm)s');
const G = '#32D74B', O = '#FF9F0A', R = '#FF453A';
const c2 = co2 === null ? ['—', '#8E8E93'] : co2 < 800 ? ['свіже', G] : co2 < 1200 ? ['задушливо', O] : ['дуже задушливо', R];
const vc = voc === null ? ['—', '#8E8E93'] : voc <= 150 ? ['норма', G] : voc <= 250 ? ['підвищена', O] : ['висока', R];
const pc = pm === null ? ['—', '#8E8E93'] : pm <= 12 ? ['чисто', G] : pm <= 35 ? ['помірно', O] : ['брудно', R];
const row = (l, v, c) => `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:6px 0">
  <span style="color:var(--primary-text-color)">${l}</span><span style="color:${c[1]};text-align:right">${v} · ${c[0]}</span></div>`;
return `<div style="padding:10px 16px;font-size:14px;text-align:left">
  ${row('CO₂', r0(co2) + ' ppm', c2)}
  ${row('Летка органіка (VOC)', r0(voc), vc)}
  ${row('Пил PM2.5', f1(pm) + ' µg/m³', pc)}</div>`;
""" % {'co2': CO2, 'voc': VOC, 'pm': PM_IN}

WEEKDAY = "EVAL:(v) => ['Нд','Пн','Вт','Ср','Чт','Пт','Сб'][new Date(v).getDay()]"

# Forecast card: the weather entity has no forecast attributes any more, so the card subscribes to
# weather/subscribe_forecast itself (one subscription per page, cached on window.__wxF) and patches
# its own shadow DOM when data arrives. Re-renders on weather updates reuse the cache.
FORECAST_JS = r"""
const WX = '%(wx)s';
const W = window.__wxF || (window.__wxF = {h: null, d: null, sub: false, cards: new Set()});
W.cards.add(this);
if (!W.sub && hass && hass.connection) {
  W.sub = true;
  const push = () => W.cards.forEach((c) => { const el = c.shadowRoot && c.shadowRoot.querySelector('#wxf'); if (el && W.html) el.innerHTML = W.html(); });
  hass.connection.subscribeMessage((m) => { W.h = m.forecast; push(); }, {type: 'weather/subscribe_forecast', entity_id: WX, forecast_type: 'hourly'});
  hass.connection.subscribeMessage((m) => { W.d = m.forecast; push(); }, {type: 'weather/subscribe_forecast', entity_id: WX, forecast_type: 'daily'});
}
const sun = states['sun.sun'];
W.html = () => {
  const IC = {'clear-night': 'mdi:weather-night', cloudy: 'mdi:weather-cloudy', exceptional: 'mdi:alert-circle-outline', fog: 'mdi:weather-fog',
    hail: 'mdi:weather-hail', lightning: 'mdi:weather-lightning', 'lightning-rainy': 'mdi:weather-lightning-rainy', partlycloudy: 'mdi:weather-partly-cloudy',
    pouring: 'mdi:weather-pouring', rainy: 'mdi:weather-rainy', snowy: 'mdi:weather-snowy', 'snowy-rainy': 'mdi:weather-snowy-rainy', sunny: 'mdi:weather-sunny',
    windy: 'mdi:weather-windy', 'windy-variant': 'mdi:weather-windy-variant'};
  const WET = ['rainy', 'pouring', 'snowy', 'snowy-rainy', 'hail', 'lightning-rainy'];
  const hhmm = (d) => String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
  const rise = sun ? new Date(sun.attributes.next_rising) : null, set = sun ? new Date(sun.attributes.next_setting) : null;
  const mins = (d) => d.getHours() * 60 + d.getMinutes();
  const isDay = (d) => !rise || !set || (mins(d) >= mins(rise) && mins(d) < mins(set));
  const icon = (c, d) => {
    let i = IC[c] || 'mdi:weather-cloudy';
    if (d && !isDay(d)) { if (c === 'sunny') i = 'mdi:weather-night'; if (c === 'partlycloudy') i = 'mdi:weather-night-partly-cloudy'; }
    const col = WET.includes(c) ? '#0A84FF' : (c === 'sunny' && (!d || isDay(d))) ? '#FF9F0A' : 'var(--secondary-text-color)';
    return `<ha-icon icon="${i}" style="--mdc-icon-size:22px;color:${col}"></ha-icon>`;
  };
  const sg0 = (v) => (Math.round(v) > 0 ? '+' : '') + Math.round(v);
  if (!W.h || !W.d) return '<div style="padding:24px 16px;color:var(--secondary-text-color);font-size:13px">Завантаження прогнозу</div>';
  const now = Date.now() - 3600e3;
  const hours = W.h.filter((f) => new Date(f.datetime).getTime() >= now).slice(0, 13);
  const cols = [0, 2, 4, 6, 8, 10].map((i) => hours[i]).filter(Boolean).map((f) => {
    const d = new Date(f.datetime), p = f.precipitation_probability || 0;
    return `<div style="display:flex;flex-direction:column;align-items:center;gap:4px">
      <span style="font-size:12px;color:var(--secondary-text-color)">${String(d.getHours()).padStart(2, '0')}:00</span>${icon(f.condition, d)}
      <span style="font-size:15px;font-weight:500;color:var(--primary-text-color)">${sg0(f.temperature)}°</span>
      <span style="font-size:11px;height:13px;color:#0A84FF">${p >= 20 ? p + '%%' : ''}</span></div>`;
  }).join('');
  const wet = hours.map((f) => (f.precipitation_probability || 0) >= 50);
  const a = wet.indexOf(true);
  let hint;
  if (a < 0) hint = 'Без опадів найближчі 12 годин';
  else {
    let b = a; while (b + 1 < wet.length && wet[b + 1]) b++;
    const to = new Date(new Date(hours[b].datetime).getTime() + 3600e3);
    hint = (a <= 1 ? 'Опади зараз' : 'Опади з ' + hhmm(new Date(hours[a].datetime))) + (b + 1 < wet.length ? ' до ' + hhmm(to) : ', надовго');
  }
  const sunTxt = rise && set ? (rise < set ? 'схід о ' + hhmm(rise) : 'захід о ' + hhmm(set)) : '';
  const days = W.d.slice(0, 5);
  const lo = Math.min(...days.map((f) => f.templow ?? f.temperature)), hi = Math.max(...days.map((f) => f.temperature));
  const span = Math.max(hi - lo, 1);
  const DN = ['Нд', 'Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб'];
  const rows = days.map((f, i) => {
    const d = new Date(f.datetime), l = f.templow ?? f.temperature, h = f.temperature, p = f.precipitation_probability || 0;
    const col = h <= 5 ? '#64D2FF' : h <= 15 ? '#66D4A0' : '#FF9F0A';
    return `<div style="display:grid;grid-template-columns:72px 24px 36px 30px 1fr 30px;align-items:center;gap:8px;min-height:32px">
      <span style="font-size:14px;color:var(--primary-text-color)">${i === 0 ? 'Сьогодні' : DN[d.getDay()]}</span>${icon(f.condition)}
      <span style="font-size:12px;color:#0A84FF">${p >= 30 ? p + '%%' : ''}</span>
      <span style="font-size:14px;color:var(--secondary-text-color);text-align:right">${sg0(l)}°</span>
      <div style="height:6px;border-radius:3px;background:rgba(255,255,255,0.08);position:relative">
        <div style="position:absolute;left:${(l - lo) / span * 100}%%;width:${Math.max((h - l) / span * 100, 4)}%%;height:6px;border-radius:3px;background:${col}"></div></div>
      <span style="font-size:14px;color:var(--primary-text-color)">${sg0(h)}°</span></div>`;
  }).join('');
  return `<div style="padding:16px;text-align:left">
    <div style="display:grid;grid-template-columns:repeat(6,1fr)">${cols}</div>
    <div style="display:flex;justify-content:space-between;gap:8px;font-size:13px;color:var(--secondary-text-color);margin-top:12px">
      <span>${hint}</span><span style="white-space:nowrap">${sunTxt}</span></div>
    <div style="height:1px;background:rgba(255,255,255,0.08);margin:16px 0 8px"></div>
    <div>${rows}</div></div>`;
};
return `<div id="wxf">${W.html()}</div>`;
""" % {'wx': WX}


# "Типова доба": one card with the weekly CO2 count, a 24-cell typical-day strip and a dust/cooking footer.
# Chosen on 2026-11-10 from three design-agent concepts plus a critic round. It fetches hourly long-term
# statistics itself (14 local days, cached on window.__aqS for 15 min) and patches its shadow DOM on arrival.
STATS_JS = r"""
const IDS = ['%(co2)s', '%(pm)s', '%(voc)s'];
const S = window.__aqS || (window.__aqS = {t: 0, busy: false, data: null, cards: new Set()});
S.cards.add(this);
const day0 = new Date(); day0.setHours(0, 0, 0, 0);
if (!S.busy && Date.now() - S.t > 15 * 60e3 && hass && hass.callWS) {
  S.busy = true;
  hass.callWS({type: 'recorder/statistics_during_period', start_time: new Date(day0.getTime() - 14 * 864e5).toISOString(),
    end_time: day0.toISOString(), period: 'hour', statistic_ids: IDS, types: ['mean', 'max']})
    .then((r) => { S.data = r; S.t = Date.now(); })
    .catch(() => { S.t = Date.now() - 10 * 60e3; })
    .finally(() => { S.busy = false; S.cards.forEach((c) => { const el = c.shadowRoot && c.shadowRoot.querySelector('#aqs'); if (el && S.html) el.innerHTML = S.html(); }); });
}
S.html = () => {
  const G = '#32D74B', O = '#FF9F0A', R = '#FF453A', N = '#8E8E93';
  const muted = 'var(--secondary-text-color)', prim = 'var(--primary-text-color)';
  if (!S.data) return `<div style="padding:16px;font-size:13px;color:${muted}">Завантаження статистики</div>`;
  const ts = (v) => new Date(typeof v === 'number' ? v : Date.parse(v));
  const dayIdx = (d) => Math.floor((day0 - new Date(d.getFullYear(), d.getMonth(), d.getDate())) / 864e5);
  const grid = (id, key) => {
    const g = Array.from({length: 14}, () => Array(24).fill(null));
    (S.data[id] || []).forEach((p) => { const d = ts(p.start); const k = dayIdx(d) - 1; if (k >= 0 && k < 14 && p[key] != null) g[k][d.getHours()] = p[key]; });
    return g;
  };
  const avg = (a) => { const v = a.filter((x) => x != null); return v.length ? v.reduce((x, y) => x + y, 0) / v.length : null; };
  const co2 = grid(IDS[0], 'mean'), pmM = grid(IDS[1], 'mean'), pmX = grid(IDS[1], 'max'), vocX = grid(IDS[2], 'max');
  const valid = (row) => row.filter((x) => x != null).length >= 18;
  const last = co2.slice(0, 7), prev = co2.slice(7, 14);
  const vDays = last.filter(valid);
  if (!vDays.length) return `<div style="padding:16px;font-size:13px;color:${muted}">Немає даних за 7 днів</div>`;
  const m7 = avg(last.flat()), mp = prev.filter(valid).length >= 5 ? avg(prev.flat()) : null;
  const stuffy = vDays.filter((r) => avg(r) >= 800).length;
  const cls = (v) => v == null ? ['немає даних', N] : v < 800 ? ['свіжо', G] : v < 1200 ? ['задушливо', O] : ['дуже задушливо', R];
  const lead = cls(m7);
  const leadTxt = stuffy === 0 ? `<span style="color:${G}">Свіжо</span> усі ${vDays.length} днів`
    : `<span style="color:${lead[1] === G ? O : lead[1]}">Задушливо</span> ${stuffy} з ${vDays.length} днів`;
  const dl = mp ? Math.round((m7 / mp - 1) * 100) : null;
  const delta = dl == null ? 'попередній тиждень: мало даних' : `${dl > 0 ? '+' : ''}${dl} %% до попередніх 7 (${dl > 0 ? 'гірше' : dl < 0 ? 'краще' : 'так само'})`;
  const typ = Array.from({length: 24}, (_, h) => { const v = last.map((r) => r[h]).filter((x) => x != null); return v.length >= 3 ? avg(v) : null; });
  const cells = typ.map((v, h) => `<div title="${String(h).padStart(2, '0')}:00 · ${v == null ? '—' : Math.round(v) + ' ppm'}" style="height:28px;border-radius:3px;background:${v == null ? 'rgba(142,142,147,0.3)' : cls(v)[1]}"></div>`).join('');
  const run = (thr) => {
    const f = typ.map((v) => v != null && v >= thr);
    if (f.every(Boolean)) return {s: 0, len: 24};
    let best = null;
    for (let i = 0; i < 24; i++) {
      if (!f[i] || f[(i + 23) %% 24]) continue;
      let n = 0; while (n < 24 && f[(i + n) %% 24]) n++;
      if (!best || n > best.len) best = {s: i, len: n};
    }
    return best;
  };
  const r = run(1200) || run(800);
  const hh = (h) => String(h %% 24).padStart(2, '0') + ':00';
  let insight;
  if (!r) insight = `<span style="color:${G}">Свіжо цілодобово.</span>`;
  else if (r.len === 24) insight = 'Задушливо цілодобово. Провітрюйте частіше.';
  else {
    const hrs = Array.from({length: r.len}, (_, k) => (r.s + k) %% 24);
    const peak = Math.round(Math.max(...hrs.map((h) => typ[h])));
    const night = hrs.some((h) => h >= 18 || h < 6);
    insight = `Найгірше ${hh(r.s)}–${hh(r.s + r.len)}, до <span style="color:${cls(peak)[1]}">${peak} ppm</span>. ${night ? 'Провітрюйте перед сном.' : 'Провітрюйте частіше вдень.'}`;
  }
  const events = (a, b) => { let n = 0; for (let k = 0; k < 7; k++) { let prevOn = false; for (let h = 0; h < 24; h++) {
    const on = (a[k][h] != null && a[k][h] > 250) || (b[k][h] != null && b[k][h] > 35); if (on && !prevOn) n++; prevOn = on; } } return n; };
  const pmDays = pmM.slice(0, 7).filter(valid);
  const dirty = pmDays.filter((row) => avg(row) > 12).length;
  const cook = events(vocX, pmX), cookPrev = events(vocX.slice(7), pmX.slice(7));
  const pmTxt = dirty ? `Пил: <span style="color:${O}">помірно</span> ${dirty} з ${pmDays.length} днів` : `Пил: <span style="color:${G}">чисто</span> ${pmDays.length} з ${pmDays.length} днів`;
  const cookTxt = `<br>Сплески органіки або пилу: ${cook} (тиждень тому ${cookPrev})`;
  const sw = (c, t) => `<span style="display:inline-flex;align-items:center;gap:4px"><span style="width:8px;height:8px;border-radius:2px;background:${c}"></span>${t}</span>`;
  return `<div style="padding:16px;text-align:left;white-space:normal">
    <div style="font-size:12px;color:${muted}">CO₂ у вітальні, останні 7 днів</div>
    <div style="font-size:22px;font-weight:500;line-height:1.3;margin-top:4px;color:${prim}">${leadTxt}</div>
    <div style="font-size:13px;color:${muted};margin-top:2px">Середнє ${Math.round(m7)} ppm, ${delta}</div>
    <div style="font-size:12px;color:${muted};margin-top:16px">Типова доба: середнє за кожну годину</div>
    <div style="display:grid;grid-template-columns:repeat(24,minmax(0,1fr));gap:2px;margin-top:4px">${cells}</div>
    <div style="display:grid;grid-template-columns:repeat(4,1fr);font-size:11px;color:${muted};margin-top:4px"><span>00</span><span>06</span><span>12</span><span>18</span></div>
    <div style="display:flex;flex-wrap:wrap;gap:4px 12px;font-size:11px;color:${muted};margin-top:8px">${sw(G, 'свіжо')}${sw(O, 'задушливо')}${sw(R, 'дуже задушливо')}</div>
    <div style="font-size:15px;line-height:1.4;color:${prim};margin-top:16px">${insight}</div>
    <div style="font-size:13px;color:${muted};line-height:1.5;margin-top:12px;padding-top:12px;border-top:1px solid rgba(255,255,255,0.08)">${pmTxt}${cookTxt}</div></div>`;
};
return `<div id="aqs">${S.html()}</div>`;
""" % {'co2': CO2, 'pm': PM_IN, 'voc': VOC}


def co2_week():
    return {
        'type': 'custom:apexcharts-card',
        'graph_span': '6d',
        'span': {'end': 'day', 'offset': '-1d'},
        'experimental': {'color_threshold': True},
        'header': {'show': True, 'title': 'CO₂ у вітальні', 'show_states': False},
        'series': [{
            'entity': CO2, 'name': 'CO₂', 'type': 'column', 'float_precision': 0, 'show': {'datalabels': True},
            'statistics': {'type': 'mean', 'period': 'day', 'align': 'middle'},
            'color_threshold': [{'value': 0, 'color': '#32D74B'}, {'value': 800, 'color': '#FF9F0A'}, {'value': 1200, 'color': '#FF453A'}],
        }],
        'yaxis': [{'min': 0, 'max': '~1500', 'decimals': 0, 'show': False}],
        'apex_config': {
            'chart': {'height': 195},
            'subtitle': {'text': 'Середнє за добу, останні 7 днів. Пунктир: 1000 ppm', 'offsetY': -4, 'offsetX': 6,
                         'style': {'fontSize': '12px', 'fontWeight': 400, 'color': '#8e8e93'}},
            'grid': {'show': False, 'padding': {'right': 12, 'left': 4, 'bottom': -4}},
            'legend': {'show': False},
            'xaxis': {'labels': {'show': False}, 'axisTicks': {'show': False}},
            'dataLabels': {'enabled': True, 'offsetY': -10, 'background': {'enabled': False}, 'style': {'fontSize': '12px', 'fontWeight': 500, 'colors': ['#c7c7cc']}, 'formatter': 'EVAL:(v) => Math.round(v)'},
            'plotOptions': {'bar': {'columnWidth': '60%', 'borderRadius': 4, 'dataLabels': {'position': 'top'}}},
            'annotations': {'yaxis': [{'y': 1000, 'borderColor': '#FF453A', 'strokeDashArray': 4}]},
            'tooltip': {'x': {'formatter': "EVAL:(v) => { const d = new Date(v); return ['Нд','Пн','Вт','Ср','Чт','Пт','Сб'][d.getDay()] + ', ' + d.getDate() + '.' + (d.getMonth() + 1); }"}},
        },
    }


def pm_day():
    return {
        'type': 'custom:apexcharts-card',
        'graph_span': '24h',
        'header': {'show': True, 'title': 'Пил PM2.5', 'show_states': False},
        'all_series_config': {'float_precision': 1, 'group_by': {'func': 'avg', 'duration': '15min'}},
        'series': [
            {'entity': PM_IN, 'name': 'вдома', 'color': '#BF5AF2', 'stroke_width': 3},
            {'entity': PM_OUT, 'name': 'надворі', 'color': '#8E8E93', 'stroke_width': 2},
        ],
        'yaxis': [{'min': 0, 'max': '~15', 'decimals': 0, 'apex_config': {'tickAmount': 3,
                   'labels': {'style': {'colors': '#8e8e93'}}}}],
        'apex_config': {'chart': {'height': 190},
                        'subtitle': {'text': 'µg/m³ за добу. До 12: чисто', 'offsetY': -4, 'offsetX': 6,
                                     'style': {'fontSize': '12px', 'fontWeight': 400, 'color': '#8e8e93'}},
                        'stroke': {'dashArray': [0, 4]},
                        'grid': {'show': True, 'borderColor': 'rgba(255,255,255,0.06)', 'strokeDashArray': 0,
                                 'xaxis': {'lines': {'show': False}}},
                        'legend': {'show': True, 'position': 'top', 'horizontalAlign': 'left', 'fontSize': '12px',
                                   'labels': {'colors': '#c7c7cc'}, 'markers': {'size': 5}, 'offsetY': -6},
                        'xaxis': {'labels': {'format': 'HH:mm', 'datetimeUTC': False, 'style': {'colors': '#8e8e93'}}},
                        'tooltip': {'shared': True, 'x': {'format': 'HH:mm'}}},
    }


def device(entity, name, icon):
    return {'type': 'tile', 'entity': entity, 'name': name, 'icon': icon, 'vertical': False,
            'tap_action': {'action': 'toggle', 'confirmation': {'text': f'Перемкнути: {name}?'}},
            'icon_tap_action': {'action': 'more-info'},
            'grid_options': {'columns': 6, 'rows': 1}}


def sections():
    hero = bc(HERO_JS, [CO2, VOC, PM_IN, PM_OUT, AQI, WX], extra={'grid_options': {'columns': 'full', 'rows': 'auto'}},
              tap={'action': 'more-info', 'entity': CO2})
    forecast = bc(FORECAST_JS, [WX, 'sun.sun'], extra={'grid_options': {'columns': 'full', 'rows': 'auto'}},
                  tap={'action': 'more-info', 'entity': WX})
    # Parked since 2026-11-10 (user: readings moved into the hero, device tiles only when action is needed).
    parked = [bc(AIR_JS, [CO2, VOC, PM_IN], extra={'grid_options': {'columns': 'full', 'rows': 'auto'}}),
              device(HUM, 'Зволожувач', 'mdi:air-humidifier'), device(DEHUM, 'Осушувач ванни', 'mdi:water-minus')]
    for c in parked:
        c['visibility'] = copy.deepcopy(PARK)
    gap = {'card_mod': {'style': ':host { display: block; margin-top: 16px; }'}}
    # Two columns on desktop: air left, weather and history right. A phone reads them top to bottom.
    left = {'type': 'grid', 'column_span': 1, MARK: True, 'cards': [heading('Стан', 'mdi:weather-windy'), hero] +
            suggestions() + [room_tile(*r) for r in ROOMS] + parked}
    right = {'type': 'grid', 'column_span': 1, MARK: True, 'cards': [heading('Прогноз', 'mdi:weather-partly-cloudy'), forecast,
             dict(heading('Статистика', 'mdi:chart-bar'), **gap),
             bc(STATS_JS, [CO2], extra={'grid_options': {'columns': 'full', 'rows': 'auto'}}, tap={'action': 'more-info', 'entity': CO2})]
             + [dict(c, visibility=copy.deepcopy(PARK)) for c in (co2_week(), pm_day())]}
    return [left, right]


def park(sec):
    for c in sec.get('cards', []):
        c['visibility'] = copy.deepcopy(PARK)


def main():
    d = json.load(open(SCR + 'dash.json'))
    new = copy.deepcopy(d)
    vi = {v.get('path'): i for i, v in enumerate(new['views'])}
    w = new['views'][vi['weather']]
    old = [s for s in w['sections'] if not s.get(MARK)]
    for s in old:
        park(s)
    w['title'] = 'Повітря і погода'
    w['max_columns'] = 2
    w['sections'] = sections() + old

    a = new['views'][vi['air']]
    old_a = [s for s in a['sections'] if not s.get(MARK)]
    for s in old_a:
        park(s)
    link = {'type': 'grid', MARK: True, 'cards': [
        heading('Якість повітря', 'mdi:air-filter'),
        {'type': 'tile', 'entity': CO2, 'name': 'Тепер на вкладці «Повітря і погода»', 'icon': 'mdi:arrow-right-circle',
         'tap_action': {'action': 'navigate', 'navigation_path': '/lovelace/weather'}, 'grid_options': {'columns': 'full'}}]}
    a['sections'] = [link] + old_a
    a['visible'] = False
    json.dump(new, open(SCR + 'dash_new.json', 'w'), ensure_ascii=False, indent=1)
    print('ok', len(json.dumps(w, ensure_ascii=False)))


main()
