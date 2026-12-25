# Bo Zhang's Personal Website

This repository holds the source files for my personal website.

The website is built with the [Hugo Blox Academic CV template](https://github.com/HugoBlox/hugo-theme-academic-cv) on the [Hugo Blox Kit](https://github.com/HugoBlox/kit), styled in Michigan Tech gold and black, and published with GitHub Pages at <https://www.bozhang-hpc.com/>.

## Local preview

Requires Hugo extended 0.162.0, Go, Node.js 22 and pnpm.

```bash
pnpm install
pnpm dev
```

## Where things live

- Profile, education and experience: `data/authors/bozhang.yaml`
- Home page sections: `content/_index.md`, including the skills and the DeepBlizzard steward highlight in the hero (rendered by the site's copy of the hero block, `layouts/_partials/hbx/blocks/resume-biography-3/block.html`)
- Publications: `content/publications/<paper>/index.md`; `venue_abbr` and `badges` set the venue box and ranking tags in publication lists (`layouts/_partials/views/citation.html`)
- Projects: `content/projects/<project>/index.md`
- Michigan Tech colors and custom styles: `assets/css/custom.css` and `data/themes/`

## Publishing

Every push to `master` goes live: [deploy.yml](.github/workflows/deploy.yml) builds the site and publishes it, which can take up to ten minutes. If the build fails, the site online stays as it was.

The CV comes from Overleaf. Every night at about 3:30 am Eastern, and whenever the site is published, the same workflow downloads the Overleaf project. If the CV has changed, it builds the PDF and publishes it at <https://www.bozhang-hpc.com/cv/BoZhang_CV.pdf> (<https://www.bozhang-hpc.com/cv/> opens it too). Only the PDF is published, without the phone number; the LaTeX source stays on Overleaf. If the CV can't be updated, the site keeps the PDF that is online.

To publish right away, open **Actions > Publish website** and click **Run workflow**. The CV settings (which document, the PDF's name, the phone number) are at the top of [scripts/cv.sh](scripts/cv.sh).

### One-time setup

1. **Overleaf token.** Open the CV project on Overleaf, click **Integrations** on the left, then **Git**. The dialog shows the project's address, `https://git.overleaf.com/<project ID>`. Click **Generate token** and copy the token; Overleaf shows it only once.
2. **Secrets.** In this repository, open **Settings > Secrets and variables > Actions** and add two with **New repository secret**: `OVERLEAF_TOKEN` and `OVERLEAF_PROJECT_ID`. The token opens every project in the Overleaf account, so keep it nowhere else.
3. **Source.** Under **Settings > Pages**, set **Source** to **GitHub Actions**, and check that the custom domain is still `www.bozhang-hpc.com`. Do this before pushing this version of the site to `master`; until then, GitHub publishes the files on `master` as they are.

### If it stops working

GitHub emails you when a run fails, and the run's page says why:

- **Overleaf refused the token.** Tokens expire after a year. Create a new one in the [Overleaf account settings](https://www.overleaf.com/user/settings), then update the `OVERLEAF_TOKEN` secret.
- **The CV did not build.** The message gives the file and line. The workflow uses pdfLaTeX, so set the project's compiler on Overleaf to pdfLaTeX to see the same result there.
- **GitHub says the scheduled workflow is or will be disabled.** Open **Actions > Publish website** and click **Enable workflow**.
