# Web Fundamentals Deep Dive (Basic → Advanced) — OA & Interview Guide

> **Why this file matters:** **Web & Node.js** is **4 out of 20 MCQs (8 marks)** — explicitly mentioning **"HTTP, the browser, caching, requests and a small server."** Every concept here is fair game for tricky MCQs.

---

## Table of Contents
1. [What Happens When You Type a URL? (Full Lifecycle)](#1-what-happens-when-you-type-a-url)
2. [HTTP Fundamentals: Methods, Safety, Idempotency & Versions](#2-http-fundamentals)
3. [HTTP Status Codes (Every Tricky One!)](#3-http-status-codes)
4. [HTTP Headers & Request/Response Anatomy](#4-http-headers--anatomy)
5. [HTTP Caching (HIGH-YIELD OA TOPIC!)](#5-http-caching)
6. [Cookies, Sessions & Browser Storage](#6-cookies-sessions--browser-storage)
7. [Same-Origin Policy, CORS & Preflight (`OPTIONS`)](#7-same-origin-policy-cors--preflight)
8. [Browser DOM, Events & Rendering Pipeline](#8-browser-dom-events--rendering-pipeline)
9. [Real-Time Web: Polling, SSE & WebSockets](#9-real-time-web)
10. [Web Security (XSS, CSRF, CSP, Clickjacking, SSRF)](#10-web-security)
11. [Tricky OA Practice Set (15 Questions)](#11-tricky-oa-practice-set)
12. [Interview Questions (Basic → Advanced)](#12-interview-questions-basic--advanced)

---

## 1. What Happens When You Type a URL?

1. **URL parsing** (`scheme://host:port/path?query#fragment`). *(`#fragment` is NEVER sent to the server!)*
2. **Cache check** (browser memory/disk cache, service worker).
3. **DNS lookup** (browser cache → OS cache → hosts file → recursive resolver → root → TLD → authoritative NS).
4. **TCP 3-way handshake** (`SYN` → `SYN-ACK` → `ACK`). *(Skipped/replaced with 0/1-RTT QUIC over UDP in HTTP/3.)*
5. **TLS handshake** (for HTTPS: negotiate cipher, verify server cert chain, exchange session keys — symmetric encryption for bulk data!).
6. **HTTP request sent** → Server processes → HTTP response received.
7. **Browser parsing & rendering:**
   - HTML → **DOM Tree**
   - CSS → **CSSOM Tree** *(CSS is **render-blocking**!)*
   - `<script>` without `defer`/`async` → **parser-blocking**!
   - DOM + CSSOM → **Render Tree** (excludes `display: none`; *includes* `visibility: hidden`!)
   - **Layout (Reflow)** → compute exact positions/sizes
   - **Paint** → draw pixels/layers
   - **Composite** → GPU merges layers (e.g. `transform`, `opacity`!)

### `<script>` vs `async` vs `defer` (Classic MCQ!)
| Tag | Downloads | Executes | Preserves Order? |
|---|---|---|---|
| `<script>` | Blocks HTML parsing | Immediately after download | Yes |
| `<script async>` | Parallel with HTML | Immediately when downloaded (pauses HTML!) | **No** (whichever finishes first) |
| `<script defer>` | Parallel with HTML | **After** HTML parsed, before `DOMContentLoaded` | **Yes** |

---

## 2. HTTP Fundamentals

### Safe vs Idempotent Methods (Guaranteed MCQ!)
- **Safe:** Does NOT modify server state (read-only).
- **Idempotent:** Calling it **N times** produces the **same server state** as calling it **once** (note: HTTP status code might differ, e.g. second `DELETE` returns `404` — still idempotent!).

| Method | Request Body? | Safe? | Idempotent? | Typical Use |
|---|---|---|---|---|
| `GET` | No (avoid) | ✅ | ✅ | Fetch resource (cacheable!) |
| `HEAD` | No | ✅ | ✅ | Same headers as `GET`, **no response body** |
| `OPTIONS` | No | ✅ | ✅ | CORS preflight / allowed methods |
| `POST` | Yes | ❌ | **❌** | Create resource / non-idempotent action |
| `PUT` | Yes | ❌ | **✅** | Replace entire resource (upsert) |
| `PATCH` | Yes | ❌ | *Usually ❌* (can be ✅) | Partial update |
| `DELETE` | Rare | ❌ | **✅** | Delete resource |

> **Interview twist:** How do you make a `POST /payments` request safe to retry? Send an **`Idempotency-Key`** header! Server stores the key + result so retries return the original response instead of double-charging.

### HTTP/1.1 vs HTTP/2 vs HTTP/3
- **HTTP/1.0:** New TCP connection per request (slow).
- **HTTP/1.1:** Persistent connections (`keep-alive`), text-based, **HTTP head-of-line (HoL) blocking** (browsers open ~6 parallel TCP connections per origin).
- **HTTP/2:** Binary framing, **multiplexing** (many streams over ONE TCP connection), header compression (HPACK), server push (deprecated in Chrome). Still suffers from **TCP-level HoL blocking** (one lost packet stalls all streams!).
- **HTTP/3:** Runs over **QUIC (UDP)**, built-in TLS 1.3, independent streams → eliminates TCP HoL blocking! Faster handshake (1-RTT / 0-RTT).

### GET vs POST
- `GET` parameters live in URL (logged in server logs, browser history, `Referer` header — NEVER put passwords/tokens in query strings!). Subject to URL length limits. Cacheable.
- `POST` parameters live in request body. Not cached by default. Not idempotent.

---

## 3. HTTP Status Codes

| Code | Name | Meaning / Trap |
|---|---|---|
| **200** | OK | Standard success |
| **201** | Created | Resource created (often with `Location` header) |
| **202** | Accepted | Queued for async processing (not finished yet) |
| **204** | No Content | Success, **empty body** (common for `DELETE` & CORS `OPTIONS`) |
| **301** | Moved Permanently | Permanent redirect (**cached aggressively by browsers!** Older clients may switch POST→GET) |
| **302** | Found | Temporary redirect (older clients may switch POST→GET) |
| **304** | Not Modified | **Cache hit after revalidation!** Empty body; browser reuses cached copy |
| **307** | Temporary Redirect | Temporary — **strictly preserves HTTP method & body!** |
| **308** | Permanent Redirect | Permanent — **strictly preserves HTTP method & body!** |
| **400** | Bad Request | Malformed syntax / invalid request body |
| **401** | Unauthorized | **Unauthenticated!** ("Who are you?" — missing/invalid credentials) |
| **403** | Forbidden | **Unauthorized!** ("I know who you are, but you're not allowed") |
| **404** | Not Found | Resource doesn't exist |
| **405** | Method Not Allowed | Valid path, wrong HTTP verb (e.g. `POST` to a `GET`-only route) |
| **409** | Conflict | Version/state conflict (e.g. duplicate email, concurrent edit conflict) |
| **422** | Unprocessable Entity | Valid JSON syntax, failed semantic validation |
| **429** | Too Many Requests | Rate limit exceeded (often with `Retry-After` header) |
| **500** | Internal Server Error | Unhandled server crash/bug |
| **502** | Bad Gateway | Reverse proxy/LB got an invalid response from upstream server |
| **503** | Service Unavailable | Server overloaded / down for maintenance |
| **504** | Gateway Timeout | Reverse proxy/LB timed out waiting for upstream server |

---

## 4. HTTP Headers & Anatomy

```http
GET /api/users?page=2 HTTP/1.1
Host: example.com
Accept: application/json
Authorization: Bearer <token>
If-None-Match: "abc123"
```
Key headers:
- `Content-Type`: Format of the **body** being sent (`application/json`, `multipart/form-data` for file uploads, `application/x-www-form-urlencoded`).
- `Accept`: Format the client **wants back**.
- `Content-Length` vs `Transfer-Encoding: chunked` (used for streaming when total length isn't known upfront).
- `Location`: Redirect target (3xx) or newly created resource URL (201).
- `Vary: Accept-Encoding, Origin` — tells caches (CDNs/proxies/browser) to store **separate cached copies** per value of those request headers! *(Missing `Vary: Origin` with CORS causes nasty caching bugs!)*
- `Connection: keep-alive` — reuse TCP socket.
- `Referer` / `Origin` — `Origin` contains only `scheme://host:port` (no path/query), sent on CORS & POST requests.

---

## 5. HTTP Caching

> **High probability OA topic!** Know EVERY directive trap below!

### Freshness (No network request at all!)
- **`Cache-Control: max-age=3600`** — fresh for 3600 seconds (1 hour).
- **`Cache-Control: immutable`** — won't change during `max-age`; don't even revalidate on refresh (perfect for fingerprinted bundles like `app.8f3a1.js`!).
- **`Cache-Control: public`** — both browser AND shared caches (CDN/proxy) can store it.
- **`Cache-Control: private`** — **only the user's browser** can cache it (NOT CDN/proxy! Use for user-specific data).
- **`Cache-Control: s-maxage=600`** — overrides `max-age` for **shared caches (CDN)** only.
- **`Cache-Control: stale-while-revalidate=60`** — serve stale copy immediately while fetching fresh copy in background.

### The #1 Caching Trap: `no-cache` vs `no-store`!
- **`Cache-Control: no-cache`** — **DOES cache the response!** It just forces the browser to **revalidate with the server** before reusing it (can get `304 Not Modified`).
- **`Cache-Control: no-store`** — **Truly NEVER stores** the response anywhere (use for bank statements, medical records, sensitive auth responses!).

### Conditional Requests / Revalidation (`304 Not Modified`)
Two validators:
1. **`ETag` (Strong/Weak hash of content)** ↔ client sends **`If-None-Match: "abc123"`**
   - Matches → Server returns **`304 Not Modified`** (NO body — saves bandwidth!).
   - Changed → Server returns **`200 OK`** with new body + new `ETag`.
   - *(Bonus: `If-Match` is used for **optimistic locking** on `PUT`/`PATCH` — returns `412 Precondition Failed` if stale!)*
2. **`Last-Modified` (timestamp, 1-second resolution)** ↔ client sends **`If-Modified-Since`**
   - Less accurate than `ETag` (breaks if file changes twice in 1 second or timestamp changes without content change).
   - If both exist, **`ETag` takes precedence**!

### Cache-Busting
Best production strategy for static assets:
- `index.html` → `Cache-Control: no-cache` (always revalidates so users get new JS hash references).
- `bundle.<content-hash>.js` → `Cache-Control: public, max-age=31536000, immutable` (cached for 1 year; filename changes whenever content changes!).

---

## 6. Cookies, Sessions & Browser Storage

### Cookie Attributes (Security Checklist!)
```http
Set-Cookie: sid=xyz; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600
```
- **`HttpOnly`:** Inaccessible to `document.cookie` JS → protects against **XSS stealing the cookie**. *(Still sent automatically by browser on HTTP requests!)*
- **`Secure`:** Only sent over **HTTPS** (exception: `localhost`).
- **`SameSite`:** Defends against **CSRF**!
  - `Strict`: NEVER sent on cross-site requests (even clicking a link from Gmail to your site won't send it!).
  - `Lax` *(modern browser default)*: Sent on top-level safe navigations (clicking `<a href>` `GET`), NOT on cross-site `POST`, `fetch`, or `<img>`.
  - `None`: Sent on ALL cross-site requests — **MUST include `Secure`**!
- **`Domain` / `Path`:** Scope which hosts/paths receive the cookie.
- **`Max-Age` / `Expires`:** Without either, it's a **session cookie** (cleared when browser closes).

### Storage Comparison
| Feature | Cookies | `localStorage` | `sessionStorage` | `IndexedDB` |
|---|---|---|---|---|
| Capacity | **~4 KB** | ~5–10 MB | ~5 MB | Hundreds of MB+ |
| Sent to server automatically? | **YES (every matching HTTP req!)** | No | No | No |
| Lifetime | Expires / Session | Forever (until cleared) | **Per tab** (dies when tab closes) | Persistent |
| Accessible across tabs (same origin)? | Yes | Yes | **No** (even new tab starts empty) | Yes |
| API | Sync | Sync (strings only) | Sync (strings only) | Async (structured objects) |
| Protected from JS (`HttpOnly`)? | ✅ | ❌ (vulnerable to XSS!) | ❌ (vulnerable to XSS!) | ❌ |

> **All browser storage is scoped per ORIGIN** (`scheme + host + port`).

---

## 7. Same-Origin Policy, CORS & Preflight

### What Is an Origin?
**`scheme` + `host` (domain) + `port`** — ALL three must match!
Relative to `https://app.example.com:443/home`:
- `https://app.example.com/about` → **Same origin** (path differs — allowed!)
- `http://app.example.com/home` → **Cross-origin** (scheme differs)
- `https://api.example.com/home` → **Cross-origin** (subdomain differs)
- `https://app.example.com:8443/home` → **Cross-origin** (port differs)

### Crucial CORS Truth (OA Trap!)
- **CORS is enforced by the BROWSER, NOT by the server!** `curl` and Postman ignore CORS completely.
- Even when CORS blocks a `POST` response, **the server may STILL have received and executed the request** (for simple requests)!

### Simple Request vs Preflight (`OPTIONS`) Request
Browser sends an automatic **`OPTIONS` preflight** BEFORE the real request if it is NOT a "simple request".
A request is **simple** ONLY if ALL hold:
1. Method is `GET`, `HEAD`, or `POST`.
2. Only simple headers (`Accept`, `Accept-Language`, `Content-Language`, `Content-Type`).
3. `Content-Type` is ONLY one of: `application/x-www-form-urlencoded`, `multipart/form-data`, or `text/plain`.

So sending:
- `Content-Type: application/json` → **triggers preflight!**
- Custom header `Authorization: Bearer ...` or `X-Custom` → **triggers preflight!**
- Method `PUT`, `PATCH`, `DELETE` → **triggers preflight!**

### The Wildcard + Credentials Trap (Guaranteed MCQ!)
```http
Access-Control-Allow-Origin: *
Access-Control-Allow-Credentials: true
```
**INVALID! Browsers REJECT this!** When `credentials: 'include'` (cookies/auth) is used, the server **MUST echo the exact specific origin** (e.g. `https://app.example.com`), NOT `*`, and add `Vary: Origin`.

Other CORS response headers:
- `Access-Control-Allow-Methods: GET, POST, PUT`
- `Access-Control-Allow-Headers: Content-Type, Authorization`
- `Access-Control-Max-Age: 86400` (caches the preflight result so browser skips `OPTIONS` for 24h!)
- `Access-Control-Expose-Headers: X-Request-Id` (lets JS read non-safelisted response headers)

---

## 8. Browser DOM, Events & Rendering Pipeline

### Event Propagation (3 Phases!)
1. **Capturing phase:** `window` → `document` → `html` → ... → parent (downwards)
2. **Target phase:** Reaches actual clicked element
3. **Bubbling phase:** Target → parent → ... → `document` → `window` (upwards) — *default for `addEventListener`*

Pass `{ capture: true }` (or `true`) to listen in capturing phase.
- **`event.target`:** The **deepest element actually clicked**.
- **`event.currentTarget`:** The element **the listener is attached to**.
- **`event.stopPropagation()`:** Stops event from traveling further up/down (sibling listeners on SAME element still run; use `stopImmediatePropagation()` to stop those too).
- **`event.preventDefault()`:** Cancels browser default action (e.g. form submit reload, link navigation) — does **NOT** stop propagation!
- **Event Delegation:** Attach ONE listener on parent (`<ul>`) instead of 1000 listeners on children (`<li>`), check `e.target.closest('li')`. Works for dynamically added children and saves memory!
- **Events that don't bubble:** `focus`, `blur` (use `focusin`/`focusout` instead), `scroll` (on elements), `mouseenter`/`mouseleave`.

### Reflow (Layout) vs Repaint vs Composite
- **Reflow (Layout)** *(most expensive)*: Changing geometry (`width`, `height`, `top`, `left`, `margin`, `padding`, `font-size`, reading `offsetHeight` right after writing styles → **layout thrashing!**).
- **Repaint:** Changing visual look without moving layout (`color`, `background`, `visibility`, `box-shadow`).
- **Composite only** *(cheapest, GPU-accelerated 60fps)*: **`transform`** and **`opacity`**.

---

## 9. Real-Time Web

| Tech | Direction | Protocol | Reconnect | Best For |
|---|---|---|---|---|
| **Short Polling** | Client asks repeatedly | HTTP | N/A | Simple dashboards, low frequency |
| **Long Polling** | Server holds req until data ready | HTTP | Client re-opens | Legacy fallback |
| **SSE (Server-Sent Events)** | **Server → Client only** (unidirectional) | HTTP (`text/event-stream`) | **Built-in auto-reconnect!** | AI streaming tokens, live feeds, notifications |
| **WebSockets** | **Full-duplex bidirectional** | Upgrades HTTP (`101 Switching Protocols`) → `ws://`/`wss://` | Manual | Chat, multiplayer games, collaborative editing |

---

## 10. Web Security

- **XSS (Cross-Site Scripting):** Attacker injects malicious JS into your page.
  - Types: Stored (in DB), Reflected (in URL), DOM-based (client JS uses `innerHTML`/`dangerouslySetInnerHTML`/`eval`).
  - Fixes: Escape/encode output, avoid `innerHTML` (use `textContent`), sanitize HTML (DOMPurify), **CSP** (`Content-Security-Policy`), `HttpOnly` cookies (limits impact).
- **CSRF (Cross-Site Request Forgery):** Victim's browser automatically sends cookies to your site from an attacker's site (`<form action="bank.com/transfer" method="POST">`).
  - Fixes: **`SameSite=Lax/Strict` cookies**, CSRF tokens (double-submit/synchronizer token), verify `Origin`/`Referer`, don't mutate state on `GET`!
  - *(Note: APIs using `Authorization: Bearer <jwt>` from memory/header instead of cookies are NOT automatically vulnerable to CSRF — browser doesn't auto-attach headers!)*
- **Clickjacking:** Hidden iframe tricks user into clicking button → fix with `X-Frame-Options: DENY` or CSP `frame-ancestors 'none'`.
- **SQL Injection:** Parameterized queries.
- **SSRF (Server-Side Request Forgery):** User supplies URL that server fetches (`http://169.254.169.254/...` cloud metadata!) → allowlist hosts, block internal IP ranges.
- **Open Redirect:** Validating `redirect_to` param so attacker can't send users to phishing sites.
- **TLS / HTTPS:** Encrypts data in transit (confidentiality), verifies integrity (no tampering), authenticates server identity (certificates — prevents MITM).

---

## 11. Tricky OA Practice Set

**Q1:** A browser receives `Cache-Control: no-cache` and `ETag: "v1"`. On the next visit, what does it do?
<details><summary>Answer</summary>Sends a conditional request with <code>If-None-Match: "v1"</code>. If unchanged, server replies <b><code>304 Not Modified</code></b> with no body and browser reuses the cached copy!</details>

**Q2:** Which HTTP methods are **idempotent**? `GET`, `POST`, `PUT`, `DELETE`, `PATCH`.
<details><summary>Answer</summary><b><code>GET</code>, <code>PUT</code>, <code>DELETE</code></b> are guaranteed idempotent. <code>POST</code> is NOT. <code>PATCH</code> is not guaranteed idempotent.</details>

**Q3:** A user logs in successfully, then tries to access `/admin` and is denied. What status code?
<details><summary>Answer</summary><b><code>403 Forbidden</code></b> (authenticated, lacks permission). <code>401 Unauthorized</code> means unauthenticated.</details>

**Q4:** Server responds with `Access-Control-Allow-Origin: *` and `Access-Control-Allow-Credentials: true`. Client uses `fetch(url, { credentials: "include" })`. Result?
<details><summary>Answer</summary><b>Blocked by browser CORS error!</b> Wildcard <code>*</code> is forbidden with credentials; server must return the exact origin.</details>

**Q5:** Does a `fetch('https://api.other.com/items', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' })` trigger a preflight `OPTIONS` request?
<details><summary>Answer</summary><b>YES!</b> <code>application/json</code> is NOT a simple content type.</details>

**Q6:** You hit `https://example.com/docs?v=2#section3`. What does the server see in `req.url`?
<details><summary>Answer</summary><b><code>/docs?v=2</code></b>. The URL fragment (<code>#section3</code>) is never sent over HTTP.</details>

**Q7:** A cookie has `HttpOnly` set. Can a browser's `fetch('/api/me')` still send it to the same origin? Can JS read it via `document.cookie`?
<details><summary>Answer</summary>Sent by browser: <b>YES</b>. Readable by JS: <b>NO</b>.</details>

**Q8:** A `301` redirect vs `308` redirect on a `POST` request — key difference?
<details><summary>Answer</summary><b><code>308</code> guarantees the method stays <code>POST</code> and body is preserved</b>. Older browsers/clients often downgrade <code>301</code>/<code>302</code> POST to GET.</details>

**Q9:** You click a `<span>` inside a `<button>` that has a click listener. In the listener, what are `e.target` and `e.currentTarget`?
<details><summary>Answer</summary><code>e.target</code> is the <b><code>&lt;span&gt;</code></b>; <code>e.currentTarget</code> is the <b><code>&lt;button&gt;</code></b>.</details>

**Q10:** What does `e.preventDefault()` do to event bubbling?
<details><summary>Answer</summary><b>Nothing!</b> Event still bubbles up to parent elements; only the default browser action is canceled.</details>

**Q11:** If two tabs open `https://app.com`, is `sessionStorage` shared between them?
<details><summary>Answer</summary><b>NO.</b> <code>sessionStorage</code> is isolated per browser tab/window (unlike <code>localStorage</code> and cookies).</details>

**Q12:** Why does `Vary: Origin` matter on a CDN-cached CORS API?
<details><summary>Answer</summary>Without it, the CDN might cache the response containing <code>Access-Control-Allow-Origin: https://siteA.com</code> and serve it to <code>https://siteB.com</code>, breaking CORS.</details>

**Q13:** Which CSS property change triggers **only Compositing** (no Layout, no Paint)?
<details><summary>Answer</summary><b><code>transform</code></b> and <b><code>opacity</code></b>.</details>

**Q14:** If a `POST` request fails with a CORS error in the browser console, is it guaranteed the server didn't save the data?
<details><summary>Answer</summary><b>NO!</b> Simple requests execute on the server first; the browser only blocks JavaScript from reading the response. (Non-simple requests are stopped at preflight.)</details>

**Q15:** Difference between `502 Bad Gateway` and `504 Gateway Timeout`?
<details><summary>Answer</summary><b>502:</b> Upstream responded with invalid/broken data (or connection reset). <b>504:</b> Upstream took too long and timed out.</details>

---

## 12. Interview Questions (Basic → Advanced)

1. **Explain everything that happens from typing `https://google.com` to seeing the page.**
2. **Explain HTTP caching end-to-end** (`Cache-Control`, `no-cache` vs `no-store`, `ETag`, `304`, CDN `s-maxage`, cache busting).
3. **What is CORS? Why does it exist? Why doesn't `curl` hit CORS errors?**
4. **Cookies vs `localStorage` vs `sessionStorage` — where should you store a JWT/session token and why?** (`HttpOnly; Secure; SameSite` cookie protects against XSS stealing tokens; add CSRF defense. `localStorage` is readable by any XSS script!)
5. **Explain XSS vs CSRF and how to prevent each.**
6. **HTTP/1.1 vs HTTP/2 vs HTTP/3** (multiplexing & head-of-line blocking).
7. **WebSockets vs Server-Sent Events vs Polling.** (Why ChatGPT/LLM streaming uses SSE instead of WebSockets!)
8. **What is the Critical Rendering Path?** How do `async` and `defer` affect it?
9. **How do you make a non-idempotent endpoint (`POST /orders`) safe for client retries?**
10. **How does TLS/HTTPS actually work?** (Asymmetric encryption only during handshake to verify cert & agree on a shared secret; symmetric encryption for actual traffic because it's much faster!)
