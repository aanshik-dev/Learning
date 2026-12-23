# JavaScript Deep Dive (Basic → Advanced) — OA & Interview Guide

> **Why this file matters most for your OA:** JavaScript is **6 out of 20 MCQs (12 marks)** *plus* overlaps heavily with **Debugging (6 marks)** and **Coding Problems (60 marks)** if you code in JS. That's up to 78/100 marks touched by JS.
>
> **OA question style (from your sample):**
>
> ```js
> let n = 0;
> const add = async () => { n += await 1; };
> await Promise.all([add(), add(), add()]);
> console.log(n); // 1, NOT 3!
> ```
>
> Expect short, brutal snippets testing **exact evaluation order, closures, microtasks, mutation vs copying, and coercion**.

---

## Table of Contents

1. [Types, Values, Coercion &amp; Equality](#1-types-values-coercion--equality)
2. [Scope, Hoisting, Temporal Dead Zone &amp; Execution Context](#2-scope-hoisting-temporal-dead-zone--execution-context)
3. [Closures &amp; Lexical Environment](#3-closures--lexical-environment)
4. [`this`, Call/Apply/Bind &amp; Arrow Functions](#4-this-callapplybind--arrow-functions)
5. [Objects, Arrays, References &amp; Mutation](#5-objects-arrays-references--mutation)
6. [Prototypes, Inheritance &amp; Classes](#6-prototypes-inheritance--classes)
7. [Functions, Higher-Order Functions &amp; Subtle Traps](#7-functions-higher-order-functions--subtle-traps)
8. [Asynchronous JS: Event Loop, Microtasks, Promises &amp; `async/await`](#8-asynchronous-js-event-loop-microtasks-promises--asyncawait)
9. [Modern JS Internals (Map/Set, WeakMap, Iterators, Generators, Proxy, Errors)](#9-modern-js-internals)
10. [Tricky OA &#34;What Does This Print?&#34; Practice Set (20 Questions)](#10-tricky-oa-what-does-this-print-practice-set)
11. [Interview Questions (Basic → Advanced)](#11-interview-questions-basic--advanced)

---

## 1. Types, Values, Coercion & Equality

### The 8 Data Types

- **7 Primitives (immutable, passed by value):** `string`, `number`, `bigint`, `boolean`, `undefined`, `symbol`, `null`
- **1 Non-primitive (mutable, passed by reference value):** `object` (includes plain objects, arrays, functions, Date, RegExp, Map, Set, etc.)

### `typeof` Quirks (Guaranteed MCQ fodder)

```js
typeof undefined      // "undefined"
typeof null           // "object"   <-- historic JS bug!
typeof NaN            // "number"
typeof Infinity       // "number"
typeof []             // "object"   <-- use Array.isArray([])
typeof {}             // "object"
typeof function(){}   // "function" <-- callable object
typeof (() => {})     // "function"
typeof Symbol()       // "symbol"
typeof 10n            // "bigint"
typeof undeclaredVar  // "undefined" (does NOT throw!)
```

### Falsy Values (Only 8 — memorize all 8!)

`false`, `0`, `-0`, `0n`, `""`, `null`, `undefined`, `NaN`
Everything else is **truthy** — including `[]`, `{}`, `"0"`, `"false"`, `" "`, `new Boolean(false)`, `function(){}`.

### Type Coercion Rules

1. **`+` (binary plus):** If *either* operand is a string (after `ToPrimitive`), it does **string concatenation**. Otherwise numeric addition.
2. **`-`, `*`, `/`, `%`, `<`, `>`:** Convert both sides to numbers (exception: `<`/`>` with *two strings* compares lexicographically!).
3. **Objects → Primitives:** Calls `[Symbol.toPrimitive]`, then `valueOf()` (for numeric hint) or `toString()` (for string hint).
   - `[].toString()` → `""`
   - `[1, 2].toString()` → `"1,2"`
   - `({}).toString()` → `"[object Object]"`
   - `Number(null)` → `0`, `Number(undefined)` → `NaN`, `Number("")` → `0`, `Number([])` → `0`, `Number([5])` → `5`, `Number([1,2])` → `NaN`, `Number({})` → `NaN`

```js

"5" + 3       // "53"
"5" - 3       // 2
true + true   // 2
1 + "2" + 3   // "123"
1 + 2 + "3"   // "33"   (evaluated left-to-right!)
[] + []       // ""
[] + {}       // "[object Object]"
undefined + 1 // NaN
"10" > "2"    // false  (string comparison: "1" < "2"!)
"10" > 2      // true   (numeric comparison: 10 > 2!)
1 < 2 < 3     // true   -> (1 < 2) < 3 -> true < 3 -> 1 < 3 -> true
3 > 2 > 1     // false  -> (3 > 2) > 1 -> true > 1 -> 1 > 1 -> false
```

### `==` (Abstract Equality) vs `===` (Strict Equality) vs `Object.is`

- `===`: No coercion. Special cases: `NaN === NaN` is `false`; `+0 === -0` is `true`.
- `Object.is(a, b)`: Like `===`, EXCEPT `Object.is(NaN, NaN)` is `true` and `Object.is(+0, -0)` is `false`. (React uses `Object.is` to compare hook dependencies and state!)
- `==` key rules:
  - `null == undefined` is `true` (and neither equals anything else, NOT even `0`, `""`, or `false`!).
  - `NaN == anything` is `false`.
  - Boolean is converted to Number FIRST: `true → 1`, `false → 0`.
  - String vs Number → String converted to Number.
  - Object vs Primitive → Object converted via `ToPrimitive`.

```js
null == undefined  // true
null == 0          // false
null >= 0          // true!  (>= uses ToNumber: Number(null) is 0, 0 >= 0)
null > 0           // false  (0 > 0)
"" == 0            // true
" " == 0           // true
[] == false        // true   ([] -> "" -> 0, false -> 0)
[] == ![]          // true!  (![] is false, then [] == false -> true)
[1] == "1"         // true
[1] == true        // true
0.1 + 0.2 === 0.3  // false  (0.30000000000000004, IEEE-754 float)
```

### Short-Circuit Operators: `&&`, `||`, `??`

They return **one of the actual operands**, NOT a boolean!

- `a || b`: returns `a` if `a` is **truthy**, else `b`. (Falls back on `0`, `""`, `false`!)
- `a ?? b` (Nullish Coalescing): returns `a` if `a` is NOT `null` or `undefined`, else `b`. (Preserves `0`, `""`, `false`!)
- `a && b`: returns `a` if `a` is **falsy**, else `b`.
- `?.` (Optional Chaining): short-circuits to `undefined` if left side is `null`/`undefined`. Does NOT catch errors thrown inside a function if the function exists.

```js
0 || 42           // 42
0 ?? 42           // 0
"" ?? "default"   // ""
null ?? "default" // "default"
"a" && "b"        // "b"
0 && "b"          // 0
```

### Floating-Point & `Number` Gotchas

- Safe integer range: `Number.MIN_SAFE_INTEGER` to `Number.MAX_SAFE_INTEGER` (`±(2^53 - 1)` ≈ `±9e15`). Above that, precision silently breaks (`9007199254740992 === 9007199254740993` is `true`). Use `BigInt` for big integers.
- `isNaN("abc")` is `true` (coerces first!). **`Number.isNaN("abc")` is `false`** (only returns `true` for actual `NaN`).
- `parseInt("08")` is `8` in modern JS, `parseInt("10px")` is `10`, `parseInt(0.0000005)` is `5` (converts to `"5e-7"` string first!).
- **Classic trap:** `["1", "2", "3"].map(parseInt)` → `[1, NaN, NaN]`!
  - Because `map` calls `parseInt("1", 0)`, `parseInt("2", 1)`, `parseInt("3", 2)`. Radix `1` is invalid; `"3"` is invalid in base `2`.

---

## 2. Scope, Hoisting, Temporal Dead Zone & Execution Context

### Execution Context (How JS actually runs)

Every time code runs (global or function call), JS creates an Execution Context in **two phases**:

1. **Creation (Memory) Phase:**
   - `var` declarations are hoisted and initialized to **`undefined`**.
   - `function foo() {}` declarations are hoisted with their **entire function body**.
   - `let` / `const` / `class` declarations are hoisted into the lexical environment **uninitialized** → accessing them before declaration throws `ReferenceError` (**Temporal Dead Zone / TDZ**).
2. **Execution Phase:**
   - Lines execute top-to-bottom; assignments happen here.

```js
console.log(a); // undefined (hoisted var)
console.log(b); // ReferenceError (TDZ!)
console.log(fn()); // "hi" (full function hoisted)
console.log(expr); // undefined (var hoisted, NOT the function!)
expr(); // TypeError: expr is not a function

var a = 1;
let b = 2;
function fn() { return "hi"; }
var expr = function() { return "bye"; };
```

### Scope Types

- **Global scope**
- **Function scope:** `var` is function-scoped (ignores `if`, `for`, `{}` blocks!).
- **Block scope:** `let`, `const` are block-scoped (confined to `{}`).
- **Lexical scope:** A function's outer scope is determined by **where it is written in source code**, NOT where it is called!

### Tricky TDZ & Shadowing Cases

```js
let x = 10;
{
  // TDZ shadows outer x for the ENTIRE block!
  console.log(x); // ReferenceError (NOT 10!)
  let x = 20;
}
```

```js
// Default parameters have their own scope and left-to-right TDZ
function f(a = b, b = 1) {}
f(); // ReferenceError: Cannot access 'b' before initialization
```

```js
// Precedence: function declaration vs var
console.log(typeof foo); // "function"
var foo = 10;
function foo() {}
console.log(typeof foo); // "number" (assignment runs in execution phase)
```

```js
// Accidental global in sloppy mode
function test() {
  var a = b = 5; // parsed as: b = 5; var a = b;
}
test();
console.log(typeof a); // "undefined"
console.log(typeof b); // "number" (5 leaked to global in non-strict mode!)
// In "use strict", b = 5 throws ReferenceError.
```

---

## 3. Closures & Lexical Environment

**Definition:** A closure is a function bundled together with references to its surrounding lexical environment (NOT copies of values!).

### Live Reference (Not Snapshot!)

```js
function outer() {
  let count = 0;
  return {
    inc: () => ++count,
    get: () => count,
  };
}
const c = outer();
c.inc(); c.inc();
console.log(c.get()); // 2
// count is STILL alive on the heap because inc & get close over it.
```

### The #1 Classic Loop Trap (`var` vs `let`)

```js
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 0);
}
// Prints: 3, 3, 3
// Why: ONE shared `i` binding across all iterations. By the time timers run, i === 3.

for (let i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 0);
}
// Prints: 0, 1, 2
// Why: `let` creates a fresh binding per loop iteration.
```

Fix for `var` (pre-ES6): IIFE `(function(j){ setTimeout(() => console.log(j), 0); })(i)` or `setTimeout(console.log, 0, i)`.

### Stale Capture / Snapshot Trap

```js
function make() {
  let x = 0;
  const msg = `Count is ${x}`; // evaluated ONCE when x is 0!
  return {
    inc() { x++; },
    log() { console.log(msg); },     // always prints "Count is 0"
    logNow() { console.log(`Count is ${x}`); }, // reads live x
  };
}
const m = make();
m.inc(); m.inc();
m.log();    // "Count is 0"
m.logNow(); // "Count is 2"
```

(This is the *exact* mechanism behind React stale closure bugs in `useEffect`/`useCallback`!)

### Practical Closure Uses

- Private state / encapsulation (module pattern)
- Memoization / caching
- Currying & partial application
- Debounce & throttle
- Function factories (`once`, `retry`)

```js
const once = (fn) => {
  let called = false, result;
  return (...args) => {
    if (!called) { called = true; result = fn(...args); }
    return result;
  };
};
```

### Memory Note

Closures keep referenced variables alive. In JS engines, only variables actually referenced by *some* inner closure (or if `eval` is present) are retained, though naive engines/scopes share a single context object across sibling closures inside the same outer function — if one sibling lives forever, a large unused variable referenced by *another* sibling can stay retained!

---

## 4. `this`, Call/Apply/Bind & Arrow Functions

### The 5 Rules of `this` (in priority order, highest → lowest)

1. **`new` binding:** `new Foo()` → `this` is the newly created object.
2. **Arrow function:** **NO own `this`!** Captures `this` lexically from enclosing scope at *creation time*. `call`/`apply`/`bind` CANNOT change an arrow function's `this`!
3. **Explicit binding:** `fn.call(obj, a, b)`, `fn.apply(obj, [a, b])`, `fn.bind(obj, a)` → `this` is `obj`.
4. **Implicit binding:** `obj.fn()` → `this` is `obj` (the object immediately before the dot *at the call site*).
5. **Default binding:** bare `fn()` → `undefined` in strict mode (and ES modules / classes), `globalThis` in sloppy mode.

```js
const obj = {
  x: 10,
  normal() { return this.x; },
  arrow: () => this.x,
};

obj.normal();          // 10
obj.arrow();           // undefined (arrow captured outer/global `this`, NOT obj!)

const fn = obj.normal; // LOST implicit binding!
fn();                  // TypeError in strict mode (this is undefined), undefined in sloppy

setTimeout(obj.normal, 0);        // loses `this`!
setTimeout(() => obj.normal(), 0); // works: 10
setTimeout(obj.normal.bind(obj), 0); // works: 10
```

### Subtle `bind` Traps

- **Double `bind`:** Only the **FIRST** `bind` wins!
  ```js
  function f() { return this.a; }
  const g = f.bind({ a: 1 }).bind({ a: 2 });
  g(); // 1, NOT 2!
  ```
- **`new` overrides `bind`:** `new (f.bind({ a: 1 }))()` creates a brand new object as `this`, ignoring `{ a: 1 }`. (Partial arguments from `bind` *are* kept!)
- **Arrow function + `bind`:** Ignored! `(() => this).bind({ a: 1 })()` still uses lexical `this`.
- **No `arguments` in arrow functions:** Arrow functions inherit `arguments` from the enclosing non-arrow function (use rest params `...args`).

---

## 5. Objects, Arrays, References & Mutation

### References & Aliasing

```js
const a = { x: 1 };
const b = a;
b.x = 2;
console.log(a.x); // 2 (same object reference)

const c = { x: 2 };
console.log(a === c); // false (different references!)
```

### Shallow Copy vs Deep Copy

- **Shallow copy:** `{ ...obj }`, `Object.assign({}, obj)`, `[...arr]`, `arr.slice()`
  - Top-level properties copied; **nested objects/arrays still share references!**

  ```js
  const orig = { a: 1, nested: { b: 2 } };
  const copy = { ...orig };
  copy.nested.b = 99;
  console.log(orig.nested.b); // 99! (shared nested ref)
  ```
- **Deep copy:**
  - `structuredClone(obj)`: Handles nested objects, arrays, Map, Set, Date, RegExp, circular references. Throws on functions, Symbols, DOM nodes.
  - `JSON.parse(JSON.stringify(obj))`: Loses `undefined`, functions, `Symbol`, `NaN`/`Infinity` (→ `null`), converts `Date` to string, drops `Map`/`Set` (→ `{}`), crashes on `BigInt` and circular refs!

### Array Methods: Mutating vs Non-Mutating (Huge OA & Debugging Trap!)

| Mutates original!                         | Returns new array / value (non-mutating)                                                               |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| `push`, `pop`, `shift`, `unshift` | `concat`, `slice`, `join`                                                                        |
| `splice`                                | `map`, `filter`, `reduce`, `flat`, `flatMap`                                                 |
| **`sort`**, **`reverse`** | **`toSorted`**, **`toReversed`**, **`toSpliced`**, **`with`** (ES2023) |
| `fill`, `copyWithin`                  | `find`, `findIndex`, `some`, `every`, `includes`, `indexOf`                                |

### Classic Array Traps

1. **`sort()` sorts as STRINGS by default!**
   ```js
   [10, 2, 1, 20].sort();              // [1, 10, 2, 20]  <-- WRONG for numbers!
   [10, 2, 1, 20].sort((a, b) => a - b); // [1, 2, 10, 20] <-- Correct!
   // Also MUTATES the original array in place!
   ```
2. **Sparse arrays:** `map`/`forEach`/`filter`/`reduce` **skip holes**, while `for` loops visit `undefined`, and `Array.from({length: 3})` creates dense `undefined` elements.
   ```js
   new Array(3).map(() => 1);          // [ <3 empty items> ]  <-- NOT [1, 1, 1]!
   Array.from({ length: 3 }, () => 1); // [1, 1, 1]
   new Array(3).fill(1);               // [1, 1, 1]
   ```
3. **`fill({})` shares the SAME object reference!**
   ```js
   const grid = new Array(3).fill([]);
   grid[0].push(1);
   console.log(grid); // [[1], [1], [1]]  <-- Classic bug in 2D DP tables!
   // Fix:
   const ok = Array.from({ length: 3 }, () => []);
   ```
4. **`reduce` without initial value:** On an empty array → throws `TypeError`! On a 1-element array → returns that element without calling callback.
5. **`indexOf` vs `includes`:** `[NaN].indexOf(NaN)` is `-1`, while `[NaN].includes(NaN)` is `true`! (SameValueZero)
6. **Object keys are always strings (or Symbols)!**
   ```js
   const obj = {};
   const a = { key: "a" }, b = { key: "b" };
   obj[a] = 123;
   obj[b] = 456;
   console.log(obj[a]); // 456! Both keys became "[object Object]"!
   ```
7. **Property key ordering:** Integer-like string keys (`"0"`, `"2"`, `"10"`) are iterated FIRST in ascending numeric order, then other string keys in insertion order, then Symbols.
8. **Creating empty arrays/objects with `const`:** `const` freezes the *binding*, NOT the value. You can still mutate properties/elements (`arr.push(1)` works; `arr = []` throws). Use `Object.freeze()` for shallow immutability.
9. **`delete arr[1]`:** Leaves an empty hole, does NOT update `arr.length`!
10. **Setting `arr.length = 2`:** Truncates the array immediately!

---

## 6. Prototypes, Inheritance & Classes

Every object has an internal `[[Prototype]]` link (inspected via `Object.getPrototypeOf(obj)`).
Property lookup walks up the prototype chain until found or `null`.

```js
const proto = { greet() { return `Hi ${this.name}`; } };
const user = Object.create(proto);
user.name = "Sam";
user.greet(); // "Hi Sam" (`this` is `user`, method lives on `proto`)
"greet" in user;                    // true (walks prototype chain)
Object.hasOwn(user, "greet");       // false (own properties only)
```

### Important Distinctions

- `fn.prototype` is the object assigned as `[[Prototype]]` to instances created by `new fn()`.
- `Object.getPrototypeOf(fn)` is `Function.prototype` (NOT `fn.prototype`!).
- `class` in JS is syntactic sugar over prototypes, with a few real differences:
  - Classes are **NOT hoisted** (TDZ).
  - Class bodies run in **strict mode**.
  - Must be called with `new` (throws `TypeError` otherwise).
  - Methods on class prototype are **non-enumerable**.
  - Private fields (`#secret`) are truly private and throw `SyntaxError` if accessed outside.
- `Object.create(null)` creates a dictionary with NO prototype (no `toString`, no `hasOwnProperty` — safe from prototype pollution!).
- **What `new Foo()` does (4 steps):**
  1. Creates a brand new empty object `{}`.
  2. Sets its `[[Prototype]]` to `Foo.prototype`.
  3. Calls `Foo` with `this` bound to that object.
  4. If `Foo` returns an **object**, return that object; otherwise return the newly created object. (Returning a primitive is ignored!)

---

## 7. Functions, Higher-Order Functions & Subtle Traps

### Pass-by-Sharing

JS passes object references **by value**. You can mutate the passed object, but reassigning the parameter does NOT change the caller's variable:

```js
function modify(o) {
  o.a = 2;       // mutates caller's object!
  o = { a: 99 }; // only reassigns local param `o`!
}
const x = { a: 1 };
modify(x);
console.log(x.a); // 2
```

### Evaluation Order Trap (Left-to-Right + Compound Assignment!)

```js
let n = 0;
const add = async () => { n += await 1; };
```

Per the ECMAScript spec, `lhs += rhs` evaluates **LHS first** (reads `n`, which is `0`), **then evaluates RHS** (`await 1` suspends the function and yields control!), and when resumed, computes `0 + 1` and assigns `1` back to `n`!
All 3 calls read `0` synchronously before suspending, then each writes `1` → final result is **`1`**!
Compare with:

```js
let n = 0;
const add = async () => { const v = await 1; n += v; };
await Promise.all([add(), add(), add()]);
console.log(n); // 3! (reads n AFTER the await!)
```

That single distinction is the exact style of your OA screenshot!

### `try / catch / finally` Return Trap

`finally` ALWAYS runs, and a `return` (or `throw`) inside `finally` **overrides** any `return` or `throw` from `try` or `catch`!

```js
function test() {
  try {
    return 1;
  } finally {
    return 2;
  }
}
test(); // 2!

function test2() {
  let x = 1;
  try {
    return x;  // captures return value 1 before finally runs
  } finally {
    x = 2;     // modifies x, NOT the already-captured return value!
  }
}
test2(); // 1!
```

---

## 8. Asynchronous JS: Event Loop, Microtasks, Promises & `async/await`

> **High probability:** Expect at least 2–3 questions on this section alone.

### Browser / JS Runtime Execution Order

1. **Call Stack** runs synchronous code until completely empty.
2. **Microtask Queue** drains **completely** (including new microtasks queued *while* draining!).
   - What goes here: `Promise.then / catch / finally`, code after `await`, `queueMicrotask()`, `MutationObserver`.
   - *(In Node.js: `process.nextTick` runs BEFORE the Promise microtask queue!)*
3. **(Browser) Render step** if needed.
4. **Macrotask (Task) Queue** runs **ONE** task, then back to step 2 (drain ALL microtasks again!).
   - What goes here: `setTimeout`, `setInterval`, I/O callbacks, UI events, `MessageChannel`, `setImmediate` (Node).

```js
console.log("1");
setTimeout(() => console.log("2"), 0);
Promise.resolve().then(() => {
  console.log("3");
  Promise.resolve().then(() => console.log("4"));
});
console.log("5");
// Output: 1, 5, 3, 4, 2
```

### Promise Internals (Every Rule!)

1. **The executor `(resolve, reject) => { ... }` runs SYNCHRONOUSLY!**
   ```js
   console.log("A");
   new Promise((resolve) => {
     console.log("B"); // synchronous!
     resolve("C");
     console.log("D"); // ALSO synchronous! resolve() does NOT return!
   }).then(console.log);
   console.log("E");
   // Output: A, B, D, E, C
   ```
2. **Promises settle ONCE.** Subsequent `resolve()`/`reject()` calls are silently ignored.
3. **`.then()` always returns a NEW Promise** and always runs asynchronously (even if the promise is already resolved).
4. **Value passthrough:** `.then(nonFunction)` ignores the non-function and passes the value/rejection straight through!
   ```js
   Promise.resolve(1)
     .then(2)            // ignored! (not a function)
     .then(Promise.resolve(3)) // ignored!
     .then(console.log); // prints 1!
   ```
5. **`.catch()` recovers the chain** unless it throws/returns a rejected promise.
   ```js
   Promise.reject("err")
     .catch(() => "recovered")
     .then(console.log); // "recovered"
   ```
6. **`.finally(cb)`** receives NO arguments, preserves the original value/rejection, and only overrides if it throws or returns a rejected promise (it *waits* for a returned promise).
7. **Synchronous `throw` inside `new Promise` or `.then`** automatically rejects the promise. **Synchronous `throw` inside `setTimeout` inside `new Promise` does NOT reject it!**

### `async / await` Desugaring Rules

- An `async` function **ALWAYS returns a Promise** (even if it returns a plain number `return 5` → `Promise.resolve(5)`).
- Everything **before** the first `await` executes **synchronously**.
- `await expr` pauses *only that async function*, wraps `expr` in `Promise.resolve(expr)` (if not already a promise), and schedules the remainder as a **microtask**.
- **`return await p` vs `return p` inside `try/catch`:**
  - `try { return p; } catch (e) {}` → **does NOT catch** rejection of `p`! The caller gets the rejection.
  - `try { return await p; } catch (e) {}` → **DOES catch** rejection of `p`!
- **`forEach` with `async` does NOT await!**
  ```js
  // BUG: prints "done" immediately!
  arr.forEach(async (item) => { await work(item); });
  console.log("done");
  // Fix sequential: for (const item of arr) { await work(item); }
  // Fix parallel:   await Promise.all(arr.map((item) => work(item)));
  ```
- **Sequential vs Parallel:**
  ```js
  // Sequential (~2s):
  const a = await fetchA(); // waits 1s
  const b = await fetchB(); // waits 1s

  // Parallel (~1s):
  const [a2, b2] = await Promise.all([fetchA(), fetchB()]);
  ```

### Promise Combinators (Know all 4!)

| Method                      | Resolves when                               | Rejects when                         | Result                                                         |
| --------------------------- | ------------------------------------------- | ------------------------------------ | -------------------------------------------------------------- |
| `Promise.all(arr)`        | **All** fulfill                       | **First** rejects (fail-fast!) | Array of values (in input order!)                              |
| `Promise.allSettled(arr)` | **All** settle (never rejects)        | Never                                | `[{status:"fulfilled", value}, {status:"rejected", reason}]` |
| `Promise.race(arr)`       | **First** settles (fulfill OR reject) | First settles as rejected            | Value/reason of fastest                                        |
| `Promise.any(arr)`        | **First** fulfills                    | **All** reject                 | First fulfilled value, or `AggregateError`                   |

> Note: `Promise.all([])` resolves immediately to `[]`. `Promise.race([])` stays **pending forever**! `Promise.any([])` rejects with `AggregateError`.

### Subtle `async/await` Tick Timing (Hard OA Favorite!)

```js
async function a() {
  console.log(1);
  await Promise.resolve();
  console.log(2);
}
a();
Promise.resolve().then(() => console.log(3)).then(() => console.log(4));
// Output: 1, 2, 3, 4 (modern ES spec: await Promise.resolve() takes 1 microtask tick)
```

Watch out for `return Promise.resolve(v)` inside an `async` function: that takes **2 extra microtask ticks** (spec quirk `PromiseResolveThenableJob`!).

```js
Promise.resolve().then(() => console.log(0))
  .then(() => console.log(1))
  .then(() => console.log(2))
  .then(() => console.log(3));

async function f() { return Promise.resolve(4); }
f().then(() => console.log(4));
// Output: 0, 1, 2, 4, 3  (f()'s .then is delayed by 2 extra ticks!)
```

---

## 9. Modern JS Internals

- **`Map` vs plain `Object`:** `Map` accepts ANY key type (objects, functions, numbers without stringifying), preserves insertion order, has `.size`, O(1) lookup, no prototype collisions, faster for frequent add/delete.
- **`Set`:** Unique values using SameValueZero (`NaN === NaN`, `+0 === -0`). `[...new Set(arr)]` deduplicates primitives (NOT distinct object literals!).
- **`WeakMap` / `WeakSet`:** Object keys only; weakly referenced (GC can reclaim keys if no other ref exists); NOT iterable; no `.size`. Used for caching/private metadata per object without memory leaks.
- **Iterators & Generators:** `function* gen() { yield 1; yield 2; }` returns an iterator; lazy evaluation; paused/resumed on `.next()`. `for...of` consumes iterables (values); `for...in` iterates enumerable string keys (including inherited prototype keys!).
- **Errors:** Always check `try/catch` catches only *synchronous* throws (or `await`ed rejections inside `async`). Re-throw unknown errors. `new Error("msg", { cause: err })` preserves original stack/cause.
- **Destructuring traps:**
  - Defaults only trigger for `undefined`, NOT `null`: `const { a = 5 } = { a: null }; // a is null`!
  - Renaming: `const { a: b } = { a: 1 }; // b is 1, a is ReferenceError`!
- **Rest vs Spread:** Rest collects remaining items (must be last); Spread expands iterables/own enumerable properties (shallow copy).
- **JSON quirks:** `JSON.stringify` omits `undefined`, functions, and Symbols in objects; turns them into `null` in arrays; turns `NaN`/`Infinity` into `null`; calls `.toJSON()` if present.

---

## 10. Tricky OA "What Does This Print?" Practice Set

Try each on paper FIRST before checking the answer!

**Q1:**

```js
let n = 0;
const add = async () => { n += await 1; };
await Promise.all([add(), add(), add()]);
console.log(n);
```

<details><summary>Answer</summary><b><code>1</code></b>. All three calls evaluate LHS (<code>n === 0</code>) synchronously before pausing at <code>await 1</code>. When each resumes, it writes <code>0 + 1 = 1</code>.</details>

**Q2:**

```js
const a = [1, 2, 3];
const b = a;
a.length = 0;
console.log(b);
```

<details><summary>Answer</summary><b><code>[]</code></b>. <code>b</code> points to the same array; setting <code>length = 0</code> mutates it in place.</details>

**Q3:**

```js
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 0);
}
```

<details><summary>Answer</summary><b><code>3 3 3</code></b>. Single function-scoped <code>i</code> shared by all closures.</details>

**Q4:**

```js
console.log(1);
setTimeout(() => console.log(2), 0);
new Promise((r) => {
  console.log(3);
  r();
}).then(() => console.log(4));
console.log(5);
```

<details><summary>Answer</summary><b><code>1 3 5 4 2</code></b>. Executor runs synchronously (<code>3</code>), microtasks (<code>4</code>) run before macrotasks (<code>2</code>).</details>

**Q5:**

```js
console.log(["10", "10", "10"].map(parseInt));
```

<details><summary>Answer</summary><b><code>[10, NaN, 2]</code></b>. <code>parseInt("10", 0) → 10</code>, <code>parseInt("10", 1) → NaN</code>, <code>parseInt("10", 2) → 2</code>.</details>

**Q6:**

```js
const obj = {
  x: 42,
  getX() { return this.x; },
};
const f = obj.getX;
console.log(f());
```

<details><summary>Answer</summary><b><code>undefined</code></b> (sloppy mode) or <b><code>TypeError</code></b> (strict mode). Implicit binding is lost when detached from <code>obj</code>.</details>

**Q7:**

```js
let x = 1;
function foo() {
  console.log(x);
  var x = 2;
}
foo();
```

<details><summary>Answer</summary><b><code>undefined</code></b>. Local <code>var x</code> shadows outer <code>x</code> and is hoisted as <code>undefined</code>.</details>

**Q8:**

```js
let x = 1;
function foo() {
  console.log(x);
  let x = 2;
}
foo();
```

<details><summary>Answer</summary><b><code>ReferenceError</code></b>. Local <code>let x</code> is in the Temporal Dead Zone.</details>

**Q9:**

```js
console.log([] == ![]);
console.log([] === ![]);
```

<details><summary>Answer</summary><b><code>true</code></b>, then <b><code>false</code></b>. <code>![]</code> is <code>false</code>; for <code>==</code>, both coerce to <code>0</code>.</details>

**Q10:**

```js
function f() {
  try { return 1; }
  finally { return 2; }
}
console.log(f());
```

<details><summary>Answer</summary><b><code>2</code></b>. <code>finally</code> return overrides <code>try</code> return.</details>

**Q11:**

```js
const s = new Set();
s.add({ a: 1 });
s.add({ a: 1 });
console.log(s.size);
```

<details><summary>Answer</summary><b><code>2</code></b>. Two distinct object references.</details>

**Q12:**

```js
const nums = [10, 2, 1, 20];
const sorted = nums.sort();
console.log(nums[1], sorted === nums);
```

<details><summary>Answer</summary><b><code>10 true</code></b>. Lexicographic sort (<code>[1, 10, 2, 20]</code>) and in-place mutation.</details>

**Q13:**

```js
const a = { n: 1 };
const b = { ...a, m: { k: 2 } };
const c = { ...b };
c.n = 9;
c.m.k = 99;
console.log(b.n, b.m.k);
```

<details><summary>Answer</summary><b><code>1 99</code></b>. Spread is shallow: <code>n</code> is copied, <code>m</code> is shared.</details>

**Q14:**

```js
Promise.resolve(1)
  .then((x) => { throw new Error("boom"); })
  .then(() => 2)
  .catch(() => 3)
  .then((x) => console.log(x));
```

<details><summary>Answer</summary><b><code>3</code></b>. Second <code>.then</code> is skipped; <code>.catch</code> recovers with <code>3</code>.</details>

**Q15:**

```js
Promise.resolve(1)
  .finally(() => 99)
  .then((x) => console.log(x));
```

<details><summary>Answer</summary><b><code>1</code></b>. <code>finally</code> passes through the previous value unless it throws/rejects.</details>

**Q16:**

```js
const o = { a: undefined, b: null, c: NaN, d: () => {} };
console.log(JSON.stringify(o));
```

<details><summary>Answer</summary><b><code>{"b":null,"c":null}</code></b>. <code>undefined</code> and functions are dropped in objects; <code>NaN</code> becomes <code>null</code>.</details>

**Q17:**

```js
function make() {
  let x = 0;
  return () => x++;
}
const f1 = make();
const f2 = make();
console.log(f1(), f1(), f2());
```

<details><summary>Answer</summary><b><code>0 1 0</code></b>. Post-increment returns before incrementing, and <code>f1</code>/<code>f2</code> have separate closures.</details>

**Q18:**

```js
console.log(null == undefined, null === undefined, null >= 0, null == 0);
```

<details><summary>Answer</summary><b><code>true false true false</code></b>.</details>

**Q19:**

```js
const obj = { a: 1 };
const fn = () => this?.a;
console.log(fn.call(obj));
```

<details><summary>Answer</summary><b><code>undefined</code></b>. Arrow functions ignore <code>.call()</code>, <code>.apply()</code>, and <code>.bind()</code>.</details>

**Q20:**

```js
async function f() {
  try {
    return Promise.reject("oops");
  } catch (e) {
    return "caught";
  }
}
f().then(console.log).catch((e) => console.log("outer:", e));
```

<details><summary>Answer</summary><b><code>outer: oops</code></b>. Missing <code>await</code> before <code>Promise.reject</code>, so the rejection escapes the <code>try/catch</code>!</details>

---

## 11. Interview Questions (Basic → Advanced)

1. **Explain the Event Loop, call stack, microtask queue, and macrotask queue.** Why can recursive `Promise.resolve().then(f)` freeze the browser even when `setTimeout(f, 0)` wouldn't? *(Microtasks starve rendering and macrotasks because the queue must drain completely before the next task/paint.)*
2. **What is a closure and where does it cause bugs in production?** *(Loop captures with `var`, stale state in React hooks/event listeners, unintended memory retention.)*
3. **Difference between `var`, `let`, `const`, and Temporal Dead Zone?**
4. **How does `this` binding work?** How would you polyfill `Function.prototype.bind`?
5. **Difference between `Promise.all`, `allSettled`, `race`, and `any`?** What happens on empty input?
6. **How would you implement `debounce` vs `throttle`?** *(Debounce resets timer until silence; throttle runs at most once per interval.)*
7. **Shallow copy vs deep copy.** Why does `JSON.parse(JSON.stringify(x))` break? When does `structuredClone` throw?
8. **How does prototypal inheritance work under the hood?** What does `new` actually do?
9. **Why is `typeof null === "object"` and how do you safely check for a plain object?** *(Check `val !== null && typeof val === "object" && !Array.isArray(val)` or `Object.prototype.toString.call(val)`.)*
10. **What causes memory leaks in JS?** *(Forgotten event listeners, uncleaned `setInterval`, accidental globals, detached DOM references, unbounded caches/closures.)*
11. **Write a concurrency-limited Promise runner** (run max `k` async tasks at once and preserve output order).
12. **Explain Garbage Collection (Mark-and-Sweep).** Why don't circular references leak in modern JS? *(Reachability from GC roots, not simple reference counting.)*
