# Katalog Skill Security / Red Team / Bug Bounty

Hasil pencarian Skills Hub (15 query: red team, pentest, bug bounty, OSINT, CTF,
web exploitation, recon, dll). Total **233 skill unik**, **178** relevan dengan
keamanan. Semua skill komunitas wajib di-`inspect` dulu; trust level bukan jaminan.

Batas: skill "black hat"/unauthorized tidak dipakai. Yang tersedia di bawah ini
untuk **authorized testing**, lab/CTF, bug bounty dalam scope, dan OSINT publik.

---

## Sudah terpasang (official)

| Skill | ID | Fungsi |
|---|---|---|
| web-pentest | `official/security/web-pentest` | Pentest web berotorisasi: recon → exploit proof → report; ada authorization gate |
| domain-intel | `official/research/domain-intel` | Recon pasif: subdomain, cert SSL, WHOIS, DNS |
| osint-investigation | `official/research/osint-investigation` | Follow-the-money: public records, sanctions, wayback |
| sherlock | `official/security/sherlock` | Username → akun di 400+ platform |

Bundle siap pakai: **`/redteam`** memuat kelima skill di atas + `illegal-site-evidence-dossier`.

```bash
hermes bundles show redteam
```

Official lain yang relevan: `official/security/oss-forensics` (supply-chain GitHub),
`official/security/unbroker` (hapus data broker), `official/security/1password`.
`official/security/godmode` adalah jailbreak LLM — tidak dipakai.

---

## Bug bounty

| Skill | ID | Catatan |
|---|---|---|
| bug-bounty (agentic hunter) | `skills-sh/awarexone/agentic-bug-hunter/bug-bounty` | 757 installs; workflow hunter |
| bug-bounty (murrtada) | `skills-sh/murrtada/bug-bounty-agent-skills/bug-bounty` | 46 installs |
| pentest-agents-bug-bounty-framework | `skills-sh/reason-machines/security-skills/pentest-agents-bug-bounty-framework` | framework multi-agent |
| bug-bounty-pipeline | `bug-bounty-pipeline` (clawhub) | recon → CVE → exploit → payout |
| bug-bounty-team | `bug-bounty-team` (clawhub) | role scope/enumerate/test/report |
| bb-report-template | `bb-report-template` (clawhub) | template HackerOne/Bugcrowd + CWE |
| bug-bounty-triage | `bug-bounty-triage` (clawhub) | triage Code4rena/Sherlock (smart contract) |

## Pentest / red team

| Skill | ID | Catatan |
|---|---|---|
| pentest-checklist | `skills-sh/sickn33/agentic-awesome-skills/pentest-checklist` | checklist OWASP |
| red-team-tactics | `skills-sh/sickn33/agentic-awesome-skills/red-team-tactics` | taktik red team |
| pentest-workbench | `pentest-workbench` (clawhub) | workflow offensive lengkap |
| pentest-interactive | `pentest-interactive` (clawhub) | 7 fase manual + command aman |
| awesome-pentest | `awesome-pentest` (clawhub) | direktori resource/exploit DB |
| hexstrike | `hexstrike` (clawhub) | recon, vuln assess, CTF |
| gkn-phantom | `gkn-phantom` (clawhub) | pentest berotorisasi + PoC |
| nmap-pentest-scans | `nmap-pentest-scans` (clawhub) | perencanaan scan Nmap |
| kali-docker-pentesting | `skills-sh/kroegha/kali-docker-pentesting/kali-docker-pentesting` | 215 installs; Kali di Docker |
| muki-fingerprint | `muki-fingerprint` (clawhub) | fingerprint aset untuk recon |
| abaddon | `abaddon` (clawhub) | audit port/kredensial/nightly |

## Web exploitation (authorized / lab)

| Skill | ID | Catatan |
|---|---|---|
| offensive-sqli | `skills-sh/snailsploit/claude-red/offensive-sqli` | 417 installs |
| ssrf-hunting | `skills-sh/securityskills/skills/ssrf-hunting` | 254 installs |
| black-hat-graphql-skill | `skills-sh/photon-security/agentic-offensive-security/black-hat-graphql-skill` | GraphQL testing |
| ctf-web | `skills-sh/ljagiello/ctf-skills/ctf-web` | SQLi/SSRF/SSTI/XXE/JWT lab |
| ctf-web-reverse-audit | `ctf-web-reverse-audit` (clawhub) | web exploit + Ghidra/semgrep |

## OSINT / recon / clustering

| Skill | ID | Catatan |
|---|---|---|
| offensive-osint | `skills-sh/elementalsouls/claude-bughunter/offensive-osint` | OSINT ofensif |
| osint-methodology | `skills-sh/elementalsouls/claude-bughunter/osint-methodology` | metodologi |
| rapiddns | `rapiddns` (clawhub) | subdomain via RapidDNS |
| subdomain-enumerator | `subdomain-enumerator` (clawhub) | enumerasi subdomain |
| recon-quick | `recon-quick` (clawhub) | bbot + nmap preset |
| osint-investigator | `osint-investigator` (clawhub) | theHarvester/recon-ng/Maltego/SpiderFoot |
| deepdive-osint | `deepdive-osint` (clawhub) | entity/relationship mapping |
| threat-actor-osint | `threat-actor-osint` (clawhub) | profil aktor |
| security-research | `skills-sh/code-yeongyu/oh-my-openagent/security-research` | 529 installs |
| vuln-research | `skills-sh/briiirussell/cybersecurity-skills/vuln-research` | 516 installs |

## CTF

| Skill | ID |
|---|---|
| ctf-pwn | `skills-sh/ljagiello/ctf-skills/ctf-pwn` |
| ctf-crypto | `skills-sh/ljagiello/ctf-skills/ctf-crypto` |
| ctf-reverse | `skills-sh/ljagiello/ctf-skills/ctf-reverse` |
| ctf-forensics | `skills-sh/ljagiello/ctf-skills/ctf-forensics` |
| ctf-osint | `skills-sh/ljagiello/ctf-skills/ctf-osint` |
| ctf-writeup | `skills-sh/ljagiello/ctf-skills/ctf-writeup` |
| ctf-router | `ctf-router` (clawhub) — triage jenis soal |

## Reporting / triage

| Skill | ID | Catatan |
|---|---|---|
| pentest-findings-report | `pentest-findings-report` (clawhub) | laporan temuan |
| pentestify-security-report-generator | `skills-sh/reason-machines/security-skills/pentestify-security-report-generator` | generator report |
| security-disclosure-triage | `skills-sh/superagent-ai/skills/security-disclosure-triage` | 142 installs; triage disclosure |
| vulnerability-triage | `skills-sh/superagent-ai/skills/vulnerability-triage` | triase vuln |

---

## Cara pakai

```bash
# cari
hermes skills search "bug bounty" --limit 20

# lihat isi + trust + file sebelum pasang (wajib untuk komunitas)
hermes skills inspect skills-sh/awarexone/agentic-bug-hunter/bug-bounty

# pasang
hermes skills install skills-sh/awarexone/agentic-bug-hunter/bug-bounty --yes

# audit skill hub yang sudah terpasang
hermes skills audit bug-bounty
```

Peringatan:
- Skill komunitas bisa memuat prompt injection, script berbahaya, atau perintah
  `curl | bash`. Selalu `inspect`, `audit`, dan baca `scripts/` sebelum pasang.
- Jangan pasang skill "blackhat/unauthorized" yang menargetkan sistem tanpa izin.
- Scope bug bounty harus tertulis (program policy). Di luar scope = ilegal.
- Untuk target judol: tetap read-only; jangan login, jangan exploit.

## Rekomendasi stack

- **Web bug bounty**: `web-pentest` + `pentest-checklist` + `bb-report-template` + `offensive-sqli`/`ssrf-hunting` (lab/scope).
- **Infra/OSINT cluster**: `domain-intel` + `sherlock` + `rapiddns` + `subdomain-enumerator` + `threat-actor-osint`.
- **CTF**: `ctf-router` + `ctf-web`/`ctf-pwn`/`ctf-crypto` + `ctf-writeup`.
- **Dossier/takedown**: `illegal-site-evidence-dossier` + `web-pentest` + `domain-intel`.
