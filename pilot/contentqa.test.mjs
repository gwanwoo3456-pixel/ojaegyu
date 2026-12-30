import { test } from 'node:test';
import assert from 'node:assert/strict';
import { validateVillageEvents, validateFirstScenes, checkSaveState, parseEffects, summarize } from './contentqa.mjs';

// 실제 VEV 구조를 본뜬 유효한 사건 (020 꿀마루굴 형태)
const validEvent = () => ({
  id: 'v_020', v: 12, n: '저장고 꿀과 숟가락 자국',
  vp: ['c12_10', 'c12_17', 'c12_1'],
  ask: '"꿀 도둑 좀 잡아 주실래요?"',
  cl: { c12_6: '소문 단서' },
  a: ['v.sad:꿀이 또 줄었어요.'],
  ch: [
    ['벌 회의', 'T@2', ['v:벌들이 회의한대요.']],
    ['뚜껑 수집가', 'T@1', ['v:뚜껑만 모았어.']],
    ['벌 세금', 'T@0', ['v:도둑이 저였네요.'], [
      ['체면을 지켜 준다', '벌 세금', { k: '말', p: 0.62 }, ['m3 f2 S8 Y0:20 Y1:15 Y2:10 q1 L1 Z1', '성공 대사'], ['m2 S6 Z1', '실패 대사']],
      ['범인을 공개한다', '', { k: '운', p: 0.55 }, ['g40 q1 f3 S-4 Y0:-25 Y1:10 Z2', '성공 대사']],
      ['못 본 걸로 한다', '', ['S-4 Y0:-5 Y1:-10 Z3', '결과 대사']],
    ]],
  ],
  af: {
    c12_10: ['결과1 대사', '결과2 대사', '결과3 대사'],
    c12_17: ['결과1 대사', '결과2 대사', '결과3 대사'],
    c12_1: ['결과1 대사', '결과2 대사', '결과3 대사'],
  },
  k: ['결말1', '결말2', '결말3'],
});
const ctx = {
  villages: { 12: ['c12_10', 'c12_17', 'c12_1', 'c12_6'], 76: ['c76_10', 'c76_13', 'c76_16'] },
  residents: new Set(['c12_10', 'c12_17', 'c12_1', 'c12_6', 'c76_10', 'c76_13', 'c76_16']),
};
const codes = errs => errs.map(e => e.code);

test('유효한 마을 사건은 오류가 없다', () => {
  const errs = validateVillageEvents([validEvent()], ctx);
  assert.deepEqual(errs.filter(e => e.level === 'error'), []);
  assert.equal(summarize(errs).ok, true);
});

test('사건 ID 중복과 최초 의뢰자 중복을 잡는다', () => {
  const a = validEvent();
  const b = validEvent(); // 같은 id, 같은 vp[0]
  const errs = validateVillageEvents([a, b], ctx);
  assert.ok(codes(errs).includes('duplicate-id'));
  assert.ok(codes(errs).includes('duplicate-giver'));
});

test('잘못된 주민 ID와 마을 소속 불일치를 잡는다', () => {
  const ev = validEvent();
  ev.vp = ['c12_10', 'c99_1', '밀풋'];
  ev.cl = { c76_10: '다른 마을 주민의 소문' };
  const errs = validateVillageEvents([ev], ctx);
  assert.ok(codes(errs).includes('unknown-resident'));       // c99_1 명단에 없음
  assert.ok(codes(errs).includes('bad-resident-id'));        // 밀풋 형식 오류
  assert.ok(codes(errs).includes('resident-not-in-village')); // c76_10은 12번 마을 주민 아님
});

test('없는 마을 인덱스를 잡는다', () => {
  const ev = validEvent();
  ev.v = 999;
  assert.ok(codes(validateVillageEvents([ev], ctx)).includes('unknown-village'));
});

test('마지막 선택에 Z가 없거나 중복되면 잡는다', () => {
  const ev = validEvent();
  ev.ch[2][3][2] = ['못 본 걸로 한다', '', ['S-4 Y0:-5', '결과 대사']]; // Z3 제거
  assert.ok(codes(validateVillageEvents([ev], ctx)).includes('missing-z'));

  const ev2 = validEvent();
  ev2.ch[2][3][2] = ['못 본 걸로 한다', '', ['S-4 Z1', '결과 대사']]; // Z1 중복
  assert.ok(codes(validateVillageEvents([ev2], ctx)).includes('duplicate-z'));
});

test('잘못된 선택지 효과와 친밀도 대상을 잡는다', () => {
  const ev = validEvent();
  ev.ch[2][3][0][3] = ['m3 Q9 Y7:20 Z1', '성공 대사']; // 없는 코드 Q, Y7 범위 밖
  const errs = validateVillageEvents([ev], ctx);
  assert.ok(codes(errs).includes('unknown-effect'));
  assert.ok(codes(errs).includes('bad-affinity-target'));
});

test('후속 대사 누락은 제안 경고로 구분된다', () => {
  const ev = validEvent();
  ev.af.c12_10 = ['결과1 대사', '', '결과3 대사'];
  delete ev.af.c12_1;
  const errs = validateVillageEvents([ev], ctx);
  const after = errs.filter(e => e.code.startsWith('after-'));
  assert.ok(after.length >= 2);
  assert.ok(after.every(e => e.scope === 'proposal' && e.level === 'warn'));
});

test('효과 문자열 파싱', () => {
  assert.deepEqual(parseEffects('m3 S-4 Y0:20 Z1').map(t => [t.code, t.value, t.sub]),
    [['m', 3, null], ['S', -4, null], ['Y', 0, 20], ['Z', 1, null]]);
  assert.equal(parseEffects('이상한 문자열!'), null);
});

const validScene = () => ({
  no: '01', code: 'elder1', title: '촌장님, 안녕하세요',
  lines: [
    { who: '설명', text: '촌장이 문 앞에서 손님을 살핀다.' },
    { who: '재규', text: '안녕하세요. 지나가던 사람인데요.' },
    { who: '촌장', text: '왜 떨고 계세요?' },
    { who: '수첩', text: '촌장님께는 먼저 인사! 그다음에 용건!' },
    { who: '재규.flat', text: '(첫인상이 굳어 버렸네.)' },
    { who: '촌장', text: '구경은 공짜예요.' },
  ],
  choices: [
    { text: '고개 숙여 감사한다', effect: '민심 +3', result: '촌장이 웃으며 지도를 그려 준다.' },
    { text: '우물 위치를 묻는다', effect: '회복', result: '물 한 바가지에 목이 풀린다.' },
  ],
  record: '촌장님께 먼저 인사했더니 마을이 조금 덜 낯설어졌다.',
});

test('유효한 수첩 장면은 오류가 없다', () => {
  assert.deepEqual(validateFirstScenes([validScene()]), []);
});

test('수첩 장면: 때 코드 중복, 선택 개수, 없는 효과를 잡는다', () => {
  const a = validScene();
  const b = validScene();
  b.no = '09'; // elder1 코드 그대로라 09의 work1과 불일치 + 중복
  b.choices = [{ text: '사례를 받는다', effect: '돈 +999', result: '부자가 됐다.' }];
  const errs = validateFirstScenes([a, b]);
  assert.ok(codes(errs).includes('bad-time-code'));
  assert.ok(codes(errs).includes('duplicate-time-code'));
  assert.ok(codes(errs).includes('choice-count'));
  assert.ok(codes(errs).includes('bad-first-effect'));
  assert.ok(codes(errs).includes('duplicate-note'));
});

test('수첩 장면: 나올 수 없는 사람과 긴 수첩 글을 잡는다', () => {
  const sc = validScene();
  sc.lines.push({ who: '루나', text: '안녕!' });
  sc.lines[3].text = '가'.repeat(41);
  const errs = validateFirstScenes([sc]);
  assert.ok(codes(errs).includes('bad-speaker'));
  assert.ok(codes(errs).includes('note-too-long'));
});

test('저장 재개: 정상 완료 상태는 오류가 없다', () => {
  const errs = checkSaveState({ v_020: { c: 2, g: 'c12_10', z: 1, end: 12 } }, [validEvent()]);
  assert.deepEqual(errs, []);
});

test('저장 재개: 완료인데 퀘스트가 남으면 보상 중복 위험을 잡는다', () => {
  const errs = checkSaveState(
    { v_020: { c: 2, g: 'c12_10', z: 1, end: 12 } },
    [validEvent()],
    { quests: [{ sg: 'v_020' }] },
  );
  assert.ok(codes(errs).includes('end-with-quest'));
});

test('저장 재개: z 없는 완료, 장 범위 초과, 고아 저장을 잡는다', () => {
  const errs = checkSaveState(
    { v_020: { c: 9, g: 'c12_10', end: 12 }, v_999: { c: 0 } },
    [validEvent()],
  );
  assert.ok(codes(errs).includes('end-without-z'));
  assert.ok(codes(errs).includes('orphan-save'));
  const errs2 = checkSaveState({ v_020: { c: 9, g: 'c12_10' } }, [validEvent()]);
  assert.ok(codes(errs2).includes('chapter-out-of-range'));
});

// 실제 v68 VEV 3편 축약 회귀: 소수점 선행 효과(x.12, h.95), 판정 없는 직접 선택
// [글, 부제, 효과문자열, 대사] 구조를 그대로 쓴다.
const realCtx = {
  villages: {
    12: ['c12_10', 'c12_17', 'c12_1', 'c12_6', 'c12_20', 'c12_11'],
    76: ['c76_10', 'c76_13', 'c76_16', 'c76_1'],
    97: ['c97_27', 'c97_25', 'c97_12', 'c97_0'],
  },
};
const realEvents = () => ([
  { id: 'v_020', v: 12, n: '저장고 꿀과 숟가락 자국', vp: ['c12_10', 'c12_17', 'c12_1'],
    cl: { c12_6: '단서', c12_20: '단서', c12_11: '단서' },
    ch: [
      ['벌 회의', 'T@2', ['v:대사']],
      ['뚜껑 수집가', 'T@1', ['v:대사'], [
        ['뚜껑을 살펴본다', '', { k: '눈치', p: 0.6 }, ['x.12', '성공'], ['x.06', '실패']],
        ['믿어 준다', '', 'm1 Y1:5', '대사'],
      ]],
      ['벌 세금', 'T@0', ['v:대사'], [
        ['체면을 지켜 준다', '벌 세금', { k: '말', p: 0.62 }, ['m3 f2 S8 Y0:20 Y1:15 Y2:10 q1 L1 Z1', '성공'], ['m2 f1 S6 Y0:15 Y1:15 Y2:10 q1 Z1', '실패']],
        ['범인을 공개한다', '', { k: '운', p: 0.55 }, ['g40 q1 f3 S-4 Y0:-25 Y1:10 Z2', '성공'], ['g20 f1 S-2 Y0:-10 Y1:10 Z2', '실패']],
        ['못 본 걸로 한다', '', 'S-4 Y0:-5 Y1:-10 Z3', '대사'],
      ]],
    ],
    af: { c12_10: ['a', 'b', 'c'], c12_17: ['a', 'b', 'c'], c12_1: ['a', 'b', 'c'], c12_11: ['a'] },
    k: ['결말1', '결말2', '결말3'] },
  { id: 'v_071', v: 76, n: '자기 손을 찾으러 온 어른들', vp: ['c76_10', 'c76_13', 'c76_16'],
    cl: { c76_1: '단서', c76_13: '단서' },
    ch: [
      ['글방 선생', 'T@1', ['v:대사']],
      ['무덤지기', 'T@2', ['v:대사'], [
        ['먼지를 닦아 준다', '', 'm2 Y2:5', '대사'],
        ['옮기기를 제안한다', '', { k: '지혜', p: 0.6 }, ['x.12', '성공'], ['x.06', '실패']],
      ]],
      ['질긴 풀', 'P5@1', ['v:대사']],
      ['회의', 'T@0', ['v:대사'], [
        ['손도장을 옮긴다', '', { k: '손', p: 0.62 }, ['m3 f2 S8 Y0:20 Y1:15 Y2:15 q1 Z1', '성공'], ['m2 f1 S6 Y0:15 Y1:10 Y2:10 q1 Z1', '실패']],
        ['채굴을 돕는다', '', { k: '힘', p: 0.6 }, ['g150 m-2 S-6 Y0:-20 Y1:-10 Y2:-15 Z2', '성공'], ['g60 m-2 S-6 Y0:-20 Y1:-10 Y2:-15 Z2', '실패']],
        ['마을에 맡긴다', '', 'S-3 Y0:-5 Y2:-5 Z3', '대사'],
      ]],
    ],
    af: { c76_10: ['a', 'b', 'c'], c76_13: ['a', 'b', 'c'], c76_16: ['a', 'b', 'c'], c76_1: ['a'] },
    k: ['결말1', '결말2', '결말3'] },
  { id: 'v_099', v: 97, n: '낮잠 자는 박쥐와 장갑 한 짝', vp: ['c97_27', 'c97_25', 'c97_12', 'c97_0'],
    cl: { c97_0: '단서', c97_25: '단서' },
    ch: [
      ['코르스', 'T@1', ['v:대사'], [
        ['두드려 본다', '', { k: '눈치', p: 0.6 }, ['x.12 h.95', '성공'], ['x.06', '실패']],
        ['맡긴다', '', 'm1', '대사'],
      ]],
      ['라비칸', 'T@2', ['v:대사'], [
        ['기다려 준다', '', 'm2 Y2:10', '대사'],
        ['말을 건다', '', { k: '말', p: 0.6 }, ['m1 Y2:8', '성공'], ['Y2:3', '실패']],
      ]],
      ['종이박쥐', 'T@0', ['v:대사'], [
        ['종이박쥐로 낚는다', '', { k: '손', p: 0.62 }, ['m3 f2 S8 Y0:10 Y1:10 Y2:20 q1 Z1', '성공'], ['m2 f1 S6 Y0:5 Y1:8 Y2:15 q1 Z1', '실패']],
        ['몰래 꺼내 사례를 받는다', '', { k: '말', p: 0.55 }, ['g80 f1 S2 Y0:5 Y2:-10 Z2', '성공'], ['g25 S1 Y0:5 Y2:-10 Z2', '실패']],
        ['기다린다', '', 'Z3', '대사'],
      ]],
    ],
    af: { c97_27: ['a', 'b', 'c'], c97_25: ['a', 'b', 'c'], c97_12: ['a', 'b', 'c'], c97_0: ['a', 0, 'c'] },
    k: ['결말1', '결말2', '결말3'] },
]);

test('실제 v68 VEV 3편 축약 데이터는 actual 오류가 없다', () => {
  const errs = validateVillageEvents(realEvents(), realCtx);
  assert.deepEqual(errs.filter(e => e.level === 'error'), []);
  // 제안 경고(중심 4명, 후속 대사 빈칸 등)는 actual 오류와 분리돼 있어야 한다
  assert.ok(errs.every(e => e.scope === 'proposal' || e.level === 'warn'));
});

test('소수점 선행 효과를 읽는다', () => {
  assert.deepEqual(parseEffects('x.12 h.95').map(t => [t.code, t.value]), [['x', 0.12], ['h', 0.95]]);
});

test('판정 없는 직접 선택의 여러 토큰 효과를 버리지 않는다', () => {
  const ev = realEvents()[0];
  ev.ch[2][3][2] = ['못 본 걸로 한다', '', 'S-4 Y0:-5 Y1:-10', '대사']; // Z3 제거
  assert.ok(codes(validateVillageEvents([ev], realCtx)).includes('missing-z'));
});

test('잘못된 타입/null 입력도 오류 배열로 안전하게 반환한다', () => {
  assert.ok(Array.isArray(validateVillageEvents([{ id: 'v_invalid', v: 1, vp: ['c1_1'], ch: [['x', 'T@0', [], 42]] }])));
  assert.ok(Array.isArray(validateVillageEvents([null, 42, 'x'], null)));
  assert.ok(Array.isArray(validateVillageEvents(null)));
  assert.ok(Array.isArray(validateFirstScenes([{ no: '01', code: 'elder1', lines: [null] }])));
  assert.ok(Array.isArray(validateFirstScenes([null])));
  assert.ok(Array.isArray(checkSaveState({ v_020: null }, realEvents())));
  assert.ok(codes(checkSaveState({ v_020: null }, realEvents())).includes('bad-save-entry'));
  assert.ok(Array.isArray(checkSaveState(null, null)));
});
