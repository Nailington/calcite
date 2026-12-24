until test -f rest.done; do sleep 2; done
cd nix
export LD_LIBRARY_PATH=/run/current-system/sw/share/nix-ld/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
unset CALCITE_WASMTIME
readlink -f "$(command -v calcite)" > binary.txt
echo "nix start $(uptime)" >> ../host.log
./py -u run.py profile > profile.log 2>&1 && touch profile/valid
echo "nix exit $?" >> ../rest.status
echo "nix end $(uptime)" >> ../host.log
touch ../nix.done
