#!/bin/bash
# Runs on the web server from cron. Brings the live site up to the last release that passed every check on GitHub (branch "live").
# Only files that changed between the two releases are touched, so form entries, uploads and passwords stay. Edits made in the Management Centre live in its database and are put back on top of every release.
# Undo the last release:  bash ~/lcc-release/tools/deploy-pull.sh undo     Log: ~/lcc-backups/releases/log.txt
set -euo pipefail
SITE="$HOME/lcc.germaineinstitute.ac.ke"; REPO="$HOME/lcc-release"; KEEP="$HOME/lcc-backups/releases"
mkdir -p "$KEEP"; exec 9>"$KEEP/.lock"; flock -n 9 || exit 0
say(){ echo "$(date '+%F %T') $*" | tee -a "$KEEP/log.txt"; }
# Whatever happens below, the pages are then brought in line with the Management Centre (announcements on time, church edits kept, a backup a day).
tick(){ for p in /opt/cpanel/ea-php{84,83,82,81,80,74}/root/usr/bin/php /usr/local/bin/php /usr/bin/php; do
  if [ -x "$p" ] && "$p" -r 'exit(PHP_VERSION_ID>=70400&&extension_loaded("pdo_sqlite")?0:1);' >/dev/null 2>&1; then "$p" "$SITE/tools/mc-tick.php" >> "$KEEP/management-centre.txt" 2>&1 || true; return 0; fi; done; }
[ -f "$SITE/tools/mc-tick.php" ] && trap tick EXIT
cd "$REPO"
if [ "${1:-}" = undo ]; then
  B=$(ls -t "$KEEP"/before-*.tar.gz | head -1); tar xzf "$B" -C "$SITE"
  [ -f "${B%.tar.gz}.new" ] && while IFS= read -r f; do rm -f -- "$SITE/$f"; done < "${B%.tar.gz}.new"
  touch "$KEEP/PAUSED"; say "UNDONE with $(basename "$B"). Releases are paused; delete $KEEP/PAUSED to start again."; exit 0
fi
[ -e "$KEEP/PAUSED" ] && exit 0
git fetch -q origin live || { say "FAILED: GitHub could not be reached"; exit 1; }
OLD=$(cat "$KEEP/current"); NEW=$(git rev-parse FETCH_HEAD); [ "$OLD" = "$NEW" ] && exit 0
git merge-base --is-ancestor "$OLD" "$NEW" || { say "FAILED: $NEW does not follow $OLD"; exit 1; }
git checkout -q --detach "$NEW"; python3 tools/check_site.py . > "$KEEP/check.txt" 2>&1 || { say "STOPPED: $NEW did not pass its checks"; exit 1; }
mine(){ case "$1" in .github/*|.gitattributes|docs/*|README.md|.gitignore|.nojekyll|.htaccess|private/config.php|private/submissions/*|assets/uploads/*) return 1;; esac; return 0; }
S=$(date +%Y%m%d-%H%M%S); : > "$KEEP/$S.save"; : > "$KEEP/before-$S.new"; PUT=(); DEL=()
git -c core.quotepath=off diff --no-renames --name-status "$OLD" "$NEW" > "$KEEP/$S.list"   # a file, because this host has no /dev/fd
while IFS=$'\t' read -r st f; do
  mine "$f" || continue
  [ -f "$SITE/$f" ] && echo "$f" >> "$KEEP/$S.save" || echo "$f" >> "$KEEP/before-$S.new"
  if [ "$st" = D ]; then DEL+=("$f"); else PUT+=("$f"); fi
done < "$KEEP/$S.list"; rm "$KEEP/$S.list"
tar czf "$KEEP/before-$S.tar.gz" -C "$SITE" -T "$KEEP/$S.save"; rm "$KEEP/$S.save"
copy(){ mkdir -p "$SITE/$(dirname "$1")"; case "$1" in private/*.php|tools/*.py|tools/*.php) m=600;; *) m=644;; esac; install -m $m "$1" "$SITE/$1.part" && mv -f "$SITE/$1.part" "$SITE/$1"; }
for f in "${PUT[@]:-}"; do [ -n "$f" ] && [[ "$f" != *.html ]] && copy "$f"; done   # pictures and styles first, pages last
for f in "${PUT[@]:-}"; do [ -n "$f" ] && [[ "$f" == *.html ]] && copy "$f"; done
for f in "${DEL[@]:-}"; do [ -n "$f" ] && rm -f -- "$SITE/$f"; done
echo "$NEW" > "$KEEP/current"; say "RELEASED $NEW: ${#PUT[@]} files, ${#DEL[@]} removed"
ls -t "$KEEP"/before-*.tar.gz | tail -n +9 | while read -r x; do rm -f "$x" "${x%.tar.gz}.new"; done
