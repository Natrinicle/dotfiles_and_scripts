---
name: name-express-middleware
description: Use when naming anonymous Express middleware or route handlers for OTEL trace visibility — prevents indentation bloat in diffs caused by incorrect function naming placement in factory/curried patterns
---

# Name Express Middleware for OTEL Traces

Anonymous Express middleware appears as `<anonymous>` in OpenTelemetry traces, making debugging impossible. This skill teaches how to name them **without inflating diffs with whitespace-only re-indentation**.

## When to Use

- Converting anonymous arrow functions to named functions in Express middleware
- Adding OTEL trace visibility to an Express codebase
- Reviewing PRs that name middleware (check for indentation bloat)

## When NOT to Use

- Non-Express code (React components, utility functions, etc.)
- Middleware that already has a name

## Decision Flow

```
Is it a factory/curried function?  (e.g., `const foo = (...) => (req, res, next) => {`)
  |
  +-- NO: Direct middleware → Pattern 1 (simple rename)
  |
  +-- YES: Does the outer function take arguments?
        |
        +-- YES (e.g., `(app) =>`, `(options) =>`) → Pattern 2 (same-line)
        |
        +-- NO (e.g., `() =>`) → Pattern 3 (flatten)
```

## Pattern 1: Direct Middleware (Safe — No Bloat Risk)

Simple replacement. Just add a name to the function.

```js
// BEFORE
app.use((req, res, next) => {
  req.log = initLogger('{api_service}-req', req)
  next()
})

// AFTER
app.use(function initRequestLogger(req, res, next) {
  req.log = initLogger('{api_service}-req', req)
  next()
})
```

Body unchanged. Diff: 1 line.

Also works for route handlers:
```js
router.get('/', function getAnalyticsInfo(req, res, next) { ... })
router.post('/', async function authenticateExternalToken(req, res) { ... })
```

## Pattern 2: Factory With Args — SAME-LINE (Critical)

When the factory takes parameters, the named function MUST stay on the **same line** as the arrow.

```js
// BEFORE
module.exports = (app) => async (req, res, next) => {
  const token = req.token
  if (!token) throw createError(401)
  // ...50+ lines of body at 2-space indent
}

// WRONG — causes entire body to re-indent by 2 spaces
module.exports = (app) =>
  async function validateToken(req, res, next) {
    const token = req.token         // shifted right 2 spaces
    if (!token) throw createError(401)  // shifted right 2 spaces
    // ...50+ lines ALL showing as changed in diff
  }

// CORRECT — body stays at original indent, diff is 1 line
module.exports = (app) => async function validateToken(req, res, next) {
  const token = req.token
  if (!token) throw createError(401)
  // ...body completely unchanged
}
```

### Why the wrong approach bloats diffs

When `function name(` moves to a new line under `=>`, Prettier indents it as a continuation. The entire function body must then indent to match. A 60-line function produces a 120-line diff (60 deletions + 60 additions) where every line is just +2 spaces.

### Prettier constraint

Same-line declarations must fit within the project's `printWidth` (often 80 or 120). Check before committing:
```bash
echo -n "module.exports = (app) => async function validateToken(req, res, next) {" | wc -c
# Must be <= 120
```

If it exceeds 120, **shorten the function name** rather than breaking to a new line.

## Pattern 3: No-Arg Factory — FLATTEN

When the factory takes **zero arguments**, the `() =>` wrapper is a pointless thunk. Remove it entirely.

```js
// BEFORE
const requireFeatureAccess = () => (req, res, next) =>
  (req.settings?.useRelaxedGate
    ? requireBasicAccess({...})
    : requireAdminAccess({...}))(req, res, next)

// Called as:
requireFeatureAccess()

// AFTER — flatten, remove the thunk
function requireFeatureAccessMiddleware(req, res, next) {
  return (req.settings?.useRelaxedGate
    ? requireBasicAccess({...})
    : requireAdminAccess({...}))(req, res, next)
}

// Called as (no invocation — it's a function, not a factory):
requireFeatureAccessMiddleware
```

When flattening:
1. Change all call sites from `factoryName()` to `functionName` (drop the `()`)
2. Verify the factory truly captures nothing from closure — search the body for variables from the outer scope
3. If unsure, use Pattern 2 (same-line) instead — it's always safe

## Common Mistakes

| Mistake | Why It's Wrong | Fix |
|---------|---------------|-----|
| Breaking `function` to new line under `=>` | Re-indents entire body, bloats diff | Keep on same line |

## Naming Conventions

| Context | Pattern | Examples |
|---------|---------|----------|
| Setup/init | `init` / `setup` / `attach` + noun | `initRequestLogger`, `setupRoleUtilities`, `attachBearerToken` |
| Validation | `validate` / `ensure` / `verify` + noun | `validateToken`, `ensureUserAuthenticated`, `verifyCsrfToken` |
| Transformation | `resolve` / `parse` / `extract` + noun | `resolveEnvType`, `parseUserAgent`, `extractAuthToken` |
| Access control | `require` / `ensure` + access type | `ensureAdminAccess`, `ensureSuperUser` |
| Response hooks | `capture` / `record` / `log` + noun | `captureResponseCode`, `logApiRequest`, `recordWorkflowMetrics` |
| Feature flags | `detect` / `check` + condition | `detectBrowserRequest`, `checkWorkspacePermissions` |

## Scanning for Anonymous Handlers

Single-line grep MISSES multi-line route registrations. Always use a multi-line scan.

### Wrong (misses ~40% of handlers):
```bash
grep -rn 'router\.get.*=>' src/ | grep -v 'function '
```

### Correct (catches multi-line registrations):
```python
# Search for router.method( then look for => within the next 500 chars
for m in re.finditer(r'router\.(get|post|put|delete|patch|all)\(', content):
    chunk = content[m.end():m.end()+500]
    arrow = re.search(r'(?:async\s+)?\(req,\s*res(?:,\s*next)?\)\s*=>\s*\{', chunk)
    if arrow and 'function ' not in chunk[:arrow.start()]:
        # Found anonymous handler
```

### Final verification (run AFTER all conversions):
Search for what SHOULD BE GONE, not what should be there:
```python
# This catches everything — single-line AND multi-line
grep -rn 'async (req, res) =>\|(req, res) =>\|(req, res, next) =>' src/ \
  | grep -v 'function ' | grep -v test | grep -v node_modules
```

## Conversion Rules

1. **Always inline** — `router.get('/', async function name(req, res) {` — never hoist
2. **No unnecessary return** — don't add `return` before `res.send/json/render` as the last statement. Express ignores handler return values. Exception: `return next()` for early exit IS meaningful.
3. **Consistent naming** — use the same verb prefix for the same type of operation across all files (see Naming Conventions table)
4. **Verify consistency** — after conversion, diff a sample from each batch/file and confirm the same pattern was used everywhere
5. **Check import shadowing** — verify chosen names don't shadow imported functions in the same file:
```python
for m in re.finditer(r'function\s+(\w+)\s*\(req', content):
    if re.search(rf'import\s*\{{[^}}]*\b{m.group(1)}\b', content):
        # SHADOW — rename with handle* prefix or add qualifier
```

## Before Committing

Follow the project's `code-quality` / pre-commit checklist. Use the repo's own formatter and linter (`yarn prettier` / `yarn eslint` only if that is what the repo uses).

## Quick Reference

```
Direct:    app.use(function name(req, res, next) { ... })           ← always safe
Same-line: const f = (app) => async function name(req, res, next) { ← for factories with args
Flatten:   function name(req, res, next) { ... }                    ← for no-arg factories
```
