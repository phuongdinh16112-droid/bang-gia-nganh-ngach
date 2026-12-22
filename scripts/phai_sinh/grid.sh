for v in "$@"; do name="${v%%=*}"; js="${v#*=}"; line="$name:"
for y in 2021 2022 2023 2024 2025 2026; do OUT=g.json node bt.js $y-01-01 $y-12-31 "$js" >/dev/null; line="$line $(python3 -c "
import json;r=json.load(open('g.json'));D=r['daily'];pk=5e8;dd=0
for x in D: pk=max(pk,x['eq']);dd=min(dd,x['eq']/pk-1)
print(f\"{(D[-1]['eq']/5e8-1)*100:+.0f}/{dd*100:.0f}\")")"; done; echo "$line"; done
