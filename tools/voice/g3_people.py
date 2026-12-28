# Sprich-Stimme, Г4 (28.12, «можно учить движок на открытых наборах записей настоящих людей»): записи многих людей для обучения манере речи. Только GitHub Actions; записи людей в хранилище не кладутся.
#   python3 tools/voice/g3_people.py probe            доступен ли источник, список файлов архива
# Источник DE: HUI-Audio-Corpus-German (Puchtler, Wirth, Peinl 2021, arXiv 2106.06309; CC0; LibriVox; 44,1 кГц; 113 чтецов в «others, clean»; тексты с пунктуацией). Из архива берутся только нужные файлы (HTTP Range).
import sys
URL = "https://opendata.iisys.de/opendata/Datasets/HUI-Audio-Corpus-German/dataset_clean/others_Clean.zip"
def probe():
    import requests, collections
    for u in (URL, "https://opendata.iisys.de/datasets.html", "https://opendata.iisys.de/dataset/hui-audio-corpus-german/", "https://opendata.iisys.de/robots.txt"):
        try: r = requests.get(u, stream=True, timeout=60, headers={"Range": "bytes=0-3000"}); print(u, r.status_code, dict((k, v) for k, v in r.headers.items() if k.lower() in ("content-length", "content-range", "accept-ranges", "content-type")), flush=True); print("" if u == URL else r.raw.read(1500)) ; r.close()
        except Exception as e: print(u, "ОШИБКА", str(e)[:200], flush=True)
    from remotezip import RemoteZip
    with RemoteZip(URL) as z:
        I = z.infolist(); print(len(I), "файлов", round(sum(i.file_size for i in I) / 1e9, 1), "ГБ"); print([i.filename for i in I[:12]])
        C = collections.Counter("/".join(i.filename.split("/")[:2]) for i in I); print(len(C), list(C.items())[:150])
        for i in [i for i in I if i.filename.endswith((".csv", ".txt", ".md", ".json"))][:3]: print("---", i.filename, i.file_size); print(z.read(i.filename)[:1200].decode("utf8", "replace"))
if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
