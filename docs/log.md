# Kutatási napló

| Dátum | Esemény | Forrás |
|---|---|---|
| 2026-10-19 | A miniszterelnök bejelenti az árrésstop kivezetését | infostart.hu |
| 2026-10-28 | Benyújtják a T/937. törvényjavaslatot (2005. évi CLXIV. tv. módosítása) | economx.hu |
| 2026-11-24 | Az Országgyűlés elfogadja: 135 igen / 49 nem / 6 tartózkodás, a kihirdetést követő 8. napon lép hatályba | mfor.hu |
| 2026-11-24 | A Közlöny 177–179. számában még nincs kihirdetve | magyarkozlony.hu |
| 2026-11-30 | Kihirdetés a Magyar Közlönyben | 444.hu (via Portfolio) |
| 2026-12-08 | Az árrésstop megszűnik (T), beírva a `src/config.py`-ba | bankmonitor.hu |

## Jegyzetek

**2026-11-25.** A linkeket követő gyűjtés nem működött, a főoldalról nem lehet így eljutni a kategóriákhoz. Helyette az oldal API-ját kérdezem le kategóriánként, 48-as lapokban. A hivatalos napi Excelt is mentem, de az csak min/max árat ad és nem látszik melyik az akciós. Ma délben még a 24-i Excel volt kint.

Van egy 2025.03.13-i Excel is, pár nappal az árrésstop előttről, jó lesz bázisnak. Drogéria nincs benne.

Kategóriák: a listák átkerültek a 42/2025. és 93/2025. rendeletből a 2005. évi CLXIV. törvény 1. és 2. mellékletébe (njt.jog.gov.hu, 2026.11.14-től hatályos szöveg). A tejtermékeknél és a margarinnál a laktózmentes változat is beletartozik.

Nyitott:
- [ ] `unclear` kategóriák átnézése (NKFH gyakori kérdések)
- [ ] a Müller, dm, Rossmann főtevékenysége tényleg 47.75-e (cégjegyzék)
- [ ] a bővítés kategóriáinak kezdő dátuma, most 2025.12.01. van beírva (352/2025. Korm. rend. 4. §)
- [ ] a 25-i API-mentésben 2591 termék×lánc sor nincs meg, ami a 24-i Excelben igen (főleg Auchan), a közös sorok 96%-ánál a normál ár egyezik az Excel minimumával. Kiderítendő, hogy a nap vagy a forrás miatt, ha lesz azonos napi pár
