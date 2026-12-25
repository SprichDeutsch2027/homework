#!/bin/sh
# Новая партия примеров B2–C1: собрать всё, но прежние примеры 0–B1 и запас exs/ не переставлять — только добавить новые предложения.
# Запуск: sh tools/ex_portion.sh de_5i en_5e   (имена новых файлов из tools/ex)
set -e
git checkout HEAD -- words/data/sprint words/data/exs words/data/groza   # начать с выложенного, чтобы правки примеров доходили
for s in path_build ex_build decent core_build bridge_build; do python3 tools/$s.py | tail -1 | cut -c1-160; done
python3 tools/ex_portion.py "$@"
