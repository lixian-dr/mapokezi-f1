# Mapokezi F1 — Innovista Prime

Mfumo wa kupokea wanafunzi wapya wa Kidato cha Kwanza (Kinzudi Secondary School) kwa **namba ya mtihani** ya darasa la saba.

- Pakia orodha ya waliochaguliwa (TAMISEMI): Excel, CSV, PDF au kubandika jedwali.
- Mwanafunzi akiripoti: andika namba yake ya mtihani → fomu ya hatua 4 kama ya BEMIS-SIS.
- Pakua faili la Excel lenye safu za BEMIS (*Class Students* + *Relationship key*) na ripoti kamili.
- Data iko mtandaoni (Supabase, project ya Laboratory Ledgers: jedwali `f1_selection` na `f1_students`, zinalindwa kwa RLS — walimu walioidhinishwa wa shule tu).
- PWA: inasakinishwa kama app; APK kupitia pwabuilder.com.

## Faili
| Faili | Kazi |
|---|---|
| `index.html` | App nzima (HTML, CSS, JS) |
| `sw.js` | Service worker (app ifunguke haraka) |
| `manifest.webmanifest`, `icons/`, `icon.svg` | Utambulisho wa app |
| `vercel.json` | Mipangilio ya Vercel (static, hakuna build) |

Kila push kwenye `main` inaenda hewani: https://mapokezi-f1.vercel.app

Imetengenezwa na **Innovista Prime** · WhatsApp 0692 219 480

## Innovista Shule (kuingia mara moja kwa app zote)

App hii pia inafunguka kwenye **https://innovista-shule.vercel.app/mapokezi/**, ikitumia kuingia kule kule kwa Hub (ufunguo ule ule wa supabase-js). Hifadhi ya app (`sw.js`) inafuta hifadhi zake za zamani tu (`mapokezi-f1-*`), hivyo nakala za app nyingine kwenye Hub zinabaki. Ukitoka hapo, unatoka kwenye app zote za Hub. Kwenye anwani yake (mapokezi-kinzudi.vercel.app) na APK hakuna kilichobadilika.

Jaribio: `python3 tests/hub_test.py` (ukaguzi 9 kwenye browser halisi; linahitaji Playwright na supabase-js 2.45.4 — angalia juu ya faili).

## Lugha mbili, wanaohamia na ripoti za PDF (Dec 2026)

- **EN / SW**: kitufe juu (na kwenye skrini ya kuingia) kinabadilisha app nzima kati ya Kiswahili na Kiingereza, kama MaliTrack; chaguo linakumbukwa kwenye simu.
- **Wanaohamia** (transfers in): sehemu mpya kwa wanafunzi wanaohamia kutoka shule nyingine, kidato chochote: kidato anachojiunga, shule anayotoka, barua ya uhamisho, sababu, pamoja na fomu ileile ya BEMIS. Wanahifadhiwa kwenye `f1_students` (`data.transfer = true`) na wanaingia moja kwa moja kwenye orodha ya shule ya Innovista Shule kwenye kidato chao.
- **Ripoti PDF**: "Waliosajiliwa" → orodha ya wanafunzi wote waliopokelewa; "Wanaohamia" → orodha ya wanaohamia kwa kidato. Zote zina idadi ya wavulana na wasichana.
- Jaribio: `python3 tests/mapokezi_test.py` (ukaguzi 24).
