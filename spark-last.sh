set -eu
until grep -qx COMPLETE suite.log; do
    tmux has-session -t '=tick1072dec21' || exit 1
    sleep 10
done
test -f profile/valid
test ! -e spark
./py -u spark.py spark
touch spark/valid
