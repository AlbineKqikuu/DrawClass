# Detyra 4: Defuzzification në Sistemet Inteligjente

## Përmbledhje

Ky modul implementon procesin e defuzzification për sistemin e detektimit të dorës, duke shndërruar rezultatet fuzzy në vlera crisp për vendimmarrje.

---

## 1. Variabli i Daljes (Output Variable)

### Karakteristikat:

- **Emri**: `Intensiteti_Veprimit`
- **Min**: 0
- **Max**: 100
- **Njësia matëse**: `Njesi_Intensiteti`
- **Përshkrimi**: Intensiteti i veprimit të vizatimit/fshirjes bazuar në pozicionin e dorës

Variabli përfaqëson nivelin e intensitetit të veprimit që sistemi duhet të kryejë bazuar në input-et fuzzy (distanca e gishtave, numri i gishtave, lartësia e dorës).

---

## 2. Fuzzy Sets për Output Variable

Sistemi përdor **4 terma linguistikë** për të përshkruar intensitetin:

### 2.1. Shumë_I_Ulet
- **Forma**: Trapezoid
- **Kufijtë**: [0, 0, 15, 25]
- **Zona ku μ = 1**: [0, 15]
- **Zonat ku μ = 0**: [25, 100]

### 2.2. I_Ulet
- **Forma**: Trekëndësh
- **Kufijtë**: [15, 30, 45]
- **Pika ku μ = 1**: 30
- **Zonat ku μ = 0**: [0, 15] dhe [45, 100]

### 2.3. Mesatar
- **Forma**: Trekëndësh
- **Kufijtë**: [40, 50, 60]
- **Pika ku μ = 1**: 50
- **Zonat ku μ = 0**: [0, 40] dhe [60, 100]

### 2.4. I_Larte
- **Forma**: Trekëndësh
- **Kufijtë**: [55, 70, 85]
- **Pika ku μ = 1**: 70
- **Zonat ku μ = 0**: [0, 55] dhe [85, 100]

### 2.5. Shumë_I_Larte
- **Forma**: Trapezoid
- **Kufijtë**: [75, 85, 100, 100]
- **Zona ku μ = 1**: [85, 100]
- **Zonat ku μ = 0**: [0, 75]

---

## 3. Metoda e Defuzzification

### 3.1. Centroid (Metoda e Zgjedhur)

**Formula**:
```
x* = (∫ x * μ(x) dx) / (∫ μ(x) dx)
```

**Arsyetimi**:
- Centroid është metoda më e përdorur në sistemet fuzzy
- Jep rezultat të qëndrueshëm dhe të balancuar
- Merr parasysh të gjithë formën e fuzzy set-it
- Është e përshtatshme për aplikacione praktike

**Implementimi**:
```python
numerator = Σ(x * μ(x))
denominator = Σ(μ(x))
crisp_value = numerator / denominator
```

### 3.2. Bisector

**Formula**: Gjen pikën ku zona nën kurbë ndahet në dy pjesë të barabarta.

**Arsyetimi**: Jep rezultat që ndan zonën fuzzy në dy pjesë të barabarta sipërfaqeje.

### 3.3. MOM (Mean Of Maximum)

**Formula**: Mesatarja e pikave ku μ(x) është maksimale.

**Arsyetimi**: Përdoret kur duam të fokusohemi në vlerat me besim maksimal.

### 3.4. SOM (Smallest Of Maximum)

**Formula**: Pika më e vogël ku μ(x) është maksimale.

**Arsyetimi**: Përdoret kur preferojmë vlerën më konservatore.

### 3.5. LOM (Largest Of Maximum)

**Formula**: Pika më e madhe ku μ(x) është maksimale.

**Arsyetimi**: Përdoret kur preferojmë vlerën më optimiste.

---

## 4. Procesi i Llogaritjes - Shembull i Detajuar

### 4.1. Rezultatet Fuzzy nga Rregullat

Supozojmë që kemi 3 rregulla që aktivizohen:

```
Rregull 1: I_Ulet me membership value = 0.6
Rregull 2: Mesatar me membership value = 0.8
Rregull 3: I_Larte me membership value = 0.4
```

### 4.2. Aggregimi i Rezultateve

Për çdo pikë x, marrim maksimumin e minimumave:

```
μ_aggregated(x) = MAX(
    MIN(μ_I_Ulet(x), 0.6),
    MIN(μ_Mesatar(x), 0.8),
    MIN(μ_I_Larte(x), 0.4)
)
```

### 4.3. Llogaritjet Matematikore

| x   | μ_I_Ulet | μ_Mesatar | μ_I_Larte | μ_aggregated |
|-----|----------|-----------|-----------|--------------|
| 20  | 0.333    | 0.000     | 0.000     | 0.333        |
| 30  | 0.600    | 0.000     | 0.000     | 0.600        |
| 40  | 0.400    | 0.000     | 0.000     | 0.400        |
| 50  | 0.000    | 0.800     | 0.000     | 0.800        |
| 60  | 0.000    | 0.000     | 0.000     | 0.000        |
| 70  | 0.000    | 0.000     | 0.400     | 0.400        |
| 80  | 0.000    | 0.000     | 0.267     | 0.267        |

### 4.4. Llogaritja e Centroid

```
x* = (Σ x * μ(x)) / (Σ μ(x))

Për shembullin tonë:
x* ≈ 48.5 Njesi_Intensiteti
```

---

## 5. Paraqitja Grafike

Grafiku i defuzzification përfshin:

- **Aksi horizontal**: Intensiteti_Veprimit (0-100 Njesi_Intensiteti)
- **Aksi vertikal**: Membership Value (μ) (0-1)
- **Zona e hijezuar**: Aggregated fuzzy output
- **Vija e kuqe me pika**: Rezultati crisp (vlera e defuzzified)
- **Informacion tekstual**: Rezultatet fuzzy dhe metoda e përdorur

### Komanda për të krijuar grafikun:

```python
from defuzzification import Defuzzification

defuzz = Defuzzification()

# Rezultatet fuzzy nga rregullat
fuzzy_results = [
    {'set_name': 'I_Ulet', 'membership_value': 0.6},
    {'set_name': 'Mesatar', 'membership_value': 0.8},
    {'set_name': 'I_Larte', 'membership_value': 0.4}
]

# Paraqitja grafike
crisp_value = defuzz.plot_defuzzification(fuzzy_results, method='centroid')
print(f"Rezultati crisp: {crisp_value:.2f}")
```

---

## 6. Përdorimi i Modulit

### 6.1. Instalimi i Dependencave

```bash
pip install numpy matplotlib scipy
```

### 6.2. Shembull i Plotë

```python
from defuzzification import Defuzzification

# Krijimi i objektit
defuzz = Defuzzification()

# Paraqitja e fuzzy sets
defuzz.plot_fuzzy_sets()

# Shembull i detajuar me llogaritje
fuzzy_results, crisp_results = defuzz.detailed_calculation_example()

# Paraqitja grafike për metodat e ndryshme
methods = ['centroid', 'bisector', 'mom', 'som', 'lom']
for method in methods:
    crisp = defuzz.plot_defuzzification(fuzzy_results, method=method)
    print(f"{method.upper()}: {crisp:.4f}")
```

---

## 7. Integrimi me Sistemin e Detektimit të Dorës

Moduli mund të integrohet me `hand.py` për të përdorur defuzzification në vendimmarrje:

```python
# Në hand.py
from defuzzification import Defuzzification

defuzz = Defuzzification()

# Pas llogaritjes së input-ave fuzzy
fuzzy_results = [
    {'set_name': 'I_Ulet', 'membership_value': mu_low},
    {'set_name': 'Mesatar', 'membership_value': mu_med},
    # ...
]

# Llogaritja e vlerës crisp
intensiteti = defuzz.centroid(fuzzy_results)

# Përdorimi i intensitetit për të kontrolluar madhësinë e vijës
line_thickness = int(intensiteti / 10)  # Konvertim në pixel
```

---

## 8. Konkluzion

Moduli i defuzzification ofron:

✅ Variabël të daljes të definuar qartë
✅ 4 fuzzy sets me forma dhe kufij të specifikuar
✅ 5 metoda defuzzification (Centroid, Bisector, MOM, SOM, LOM)
✅ Shembull të detajuar me llogaritje matematikore
✅ Paraqitje grafike profesionale

Sistemi është i gatshëm për integrim dhe përdorim në aplikacione praktike.

