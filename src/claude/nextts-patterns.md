## Next-TS Patterns
Server Components default → `'use client'` only: state/effects/browser APIs.
React 19: `use`, `useTransition`, `startTransition`, promises as props.
Data: React Query client-side, Server Actions mutations, no `useEffect` for fetch.
Loading: `<Suspense>`+`useSuspenseQuery` over `isLoading`. Error boundaries+retry.
Components: pure, no consts/fns inside body. Cache keys via enum, no magic strings.

TS: strict, never `any`/`as`, E2E types (API→DB→UI), infer when possible.
Exports: named only, no default exports, no index re-exports. Types > interfaces, close to usage.
Style: `SNAKE_CAPS` consts, `camelCase` fns, `kebab-case` files. Early return > nested if. Hashmaps > switch.
Avoid: Manager/Helper/Service suffixes, magic strings, redundant names (`users` not `userList`).

