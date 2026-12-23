# Node.js Deep Dive (Basic → Advanced) — OA & Interview Guide

> **Why this file matters:** **Web & Node.js** is **4 out of 20 MCQs (8 marks)** — covering "HTTP, the browser, caching, requests and a small server" — plus overlaps directly with **Debugging (6 marks)**.

---

## Table of Contents
1. [Architecture: Single-Threaded JS + V8 + libuv](#1-architecture-v8--libuv)
2. [The Node.js Event Loop (6 Phases + `nextTick` vs Microtasks)](#2-the-nodejs-event-loop)
3. [Modules: CommonJS (`require`) vs ES Modules (`import`)](#3-modules-commonjs-vs-es-modules)
4. [Buffers, Streams & Backpressure](#4-buffers-streams--backpressure)
5. [EventEmitter & Subtle Bugs](#5-eventemitter--subtle-bugs)
6. [Building a Raw HTTP Server (`http` module) — OA Favorite!](#6-building-a-raw-http-server)
7. [Error Handling (Sync, Async, Unhandled Rejections, Shutdown)](#7-error-handling--reliability)
8. [Filesystem (`fs`), Path, Environment & Security Pitfalls](#8-fs-path--security-pitfalls)
9. [Scaling: `worker_threads` vs `cluster` vs `child_process`](#9-scaling-concurrency-vs-parallelism)
10. [Tricky OA & Debugging Practice Set (12 Questions)](#10-tricky-oa--debugging-practice-set)
11. [Interview Questions (Basic → Advanced)](#11-interview-questions-basic--advanced)

---

## 1. Architecture: V8 + libuv

- **Node.js is single-threaded for YOUR JavaScript execution**, NOT single-threaded overall!
- **V8:** Compiles and executes JS (call stack + memory heap + GC).
- **libuv:** C library providing the **Event Loop**, async OS networking (epoll/kqueue/IOCP), and a **thread pool (default size: 4, tunable via `UV_THREADPOOL_SIZE` up to 1024)**.
- **What uses the libuv thread pool?**
  - `fs.*` file system operations (most OSs lack true async file I/O)
  - `dns.lookup()` (uses OS `getaddrinfo` — *NOT* `dns.resolve*`, which uses c-ares async networking!)
  - `crypto.pbkdf2`, `crypto.scrypt`, `crypto.randomBytes` (async variants)
  - `zlib` compression/decompression
- **What does NOT use the thread pool?**
  - TCP/HTTP sockets, timers, OS signals — handled directly by OS non-blocking I/O multiplexing (`epoll`/`kqueue`/`IOCP`).
- **Golden rule:** If you block the main JS thread with heavy CPU work (e.g., `JSON.parse` on a 500MB file, sync bcrypt, `while` loop, catastrophic regex ReDoS), **ALL concurrent HTTP requests freeze!**

---

## 2. The Node.js Event Loop

### The 6 Phases (Per Tick)
1. **Timers:** Executes `setTimeout` / `setInterval` callbacks whose delay has expired.
2. **Pending callbacks:** Deferred system-level I/O callbacks (e.g. TCP errors).
3. **Idle, prepare:** Internal libuv housekeeping.
4. **Poll:** Retrieves new I/O events (HTTP requests, file reads); executes I/O callbacks; **blocks here** waiting for I/O if nothing else is scheduled (except `setImmediate`).
5. **Check:** Executes **`setImmediate()`** callbacks.
6. **Close callbacks:** e.g. `socket.on('close', ...)`.

### The Priority Microtask Queues (Run BETWEEN phases & after every callback!)
1. **`process.nextTick()` queue** — HIGHEST priority!
2. **Promise microtask queue** (`Promise.then`, `await`, `queueMicrotask`) — runs right *after* `nextTick` drains!

> **Modern Node (v11+) order:**
> `Sync code` → **`process.nextTick`** → **`Promise.then` / `queueMicrotask`** → Macrotask phase (`timers` / `poll` / `check`).

### Classic `setTimeout(fn, 0)` vs `setImmediate(fn)` Trap!
```js
// Case A: Top-level (main module) -> NON-DETERMINISTIC order!
setTimeout(() => console.log("timeout"), 0);
setImmediate(() => console.log("immediate"));
// Why? setTimeout(0) is clamped to ~1ms. If timer expires before poll check -> timeout first; else immediate first!

// Case B: Inside an I/O callback (e.g. fs.readFile) -> ALWAYS immediate first!
fs.readFile(__filename, () => {
  setTimeout(() => console.log("timeout"), 0);
  setImmediate(() => console.log("immediate"));
});
// Output: ALWAYS "immediate", then "timeout"!
// Why? I/O callbacks run in the Poll phase, and the VERY NEXT phase is Check (setImmediate), before looping back to Timers!
```

### `process.nextTick` Starvation Trap
Recursive `process.nextTick(loop)` starves Promises AND I/O forever (because `nextTick` must drain completely before anything else runs). Prefer `setImmediate` when yielding to allow I/O to breathe.

---

## 3. Modules: CommonJS vs ES Modules

| Feature | CommonJS (`require`) | ES Modules (`import`) |
|---|---|---|
| Loading | **Synchronous**, dynamic (can be inside `if`) | **Asynchronous**, statically analyzed (top-level only; dynamic via `import()`) |
| Exports | **Value copy** (for primitives; object ref shared) | **Live read-only bindings** (importer sees updated value!) |
| `this` at top-level | `module.exports` (`{}`) | `undefined` |
| Strict mode | Opt-in (`"use strict"`) | **Always strict mode** |
| Top-level `await` | ❌ Not allowed | ✅ Allowed |
| `__dirname` / `__filename` | Built-in | Not built-in (use `import.meta.dirname` in Node 20.11+ or `fileURLToPath(import.meta.url)`) |
| Circular dependencies | Partially populated `exports` object | Hoisted bindings (TDZ if accessed before init) |

### The #1 `exports` vs `module.exports` Bug (Guaranteed OA Trap!)
```js
// ❌ BUG: reassigning `exports` breaks its reference to `module.exports`!
exports = function hello() { return "hi"; };
// require('./mod') returns {} (EMPTY OBJECT)!

// ✅ Correct:
module.exports = function hello() { return "hi"; };
// OR add a property:
exports.hello = function hello() { return "hi"; };
```
### Module Caching
- `require()` **caches** modules by resolved absolute file path. Calling `require('./counter')` from 5 different files returns the **EXACT SAME singleton object**!
- Side effects at top level of a module run **only once** on first import.

---

## 4. Buffers, Streams & Backpressure

### `Buffer`
- Raw fixed-size binary memory allocated **outside** the V8 JS heap.
- `Buffer.from("hi")` (safe) vs `Buffer.alloc(10)` (zero-filled, safe) vs `Buffer.allocUnsafe(10)` (**fast, may contain old sensitive memory** — security risk if sent without overwriting!).
- **`chunk.toString()` UTF-8 trap:** A multi-byte UTF-8 character (like an emoji `🚀`, 4 bytes) can be split across two network/file chunks! Calling `chunk.toString()` on each chunk corrupts it into ``. Fix: collect raw `Buffer`s first (`Buffer.concat(chunks).toString("utf8")`) or use `StringDecoder`!

### Streams (4 Types)
1. **Readable** (`fs.createReadStream`, HTTP `req`)
2. **Writable** (`fs.createWriteStream`, HTTP `res`)
3. **Duplex** (both readable & writable independently, e.g. `net.Socket`)
4. **Transform** (duplex where output is computed from input, e.g. `zlib.createGzip`)

### Why Streams + **Backpressure** Matter
- Loading a 2GB file with `fs.readFile` buffers 2GB into RAM → **OOM crash!**
- Piping with `stream.pipe()` or better **`stream.pipeline()`** keeps memory usage tiny (~64KB chunks) AND automatically handles **backpressure**:
  - When `writable.write(chunk)` returns **`false`**, the writable's internal buffer is full (`highWaterMark` reached).
  - Producer MUST `.pause()` and wait for the `'drain'` event before writing more!
- **Why prefer `pipeline(src, transform, dst, cb)` (or `stream/promises`) over `.pipe()`?**
  - `.pipe()` does **NOT** forward errors or close upstream streams on failure → **silent memory leaks / crashes!**
  - `pipeline()` propagates errors AND cleanly destroys every stream in the chain!

---

## 5. EventEmitter & Subtle Bugs

```js
const EventEmitter = require("events");
const ee = new EventEmitter();
```
1. **Events fire SYNCHRONOUSLY** in registration order (NOT async!).
2. **Unhandled `'error'` event crashes the entire Node process!** Always attach `ee.on('error', handler)`.
3. **Memory leak warning:** Default max listeners = **10**. Attaching listeners inside a request handler/loop without removing them (`off`/`once`) causes memory leaks!
4. **`this` inside listener:** Regular function → `this === ee`; arrow function → lexical outer `this`.

---

## 6. Building a Raw HTTP Server

**Your screenshot specifically says: "HTTP, the browser, caching, requests and a small server."** Read every line here carefully!

```js
const http = require("http");

const server = http.createServer((req, res) => {
  // req is a Readable stream (IncomingMessage)
  // res is a Writable stream (ServerResponse)
  const url = new URL(req.url, `http://${req.headers.host}`);

  if (req.method === "POST" && url.pathname === "/echo") {
    const chunks = [];
    req.on("data", (chunk) => chunks.push(chunk));
    req.on("end", () => {
      try {
        const body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
        res.writeHead(200, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ received: body }));
      } catch {
        res.writeHead(400, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ error: "Invalid JSON" }));
      }
    });
    return; // ⚠️ MUST return so code below doesn't also call res.end()!
  }

  res.writeHead(404, { "Content-Type": "text/plain" });
  res.end("Not Found");
});

server.listen(3000);
```

### Top 6 Small-Server Bugs Tested in OAs & Debugging!
1. **Missing `return` after `res.end()` / `res.writeHead()`** → `ERR_HTTP_HEADERS_SENT: Cannot set headers after they are sent to the client`!
2. **Sending `req.body` directly on raw `http.createServer`** → `req.body` is **`undefined`**! You must collect chunks from `req.on('data')` + `req.on('end')` (or use Express middleware like `express.json()`).
3. **Forgetting `res.end()`** → Client hangs forever until timeout!
4. **Using `let body = ""` + `body += chunk` without size limit / UTF-8 safety** → corrupted multi-byte characters OR DoS memory exhaustion!
5. **Passing an object to `res.end({ ok: true })`** → `TypeError`! Must `JSON.stringify(...)` AND set `Content-Type: application/json`.
6. **Exact string comparison `req.url === "/users"`** → breaks for `"/users?page=2"`! Parse with `new URL(req.url, base)` and check `url.pathname`.
7. **Header casing:** `req.headers` keys are **ALWAYS lowercased** in Node (`req.headers["content-type"]`, `req.headers["authorization"]`) — `req.headers["Authorization"]` is **`undefined`**!
8. **Async handler inside `http.createServer` without `try/catch`** → unhandled rejection / request hangs forever!

---

## 7. Error Handling & Reliability

- **Synchronous `throw`:** caught by surrounding `try/catch`.
- **Error-first callbacks:** `fs.readFile(path, (err, data) => { if (err) return handle(err); ... })`. Calling `try { fs.readFile(...); } catch {}` **DOES NOT catch async callback errors!**
- **Promises / `async`:** Caught by `.catch()` or `try/catch` with `await`.
- **Process-level events:**
  - `process.on('uncaughtException', err)` — synchronous thrown error not caught. State may be corrupted → log, clean up, **exit process** (let orchestrator restart).
  - `process.on('unhandledRejection', reason)` — Promise rejected with no `.catch()`. In Node 15+, crashes the process by default!
- **Graceful Shutdown (`SIGTERM` / `SIGINT`):**
  1. Stop accepting new connections: `server.close(...)`.
  2. Finish in-flight requests.
  3. Close DB pools / Redis connections.
  4. Exit `0` (with a hard timeout fallback `setTimeout(...).unref()`).

---

## 8. `fs`, `path` & Security Pitfalls

- **Sync vs Async `fs`:** Never call `fs.readFileSync` inside HTTP request handlers (blocks the event loop for every user!).
- **Path Traversal Vulnerability:**
  ```js
  // ❌ Vulnerable: GET /files?name=../../etc/passwd
  const filePath = path.join(BASE_DIR, req.query.name);

  // ✅ Safe:
  const resolved = path.resolve(BASE_DIR, req.query.name);
  if (!resolved.startsWith(BASE_DIR + path.sep)) {
    return res.status(403).end("Forbidden");
  }
  ```
- **SQL Injection:** Never interpolate strings into SQL queries! Always use parameterized queries (`$1`, `?`).
- **Command Injection:** Never pass user input to `child_process.exec("ls " + userInput)` (spawns a shell!). Use `execFile("ls", [userInput])` (no shell!).
- **Prototype Pollution:** Merging untrusted JSON deeply without blocking `__proto__`, `constructor`, `prototype`.
- **Secrets:** Never commit `.env` or hardcode API keys/JWT secrets.
- **Timing Attacks on secret comparison:** Use `crypto.timingSafeEqual` instead of `===`.

---

## 9. Scaling: Concurrency vs Parallelism

| Mechanism | Memory | Best For | Overhead |
|---|---|---|---|
| **Event Loop (Async I/O)** | Shared (single thread) | High-concurrency I/O (HTTP, DB, files) | Tiny |
| **`worker_threads`** | Separate JS isolates, shared memory via `SharedArrayBuffer` | CPU-bound JS tasks (image processing, crypto, heavy JSON/parsing) | Medium |
| **`cluster`** | Separate OS processes sharing ONE listening port | Utilizing all CPU cores for an HTTP server | High |
| **`child_process`** (`spawn`/`execFile`/`fork`) | Separate OS process | Running external binaries/scripts (ffmpeg, python) | High |

> Note: `cluster` shares NO JS memory between workers — you must store sessions/rate limits/cache externally (e.g. Redis), NOT in a local JS `Map`!

---

## 10. Tricky OA & Debugging Practice Set

**Q1:** What does this print in Node.js?
```js
console.log("1");
setTimeout(() => console.log("2"), 0);
Promise.resolve().then(() => console.log("3"));
process.nextTick(() => console.log("4"));
console.log("5");
```
<details><summary>Answer</summary><b><code>1, 5, 4, 3, 2</code></b>. At top level / sync turn: Sync → <code>nextTick</code> → Promise microtask → timers. <i>(Subtle caveat: if both are queued inside an already-running Promise microtask/after an <code>await</code>, the remaining Promise microtasks in the current drain can run before <code>nextTick</code> — e.g. <code>3</code> before <code>4</code>!)</i></details>

**Q2:** Inside `fs.readFile('a.txt', () => { ... })`, you schedule `setTimeout(A, 0)` and `setImmediate(B)`. Which runs first?
<details><summary>Answer</summary><b>Always <code>B</code> (<code>setImmediate</code>)</b>, because Poll phase goes directly to Check phase before wrapping back to Timers.</details>

**Q3:**
```js
// math.js
exports = { add: (a, b) => a + b };
// app.js
const math = require("./math");
console.log(math.add(1, 2));
```
<details><summary>Answer</summary><b><code>TypeError: math.add is not a function</code></b>. Reassigning <code>exports</code> detached it from <code>module.exports</code>; <code>require</code> returned <code>{}</code>.</details>

**Q4:**
```js
const http = require("http");
http.createServer((req, res) => {
  if (req.url === "/health") {
    res.writeHead(200);
    res.end("ok");
  }
  res.writeHead(404);
  res.end("nope");
}).listen(3000);
```
What happens on `GET /health`?
<details><summary>Answer</summary>Sends <code>200 ok</code>, then throws <b><code>ERR_HTTP_HEADERS_SENT</code></b> because <code>return</code> is missing inside the <code>if</code> block.</details>

**Q5:** On Node's `http.IncomingMessage`, what is `req.headers["Authorization"]` when the client sends `Authorization: Bearer abc`?
<details><summary>Answer</summary><b><code>undefined</code></b>! Node lowercases all incoming header keys: must use <code>req.headers["authorization"]</code>.</details>

**Q6:** Why does `try { fs.readFile("missing.txt", cb); } catch (e) { console.log("caught"); }` NOT catch the missing file error?
<details><summary>Answer</summary><code>fs.readFile</code> returns immediately and runs <code>cb(err)</code> asynchronously in a later event loop tick, long after the <code>try/catch</code> exited.</details>

**Q7:** What happens when `const ee = new EventEmitter(); ee.emit("error", new Error("boom"));` runs with no `'error'` listener?
<details><summary>Answer</summary>Throws synchronously and <b>crashes the Node.js process</b>.</details>

**Q8:** A server handles `GET /search?q=hi` by checking `if (req.url === "/search")`. What happens?
<details><summary>Answer</summary>Returns 404! <code>req.url</code> includes the query string (<code>"/search?q=hi"</code>). Parse with <code>new URL(req.url, "http://localhost").pathname</code>.</details>

**Q9:** What happens if 5 concurrent slow `crypto.pbkdf2` calls run with default Node settings?
<details><summary>Answer</summary>The first 4 run in parallel on the <b>4-thread libuv pool</b>; the 5th waits until one of the first 4 finishes!</details>

**Q10:** Why does a server using `const cache = new Map()` behind `cluster` with 4 workers behave inconsistently?
<details><summary>Answer</summary>Each worker is a separate OS process with its own isolated heap memory. Use Redis or a shared store.</details>

**Q11:** A file-download endpoint uses `fs.readFileSync('big-video.mp4')` and `res.end(data)`. Two bugs?
<details><summary>Answer</summary>(1) Blocks the entire Event Loop during disk read. (2) Buffers the entire file in RAM (OOM under concurrency). Fix: <code>pipeline(fs.createReadStream(...), res)</code>.</details>

**Q12:** What does `Buffer.allocUnsafe(1024)` risk if immediately returned in an HTTP response?
<details><summary>Answer</summary>It does <b>not</b> zero-initialize memory, so it can leak old secrets/passwords/tokens from previous process memory (similar to Heartbleed).</details>

---

## 11. Interview Questions (Basic → Advanced)

1. **Is Node.js single-threaded or multi-threaded?** Explain V8 + libuv thread pool + OS async I/O.
2. **Walk through the Event Loop phases.** Compare `process.nextTick`, `Promise.then`, `setTimeout(0)`, and `setImmediate`.
3. **Why is `fs.readFile` bad for large files?** Explain Streams, `highWaterMark`, backpressure, `'drain'`, and `pipeline()` vs `.pipe()`.
4. **CommonJS vs ES Modules** — caching, live bindings, circular dependencies, top-level `await`.
5. **When would you pick `worker_threads` vs `cluster` vs `child_process`?**
6. **How do you handle graceful shutdown in production (Docker/K8s)?**
7. **How does Node prevent crashing on unhandled errors, and when should you actually crash & restart?**
8. **How do you debug memory leaks or high CPU in Node.js?** (`--inspect`, Chrome DevTools heap snapshots, CPU profiles, clinic.js, monitoring event loop lag.)
9. **What is the difference between `dns.lookup` and `dns.resolve4` under high load?** (`lookup` uses the 4-thread libuv pool and can starve `fs`/`crypto`; `resolve4` uses async network c-ares!)
10. **What is `http.Agent` / `keepAlive`?** Reusing TCP connections for outbound HTTP requests avoids handshake overhead and ephemeral port exhaustion.
