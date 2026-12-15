# So Brave website redesign concept

Draft concept for client review. Not the official So Brave website (https://sobrave.org.au).

- `index.html`: the built single-file site (hash routes: #home, #support, #stories, #story/<slug>, #about, #involved, #donate)
- `template.html`: source template
- `build/build.py`: injects content scraped from sobrave.org.au into the template

Search engines are blocked (`robots.txt` and a `noindex` meta tag).
