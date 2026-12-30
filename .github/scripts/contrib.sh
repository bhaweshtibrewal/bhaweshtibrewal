#!/usr/bin/env bash
# Daily: fetch the live contribution calendar and rebuild the numbers in the profile images and README.
set -euo pipefail
W="$(mktemp -d)"; mkdir -p "$W/variants/c"
cp .github/profile/build_c.py "$W/variants/c/"
python3 .github/scripts/crew_depts.py "$W/departments.txt"
ln -s "$PWD" "$W/repo"
gh api graphql -f query='{user(login:"bhaweshtibrewal"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' > "$W/contrib.json"
python3 -c 'import json,sys;t=json.load(open(sys.argv[1]))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"];assert t>0;print("contributions",t)' "$W/contrib.json"
python3 "$W/variants/c/build_c.py" | tail -1
cp "$W"/variants/c/assets/*.svg assets/ && cp "$W/variants/c/README.md" README.md
