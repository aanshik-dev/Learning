# DSA, Debugging & 75-Minute OA Strategy

> **DO NOT SKIP THIS FILE!**
> Look at your actual exam marking scheme:
> - **2 Coding Problems = 60 marks (60% of the entire test!)**
> - **6 JavaScript MCQs = 12 marks**
> - **4 Data Structures MCQs = 8 marks**
> - **4 Web & Node.js MCQs = 8 marks**
> - **3 SQL MCQs = 6 marks**
> - **3 Debugging MCQs = 6 marks**
>
> **Total: 100 marks in 75 minutes. NO negative marking. Partial credit on coding problems!**

---

## 1. Data Structures & Complexity Cheat Sheet (For the 4 DSA MCQs!)

### Choosing the Right Data Structure
| Need / Operation | Best Structure | Key Complexity |
|---|---|---|
| Fast lookup/insert/delete by key (no order needed) | **Hash Map (`Map` / `dict`)** | O(1) avg, O(n) worst |
| Unique membership check | **Hash Set (`Set`)** | O(1) avg |
| Sorted order + range queries + predecessor/successor | **Balanced BST** (TreeMap/TreeSet) or Sorted Array + Binary Search | O(log n) search/insert |
| Repeatedly get min or max (top-K, Dijkstra, scheduling) | **Heap / Priority Queue** | O(log n) push/pop, O(1) peek |
| LIFO (undo, balanced parens, DFS, monotonic stack) | **Stack** | O(1) push/pop |
| FIFO (BFS, rate-limit window, task queue) | **Queue** *(⚠️ NOT `Array.shift()` in JS — that's O(n)!)* | O(1) enqueue/dequeue (use head index!) |
| O(1) insert/delete at BOTH ends (sliding window max) | **Deque** | O(1) both ends |
| Prefix search / autocomplete | **Trie** | O(L) where L = word length |
| Dynamic connectivity / cycle detection in undirected graph | **Union-Find (DSU)** | O(α(n)) ≈ O(1) amortized |
| Static/dynamic range sum + point updates | **Prefix Sum** (static: O(1) query) / **Fenwick or Segment Tree** (dynamic: O(log n)) | |
| O(1) get/put with eviction | **LRU Cache** = Hash Map + Doubly Linked List *(or JS `Map` insertion order!)* | O(1) |

### Growth Rate Order (Smallest → Largest)
$$O(1) < O(\log n) < O(\sqrt{n}) < O(n) < O(n \log n) < O(n^2) < O(n^3) < O(2^n) < O(n!)$$

### Max Input Size Rule of Thumb (~1 second limit)
| `n` | Passing Complexity |
|---|---|
| `n ≤ 20` | `O(2^n)` (bitmask / backtracking) |
| `n ≤ 100` | `O(n^3)` (Floyd-Warshall, 3D DP) |
| `n ≤ 5,000` | `O(n^2)` |
| `n ≤ 2 × 10^5` | **`O(n log n)`** or `O(n)` *(Most hard OA problems!)* |
| `n ≤ 10^7` | `O(n)` |
| `n ≥ 10^9` | `O(log n)` or `O(1)` math! |

### Tricky Big-O MCQ Traps!
1. **String concatenation inside a loop:** `s += ch` in immutable-string languages (Java/C#/Python sometimes/naive) can be **O(n²)** — use `array.push()` + `.join("")` in JS!
2. **`arr.shift()` / `arr.unshift()` / `arr.splice(0, 1)` inside a loop:** **O(n²)**! For BFS queue in JS, use `let head = 0; while (head < q.length) { const x = q[head++]; ... }`!
3. **`arr.includes()` inside a loop:** **O(n²)**! Convert to `new Set(arr)` first → **O(n)**!
4. **Nested loop where inner variable doubles (`j *= 2`):** **O(n log n)**, NOT O(n²)!
5. **Harmonic series loop (`for i=1..n: for j=i..n step i`):** `n + n/2 + n/3 + ...` = **O(n log n)**, NOT O(n²)!
6. **Two pointers / sliding window:** Inner `while` loop increments `left` at most `n` times *total* across the entire run → **O(n)**, NOT O(n²)!
7. **Sieve of Eratosthenes:** **O(n log log n)**.
8. **Recurrence quick hits (Master Theorem):**
   - `T(n) = T(n/2) + O(1)` → `O(log n)` (binary search)
   - `T(n) = 2T(n/2) + O(1)` → **`O(n)`** (traversing binary tree!)
   - `T(n) = 2T(n/2) + O(n)` → `O(n log n)` (merge sort)
   - `T(n) = T(n-1) + O(1)` → `O(n)`
   - `T(n) = 2T(n-1) + O(1)` → `O(2^n)` (naive Fibonacci!)
9. **Space complexity counts recursion stack!**
   - Binary search recursive: `O(log n)` space; iterative: `O(1)` space.
   - DFS on a skewed tree/graph of `n` nodes: `O(n)` stack space!
10. **Sorting stability & worst case:**
    - **Merge Sort:** Always `O(n log n)`, stable, `O(n)` space.
    - **Quick Sort:** `O(n log n)` avg, **`O(n²)` worst case** (bad pivot!), NOT stable.
    - **Heap Sort:** Always `O(n log n)`, `O(1)` space, NOT stable.
    - **JS `Array.prototype.sort()`:** TimSort (stable, `O(n log n)` worst case in V8).
11. **Hash table worst case:** `O(n)` when all keys collide into one bucket!
12. **Dijkstra fails with negative edge weights!** Use Bellman-Ford (`O(VE)`) for negative weights (and detecting negative cycles), BFS for unweighted graphs (`O(V + E)`).

---

## 2. Debugging Checklist (For the 3 Debugging MCQs!)

When reading buggy code, scan specifically for these **12 classic bug classes**:
1. **Off-by-one:** `<` vs `<=`, `n` vs `n - 1`, `mid + 1` vs `mid` in binary search (infinite loop when `lo = mid` with floor!).
2. **Integer overflow / Precision:** `(lo + hi) / 2` in C++/Java (use `lo + (hi - lo) / 2`); `a * b` exceeding 32-bit int; floating-point `===`.
3. **Mutation / Shared reference:** `new Array(m).fill([])`, forgetting to copy before backtracking (`res.push([...path])`, NOT `res.push(path)`!), mutating array while iterating over it.
4. **JS `sort()` without comparator:** `[10, 2].sort()` → `[10, 2]` (string sort!).
5. **Wrong variable / shadowing / scope:** `var i` in async loop, missing `let`/`const`, typo in loop var (`i` vs `j`).
6. **Edge cases:** empty input `[]`/`""`, single element, all duplicates, all negative numbers (initializing `max = 0` instead of `-Infinity`!), zero/division by zero, `null`/`undefined`.
7. **Missing `return` / early exit:** Missing `return` after `res.end()` in HTTP server; missing `return` in recursive base case; missing `await`!
8. **Missing `break` in `switch`** (fall-through bug).
9. **Condition logic error:** `=` instead of `===`, `&&` vs `||` (De Morgan's bug: `!(a && b)` is `!a || !b`, NOT `!a && !b`!).
10. **Async race / missing `await`:** `forEach(async ...)`, `n += await 1`, `try { return promise; } catch {}`.
11. **Hashing/comparison bug:** Using `==` instead of `===`, mutating object used as key, `obj[key]` hitting prototype keys (`"constructor"`, `"toString"` — use `Map`!).
12. **SQL/API bugs:** `= NULL` instead of `IS NULL`, `NOT IN` with `NULL`, `LEFT JOIN` filter in `WHERE`, missing `GROUP BY`, `req.headers['Authorization']` uppercase.

---

## 3. Coding Problems Strategy (60 Marks — Partial Credit Goldmine!)

Read the marking rule from your screenshot again:
> **"30 marks a coding problem. You earn the share of hidden tests your code passes: half the tests, half the marks. Code that is right but slow earns the tests it gets through in time. Your best submission counts. Submit as you go."**

### The Winning Playbook:
1. **Pick your fastest, cleanest language** (JS or Python if you're fastest there — Python has built-in `heapq`, `deque`, `Counter`, arbitrary-precision ints, `@lru_cache`! JS has NO built-in heap and `shift()` is O(n), though you can still code fast if most comfortable in JS).
2. **Submit a WORKING brute-force FIRST if optimal isn't obvious in 5 minutes!**
   - A clean `O(n²)` solution submitted in 5 minutes might immediately lock in **15/30 marks**!
   - Then optimize to `O(n log n)` or `O(n)` to grab the remaining 15/30 marks.
   - Because **"your best submission counts"**, you can NEVER lose marks by trying an optimization!
3. **Never leave a problem at 0/30** chasing perfection on the other one! Two half-solutions (`15 + 15 = 30`) tie one full solution (`30 + 0 = 30`), and `20 + 18 = 38` beats `30 + 0 = 30`!
4. **JavaScript Coding Gotchas to Remember Tomorrow:**
   - Numeric sort: `arr.sort((a, b) => a - b)` (NEVER bare `.sort()`!).
   - 2D DP table: `Array.from({ length: r }, () => new Array(c).fill(0))` (NEVER `.fill(new Array(c))`!).
   - Large negative init: `-Infinity` (NOT `0`!).
   - Modulo arithmetic: `const MOD = 1_000_000_007;` (or `1000000007n` BigInt if multiplying two numbers up to `10^9`! Because `10^9 * 10^9 = 10^18 > Number.MAX_SAFE_INTEGER` ≈ `9e15` — **silent precision corruption in JS!!**).
   - Queue for BFS: `let head = 0; q.push(start); while (head < q.length) { const cur = q[head++]; ... }`.
   - Backtracking copy: `ans.push([...path])`.
   - Fast freq map: `const freq = new Map(); freq.set(x, (freq.get(x) || 0) + 1);` (safer than `{}` against `__proto__`/`constructor` keys!).
   - Check `n === 0`, `n === 1`, empty string, duplicates, negatives on paper before submitting!

---

## 4. Exact 75-Minute Game Plan for Tomorrow

| Time Window | Activity | Target Marks |
|---|---|---|
| **0:00 – 0:25** (25 min) | **All 20 MCQs!** (~1.25 min each). If stuck on a hard trace for >90 sec, pick best educated guess, flag it, and move on! **NEVER leave an MCQ blank (no negative marking!).** | 40 marks |
| **0:25 – 0:28** (3 min) | Quick read of **BOTH** coding problems — spot which one is easier / clearer. | Planning |
| **0:28 – 0:50** (22 min) | **Coding Problem #1 (easier one):** Brute-force submit fast (lock partial credit) → optimize → submit → handle edge cases. | 30 marks |
| **0:50 – 1:10** (20 min) | **Coding Problem #2:** Brute-force submit fast (lock partial credit!) → optimize → submit. | 30 marks |
| **1:10 – 1:15** (5 min) | **Final pass:** Verify every single one of the 20 MCQs has an answer selected, revisit flagged MCQs, verify best coding submissions are saved. | Safety net |

### Pre-Test Checklist (From Screenshot)
- [ ] Laptop charged & plugged in; stable Wi-Fi
- [ ] Current Chrome/Edge/Firefox/Safari; close all extra tabs & notifications (opens in full screen!)
- [ ] Solve 1 warm-up problem in the website's practice editor *before* starting so the buttons/UI are familiar!
- [ ] **Pen and paper** next to you (trace closures, async ticks, SQL tables, and edge cases by hand!)
- [ ] Block full **90 minutes** (test is 75 min, **cannot be paused!**)
- [ ] Remember: **Answer every MCQ. Submit coding solutions early and often.**
