# Bo Zhang's Personal Website

The source of <https://www.bozhang-hpc.com/>. It is built with the [Hugo Blox Academic CV template](https://github.com/HugoBlox/hugo-theme-academic-cv), styled in Michigan Tech gold and black, and published with GitHub Pages.

**Contents:** [Updating the website](#updating-the-website) · [Where things live](#where-things-live) · [Publishing](#publishing) · [CV](#cv) · [Visitor globe](#visitor-globe) · [Conferences](#conferences) · [If something stops working](#if-something-stops-working) · [License](#license)

## Updating the website

1. Start the preview and open <http://localhost:1313/>. Edits show up by themselves. If a new file doesn't, press Ctrl+C and start the preview again.

   ```bash
   pnpm dev
   ```

2. Edit the files listed under [Where things live](#where-things-live).

3. Put the change online. **Every push to `master` is public** within about ten minutes.

   ```bash
   git add -A
   git commit -m "Describe the change"
   git push
   ```

To take back a change that is already online, run `git revert <commit>` and push again.

The preview differs from the published site in three ways: search finds nothing, the visitor globe shows sample numbers, and the conferences have the dates in `static/conferences/list.json` instead of last night's.

On a new computer, install Hugo extended 0.162.0, Go, Node.js 22 or newer, and pnpm 10, then run `pnpm install` once.

## Where things live

| What | Where |
| --- | --- |
| Name, links, bio, interests, education, experience, awards | `data/authors/bozhang.yaml` |
| Photo | `assets/media/authors/bozhang.jpg` |
| Home page: its sections, the skills, the DeepBlizzard badge, the address | `content/_index.md` |
| Papers | `content/publications/<paper>/` |
| Projects | `content/projects/<project>/` |
| Courses | `content/teaching/<year>-<term>-<number>/` |
| Students | `content/students.md` |
| Service | `content/service.md` |
| Conferences | `conferences/`, see [Conferences](#conferences) |
| CV | on Overleaf, see [CV](#cv) |
| Menu | `config/_default/menus.yaml` |
| Logos | `assets/media/icons/custom/` |
| Colors and styles | `data/themes/mtu.yaml` and `assets/css/custom.css` |
| Parts of pages that differ from the template | `layouts/` |
| Other settings, such as the footer | `config/_default/` |

### Adding something

- **A paper:** copy the folder of a similar one, then change `index.md` and `cite.bib` (for the Cite button). `venue_abbr` is the text in the gold box, and `badges` are the tags under it, such as `CCF-C`. With `featured: true`, the paper also appears under Featured Publications on the home page, where three fit in a row; `featured.png` is its picture.
- **A project:** copy a folder in the same way. A link with `icon: custom/trophy` becomes a gold award badge.
- **A course:** copy a folder and change `index.md`. The text above `<!--more-->` also appears on the Teaching page. `date` is the first day of class, and the newest course comes first. The editable drawings behind the pictures are in `assets/media/teaching/`.
- **A student:** add an entry to `content/students.md`. To show a photo instead of the initials, put it in a new folder `assets/media/students/` and add `photo: <file name>` to the entry.

Everything in a paper's, project's or course's folder is published with the page. To keep syllabi and assignments off the website, Git ignores PDF and Office files in the course folders.

## Publishing

[deploy.yml](.github/workflows/deploy.yml) builds the site and puts it online

- after every push to `master`,
- every night at about 3:30 am Eastern (4:30 am in summer), if the CV or the number of visits has changed,
- when the list of [conferences](#conferences) has changed, and
- when you click **Run workflow** under **Actions > Publish website**.

If the build fails, the site online stays as it was.

The [sitemap](https://www.bozhang-hpc.com/sitemap.xml) tells Google when each page last changed. These dates come from Git, so there is nothing to keep up to date by hand.

These settings are needed once, in this repository on GitHub:

- **Settings > Pages:** the **Source** is **GitHub Actions**, and the custom domain is `www.bozhang-hpc.com`.
- **Settings > Secrets and variables > Actions:** the secrets below, each added with **New repository secret**.

| Secret | What it is |
| --- | --- |
| `OVERLEAF_TOKEN`, `OVERLEAF_PROJECT_ID` | access to the [CV](#cv) on Overleaf |
| `GOATCOUNTER_CODE`, `GOATCOUNTER_TOKEN` | access to the numbers for the [visitor globe](#visitor-globe); the site works without them |

The versions are fixed, so nothing changes by itself: the template's in `go.mod` and Hugo's in `hugoblox.yaml`. Some files in `layouts/` replace files of the template, so compare the two when upgrading it.

## CV

The CV is edited only on Overleaf. Every night, and whenever the site is published, the workflow downloads the Overleaf project. If the CV has changed, it builds the PDF and publishes it at <https://www.bozhang-hpc.com/cv/BoZhang_CV.pdf> (<https://www.bozhang-hpc.com/cv/> opens it too). To get a change online right away, use **Run workflow**.

- **Only the PDF is published**, without the phone number. The LaTeX source stays on Overleaf.
- **If the CV can't be updated**, the site keeps the PDF that is online.
- **The website's own text doesn't follow the CV.** After changing the positions, awards, students, service or papers on the CV, change them here too.
- **The settings are at the top of [scripts/cv.sh](scripts/cv.sh):** the main document (now `cv_8.tex`), the PDF's name, and whether to show the phone number.

### Setup

1. Open the CV project on Overleaf, click **Integrations** on the left, then **Git**. The dialog shows the project's address, `https://git.overleaf.com/<project ID>`. Save the ID as the secret `OVERLEAF_PROJECT_ID`.
2. Click **Generate token** and save the token as the secret `OVERLEAF_TOKEN`. Overleaf shows it only once. It opens every project in the Overleaf account, so keep it nowhere else.

## Visitor globe

The last section of the home page shows where visits come from. [GoatCounter](https://www.goatcounter.com/) counts them, without cookies and without storing IP addresses. Every night, [scripts/visitors.py](scripts/visitors.py) gets the new numbers. A visitor who opens three pages counts as three page visits.

- **It appears by itself at 10 page visits.** Until then, Contact fills the whole row. The limit is at the top of the script.
- **To leave out your own visits**, open <https://www.bozhang-hpc.com/#toggle-goatcounter> once in each browser you use. Opening it again counts them again.

### Setup

1. [Sign up at GoatCounter](https://www.goatcounter.com/signup), then open the link in the email it sends. Save the **Account name** as the secret `GOATCOUNTER_CODE`. The name is public, because every page of the site contains it.
2. Signed in there, click your email name at the top right, then **API**. Under **Add new API Token**, tick only **Read statistics** and click **Add new**. Save the key as the secret `GOATCOUNTER_TOKEN`.
3. Click **Run workflow** to start counting.

### Sources

- **Earth** (`assets/media/visitors-earth.webp`): NASA's [Blue Marble: Next Generation](https://commons.wikimedia.org/wiki/File:Blue_Marble_Next_Generation_%2B_topography_%2B_bathymetry.jpg), shaded with the heights of NOAA's [ETOPO1](https://www.ncei.noaa.gov/products/etopo-global-relief-model). Both may be used freely.
- **Borders** (`assets/js/visitors-borders.json`): the land borders in the [UN's simplified geodata](https://geoportal.un.org/), so that the globe agrees with the UN's maps. Dashed lines are the ones that the UN marks as not final. For non-commercial use only.
- **Positions of the dots** (`scripts/visitors-places.json`): [Natural Earth](https://www.naturalearthdata.com/), public domain.

## Conferences

The [Conferences page](https://www.bozhang-hpc.com/conferences/) lists the paper deadlines, dates and places of the main HPC conferences. Every night at about 3 am Eastern (4 am in summer), [conferences/update.py](conferences/update.py) looks for changes:

- **Most conferences** are in [ccf-deadlines](https://github.com/ccfddl/ccf-deadlines), an open data set (MIT license) that volunteers update almost every day. It also knows the new address of a conference that moves to another one each year.
- **ISC, HiPC, eScience and PASC** aren't in it. Their addresses stay the same, so the dates come from their own websites.
- **Extensions** can take months to reach the data set. So from 30 days before a deadline until 14 days after it, the script also looks at the conference's website. It accepts a later date only if the old one is struck out or stands right before it, or if the text says that the deadline was extended.
- **What can't be read** stays as it was.

To change the list:

- **Add a conference:** if it has a file [in the data set](https://github.com/ccfddl/ccf-deadlines/tree/main/conference), add a line to `DATA_SET` at the top of the script. If not, add its website to `WEBSITES`, or enter it by hand.
- **Drop a conference:** delete its line there.
- **Enter something by hand, or correct it:** add it to [conferences/by-hand.yaml](conferences/by-hand.yaml), where the first lines explain how.
- **Update the copy in this repository**, which the preview shows:

  ```bash
  conferences/update.py static/conferences/list.json
  ```

### Kept apart from the website

Nothing that goes wrong with the list can affect the other pages, or stop the website from being built and published:

- **The update has its own workflow**, [conferences.yml](.github/workflows/conferences.yml). It saves the list on a branch of its own, `conferences-list`, and then has the website published.
- **The website is built without the list.** Hugo only makes an empty page, and [deploy.yml](.github/workflows/deploy.yml) copies the list next to it. If that fails, the website is published with the list in `static/conferences/`.
- **The browser draws the table**, with `static/conferences/table.js`. It leaves out an entry with a mistake in it and shows the others. If there is no list, the page says so.

## If something stops working

GitHub sends an email when a run fails, and the run's page under **Actions** says why:

- **Overleaf refused the token.** Tokens expire after a year. Create a new one in the [Overleaf account settings](https://www.overleaf.com/user/settings), then update the secret `OVERLEAF_TOKEN`.
- **The CV did not build.** The message gives the file and line. The workflow uses pdfLaTeX, so set the project's compiler on Overleaf to pdfLaTeX to see the same result there.
- **The finished CV shows a phone number.** The number is written in a way that [scripts/cv_phone.py](scripts/cv_phone.py) doesn't recognize, so nothing was published. Write it as in +1 (906) 555-0100.
- **GoatCounter refused the API key.** Create a new one as described above, then update the secret `GOATCOUNTER_TOKEN`. Until then, the globe keeps the numbers that are online.
- **"Update conferences" failed.** The rest of the website isn't affected, and the list keeps the dates that it has.
  - **A conference can't be read:** its file in ccf-deadlines was moved or has a mistake in it. If it isn't fixed there after a few days, look for the file's new name and change it in `DATA_SET` at the top of [conferences/update.py](conferences/update.py).
  - **There is a mistake in `conferences/by-hand.yaml`:** the message says where.
  - **The last list can't be read:** this should pass by itself. If it doesn't, delete the branch `conferences-list` and click **Run workflow** under **Actions > Update conferences**. The list then starts again from the copy in this repository.
- **GitHub says that a scheduled workflow is or will be disabled.** Open it under **Actions** and click **Enable workflow**.

The branch `old-site` holds the website that this one replaced in December 2026.

## License

The website's content is licensed under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/), and the template's code under the [MIT License](LICENSE.md). Logos belong to their organizations, papers to their publishers and authors, and the [globe's sources](#sources) have their own terms.
