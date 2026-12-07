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
