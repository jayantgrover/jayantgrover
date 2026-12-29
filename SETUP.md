# Setup & Customization Guide

This project generates a polished, **dark/light mode aware** GitHub Profile README (`README.md`), bespoke SVG graphics (`assets/`), and a local interactive browser preview (`preview.html`) from a single config file: [`profile.config.json`](./profile.config.json).

No external Python packages are required — it uses only the Python 3 standard library.

## 1. Personalize Your Profile

Open [`profile.config.json`](./profile.config.json) and replace the clearly marked placeholders:

- `username`: Replace `YOUR_GITHUB_USERNAME` with your real GitHub username (used for stats, streaks, top languages, activity graph, and trophies).
- `socials`: Update your LinkedIn handle, email address, GitHub URL, and portfolio link (or remove any channel you don't want shown).
- `projects`: Replace the 4 template slots with your real repositories, concise descriptions, stack tags, and GitHub links.
  - Set `"status"` to something like `"Open Source"`, `"Active"`, or `"Desktop App"` (or remove it).
- `display_name`, `tagline`, `about_summary`, `focus_pillars`, `engineering_spec`: Tweak any copy so it reflects your exact voice.

## 2. Regenerate Everything

Run:

```bash
python scripts/generate.py
```

This updates:
- `assets/*-dark.svg` and `assets/*-light.svg`
- `README.md`
- `preview.html`

Open `preview.html` in any browser to inspect your profile and toggle between **Dark Mode** and **Light Mode**.

## 3. Publish to Your GitHub Profile

1. Create a **public** GitHub repository whose name **exactly matches your GitHub username** (e.g., `octocat/octocat`).
2. Push this project to the `main` branch:

```bash
git init
git add .
git commit -m "feat: add custom GitHub profile README"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/YOUR_GITHUB_USERNAME.git
git push -u origin main
```

3. Whenever you push edits to `profile.config.json`, [`.github/workflows/update-profile.yml`](./.github/workflows/update-profile.yml) automatically regenerates your SVGs and `README.md`.

## Optional: Contribution Snake Animation

[`.github/workflows/snake.yml`](./.github/workflows/snake.yml) generates an animated contribution grid snake into the `output` branch daily. Once it runs once on GitHub, you can embed it in your README:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/YOUR_GITHUB_USERNAME/output/github-contribution-grid-snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/YOUR_GITHUB_USERNAME/output/github-contribution-grid-snake.svg">
  <img alt="Contribution snake" src="https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/YOUR_GITHUB_USERNAME/output/github-contribution-grid-snake-dark.svg">
</picture>
```
