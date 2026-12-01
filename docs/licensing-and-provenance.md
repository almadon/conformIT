# Licensing and provenance

Not legal advice. This is an engineering procedure for keeping provenance
traceable and obligations checkable before they become expensive.

The governing observation, from `novak/docs/credits.md`:

> Novak is mostly other people's work wired together.

That's true of nearly every project, and it's truer when a model is writing
the code. A model's training makes it fluent in patterns whose origins it
can't cite. Provenance therefore has to be recorded by the person adding the
thing, at the moment they add it.

## Every project has a `docs/credits.md`

A table of what the project depends on, what each is used for, and its
licence.

| Project | Used for | Licence |
|---|---|---|
| … | … | MIT |
| … | … | **VERIFY** |

### The VERIFY marker

**An unchecked licence is recorded as `VERIFY`, never guessed.** A guessed
licence is worse than a blank one, because it stops anyone from looking.

The header of the table says so explicitly:

> Licences marked VERIFY have not been checked. Do that before distributing
> this repo or any image built from it.

Resolving every `VERIFY` is a release gate. Before publication,
distribution, or any commercial use:

```bash
grep -rn "VERIFY" docs/
```

### Licences that need a second look

Flag these in the table with the obligation spelled out, not just the SPDX
identifier. The identifier is what people skim past.

- **BSL, SSPL, Elastic, and other source-available licences**, often fine
  for internal use, restricted commercially, and with a delayed
  open-source conversion date. `novak` annotates Outline as "BSL 1.1,
  check before any commercial use."
- **AGPL**, where network use can count as distribution. Matters the
  moment the thing is reachable by someone else.
- **GPL**, which affects what can be linked or bundled with it.
- **Relicensed projects**, where the licence is recorded at the version
  you pinned. Several well-known projects have changed licence mid-life.
  "It was MIT when I looked" is not a defence, and `novak` flags Open
  WebUI on exactly this basis.

### Also record what you rejected

A section for evaluated-and-not-adopted, with a one-line outcome and a
pointer to the decision. This is the highest-value part of the file, and
the first part people leave out.

State plainly that no criticism is intended. Several rejected projects are
excellent and simply aim at a different shape of problem.

## Before adding a dependency

1. Record it in `docs/credits.md` with a link and a licence, or `VERIFY`.
2. **Pin a version.** See [security-posture](security-posture.md) rule 8.
3. Check it isn't already solved in-repo. See
   [rules-of-engagement](rules-of-engagement.md) rule 7.
4. If it's under 15 lines of well-understood logic, consider not adding
   it.

## Your own licence, chosen deliberately

Every repo has a `LICENSE` from its first commit. A repo with no licence
isn't "open by default." It's all-rights-reserved by default, which is the
opposite of what people usually intend.

Currently 1 of 9 surveyed repos has one. That's the gap this standard
exists to close.

Defaults:

| Content | Licence | Why |
|---|---|---|
| Libraries, tools, templates | MIT | Maximum adoption, no obligation dragged into a consumer's codebase |
| Standards, prose, documentation | CC BY 4.0 | Attribution preserved; code licences fit prose badly |
| Applications not intended for reuse | MIT, or explicit "all rights reserved" | Either is fine; silence is not |

Non-commercial or fan projects state that in `CONTRIBUTING.md`, since it
changes what a contributor is agreeing to.

## The audit warns about dependency licences

Every project has a licence, and a missing `LICENSE` file is a **failure**:
without one all rights are reserved and nobody may legally reuse the code. A
private repository says so plainly in the file instead. Which licence is the
project's own choice, and conformIT takes no view on it, on where it came from,
or on how it is applied.

What the audit does watch is what you depend on. For the direct, non-dev
dependencies it can read in npm lockfiles and pinned Python requirements, it
looks up the **declared** licence on [deps.dev](https://deps.dev) and warns
when one of these shows up:

| Alert | Why it might matter |
|---|---|
| no recognisable licence | no right to use the code can be assumed |
| source-available, non-commercial or proprietary (for example BUSL, Elastic, CC-BY-NC) | may restrict commercial or competing use |
| network copyleft (AGPL, SSPL) | may require offering source to people who use a service built with it |
| strong copyleft (GPL family) in a project under a permissive, weak-copyleft, proprietary or unstated licence | distributing the combined work may carry obligations |
| the newest version has stricter terms than the one in use | an update could change your obligations |

Where a dependency offers a choice (`MIT OR GPL-3.0`), the least restrictive
option counts; where several terms apply (`AND`), the most restrictive does.
Dev-only dependencies are not checked.

**These are prompts, not findings of infringement.** The audit compares licence
names. It cannot see how a dependency is linked, modified or distributed, which
is what decides whether an obligation applies, and a declared licence can be
wrong. It does not read transitive dependencies, Cargo, or licences found in
source files. conformIT is not a legal authority; take a real question to a
qualified person. The package names and versions it checks are sent to deps.dev,
a Google service, as the audit already sends them to the npm and PyPI registries.

## Clean-room procedure

Required when reimplementing behaviour you've seen in source you can't
legally copy from: a licence-incompatible project, decompiled or
disassembled output, leaked code, an employer's proprietary work, or a
competitor's product you've studied closely.

Not required for reading public documentation, using a published API to
its spec, or reimplementing an idea you never saw expressed as code. Ideas,
interfaces, and facts aren't the protected part. The expression is.

### The two roles

Never the same person, and never the same model session.

1. **The analyst** examines the original and writes a specification of
   behaviour only: inputs, outputs, states, protocol, timing, error
   conditions. No code. No variable names, function names, comments,
   structure, or ordering carried over. If a sentence would let a reader
   reconstruct the original's code rather than its behaviour, cut it.
2. **The implementer** builds from that specification alone, having never
   seen the original. They don't read the original to "check something."
   Questions go back to the analyst, who answers from the spec or amends
   it.

### Doing this with an AI agent

The context window is the contaminated surface. Specifically:

- The analyst's session and the implementer's session are separate
  sessions, not separate turns. Context carries; a fresh prompt in the
  same session isn't a fresh room.
- The implementer's session must never have the original in context: not
  pasted, not fetched, not read from disk, not in a summary, not in a
  memory store that gets re-injected. Check what the harness is
  auto-loading.
- Transcripts are the evidence. Retain both.
- If the implementer session ever ingests the original, that session is
  burned. Discard the output and restart from the spec in a new one.
  There's no partial recovery, and this is the rule most likely to be
  rationalised away under time pressure.

### The record

A `docs/clean-room/` directory containing:

- `spec.md`, the analyst's behavioural specification
- `procedure.md`, recording who did what, when, in which sessions, and
  what each had access to
- The retained transcripts

Undocumented clean-room work provides no protection. The documentation is
the deliverable, as much as the code is. The whole value is being able to
demonstrate, later and to someone skeptical, that the implementer never saw
the original.

## Attribution for AI-assisted work

- Substantial AI authorship is disclosed in the commit trailer, not
  hidden. See [commit-and-history.md](commit-and-history.md).
- This is separate from the project-level disclosure required by
  [documentation-standard.md](documentation-standard.md): the trailer says
  who wrote a given change, the README says how the project as a whole is
  built.
- **Attribution is not a licence.** A trailer records who wrote it. It
  doesn't resolve where the pattern came from. If a model produces
  something that looks like it was copied from a specific known source,
  treat it as an unrecorded dependency and check it.
