export LD_LIBRARY_PATH=/run/current-system/sw/share/nix-ld/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
unset CALCITE_WASMTIME
uptime > host.log
./py -u run.py profile > profile.log 2>&1 && touch profile/valid
echo "exit $?" > done
uptime >> host.log
