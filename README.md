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

- Profile, education, experience and awards: `data/authors/bozhang.yaml`
- Home page sections: `content/_index.md`, including the skills and the DeepBlizzard steward highlight in the hero (rendered by the site's copy of the hero block, `layouts/_partials/hbx/blocks/resume-biography-3/block.html`)
- Publications: `content/publications/<paper>/index.md`; `venue_abbr` and `badges` set the venue box and ranking tags in publication lists (`layouts/_partials/views/citation.html`)
- Projects: `content/projects/<project>/index.md`
- Students: `content/students.md`. To show a photo instead of the initials, put it in `assets/media/students/` and add `photo: <file name>` to the student's entry.
- Visitor globe next to Contact: `layouts/_partials/hbx/blocks/visitors/block.html` and `assets/js/visitors-globe.js`; see [Visitor globe](#visitor-globe)
- Michigan Tech colors and custom styles: `assets/css/custom.css` and `data/themes/`

## Publishing

Every push to `master` goes live: [deploy.yml](.github/workflows/deploy.yml) builds the site and publishes it, which can take up to ten minutes. If the build fails, the site online stays as it was.

The CV comes from Overleaf. Every night at about 3:30 am Eastern, and whenever the site is published, the same workflow downloads the Overleaf project. If the CV has changed, it builds the PDF and publishes it at <https://www.bozhang-hpc.com/cv/BoZhang_CV.pdf> (<https://www.bozhang-hpc.com/cv/> opens it too). Only the PDF is published, without the phone number; the LaTeX source stays on Overleaf. If the CV can't be updated, the site keeps the PDF that is online.

To publish right away, open **Actions > Publish website** and click **Run workflow**. The CV settings are at the top of [scripts/cv.sh](scripts/cv.sh): the main document (now `cv_8.tex`), the PDF's name, and whether to show the phone number.

The numbers on the visitor globe are updated by the same nightly run; see [Visitor globe](#visitor-globe).

### One-time setup

1. **Overleaf token.** Open the CV project on Overleaf, click **Integrations** on the left, then **Git**. The dialog shows the project's address, `https://git.overleaf.com/<project ID>`. Click **Generate token** and copy the token; Overleaf shows it only once.
2. **Secrets.** In this repository, open **Settings > Secrets and variables > Actions** and add two with **New repository secret**: `OVERLEAF_TOKEN` and `OVERLEAF_PROJECT_ID`. The token opens every project in the Overleaf account, so keep it nowhere else.
3. **Source.** Under **Settings > Pages**, set **Source** to **GitHub Actions**, and check that the custom domain is still `www.bozhang-hpc.com`. Do this before pushing this version of the site to `master`; until then, GitHub publishes the files on `master` as they are.

### If it stops working

GitHub emails you when a run fails, and the run's page says why:

- **Overleaf refused the token.** Tokens expire after a year. Create a new one in the [Overleaf account settings](https://www.overleaf.com/user/settings), then update the `OVERLEAF_TOKEN` secret.
- **The CV did not build.** The message gives the file and line. The workflow uses pdfLaTeX, so set the project's compiler on Overleaf to pdfLaTeX to see the same result there.
- **The finished CV shows a phone number.** The number is written in a way that [scripts/cv_phone.py](scripts/cv_phone.py) doesn't recognize, so nothing was published. Write it as in +1 (906) 555-0100.
- **GitHub says the scheduled workflow is or will be disabled.** Open **Actions > Publish website** and click **Enable workflow**.
- **GoatCounter refused the API key.** Create a new one as described below, then update the `GOATCOUNTER_TOKEN` secret. Until then, the globe keeps the numbers that are online.

## Visitor globe

The last section of the home page shows where visits come from. [GoatCounter](https://www.goatcounter.com/) counts them, without cookies and without storing IP addresses. Every night, [scripts/visitors.py](scripts/visitors.py) gets the new numbers for the globe. A visitor who opens three pages counts as three page visits.

- **It appears by itself at 10 page visits**; until then, Contact fills the whole row. The limit is at the top of the script.
- **The local preview always shows sample numbers**, marked as such. Only the published site counts visits.
- **To leave out your own visits**, open <https://www.bozhang-hpc.com/#toggle-goatcounter> once in each browser you use. Opening it again counts them again.

### Setup

1. **Account.** [Sign up at GoatCounter](https://www.goatcounter.com/signup), then open the link in the email it sends. The **Account name** is public, because every page of the site names it.
2. **API key.** Signed in there, click your email name at the top right, then **API**. Under **Add new API Token**, tick only **Read statistics** and click **Add new**.
3. **Secrets.** Add two, on the same page as the Overleaf ones: `GOATCOUNTER_CODE` (the account name) and `GOATCOUNTER_TOKEN` (the key).
4. **Start counting.** Open **Actions > Publish website** and click **Run workflow**.

### Sources

- **Earth** (`assets/media/visitors-earth.webp`): NASA's [Blue Marble: Next Generation](https://commons.wikimedia.org/wiki/File:Blue_Marble_Next_Generation_%2B_topography_%2B_bathymetry.jpg), shaded with the heights of NOAA's [ETOPO1](https://www.ncei.noaa.gov/products/etopo-global-relief-model). Both may be used freely.
- **Borders** (`assets/js/visitors-borders.json`): the land borders in the [UN's simplified geodata](https://geoportal.un.org/), so that the globe agrees with the UN's maps. Dashed lines are the ones that the UN marks as not final. For non-commercial use only.
- **Positions of the dots** (`scripts/visitors-places.json`): [Natural Earth](https://www.naturalearthdata.com/), public domain.
