# Mi történik az élelmiszerárakkal az árrésstop kivezetése után?

Független, ellenszolgáltatás nélküli elemzés a GVH Árfigyelő nyilvános adataiból. A leírtak a saját véleményemet tükrözik, nem a munkáltatómét.

## Az esemény
Az Országgyűlés 2026. november 24-én megszavazta az árrésstop kivezetését (T/937., a kereskedelemről szóló 2005. évi CLXIV. törvény módosítása). A törvény a kihirdetését követő 8. napon lép hatályba, a pontos dátum a Magyar Közlönyből derül ki.

- élelmiszer: legfeljebb 10% árrés, 2025. március 17. óta, 30 kategória, később további 13 (a törvény mellékletében most 43 van)
- drogéria: legfeljebb 15%, 2025. május 19. óta, 30 kategória

A két lista nem ugyanazokra a boltokra vonatkozik. Az élelmiszeres a 47.11, a drogériás a 47.75 főtevékenységű, 1 milliárd forint feletti árbevételű kereskedőkre. Vagyis ugyanaz a sampon egy drogériában árrésstopos, egy hipermarketben nem.

## Kérdések
1. Mennyire és milyen gyorsan emelkednek az árrésstopos termékek árai?
2. Olcsóbbak lesznek-e a nem érintett termékek? Ha a láncok máshol hozták be a kieső árrést, akkor igen.
3. Melyik láncnál nagyobb a változás, és van-e különbség saját márka és márkás termék között?
4. Mennyit változtak az árak 2025. március 13. óta az érintett és a nem érintett kategóriákban?

A bejelentés (október 19.) körüli mozgást ezzel az adattal nem lehet vizsgálni, mert a napi gyűjtés csak november végén indult.

## Adatok
| Forrás | Mi van benne | Mire kell |
|---|---|---|
| Árfigyelő API | termék × lánc ár, az akciós ár külön | napi, ebből készül a panel |
| Árfigyelő napi Excel | láncon belüli min. és max. ár, boltok száma | napi, ellenőrzésre |
| Árfigyelő Excel, 2025.03.13. | ugyanaz pár nappal az árrésstop előttről, drogéria nélkül | egyszeri bázis |
| KSH fogyasztói árak | havi, termékcsoportonként | később, robusztusság |

A kategóriák besorolása a `data/reference/categories.csv`-ben van, a törvény 1. és 2. melléklete alapján. Ahol nem dönthető el egyértelműen (pl. darált hús, sütőmargarin), ott `unclear` szerepel, és a fő becslésből kimarad.

## Módszer
Különbségek különbsége, termék×lánc és nap fix hatásokkal, kategóriánként klaszterezett hibákkal:

`log(ár_ird) = α_ir + γ_d + Σ_k β_k · kezelt_ir · 1[d − T = k] + ε`

- **élelmiszer minta:** élelmiszerláncok, árrésstopos kategóriák a többihez képest
- **drogéria minta:** a drogériás lista termékei, drogériák az élelmiszerláncokhoz képest

Fő változó a normál ár, mellette a ténylegesen fizetett (akciós) ár is.

Korlátok:
- Rövid az előtte időszak, a párhuzamos trendet csak pár napon lehet ellenőrizni.
- A kivezetés az ünnepi akciókkal esik egybe.
- Ha volt keresztfinanszírozás, a kontrollcsoport is érintett (2. kérdés). Ezt külön eredményként kell kezelni.
- Ahol boltonként eltér az ár, a lánc legalacsonyabb normál árával számolok.

## Felépítés
```
scraper/snapshot.py    napi mentés
src/config.py          beállítások, a kivezetés dátuma
src/parse.py           nyers mentés -> napi táblák
src/build_panel.py     napi táblák -> panel
src/event_study.py     becslés, ábrák
data/raw/              nyers adat, napi mappákban
data/reference/        kategóriák, 2025-ös bázis
docs/log.md            kutatási napló
```

## Futtatás
Telepítés: `bash setup.sh`, Windowson `powershell -ExecutionPolicy Bypass -File setup.ps1`.

```bash
python scraper/snapshot.py
python src/parse.py
python src/build_panel.py
python src/event_study.py    # csak a kivezetés után
```
A napi mentést a GitHub Actions is elvégzi (`napi-mentes`).
