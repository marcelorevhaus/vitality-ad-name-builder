# Vitality Ad Name Builder

A single-page tool that builds Vitality Meta ad names in the browser. Shared fields (audience, funnel stage, landing-page hint, and fan page) apply to every ad. Each ad adds a concept and 1-word name, and the page shows the finished name as you type.

Names are five parts separated by hyphens, with no trailing hyphen. Every part starts with a capital letter and the rest is lowercase (URL hint and WordConcept in PascalCase), except the fan page code, which stays all caps and always goes last:

`WordConcept-UrlHint-Audience-Funnel-FanPage`

Examples:

- `CamelAnimal-FrankRelief-Pros-Una-VEEO`
- `IcebergDiag-Heli5Benefits-Buy-Prb-TSC`
- `KnotCur-Frank5Benefits-Pros-Prb-ARC`

- **WordConcept**: 1-word name followed immediately by what the picture is (`Emo` `Diag` `Cur` `Raw` `Animal` `View` `Review` `Vs` `Prod` `Offer`) in PascalCase with no hyphen between them, e.g. `CamelAnimal`, `KnotCur`, `GaspEmo`.
- **URL hint**: PascalCase with no spaces, max 15 characters. Known landing pages use the approved hint map (`HINT_MAP` near the top of the script, editable; e.g. `/pages/frankincense-balm-relief` → `FrankRelief`, `/pages/5-benefits-helichrysum-balm` → `Heli5Benefits`). Other pages take whole slug words (filler words and "vitality" skipped, frankincense → Frank, helichrysum → Heli), e.g. `/pages/lavender-sleep-roller` → `LavenderSleep`. Typed hints get each word capitalized, e.g. `frank relief` → `FrankRelief`.
- **Audience**: `Pros` (prospecting) or `Buy` (buyers).
- **Funnel** (Schwartz awareness stage): `Una` `Prb` `Sol` `Prd` `Mst`.
- **Fan page**: the Facebook page the ad runs from, always last and all caps: `VEEO` (Vitality Extracts Essential Oils), `FFW` (Families For Wellness), `TSC` (Thin Skin Community), `ARC` (Arthritis Relief Community), `TOC` (The Oil Club).

There is no Angle field, no underscores, no format or size in the ad name, and no trailing hyphen after the fan page. The form keeps the shared-field order (Audience, Funnel, URL / URL hint, Fan page, Ads) and outputs the new hyphenated string. Downloads provide a Names CSV and a Full CSV (`ad_name`, `audience`, `funnel`, `url_hint`, `lp_url`, `concept_type`, `concept_name`, `fan_page`).

Live: https://marcelorevhaus.github.io/vitality-ad-name-builder/
