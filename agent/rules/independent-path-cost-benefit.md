---
paths:
  - "**"
---

# Independent path cost-benefit

When diagnosing or changing connected systems (power, data, packets,
tokens, conversion hops):

1. Map topology first. Each independent path has its own rating. Sum
   loads onto a source only when those loads actually share that source
   right now.
2. Operator-stated wiring is current truth. If a hop is still unknown,
   ask. Do not invent a missing utility feed, a shared bus, or a
   passthrough the operator already said is absent or off.
3. Rate each path against its own capacity. Watts or packets on path A
   do not count against path B until a switch ties them.
4. When a small conversion or routing loss buys reliability (no overload,
   no hunt, no transfer, no drop), take the loss. Reliability beats a few
   percent of watts or tokens when the failure is cut-out, freeze, sleep
   interrupt, or data loss.
5. Same shape as **expected-value**: score the independent paths, then
   the hop. Spend EV (USD, tokens, context) stays on that rule.

Palace unique phrase: `independent paths cost-benefit reliability over small loss 2026-11-29`
