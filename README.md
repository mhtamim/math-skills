# math-skills

A collection of Claude *skills* for generating math images (graphs, geometry diagrams, and LaTeX formulas) **locally**, without calling external APIs.
Ideal for creating exam questions, worksheets, teaching modules, slides, and DOCX/PDF/HTML documents.

| Skill | Function | Script |
|---|---|---|
| [`geogebra-img`](geogebra-img/SKILL.md) | Function graphs & geometry diagrams from GeoGebra commands (subset) | `geogebra-img/scripts/ggbimg.py` |
| [`latex-img`](latex-img/SKILL.md) | LaTeX formulas or mixed text and formulas rendered to PNG/JPG/WebP/GIF | `latex-img/scripts/latex_img.py` |

<p>
  <img src="examples/grafik-kuadrat.png" width="300" alt="Graph of y = x² − 2x − 3 with vertex and roots">
  <img src="examples/diagram-sudut.png" width="360" alt="Diagram of three angles on a straight line with labeled arcs">
  <img src="examples/rumus-kuadrat.png" width="220" alt="Quadratic formula x = (−b ± √(b² − 4ac)) / 2a">
</p>

## Installing in Claude

1. Download the files in the [`dist/`](dist) folder: `geogebra-img.skill` and `latex-img.skill`.
2. In Claude, go to **Settings → Capabilities → Skills**, then upload the `.skill` files (if permitted by your organization).
3. Invoke them in a conversation, for example: `/geogebra-img plot y = x^2 - 4` or `/latex-img area of a circle formula`.

For Claude Code, copy the skill folders to `~/.claude/skills/`:

```bash
git clone [https://github.com/rohmita/math-skills.git](https://github.com/rohmita/math-skills.git)
cp -r math-skills/geogebra-img math-skills/latex-img ~/.claude/skills/
