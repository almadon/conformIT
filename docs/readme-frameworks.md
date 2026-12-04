# README frameworks

Three shapes for a README. They share one
[section order](documentation-standard.md), so a reader who has seen one knows
where to look in the next. Logos, colours and imagery are yours.

| Framework | For (see [project-types.md](project-types.md)) | Opens with | Template |
|---|---|---|---|
| **A. Showcase** | apps and tools someone can see, command-line ones included | a banner and a recording or screenshot | [README.md](../templates/docs/README.md) |
| **B. Field Guide** | services and infrastructure | a diagram, and what it manages and leaves alone | [README-field-guide.md](../templates/docs/README-field-guide.md) |
| **C. Reference Card** | libraries, plugins, integrations | install in a few lines and tested versions | [README-reference-card.md](../templates/docs/README-reference-card.md) |

These are defaults. A project may prefer another framework to the one its type
suggests.

## Two boxes under the title

Status (with the warranty line) and LLM use each get their **own admonition**,
so neither hides in the other:

```markdown
> [!IMPORTANT]
> **Status: in testing.** No warranty or guarantee; use at your own risk.

> [!NOTE]
> **LLM use.** Built with substantial AI assistance; reviewed by a person.
```

A deprecated repository uses `> [!CAUTION]`. GitHub draws these as coloured
boxes. Elsewhere (a package index, HACS, other hosts) they may show as a plain
quote beginning `[!IMPORTANT]`, which still reads (VERIFY on the hosts you
publish to).

## Making it yours

GitHub controls a README's fonts and text colour, so a brand lives in the
images and badges:

- [`banner.svg`](../templates/docs/images/banner.svg) for Showcase: one fill
  colour, a mark and the name. Keep white text at 4.5:1 or better on the fill.
- [`logo.svg`](../templates/docs/images/logo.svg) for Reference Card.
- [`overview.svg`](../templates/docs/images/overview.svg) for the Field Guide
  diagram; see [visual-style.md](visual-style.md).
- Screenshots and recordings of your own project, with alt text.

Copy the files into `docs/images/` beside the template.
