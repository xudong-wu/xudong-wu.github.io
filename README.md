# xudo.ng

A bilingual Hugo blog. English lives under `/en/` and Chinese under `/zh/`.
Both languages use the same article slug. The header links directly to the
translation when one exists.

## Local setup

Use Hugo 0.172.4, Git, Python 3.10+, PyYAML and Pillow 11+ with WebP support.
On Linux x86-64, `./scripts/install-hugo` installs a verified Hugo binary under
`.tools/`. Elsewhere install Hugo on PATH.

Run `./blog preview` and visit <http://127.0.0.1:1313/>. This includes local
drafts. Edit the homepage in `content/_index.en.md` and `content/_index.zh.md`.

## Write and publish

1. Run `./blog new trip-to-japan`.
2. Edit `content/blog/trip-to-japan/index.en.md` or `index.zh.md`. Keep the
   generated date and draft fields. Add a title in each language you plan to publish.
3. Put JPEG, PNG or WebP files in the post's `originals/` directory. Use unique
   names like `tokyo.jpg`. Run `./blog optimize` and include
   `![Tokyo at night](images/tokyo.webp)` in Markdown. Translate the alt text
   in the other language. The optimizer rotates, scales to at most 1920 px,
   and writes WebP without the original metadata.
4. Run `./blog check` to validate internal links, images and feeds including
   drafts. External destinations are skipped.
5. Run `./blog publish trip-to-japan --dry-run` to verify the production
   build and see which files would be published. Add `--lang zh` or
   `--lang en` to select one language.
6. Run the same command without `--dry-run` to commit and push to main.
   The push includes any other local commits on main. Review them first.
   If a push fails after committing, retry with `git push origin main`.

`./blog drafts` lists drafts. `./blog stats` reports local production build
size and Git storage. Back up drafts and originals separately. Git ignores new
article folders by default. Publication explicitly adds selected Markdown and
referenced WebP files. Previously published files remain tracked and visible
in Git history even if you later mark them as drafts.

## Hosting

Choose GitHub Actions in repository Settings → Pages. The workflow reads the
Pages URL on every deployment. When changing the domain, rerun the workflow
so canonical URLs, feeds and redirects use the new host.

The vendored layouts and license in `themes/hugo-bearblog` come from
[Hugo Bear Blog](https://github.com/janraasch/hugo-bearblog/tree/9538d3418914b2a834e0a93c588a26590d6b9ffa).
Local template overrides live under `layouts/`.
