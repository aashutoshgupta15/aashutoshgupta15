# The pictures of the profile

Each one is an SVG that carries its own fonts and moves with CSS only, so GitHub can play it. With reduced motion they stand still.

```bash
pip install fonttools brotli
python art/hero.py            # the opening
python art/skills.py          # what I can do
python art/stack.py           # the tech stack
python art/cards.py           # the current work and the buttons
python art/contributions.py   # the wall of contributions
```

The words are at the top of `skills.py` and `stack.py`, and near the end of `cards.py`. Files that end in `-small` are for phones. The workflow "Contributions" reads the real numbers from GitHub and draws the wall again every day.

The falling blocks come from [Commit blocks](https://oddpixels.vercel.app/components/commit-blocks). The fonts are DM Sans, Geist Mono and Instrument Serif, all under the SIL Open Font License.
