# Check Upstream Before Writing

Before adding new code, check if the functionality already exists upstream in the dependency chain, base classes, standard library, or framework.

## Core Principle

Don't reimplement what a dependency, base class, or standard library already provides. This applies to every language and framework. The specific mechanisms differ but the pattern is universal: check what's already there before writing new code.

## What to check

- **Base class methods**: Before overriding lifecycle methods (`enable`/`disable`, `setup`/`teardown`, `init`/`close`, `start`/`stop`), check if the base class handles the case correctly already. Pass-through overrides that just call `super`/`parent`/`base` are noise.
- **Framework middleware/hooks**: Before writing separate middleware, interceptors, or decorators, check if the framework provides config hooks that run at the right lifecycle point. Library-internal hooks are more reliable than external wrappers because they run inside the library's own lifecycle.
- **SDK/instrumentation features**: Before manually setting attributes, tags, or metadata, check what the SDK already collects automatically. Verify by inspecting actual output (traces, logs, metrics) rather than assuming.
- **State tracking**: Before adding custom enabled/disabled flags, check if the base class exposes public accessors (`isEnabled()`, `is_active()`, `getConfig()`, `.enabled`, etc.).
- **Standard library**: Before pulling in a dependency for a single function, check if the language's standard library already provides it (`path.join` vs string concatenation, `urllib` vs `requests` for simple GETs, `sync.Once` vs custom singleton, etc.).
- **Access modifiers**: Before accessing internal/private members of a parent class, check the actual visibility. TypeScript `private readonly` won't compile from a subclass. Python `__name` mangling changes the attribute name. Go unexported fields can't be accessed outside the package. Rust `pub(crate)` limits to the crate.

## How to check

1. **Read type definitions or signatures**: `.d.ts` (TypeScript), `.pyi` stubs (Python), GoDoc, `rustdoc`, JavaDoc
2. **Read the actual source**: If type definitions are insufficient, read the compiled or source code from the dependency (yarn cache, `site-packages`, `vendor/`, `$GOPATH`)
3. **Test the actual output**: Generate traffic and inspect what the framework already produces before adding manual instrumentation
4. **Search for config options**: `grep` the dependency source for config structs, option types, or builder patterns before creating external extension points
5. **Check changelogs and issues**: The feature you need may have been added in a recent version or be tracked in an open issue
