#!/usr/bin/env bash
# Get the CV from Overleaf and make the PDF that the website publishes at /cv/.
# .github/workflows/deploy.yml runs these commands; README.md explains the setup.
#
#   scripts/cv.sh fetch <project>           download the Overleaf project into a new folder
#   scripts/cv.sh build <project> <output>  build the PDF, or take the one online if it is up to date
#   scripts/cv.sh keep <output>             take the one online, because the CV could not be updated
#
# <output> gets the files to publish; it isn't created when there is nothing to publish.
# The logs are public, so nothing about the project's contents is printed.
set -euo pipefail

# Settings (a value set from outside wins, for trying things out)
: "${MAIN_TEX:=cv_8.tex}"       # the Overleaf document to publish
: "${PDF_NAME:=BoZhang_CV.pdf}" # its name online, also used in static/cv/index.html and the CV links
: "${HIDE_PHONE:=true}"         # leaves the phone number out of the PDF ("false" shows it)
: "${SITE_URL:=https://www.bozhang-hpc.com/cv}"
: "${OVERLEAF_GIT:=https://git.overleaf.com}"
# A frozen release, so that package updates can't break the CV. Empty: use this computer's own TeX.
: "${TEXLIVE_IMAGE=texlive/texlive:TL2025-historic}"
export TZ=America/Detroit

fail() {
  echo "::error::$1"
  exit 1
}

checksum() {
  shasum -a 256 "$1" | cut -d ' ' -f 1
}

# Copy the CV that is online into a folder. For up to ten minutes after something new is published,
# the site's cache can still serve an older file, so check that the two files belong together.
take_online() {
  local output=$1 file
  mkdir -p "$output"
  for file in version.txt "$PDF_NAME"; do
    curl -fsSL --retry 2 --max-time 60 -o "$output/$file" "$SITE_URL/$file" 2>/dev/null || break
  done
  if [ -f "$output/$PDF_NAME" ] &&
    grep -qx "pdf: $(checksum "$output/$PDF_NAME")" "$output/version.txt"; then
    return 0
  fi
  rm -rf "$output"
  return 1
}

# Needs OVERLEAF_TOKEN and OVERLEAF_PROJECT_ID
fetch() {
  local folder=$1 project helper message reason attempt
  export OVERLEAF_TOKEN=${OVERLEAF_TOKEN:-}
  OVERLEAF_TOKEN=${OVERLEAF_TOKEN//[[:space:]]/}
  project=${OVERLEAF_PROJECT_ID:-}
  project=${project//[[:space:]]/}
  if [ -z "$OVERLEAF_TOKEN" ] || [ -z "$project" ]; then
    fail "Add the OVERLEAF_TOKEN and OVERLEAF_PROJECT_ID secrets first (see README.md)."
  fi
  project=${project%/}
  project=${project##*/} # accept the project's full address too
  export GIT_TERMINAL_PROMPT=0 # fail instead of waiting for a password

  # Give Git the token through a helper, so it never appears in an address, a file or a log
  helper='!f() { printf "username=git\npassword=%s\n" "$OVERLEAF_TOKEN"; }; f'

  for attempt in 1 2 3; do
    if message=$(git -c credential.helper= -c credential.helper="$helper" \
      clone --quiet "$OVERLEAF_GIT/$project" "$folder" 2>&1); then
      rm -rf "$folder/.git"
      echo "Downloaded the CV project."
      return
    fi
    case $message in
      *"Authentication failed"*)
        reason="Overleaf refused the token. Tokens expire after a year: create a new one and update the OVERLEAF_TOKEN secret (see README.md)."
        break ;;
      *"error: 403"*)
        reason="Overleaf doesn't allow Git access to this project. Check that the project still shows Git under Integrations."
        break ;;
      *"not found"*)
        reason="Overleaf has no project with this ID. Check the OVERLEAF_PROJECT_ID secret."
        break ;;
      *)
        reason="Overleaf could not be reached. The next nightly run will try again."
        echo "Attempt $attempt failed."
        sleep "${RETRY_SECONDS:-30}" ;;
    esac
  done
  echo "Git said: ${message//$project/PROJECT}"
  fail "$reason"
}

# FORCE=true always builds a new PDF. ONLY_IF_CHANGED=true publishes nothing if the CV is unchanged.
build() {
  project=$1
  output=$2
  [ -f "$project/$MAIN_TEX" ] ||
    fail "The Overleaf project has no $MAIN_TEX. If the CV was renamed, change MAIN_TEX in scripts/cv.sh."

  # 1. Is there anything new? Compare a fingerprint of the files behind this CV with the one online.
  #    Other complete documents in the project are skipped, so editing them doesn't republish it.
  fingerprint=$(
    cd "$project"
    {
      echo "$MAIN_TEX $PDF_NAME $HIDE_PHONE $TEXLIVE_IMAGE"
      find . -type f | LC_ALL=C sort | while IFS= read -r file; do
        if [[ $file == *.tex && $file != "./$MAIN_TEX" ]] && grep -q '^[^%]*\\documentclass' "$file"; then
          continue
        fi
        shasum -a 256 "$file"
      done
    } | shasum -a 256 | cut -c 1-16
  )
  online=$(curl -fsSL --retry 2 --max-time 30 "$SITE_URL/version.txt" 2>/dev/null || true)
  if [[ ${FORCE:-false} != true && $online == *"version: $fingerprint"* ]]; then
    if [ "${ONLY_IF_CHANGED:-false}" = true ]; then
      echo "No change: the CV online is up to date, so there is nothing to publish."
      return
    fi
    if take_online "$output"; then
      echo "No change: the website keeps the CV that is online."
      return
    fi
  fi

  # 2. Build a copy of the project, with pdfLaTeX and Biber
  work=$(mktemp -d)
  trap 'rm -rf "$work" 2>/dev/null || true' EXIT # a leftover must not turn a finished CV into a failure
  cp -R "$project/." "$work"

  if [ "$HIDE_PHONE" = true ]; then
    "$(dirname "$0")/cv_phone.py" remove "$work"
  fi

  # -bibtex: stop if the .bib file is missing, instead of leaving out the publications
  latex=(latexmk -pdf -bibtex -interaction=nonstopmode -halt-on-error -file-line-error "$MAIN_TEX")
  if [ -n "$TEXLIVE_IMAGE" ]; then
    docker pull --quiet "$TEXLIVE_IMAGE" >/dev/null ||
      fail "TeX Live could not be downloaded. The next nightly run will try again."
    latex=(docker run --rm --network none -e TZ -v "$work:/cv" -w /cv "$TEXLIVE_IMAGE" "${latex[@]}")
  fi
  if ! (cd "$work" && "${latex[@]}") >"$work/build.out" 2>&1; then
    # Show where it failed but not the text around it
    grep -E '^(! |[^ ]+:[0-9]+: )' "$work/build.out" | grep -v '==>' ||
      sed -n -E -e 's/^ERROR - BibTeX .*, line ([0-9]+), syntax error.*/The .bib file has an error in or just above line \1./p' \
        -e 's/^ERROR - (Cannot find .*)/\1/p' "$work/build.out" | grep . ||
      tail -n 2 "$work/build.out"
    fail "$MAIN_TEX did not build, so the CV online was left as it is."
  fi
  if [ "$HIDE_PHONE" = true ]; then
    "$(dirname "$0")/cv_phone.py" check "$work/${MAIN_TEX%.tex}.pdf"
  fi

  # 3. The files to publish: the PDF, the fingerprint for step 1 and the checksum for take_online
  mkdir -p "$output"
  cp "$work/${MAIN_TEX%.tex}.pdf" "$output/$PDF_NAME"
  printf 'built: %s\nversion: %s\npdf: %s\n' "$(date '+%F %H:%M %Z')" "$fingerprint" \
    "$(checksum "$output/$PDF_NAME")" >"$output/version.txt"
  echo "Built $PDF_NAME."
}

keep() {
  take_online "$1" ||
    fail "There is no complete copy of the CV online to keep either, so the website was not published. Fix the problem above, then run this workflow again."
  echo "::warning::The CV could not be updated, so the website keeps the one that is online."
}

case ${1:-} in
  fetch | build | keep) "$@" ;;
  *) fail "Usage: scripts/cv.sh fetch|build|keep (see the top of the script)" ;;
esac
