#!/bin/bash
# Sprich-Kern, шаг 6: скачать параллельные корпуса для памяти переводов (≈ 2,6 ГБ архивов, ≈ 10 мин) и распаковать.
# OPUS (https://opus.nlpl.eu): OpenSubtitles v2018, TED2020 v1, QED v2.0a — пары de-ru, de-uk, de-en, en-ru, en-uk, ru-uk (moses);
# Tatoeba (https://tatoeba.org, CC BY 2.0 FR): предложения deu / eng / rus / ukr и связи.
set -e
mkdir -p /tmp/opus/x /tmp/tato
cd /tmp/opus
for c in TED2020/v1 QED/v2.0a; do for p in de-ru de-uk en-ru en-uk ru-uk; do n=${c%%/*}_$p.zip; [ -s $n ] || curl -sL --retry 3 -o $n https://object.pouta.csc.fi/OPUS-${c%%/*}/${c#*/}/moses/$p.txt.zip; done; done
for p in de-uk en-uk ru-uk de-ru en-ru; do n=OpenSubtitles_$p.zip; [ -s $n ] || curl -sL --retry 3 -o $n https://object.pouta.csc.fi/OPUS-OpenSubtitles/v2018/moses/$p.txt.zip; done
cd /tmp/tato
for f in deu/deu_sentences eng/eng_sentences rus/rus_sentences ukr/ukr_sentences; do b=$(basename $f); [ -s $b.tsv.bz2 ] || curl -sL -o $b.tsv.bz2 https://downloads.tatoeba.org/exports/per_language/$f.tsv.bz2; done
[ -s links.tar.bz2 ] || curl -sL -o links.tar.bz2 https://downloads.tatoeba.org/exports/links.tar.bz2
cd /tmp/opus
[ -s OpenSubtitles_de-en.zip ] || curl -sL --retry 3 -o OpenSubtitles_de-en.zip https://object.pouta.csc.fi/OPUS-OpenSubtitles/v2018/moses/de-en.txt.zip
for f in *.zip; do n=${f%.zip}; [ -d x/$n ] || unzip -o -q $f -d x/$n; done
cd /tmp/tato
for f in *_sentences.tsv.bz2; do [ -f ${f%.bz2} ] || bunzip2 -k $f; done
[ -f links.csv ] || tar xjf links.tar.bz2
echo DONE
