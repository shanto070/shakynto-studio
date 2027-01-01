#!/bin/bash
# titles.json এ আজকের নতুন ভিডিওর নাম যোগ করে পুশ করে। একসাথে দুটো কাজ লিখলে মিলিয়ে নেয়, কোনো নাম হারায় না।
git config user.name "Shakynto Studio"; git config user.email "actions@users.noreply.github.com"
cp titles.json /tmp/mine.json 2>/dev/null || exit 0
for i in 1 2 3 4 5 6; do
  git fetch -q origin main && git reset -q --hard origin/main
  python3 -c "
import json
m = json.load(open('/tmp/mine.json')); r = json.load(open('titles.json'))
add = [x for x in m if x not in r]
if add: json.dump(r + add, open('titles.json', 'w'), ensure_ascii=False, indent=1)
print('new titles:', len(add))"
  git diff --quiet titles.json && exit 0
  git add titles.json && git commit -qm "${1:-Remember today's videos}" && git push -q origin HEAD:main && exit 0
  sleep $((RANDOM % 10 + 3))
done
echo "Could not save titles.json"
