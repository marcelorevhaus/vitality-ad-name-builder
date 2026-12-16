# Vitality Ad Name Builder

A single-page tool that builds Vitality Meta ad names in the browser. Shared fields (audience, funnel stage, landing-page hint, and angle) apply to every ad. Each ad adds a concept, and the page shows the finished name as you type.

Names are five parts separated by single spaces. Every part starts with a capital letter and the rest is lowercase:

`Audience Funnel UrlHint Angle Concept-Name`

Examples:

- `Pros Una FrankRelief History Animal-Camel`
- `Buy Prb Heli5Benefits Bruising Diag-Iceberg`
- `Pros Prb Frank5Benefits Joints Cur-Knot`

- Audience: `Pros` (prospecting) or `Buy` (buyers).
- Funnel (Schwartz awareness stage): `Una` `Prb` `Sol` `Prd` `Mst`.
- URL hint: PascalCase with no spaces, max 15 characters. Known landing pages use the approved hint map (`HINT_MAP` near the top of the script, editable; e.g. `/pages/frankincense-balm-relief` → `FrankRelief`, `/pages/5-benefits-helichrysum-balm` → `Heli5Benefits`). Other pages take whole slug words (filler words and "vitality" skipped, frankincense → Frank, helichrysum → Heli), e.g. `/pages/lavender-sleep-roller` → `LavenderSleep`. Typed hints get each word capitalized, e.g. `frank relief` → `FrankRelief`.
- Angle: one capitalized word, e.g. `Bruising`.
- Concept-Name: what the picture is (`Emo` `Diag` `Cur` `Raw` `Animal` `View` `Review` `Vs` `Prod` `Offer`) plus a 1-word name, joined by a hyphen.

There are no underscores, and no format or size in the name. Uploaded files in the ZIP go in a folder named for the ad, in the same style. Images are named by concept, variant and size, e.g. `Pros Una FrankRelief History Animal-Camel/Animal-Camel-A 45.jpg` (no size if the image isn't 4:5 or 1:1). Videos (mp4, mov, webm, any shape) get concept and variant only, e.g. `Gift-Three-A.mp4`. The size is only part of the file name; the page never warns about it. Uploading a file named in the old style (`ANIMAL-CAMEL-B_45.jpg`, `Pros_UNA_frankrelief_HISTORY_ANIMAL-CAMEL`) or the new style still fills in the concept and name, and a full ad name also fills any empty shared fields.

Live: https://marcelorevhaus.github.io/vitality-ad-name-builder/
