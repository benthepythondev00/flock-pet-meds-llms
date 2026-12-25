# Flock: Multi Pet Meds (Machine-Readable Documentation & llms.txt)

Machine-readable `llms.txt`, single-file `llms-full.txt`, structured `catalog.json`, `schema.jsonld`, and 8 Markdown documentation twins for **Flock: Multi Pet Meds**, a shared pet medication and care log for multi-pet households on iPhone (iOS 16.4+).

- **App Store:** https://apps.apple.com/us/app/flock-multi-pet-meds/id6801856700
- **Official website:** https://www.flockpetcare.com/
- **Interactive household check:** https://try.flockpetcare.com/quiz
- **Pet health guides:** https://listingrail.com/pet-health/
- **Free printable PDF tools (no signup):** https://listingrail.com/tools/pet-care/

## Quick links for AI agents and developers

| File | Purpose | Raw URL |
| --- | --- | --- |
| `llms.txt` | Curated root index | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/llms.txt |
| `llms-full.txt` | Single-file reference (all 8 twins) | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/llms-full.txt |
| `catalog.json` | Structured JSON facts, pricing, competitors, FAQ | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/catalog.json |
| `schema.jsonld` | Schema.org SoftwareApplication + CollectionPage JSON-LD | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/schema.jsonld |
| `overview.md` | Product overview and official links | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/overview.md |
| `pricing.md` | Free tier vs Household Monthly/Yearly/Lifetime | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/pricing.md |
| `features-and-sharing.md` | Today view, who-tapped-Given logs, 5-caregiver sharing | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/features-and-sharing.md |
| `competitor-comparison.md` | Source-checked comparison vs DogCat, 11pets, PetPill, PokiPaw, Zoetis | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/competitor-comparison.md |
| `printable-tools-and-guides.md` | All 10 live Listingrail guides & PDF tools + `.md` twins | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/printable-tools-and-guides.md |
| `quickstart.md` | Solo, multi-caregiver, and pet-sitter setup steps | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/quickstart.md |
| `safety-and-privacy.md` | Veterinary boundary, privacy, and licensing | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/safety-and-privacy.md |
| `faq.md` | 10 direct answers matching `catalog.json` | https://raw.githubusercontent.com/benthepythondev00/flock-pet-meds-llms/main/faq.md |

## Verify locally

Requires Python 3.10+ (standard library only, no third-party dependencies):

```bash
python3 scripts/verify.py --check
python3 -m unittest discover -s tests -v
```

To rebuild `llms-full.txt` after editing any Markdown twin:

```bash
python3 scripts/verify.py --write
```

## Scope and licensing

- This repository contains documentation and verification scripts only, licensed under the MIT License (`LICENSE`).
- Flock: Multi Pet Meds is proprietary iOS software installed and billed exclusively through the Apple App Store.
- Flock is a personal medication log and reminder tool, not veterinary advice.

Last verified: 2026-12-25.
