// 콘텐츠 QA 보조 검증 모듈 (독립 pilot, 게임 코드와 분리)
//
// 실제 구조 근거 (main play.html, v68 기준):
// - 마을 사건 VEV: {id:'v_020', v:마을인덱스, n:제목, vp:[중심 주민 id...],
//   ask, cl:{주민id:소문 단서}, a:[도입 대사], ch:[[장 제목, 할 일, 대사, 선택?], ...],
//   af:{주민id:[결과1,결과2,결과3] 대사}, k:[결말 한 줄 x3]}
// - 의뢰인은 vp[0] 한 명뿐이다 (VES[S.vp[0]]=S). 같은 주민이 두 사건의 vp[0]이면
//   뒤 사건이 인덱스를 덮어 앞 사건은 시작할 수 없다.
// - 소문 단서 VEC, 사건 뒤 대사 VEA도 주민당 1건만 유지된다.
// - 선택 효과 문자열: Y<번호>:<값> 친밀도, Z<번호> 결과 번호, 그 외 xEff 코드
//   (g 돈, f 명성, b 악명, m 선악, S 민심, q 물약, L 추천장, x 경험, c 비용, h/H 체력).
// - 진행 상태는 P.sa[id] = {c:장 번호, g:의뢰인, z:결과 번호, end:완료 날짜}.
//   end가 있으면 재실행되지 않는다. 최종 선택에 Z가 없으면 z가 비어 후일담이 나오지 않는다.
// - 수첩 장면(first/draft 지시서): 때 코드 10개, 선택은 01/04/08/09만 정확히 2개,
//   효과는 정해진 목록, 수첩 글은 장면마다 1~2줄·40자 이내·전체 중복 금지.
//
// scope 구분:
// - 'actual'  : 실제 코드/데이터 구조상 깨지거나 도달 불가능해지는 검사
// - 'proposal': 기획 지시서 기준 제안 검사 (수치 범위 등, 구현이 달라도 게임은 돈다)

const RESIDENT_RE = /^c\d+_\d+$/;
const EFFECT_TOKEN_RE = /^([A-Za-z])(-?(?:\d+(?:\.\d+)?|\.\d+))?(?::(-?\d+))?$/;
const KNOWN_EFFECTS = new Set(['g', 'f', 'b', 'm', 'S', 'q', 'L', 'x', 'c', 'h', 'H', 'X', 'T', 'A', 'Y', 'Z', 'i', '=']);

export const FIRST_TIMES = {
  '01': { code: 'elder1', speaker: '촌장', choices: 2 },
  '02': { code: 'inn1', speaker: '여관주인', choices: 0 },
  '03': { code: 'talk3', speaker: '', choices: 0 },
  '04': { code: 'win1', speaker: '', choices: 2 },
  '05': { code: 'hurt1', speaker: '', choices: 0 },
  '06': { code: 'gift1', speaker: '', choices: 0 },
  '07': { code: 'sell1', speaker: '상인', choices: 0 },
  '08': { code: 'fish1', speaker: '', choices: 2 },
  '09': { code: 'work1', speaker: '촌장', choices: 2 },
  '10': { code: 'town2', speaker: '', choices: 0 },
};
export const FIRST_EFFECTS = new Set(['없음', '회복', '물약 +1', '돈 +20', '돈 -20', '선악 +1', '선악 +2', '선악 -1', '민심 +3', '경험']);

function err(list, scope, code, id, message) {
  list.push({ level: 'error', scope, code, id, message });
}
function warn(list, scope, code, id, message) {
  list.push({ level: 'warn', scope, code, id, message });
}

// 효과 문자열("m3 f2 S8 Y0:20 Z1")을 토큰 목록으로 나눈다. 못 읽는 토큰은 null.
export function parseEffects(str) {
  if (typeof str !== 'string') return null;
  const out = [];
  for (const tok of str.trim().split(/\s+/).filter(Boolean)) {
    const m = EFFECT_TOKEN_RE.exec(tok);
    if (!m) return null;
    out.push({ code: m[1], value: m[2] === undefined ? null : Number(m[2]), sub: m[3] === undefined ? null : Number(m[3]), raw: tok });
  }
  return out;
}

// 선택 배열에서 효과 문자열들을 모은다.
// 실제 선택 구조: [글, 부제, 판정?, [성공 효과, 성공 대사] | [실패 효과, 실패 대사]...]
// 단순 형태 [글, 효과문자열]도 받아들인다 (기획 데이터 검사용).
// 효과 문자열처럼 보이는지: 모든 토큰이 영문자로 시작하고 숫자/점/콜론을 포함
function looksLikeEffects(str) {
  const toks = str.trim().split(/\s+/).filter(Boolean);
  return toks.length > 0 && toks.every(tok => /^[A-Za-z]/.test(tok) && /[\d.:-]/.test(tok));
}
function choiceEffectStrings(choice) {
  const out = [];
  if (!Array.isArray(choice)) return out;
  for (const part of choice.slice(1)) {
    if (typeof part === 'string' && looksLikeEffects(part)) out.push(part);
    else if (Array.isArray(part) && typeof part[0] === 'string' && looksLikeEffects(part[0])) out.push(part[0]);
  }
  return out;
}

/**
 * 마을 사건 목록 검증.
 * @param {Array} events VEV 형태 사건 배열
 * @param {object} ctx { villages: Map<마을인덱스, Set<주민id>> | {인덱스:[주민id]},
 *                       residents?: Set<주민id> 전체 명단 }
 * @returns {Array<{level,scope,code,id,message}>}
 */
export function validateVillageEvents(events, ctx = {}) {
  const errors = [];
  if (!Array.isArray(events)) return [{ level: 'error', scope: 'actual', code: 'not-array', id: null, message: '사건 목록이 배열이 아닙니다' }];

  const villageResidents = new Map();
  const rawVillages = ctx?.villages instanceof Map ? ctx.villages : new Map(Object.entries(ctx?.villages ?? {}).map(([k, v]) => [Number(k), v]));
  for (const [k, v] of rawVillages) villageResidents.set(Number(k), new Set(Array.isArray(v) || v instanceof Set ? v : []));
  const allResidents = ctx?.residents && typeof ctx.residents[Symbol.iterator] === 'function' ? new Set(ctx.residents) : null;

  const seenIds = new Map();
  const seenGivers = new Map(); // vp[0] -> 사건 id (VES 덮어쓰기)
  const seenClue = new Map();   // cl 키 -> 사건 id (VEC 덮어쓰기)
  const seenAfter = new Map();  // af 키 -> 사건 id (VEA 덮어쓰기)

  for (const ev of events) {
    const id = ev?.id ?? null;
    if (!id || typeof id !== 'string') { err(errors, 'actual', 'missing-id', id, '사건 id가 없습니다'); continue; }
    if (seenIds.has(id)) err(errors, 'actual', 'duplicate-id', id, `사건 id 중복: ${seenIds.get(id)}와 겹칩니다 (P.sa 키 충돌)`);
    seenIds.set(id, id);

    // 마을
    if (!Number.isInteger(ev.v)) err(errors, 'actual', 'bad-village', id, `마을 인덱스가 정수가 아닙니다: ${ev.v}`);
    else if (villageResidents.size && !villageResidents.has(ev.v)) err(errors, 'actual', 'unknown-village', id, `없는 마을 인덱스: ${ev.v}`);

    // 중심 주민
    const vp = Array.isArray(ev.vp) ? ev.vp : [];
    if (!vp.length) err(errors, 'actual', 'missing-vp', id, '중심 주민(vp)이 없습니다');
    if (vp.length < 2 || vp.length > 3) warn(errors, 'proposal', 'vp-count', id, `중심 주민 ${vp.length}명 (기획 틀 2~3명)`);
    const dupVp = vp.filter((r, i) => vp.indexOf(r) !== i);
    if (dupVp.length) err(errors, 'actual', 'duplicate-vp', id, `중심 주민 중복: ${[...new Set(dupVp)].join(', ')}`);
    for (const r of vp) checkResident(errors, id, r, ev.v, villageResidents, allResidents, '중심 주민');

    if (vp[0]) {
      if (seenGivers.has(vp[0])) err(errors, 'actual', 'duplicate-giver', id, `최초 의뢰자 ${vp[0]}가 ${seenGivers.get(vp[0])}와 겹칩니다. VES 인덱스가 덮어써져 앞 사건은 시작할 수 없습니다`);
      seenGivers.set(vp[0], id);
    }

    // 소문 단서 / 사건 뒤 대사 키
    for (const r of Object.keys(ev.cl ?? {})) {
      checkResident(errors, id, r, ev.v, villageResidents, allResidents, '소문 단서 주민');
      if (seenClue.has(r) && seenClue.get(r) !== id) warn(errors, 'actual', 'clue-overwrite', id, `소문 단서 주민 ${r}가 ${seenClue.get(r)}와 겹칩니다. VEC는 주민당 1건만 유지됩니다`);
      seenClue.set(r, id);
    }
    for (const [r, lines] of Object.entries(ev.af ?? {})) {
      checkResident(errors, id, r, ev.v, villageResidents, allResidents, '사건 뒤 대사 주민');
      if (seenAfter.has(r) && seenAfter.get(r) !== id) warn(errors, 'actual', 'after-overwrite', id, `사건 뒤 대사 주민 ${r}가 ${seenAfter.get(r)}와 겹칩니다. VEA는 주민당 1건만 유지됩니다`);
      seenAfter.set(r, id);
      if (!Array.isArray(lines) || lines.length !== 3) warn(errors, 'proposal', 'after-lines', id, `${r} 사건 뒤 대사가 결과 3개분(배열 길이 3)이 아닙니다`);
      else lines.forEach((t, i) => { if (!t) warn(errors, 'proposal', 'after-missing', id, `${r} 결과 ${i + 1} 뒤 대사가 비어 있습니다 (일반 대사로 폴백)`); });
    }
    for (const r of vp) {
      if (!ev.af || !(r in ev.af)) warn(errors, 'proposal', 'after-missing-vp', id, `중심 주민 ${r}의 사건 뒤 대사가 없습니다`);
    }

    // 장과 선택
    const ch = Array.isArray(ev.ch) ? ev.ch : [];
    if (!ch.length) err(errors, 'actual', 'missing-chapters', id, '장(ch)이 없습니다');
    if (ch.length < 2 || ch.length > 4) warn(errors, 'proposal', 'chapter-count', id, `장 ${ch.length}개 (기획 2~4단계)`);
    ch.forEach((chapter, ci) => {
      const task = Array.isArray(chapter) ? chapter[1] : null;
      if (typeof task !== 'string' || !/^[TPWKN@]/.test(task)) err(errors, 'actual', 'bad-task', id, `${ci + 1}장 할 일 기호를 읽을 수 없습니다: ${task}`);
      const m = /^[TPWKN](\d*)@(\d+)$/.exec(task ?? '');
      if (m && Number(m[2]) >= vp.length) err(errors, 'actual', 'bad-task-target', id, `${ci + 1}장 대상 @${m[2]}가 중심 주민 수(${vp.length})를 넘습니다`);
      const choices = Array.isArray(chapter) ? chapter[3] : null;
      if (choices !== undefined && !Array.isArray(choices)) err(errors, 'actual', 'bad-choices', id, `${ci + 1}장 선택이 배열이 아닙니다`);
      for (const choice of Array.isArray(choices) ? choices : []) checkChoiceEffects(errors, id, ci, choice, vp.length);
    });

    // 마지막 장 선택의 Z(결과 번호): 없으면 후일담이 나오지 않고, 중복되면 결말이 겹친다
    const lastChoices = ch.length && Array.isArray(ch[ch.length - 1]) ? ch[ch.length - 1][3] : null;
    if (Array.isArray(lastChoices) && lastChoices.length) {
      const zs = [];
      for (const choice of lastChoices) {
        // 성공/실패 분기가 같은 Z를 쓰는 것은 실제 데이터의 정상 패턴이라 선택 단위로 접는다
        const found = [...new Set(choiceEffectStrings(choice).flatMap(s => parseEffects(s) ?? []).filter(t => t.code === 'Z').map(t => t.value))];
        if (!found.length) err(errors, 'actual', 'missing-z', id, `마지막 장 선택 "${choice[0]}"에 Z(결과 번호)가 없습니다. 후일담 대사가 나오지 않습니다`);
        if (found.length > 1) err(errors, 'actual', 'multiple-z', id, `마지막 장 선택 "${choice[0]}"의 성공/실패 결과 번호가 다릅니다: ${found.join(', ')}`);
        zs.push(...found);
      }
      const dupZ = zs.filter((z, i) => zs.indexOf(z) !== i);
      if (dupZ.length) err(errors, 'actual', 'duplicate-z', id, `결과 번호 Z 중복: ${[...new Set(dupZ)].join(', ')}`);
      for (const z of zs) if (![1, 2, 3].includes(z)) err(errors, 'actual', 'bad-z', id, `결과 번호는 1~3이어야 합니다: Z${z}`);
    } else if (ch.length) {
      warn(errors, 'proposal', 'no-final-choice', id, '마지막 장에 선택이 없습니다 (선행/실리/방관 3선택 기획)');
    }

    if (!Array.isArray(ev.k) || ev.k.length !== 3 || ev.k.some(t => !t)) {
      warn(errors, 'proposal', 'ending-lines', id, '결말 한 줄(k)이 결과 3개분으로 채워져 있지 않습니다');
    }
  }
  return errors;
}

function checkResident(errors, id, r, village, villageResidents, allResidents, role) {
  if (typeof r !== 'string' || !RESIDENT_RE.test(r)) {
    err(errors, 'actual', 'bad-resident-id', id, `${role} id 형식이 잘못됐습니다: ${r}`);
    return;
  }
  if (allResidents && !allResidents.has(r)) err(errors, 'actual', 'unknown-resident', id, `${role} ${r}가 주민 명단에 없습니다`);
  const inVillage = villageResidents.get(village);
  if (inVillage && inVillage.size && !inVillage.has(r)) {
    err(errors, 'actual', 'resident-not-in-village', id, `${role} ${r}가 마을 ${village} 주민이 아닙니다`);
  }
}

function checkChoiceEffects(errors, id, ci, choice, vpCount) {
  if (!Array.isArray(choice) || typeof choice[0] !== 'string' || !choice[0]) {
    err(errors, 'actual', 'bad-choice', id, `${ci + 1}장 선택 형식이 잘못됐습니다`);
    return;
  }
  for (const str of choiceEffectStrings(choice)) {
    const tokens = parseEffects(str);
    if (!tokens) { err(errors, 'actual', 'bad-effect', id, `${ci + 1}장 선택 "${choice[0]}" 효과 문자열을 읽을 수 없습니다: ${str}`); continue; }
    for (const t of tokens) {
      if (!KNOWN_EFFECTS.has(t.code)) err(errors, 'actual', 'unknown-effect', id, `${ci + 1}장 선택 "${choice[0]}"에 없는 효과 코드: ${t.raw}`);
      if (t.code === 'Y') {
        if (t.value === null || t.value < 0 || t.value >= vpCount) err(errors, 'actual', 'bad-affinity-target', id, `친밀도 대상 Y${t.value}가 중심 주민 범위를 벗어납니다`);
        if (t.sub !== null && (t.sub < -30 || t.sub > 30)) warn(errors, 'proposal', 'affinity-range', id, `친밀도 변화 ${t.sub} (기획 -30~+30)`);
      }
      if (t.code === 'S' && t.value !== null && (t.value < -15 || t.value > 15)) {
        warn(errors, 'proposal', 'morale-range', id, `민심 변화 ${t.value} (기획 -15~+15). 참고: 실제 코드는 현재 마을에 적용합니다`);
      }
    }
  }
}

/**
 * 수첩 장면 검증. 입력은 파싱된 장면 객체 배열:
 * {no:'01', code:'elder1', title, lines:[{who,text}], choices:[{text,effect,result}], record}
 */
export function validateFirstScenes(scenes) {
  const errors = [];
  if (!Array.isArray(scenes)) return [{ level: 'error', scope: 'actual', code: 'not-array', id: null, message: '장면 목록이 배열이 아닙니다' }];
  const seenCodes = new Map();
  const seenNotes = new Map();
  for (const sc of scenes) {
    const id = sc?.no ?? sc?.code ?? null;
    const spec = FIRST_TIMES[sc?.no];
    if (!spec) { err(errors, 'actual', 'unknown-scene', id, `없는 장면 번호: ${sc?.no}`); continue; }
    if (sc.code !== spec.code) err(errors, 'actual', 'bad-time-code', id, `때 코드는 ${spec.code}여야 합니다: ${sc.code}`);
    if (seenCodes.has(sc.code)) err(errors, 'actual', 'duplicate-time-code', id, `때 코드 중복: ${sc.code} (${seenCodes.get(sc.code)}와 겹침). 한 번만 실행 보장이 깨집니다`);
    seenCodes.set(sc.code, id);

    const lines = Array.isArray(sc.lines) ? sc.lines : [];
    if (lines.length < 6 || lines.length > 9) err(errors, 'proposal', 'scene-lines', id, `장면 ${lines.length}줄 (지시서 6~9줄)`);
    const allowed = new Set(['재규', '설명', '수첩', ...(spec.speaker ? [spec.speaker] : [])]);
    let notes = 0;
    for (const rawLine of lines) {
      const line = rawLine && typeof rawLine === 'object' ? rawLine : {};
      const who = String(line.who ?? '').split('.')[0];
      if (!allowed.has(who)) err(errors, 'actual', 'bad-speaker', id, `이 장면에 나올 수 없는 사람: ${line.who}`);
      const text = String(line.text ?? '');
      if (who === '수첩') {
        notes++;
        if (text.length > 40) err(errors, 'proposal', 'note-too-long', id, `수첩 글 ${text.length}자 (40자까지)`);
        if (seenNotes.has(text)) err(errors, 'proposal', 'duplicate-note', id, `수첩 글이 ${seenNotes.get(text)} 장면과 같습니다`);
        seenNotes.set(text, id);
      } else if (text.length > 60) {
        err(errors, 'proposal', 'line-too-long', id, `장면 줄 ${text.length}자 (60자까지)`);
      }
    }
    if (notes < 1 || notes > 2) err(errors, 'proposal', 'note-count', id, `수첩 글 ${notes}줄 (1~2줄)`);
    if (spec.speaker && !lines.some(l => String(l?.who ?? '').split('.')[0] === spec.speaker)) {
      err(errors, 'actual', 'missing-speaker', id, `${spec.speaker}이 한 번은 말해야 합니다`);
    }

    const choices = Array.isArray(sc.choices) ? sc.choices : [];
    if (choices.length !== spec.choices) err(errors, 'actual', 'choice-count', id, `선택 ${choices.length}개 (이 장면은 정확히 ${spec.choices}개)`);
    for (const rawC of choices) {
      const c = rawC && typeof rawC === 'object' ? rawC : {};
      if (!c.text || c.text.length > 20) err(errors, 'proposal', 'choice-text', id, `선택 글은 20자까지: ${c.text}`);
      if (!c.result || c.result.length > 60) err(errors, 'proposal', 'choice-result', id, '선택 결과가 없거나 60자를 넘습니다');
      const effects = String(c.effect ?? '').split(',').map(s => s.trim()).filter(Boolean);
      if (!effects.length || effects.length > 2 || effects.some(e => !FIRST_EFFECTS.has(e))) {
        err(errors, 'actual', 'bad-first-effect', id, `없는 효과: ${c.effect}`);
      }
    }
    if (typeof sc.record !== 'string' || !sc.record || sc.record.length > 50) err(errors, 'proposal', 'record', id, '기록은 한 줄 50자까지여야 합니다');
  }
  return errors;
}

/**
 * 저장 상태(P.sa 형태) 점검: 1회 실행/완료 보상 중복 위험.
 * @param {object} sa {사건id:{c,g,z,end}}
 * @param {Array} events VEV 형태 사건 배열
 * @param {object} opts {quests?: 진행 중 퀘스트 목록 [{sg:사건id}]}
 */
export function checkSaveState(sa, events, opts = {}) {
  const errors = [];
  const byId = new Map((Array.isArray(events) ? events : []).filter(e => e && typeof e === 'object').map(e => [e.id, e]));
  const questSg = new Set((opts.quests ?? []).map(q => q.sg).filter(Boolean));
  for (const [id, rawS] of Object.entries(sa && typeof sa === 'object' ? sa : {})) {
    const s = rawS && typeof rawS === 'object' ? rawS : null;
    if (!s) { err(errors, 'actual', 'bad-save-entry', id, '저장 상태가 객체가 아닙니다'); continue; }
    const ev = byId.get(id);
    if (!ev) { warn(errors, 'actual', 'orphan-save', id, '저장 상태는 있는데 사건 데이터가 없습니다 (삭제된 사건이거나 구버전 저장)'); continue; }
    const chapters = Array.isArray(ev.ch) ? ev.ch.length : 0;
    if (s.end && !s.z) err(errors, 'actual', 'end-without-z', id, '완료(end)인데 결과 번호(z)가 없습니다. 후일담이 나오지 않고 결말 표시가 어긋납니다');
    if (s.end && questSg.has(id)) err(errors, 'actual', 'end-with-quest', id, '완료됐는데 진행 중 퀘스트가 남아 있습니다. 완료 보상이 다시 지급될 위험이 있습니다');
    if (!s.end && Number.isInteger(s.c) && chapters && (s.c < 0 || s.c >= chapters)) {
      err(errors, 'actual', 'chapter-out-of-range', id, `진행 장 ${s.c}가 장 수(${chapters})를 벗어납니다. 재개 시 잠길 수 있습니다`);
    }
    if (!s.end && s.z) warn(errors, 'actual', 'z-before-end', id, '완료 전인데 결과 번호가 기록돼 있습니다. 재개 후 다른 선택을 해도 후일담이 먼저 정해질 수 있습니다');
    if (s.g && Array.isArray(ev.vp) && !ev.vp.includes(s.g)) {
      warn(errors, 'actual', 'giver-mismatch', id, `의뢰인 ${s.g}가 중심 주민 목록에 없습니다`);
    }
  }
  return errors;
}

export function summarize(errors) {
  if (!Array.isArray(errors)) errors = [];
  return {
    ok: !errors.some(e => e.level === 'error'),
    errors: errors.filter(e => e.level === 'error').length,
    warnings: errors.filter(e => e.level === 'warn').length,
    actual: errors.filter(e => e.scope === 'actual').length,
    proposal: errors.filter(e => e.scope === 'proposal').length,
  };
}
