---
audited: 2026-11-24
jala-web: 1acd44a45
jala-flutter-app: 100c8fc0
jala-web-next: 08f4ec38
---

# Glossary

Farm words a requester uses, what they mean, and where they live in JALA. Indonesian words come from JALA's own app text. Formulas are in [Domain](domain.md).

## Contents

- [Farm and pond](#farm-and-pond): Farm, Pond, Treatment pond, Block, Carrying capacity, Aerator
- [Cycle](#cycle): Cycle, Stocking, Fry, Batch, DOC, Preparation, Actual / prediction / target, Cycle Pro
- [Feeding](#feeding): Feed, Feeding tray, Fasting, Feeding program, FR, FCR
- [Growth](#growth): Sampling, ABW, Size, ADG, SR, Biomass, Mortality
- [Harvest](#harvest): Partial harvest, Total harvest, Productivity
- [Water quality](#water-quality): Water quality, DO, Salinity, Transparency, Alkalinity, TAN, Plankton, Vibrio
- [Health](#health): Treatment, Disease test
- [Business](#business): Book, HPP, Receivable, Payable, Overdue, Profit and loss, Stock

## Language

### Farm and pond

**Farm**:
A shrimp farm site with its ponds, team and books.
_Indonesian_: tambak
_In JALA_: [Farm](resources/farm.md)

**Pond**:
One culture pond on a farm.
_Indonesian_: kolam
_In JALA_: [Pond](resources/pond.md)

**Treatment pond**:
A reservoir pond that holds and treats water before it goes to the culture ponds.
_Indonesian_: tandon
_In JALA_: [Pond](resources/pond.md) `purpose: treatment`

**Block**:
A named group of ponds on one farm.
_Indonesian_: blok
_In JALA_: [Farm Block](resources/farm-block.md)

**Carrying capacity**:
The most shrimp weight a pond can hold per area.
_Indonesian_: daya dukung lahan, batas biomassa per luasan
_In JALA_: [Cycle](resources/cycle.md) `limit_weight_per_area`; [Domain](domain.md#carrying-capacity)

**Aerator**:
A paddle wheel that adds oxygen to pond water.
_Indonesian_: kincir

### Cycle

**Cycle**:
One crop in one pond, from stocking to the final harvest.
_Indonesian_: siklus
_In JALA_: [Cycle](resources/cycle.md)

**Stocking**:
Putting fry into a pond, which starts a cycle; the count stocked is `total_seed`.
_Indonesian_: tebar; stocking density = padat tebar (ekor/m²)
_In JALA_: [Cycle](resources/cycle.md) `started_at`, `total_seed`

**Fry**:
Young shrimp bought from a hatchery for stocking.
_Indonesian_: benur
_In JALA_: [Fry Purchase Order](resources/fry-purchase-order.md); [Cycle](resources/cycle.md) `hatchery_id`

**Batch**:
The ponds stocked around the same time on a farm, grouped by start date.
_In JALA_: [Batch](resources/batch.md)

**DOC**:
Days of culture: the cycle's age in days.
_Indonesian_: umur, DoC
_In JALA_: [Cycle](resources/cycle.md) `age`; [Domain](domain.md#doc)

**Preparation**:
Getting a pond ready before stocking (drying, liming, filling, growing plankton).
_Indonesian_: persiapan
_In JALA_: [Cycle](resources/cycle.md) `preparation_day`; [Domain](domain.md#preparation)

**Actual, prediction, target**:
JALA's three data layers per cycle day: what was recorded, what JALA projects, and the goal. Keep them apart.
_In JALA_: [Cycle Actual](resources/cycle-actual.md), [Cycle Prediction](resources/cycle-prediction.md), [Cycle Target](resources/cycle-target.md)

**Cycle Pro**:
JALA's paid plan for a cycle, needed for some features such as chemical predictions, finance reports and stock.
_Indonesian_: Siklus Pro

### Feeding

**Feed**:
Pellet feed given to the shrimp, recorded per feeding.
_Indonesian_: pakan
_In JALA_: [Feed](resources/feed.md)

**Feeding tray**:
A tray lowered into the pond to see how much feed is left after a feeding.
_Indonesian_: anco
_In JALA_: [Feeding Tray Control](resources/feeding-tray-control.md) `feed_remaining_percent`

**Fasting**:
A day the shrimp are deliberately not fed.
_Indonesian_: puasa
_In JALA_: [Fasting](resources/fasting.md)

**Feeding program**:
The planned feed per day, from a feeding-rate table.
_Indonesian_: program pakan
_In JALA_: [Cycle FR Table](resources/cycle-fr-table.md); [Domain](domain.md#feed-plan)

**FR**:
Feeding rate: daily feed as a share of biomass.
_In JALA_: [Domain](domain.md#feeding-rate)

**FCR**:
Feed conversion ratio: kg of feed per kg of shrimp produced.
_In JALA_: Cycle Actual `fcr`; [Domain](domain.md#fcr)

### Growth

**Sampling**:
Netting a few shrimp to weigh them and estimate their average weight.
_Indonesian_: sampling
_In JALA_: [Sampling](resources/sampling.md)

**ABW**:
Average body weight in grams; JALA's apps call it MBW.
_Indonesian_: MBW, berat rata-rata
_In JALA_: Sampling `average_weight`; Cycle Actual `weight`; [Domain](domain.md#abw)

**Size**:
Count: shrimp per kilogram. A smaller size means bigger shrimp.
_Indonesian_: size
_In JALA_: Harvest `size`; Cycle Actual `size`; [Domain](domain.md#size)
_Avoid_: length, grade

**ADG**:
Average daily growth in grams per day.
_In JALA_: [Domain](domain.md#adg)

**SR**:
Survival rate: the share of stocked shrimp still alive.
_Indonesian_: SR, estimasi SR
_In JALA_: Cycle Actual `survival_rate`; [Domain](domain.md#sr)

**Biomass**:
Total weight of the shrimp in a pond.
_Indonesian_: biomassa
_In JALA_: Cycle Actual / Prediction `total_weight`; [Domain](domain.md#biomass)

**Mortality**:
Dead shrimp found and counted.
_Indonesian_: kematian
_In JALA_: [Mortality](resources/mortality.md)

### Harvest

**Partial harvest**:
Taking part of the shrimp out to make room for growth; the cycle continues.
_Indonesian_: panen parsial
_In JALA_: [Harvest](resources/harvest.md) `status: Partial`

**Total harvest**:
The final harvest that ends a cycle; a failed harvest ends it too.
_Indonesian_: panen total; failed = panen gagal
_In JALA_: [Harvest](resources/harvest.md) `status: Full` / `Failed`

**Productivity**:
Harvested weight per area.
_In JALA_: [Domain](domain.md#productivity)

### Water quality

**Water quality**:
The pond water's measured physical, chemical and biological values.
_Indonesian_: kualitas air
_In JALA_: [Measurement](resources/measurement.md), [MultiMeasurement](resources/multi-measurement.md); [Domain](domain.md#limits)

**DO**:
Dissolved oxygen, mg/L.
_Indonesian_: oksigen terlarut
_In JALA_: parameter `do`

**Salinity**:
Salt content of the water, ppt.
_Indonesian_: salinitas
_In JALA_: parameter `salinity`

**Transparency**:
How deep you can see into the water, cm; mostly reflects plankton.
_Indonesian_: kecerahan
_In JALA_: parameter `transparency`

**Alkalinity**:
The water's buffering against pH change, ppm.
_Indonesian_: alkalinitas
_In JALA_: parameter `alkalinity`

**TAN**:
Total ammonia nitrogen; NH3 (ammonia) is its toxic part.
_Indonesian_: amonia
_In JALA_: parameters `total_ammonia`, `ammonia`, `ammonium`

**Plankton**:
Microscopic algae and animals in the water; their mix and density colour the pond.
_Indonesian_: plankton
_In JALA_: plankton parameters; [Domain](domain.md#default-limits)

**Vibrio**:
Bacteria counted from water samples; some species cause disease.
_Indonesian_: vibrio
_In JALA_: vibrio parameters

### Health

**Treatment**:
Something added to the pond (probiotic, lime, chemical) to manage water or health.
_Indonesian_: perlakuan
_In JALA_: [Treatment](resources/treatment.md)

**Disease test**:
A lab or field check for a named disease.
_In JALA_: [Cycle Disease](resources/cycle-disease.md); [Domain](domain.md#diseases)

### Business

**Book**:
A farm's finance record for one batch.
_Indonesian_: buku, buku keuangan, jurnal
_In JALA_: [Journal](resources/journal.md)

**HPP**:
Cost of goods per kg of shrimp.
_Indonesian_: HPP, harga pokok penjualan
_In JALA_: [Domain](domain.md#hpp)

**Receivable**:
Money owed to the farm.
_Indonesian_: piutang
_In JALA_: [Finance Report](resources/finance-report.md) `credit`

**Payable**:
Money the farm owes.
_Indonesian_: hutang
_In JALA_: [Finance Report](resources/finance-report.md) `debt`

**Overdue**:
Unpaid past its due date.
_Indonesian_: jatuh tempo
_In JALA_: Finance Report `due_debt`, `due_credit`

**Profit and loss**:
Income minus costs over a period.
_Indonesian_: laba rugi
_In JALA_: [Finance Movement](resources/finance-movement.md#statements)

**Stock**:
Feed, probiotics and chemicals on hand.
_Indonesian_: persediaan, stok
_In JALA_: [Stock](resources/stock.md)
