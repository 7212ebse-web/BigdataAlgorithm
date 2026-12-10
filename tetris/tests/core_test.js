// 테트리스 코어 로직 자체 점검 (node tests/core_test.js)
// index.html의 <script>를 꺼내 가짜 DOM에서 실행한 뒤 충돌·회전·라인 클리어·상태 전환을 검사한다.
const fs = require("fs");
const path = require("path");
const assert = require("assert");

const html = fs.readFileSync(path.join(__dirname, "../src/tetris/static/index.html"), "utf8");
const code = html.match(/<script>([\s\S]*)<\/script>/)[1];

const fakeCtx = new Proxy({}, { get: () => () => {}, set: () => true });
const el = () => ({ getContext: () => fakeCtx, width: 300, height: 600, textContent: "",
  classList: { add() {}, remove() {} }, addEventListener() {} });
const handlers = {};
const sandbox = {
  document: { getElementById: el, addEventListener: (n, f) => (handlers[n] = f) },
  requestAnimationFrame: () => {}, Math, Array, Object,
};
const fn = new Function(...Object.keys(sandbox), code +
  "\nreturn {COLS,ROWS,SHAPES,emptyBoard,rotate,collides,merge,clearLines,tryRotate,spawn,dropInterval,game,newGame,setState,move,hardDrop};");
const T = fn(...Object.values(sandbox));

// 1) 7가지 테트로미노
assert.deepStrictEqual(Object.keys(T.SHAPES).sort(), ["I", "J", "L", "O", "S", "T", "Z"]);
// 2) 회전 4번 = 원래 모양
for (const s of Object.values(T.SHAPES)) assert.deepStrictEqual(T.rotate(T.rotate(T.rotate(T.rotate(s)))), s);
// 3) 벽/바닥 충돌
const b = T.emptyBoard();
assert.ok(T.collides(b, { shape: T.SHAPES.O, x: -1, y: 0 }), "왼쪽 벽");
assert.ok(T.collides(b, { shape: T.SHAPES.O, x: 9, y: 0 }), "오른쪽 벽");
assert.ok(T.collides(b, { shape: T.SHAPES.O, x: 0, y: 19 }), "바닥");
assert.ok(!T.collides(b, { shape: T.SHAPES.O, x: 0, y: 18 }), "바닥 바로 위는 OK");
// 4) 블록 충돌
const b2 = T.emptyBoard(); b2[10][4] = "Z";
assert.ok(T.collides(b2, { shape: T.SHAPES.O, x: 4, y: 9 }));
// 5) 라인 클리어 (2줄 동시)
const b3 = T.emptyBoard(); b3[19] = Array(10).fill("I"); b3[18] = Array(10).fill("J"); b3[17][0] = "T";
const r = T.clearLines(b3);
assert.strictEqual(r.cleared, 2);
assert.strictEqual(r.board[19][0], "T");
assert.strictEqual(r.board.length, 20);
// 6) 벽에 붙은 I 회전 시 wall kick
const iPiece = { ...T.spawn("I"), x: -1, y: 5, shape: T.rotate(T.SHAPES.I) };
assert.ok(!T.collides(T.emptyBoard(), T.tryRotate(T.emptyBoard(), iPiece)));
// 7) 레벨이 오를수록 낙하 간격 감소
assert.ok(T.dropInterval(5) < T.dropInterval(1));
// 8) 상태 전환: start → playing → paused → playing, 하드드롭 후 점수 증가
assert.strictEqual(T.game.state, "start");
T.newGame(); assert.strictEqual(T.game.state, "playing");
T.setState("paused"); assert.strictEqual(T.game.state, "paused");
T.setState("playing");
T.hardDrop(); assert.ok(T.game.score > 0);
// 9) 블록을 계속 쌓으면 game over
for (let i = 0; i < 200 && T.game.state === "playing"; i++) T.hardDrop();
assert.strictEqual(T.game.state, "gameover");

console.log("tetris core: all 9 checks passed");
