# The pictures of the profile

Each one is an SVG that carries its own fonts and moves with CSS only, so GitHub can play it. With reduced motion they stand still.

```bash
pip install fonttools brotli
python art/hero.py    # the opening
python art/stack.py   # what I work with
python art/cards.py   # the projects and the buttons
```

The words are at the top of `stack.py` and near the end of `cards.py`. Files that end in `-small` are for phones.

The falling blocks come from [Commit blocks](https://oddpixels.vercel.app/components/commit-blocks). The fonts are DM Sans, Geist Mono and Instrument Serif, all under the SIL Open Font License.
