set -eu
export LD_LIBRARY_PATH=/run/current-system/sw/share/nix-ld/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
unset CALCITE_WASMTIME
for label in nightly vanilla fabric perf; do
    if test ! -f "$label/valid"; then
        ./py -u run.py "$label" > "$label.log" 2>&1
        touch "$label/valid"
    fi
done
if ./py -c 'from statistics import mean; from pathlib import Path; avg=lambda name: mean(map(float,Path(name,"samples").read_text().split())); exit(0 if avg("nightly")>min(map(avg,["vanilla","fabric","perf"])) else 1)'; then
    ./py -u run.py profile > profile.log 2>&1
    touch profile/valid
fi
echo COMPLETE
