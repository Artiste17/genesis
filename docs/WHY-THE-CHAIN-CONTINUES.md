# Why this chain continues, and where it stops

**12 August 2026.** Until today Bitcoin (2026), the laboratory's experimental chain (not the Bitcoin of 2009, not money), had no stated purpose past about a hundred blocks. It
had a *history* — every block bound to its binary, cross-validated, byte-exact append-only — but no
**hypothesis**. Block 200 would have demonstrated nothing block 64 did not.

**That is now fixed. The chain has one remaining question to answer, a stated target, and a stated
stopping point.**

---

## The question

```
Does the 2009 difficulty retarget execute correctly on the released binary?
```

**It is the last untested consensus path in v0.1.** Everything else is already `JAN09-EXECUTED` on a
real chain rather than modelled:

```
subsidy and halving arithmetic       executed
coinbase maturity                    executed (and corrected: 120, not 100 --
                                     main.cpp:544 returns max(0, (COINBASE_MATURITY+20) - depth))
script interpreter                   executed
serialization and wire format        executed
block acceptance and reorg           executed  (R4b: a retained orphan, +223 bytes)
transaction relay                    executed  (R4c: same txid in both node logs, height 122)
proof-of-work at difficulty 1        executed  64 of 64 blocks
DIFFICULTY RETARGET                  NOT YET RUN
```

> **14 December 2026:** it has run. Height 2016 kept `nBits 0x1d00ffff`; the evidence is in
> [`bitcoin-findings/2026-12-14-first-retarget/`](../bitcoin-findings/2026-12-14-first-retarget/FINDINGS.md).

**The retarget fires at height 2016** — `nTargetTimespan / nTargetSpacing` in `main.cpp`. Until a
chain reaches that height, the code path has not executed outside a test harness.

## Why it is worth answering at all

**Because "we ran the earliest Bitcoin" is a claim about the whole client, and one consensus rule
in it has not run.** The laboratory's standard is `EXECUTED`, not `MODELLED` — that distinction is
the reason this project exists rather than being a description of somebody else's software.

**It is a genuine question, not a formality.** The retarget reads timestamps from the chain
and computes a new target from them. On a chain mined by a single node at wildly irregular intervals
— our observed gaps run from minutes to hours — **the inputs are far outside anything the 2009
network produced.** What v0.1 does with them is not obvious from reading it, and the way to
find out is to run it.

## The cost, stated plainly

```
current height                64
target                        2016
blocks needed                 1,952
observed cadence              ~105 min/block
                              not a measurement: 10 exponential samples carry ~32% standard
                              error. It is an order-of-magnitude figure and nothing more.
implied duration              roughly 4-5 months of continuous mining
```

> **This is why the decision needed making rather than drifting.** Four months of a VM running
> unattended is a real commitment, and it is only worth making for a stated result. **It now has
> one.**

## What "stopping" means

**The experiment ends at height 2016. Mining is not constrained by this document.**

```
the experiment   ends when the retarget fires. After that, further height is not a result,
                  not evidence, and must not be presented as either.

the mining       is free. It may continue, stop tomorrow, pause for a year and
                  resume. Nothing here obliges it to run, and nothing here forbids it.
```

> **Naming a hypothesis constrains what may be claimed, not what may be done.** The experiment
> is a subset of the operator's freedom to run the chain, not a limit on it. **A chain that keeps
> growing after its last hypothesis is answered is perfectly fine — it is simply not evidence, and
> the word for it is maintenance rather than experiment.**

**If the VM stops before 2016 for any reason, that is not a failure.** Every existing result stands
— the append-only proof, the cross-validation, the custody separation, every binding. **This target
adds one result; it does not put the others at risk.**

## The prediction, stated before the run

**Naming the hypothesis forced a calculation we had not done, and the expected answer is a surprise
worth stating in advance: the retarget will execute and change nothing.**

```
this chain mines at nBits 0x1d00ffff, which IS bnProofOfWorkLimit -- difficulty 1, the easiest
                    the protocol allows

at ~105 min/block the chain is ~10.5x SLOWER than the 10-minute target, so the retarget
                    wants to LOOSEN the target

    nActualTimespan > nTargetTimespan*4          -> clamped to a 4x step
    bnNew = 0x1d00ffff * 4                       -> LARGER than bnProofOfWorkLimit
    if (bnNew > bnProofOfWorkLimit)              -> clamped straight back
        bnNew = bnProofOfWorkLimit;

=> nBits stays EXACTLY 0x1d00ffff.
```

**So the predicted result is a no-op**, and the cadence after 2016 stays ~105 min/block — which also
means height 4032 is another ~147 days, not a cheap follow-on.

> ### What the experiment is worth, now that the answer is predictable
>
> **Less than it looked, and still worth having.** What executing it proves:
>
> ```
> the code path RUNS on a real chain rather than in a test harness
> nActualTimespan is computed from real block timestamps
> the 4x clamp behaves
> the proof-of-work-limit clamp behaves -- the branch that makes this a no-op
> ```
>
> **The prediction is the valuable part.** A stated-in-advance expectation that is then
> checked is stronger than any observation made afterwards. **If `nBits` is anything other than
> `0x1d00ffff` at height 2016, this prediction is wrong and that is a significant finding** — far
> more interesting than the expected pass.


## Nothing was watching for it — fixed 13 August 2026

**This document pre-registered a prediction and named a boundary, and then nothing observed either.**
`retarget.py` is a MODEL — a line-for-line port of `GetNextWorkRequired` — not a monitor, and no
scheduled job mentioned height 2016.

> Nothing was scheduled to observe the boundary; that is fixed below. The chain mines at roughly 105 min/block, so the boundary is months out and the moment it
> matters is a moment nobody would have been looking at.

**`derivatives/retarget/retarget_watch.py`** now reads the published status feed, reports the
distance to the boundary, and prints the capture list the instant the chain crosses it. It runs in
one command and has a `--json` mode for a cron job.

```
at the time of writing:  height 70 · 1,946 blocks to go · ~142 days at the observed cadence
```

## What will be recorded when it fires

```
the last block before the retarget and the first after it, with their nBits
the timestamps the retarget consumed, and the new target it computed
whether that computation matches an independent implementation of the same rule
the binary binding across the boundary -- pre and post, same process if possible
```

**And the negative:** if the retarget produces something surprising on a single-miner chain
with irregular timestamps, **that is the finding**, and it gets published exactly as readily as a
clean pass. A laboratory that only publishes the results it expected is not measuring anything.

---

## The rule this makes explicit

> **A chain that keeps growing without a stated hypothesis is activity, not evidence.** Height by
> itself proves nothing after the first few blocks — it is the *specific rule that height unlocks*
> that is worth waiting for.
>
> **Every future round of mining should be able to name what it is evidence for. Until height 2016,
> the answer is "the difficulty retarget". After it, the answer is "nothing further", and the
> mining should be described as maintenance rather than as an experiment.**

**Not money.** No premine, no token, no sale, no price. Reaching height 2016 changes none of that.

---

## Purpose after height 2016 — recorded 19 September 2026, at height 1,085

The paragraph above says that after the retarget the mining "should be described as maintenance rather
than as an experiment". It did not say what the maintenance is for. It has an answer, and the answer
predates this note: since height 221 this chain has served as an **anchor rail** — an implementation other
than this laboratory's mined blocks 221 and 222 (`bitcoin-findings/2026-08-19-external-blocks221-222/`),
and external commitments have been written into these blocks since. Those commitments exist because the
chain kept growing; they stop being renewable if it stops.

So the purpose after 2016 is stated here, once: **the chain continues as an anchor rail for commitments
written into it by implementations other than this laboratory's.** That is an ongoing purpose rather than
a terminal one, and it answers the question the earlier text left open in the same terms as everything
else on this chain: infrastructure, no unit in circulation, no third-party holder, no value. Each round of
mining after 2016 is evidence for the same thing: that the commitments already made remain anchored in a
chain that is still extended and still re-validated.

Halting instead would leave every existing commitment bound to a chain that no longer grows. That cost
falls on whoever committed, not on this laboratory alone, which is why the decision is recorded here rather
than left to whoever runs the miner. The retarget experiment is unchanged: `bitcoin-findings/PREDICTION-first-retarget.md`
states, in advance, that the first retarget will leave `nBits` at `0x1d00ffff`; the finding is published
when height 2016 is reached, and the prediction is judged against the bytes either way.

If this purpose ends — the sibling projects move, or stop — that is recorded here as a dated note before
the mining stops, not after.

---

*Experimental laboratory research, in progress: what re-runnable methods find, and no conclusion beyond that. Not money — no premine, no sale, no value assigned, no token. Not financial advice. No warranty. [Rights, sourcing and corrections](https://github.com/original-bitcoin-laboratory/genesis/blob/main/RIGHTS.md).*
