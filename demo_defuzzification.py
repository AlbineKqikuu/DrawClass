"""
Skedar demo për të testuar funksionalitetin e defuzzification
"""

from defuzzification import Defuzzification

def main():
    print("=" * 80)
    print("DEMO: DEFUZZIFICATION NË SISTEMET INTELIGJENTE")
    print("=" * 80)
    
    # Krijimi i objektit
    defuzz = Defuzzification()
    
    # 1. Paraqitja e informacionit për variablin e daljes
    print("\n1. VARIABLI I DALJES (OUTPUT VARIABLE)")
    print("-" * 80)
    print(f"Emri: {defuzz.output_variable['name']}")
    print(f"Min: {defuzz.output_variable['min']}")
    print(f"Max: {defuzz.output_variable['max']}")
    print(f"Njësia: {defuzz.output_variable['unit']}")
    print(f"Përshkrimi: {defuzz.output_variable['description']}")
    
    # 2. Paraqitja e fuzzy sets
    print("\n2. FUZZY SETS PËR OUTPUT VARIABLE")
    print("-" * 80)
    for name, fs in defuzz.fuzzy_sets.items():
        print(f"\n{name}:")
        print(f"  Forma: {fs['shape']}")
        print(f"  Kufijtë: {fs['bounds']}")
        print(f"  Zona/Pika ku μ = 1: {fs['mu_1_zone']}")
        print(f"  Zonat ku μ = 0: {fs['mu_0_zones']}")
    
    # 3. Paraqitja e fuzzy sets në grafik
    print("\n3. PARAQITJA GRAFike E FUZZY SETS")
    print("-" * 80)
    print("Duke krijuar grafikun e fuzzy sets...")
    defuzz.plot_fuzzy_sets()
    
    # 4. Shembull i detajuar
    print("\n4. SHEMBULL I DETAJUAR I LLOGARITJES")
    print("-" * 80)
    fuzzy_results, crisp_results = defuzz.detailed_calculation_example()
    
    # 5. Krahasimi i metodave
    print("\n5. KRAHASIMI I METODAVE TË DEFUZZIFICATION")
    print("-" * 80)
    
    methods_info = {
        'centroid': 'Metoda më e përdorur, jep rezultat të balancuar',
        'bisector': 'Ndan zonën fuzzy në dy pjesë të barabarta',
        'mom': 'Mesatarja e pikave me membership maksimal',
        'som': 'Vlera më e vogël me membership maksimal (konservatore)',
        'lom': 'Vlera më e madhe me membership maksimal (optimiste)'
    }
    
    for method, description in methods_info.items():
        crisp = defuzz.plot_defuzzification(fuzzy_results, method=method, 
                                           show_calculation=False)
        print(f"\n{method.upper()}:")
        print(f"  Rezultati: {crisp:.4f} {defuzz.output_variable['unit']}")
        print(f"  Përshkrimi: {description}")
    
    print("\n" + "=" * 80)
    print("DEMO I PËRFUNDUAR")
    print("=" * 80)
    print("\nGrafikët janë ruajtur si:")
    print("  - Fuzzy_Sets_Output.png")
    print("  - Defuzzification_CENTROID.png")
    print("  - Defuzzification_BISECTOR.png")
    print("  - Defuzzification_MOM.png")
    print("  - Defuzzification_SOM.png")
    print("  - Defuzzification_LOM.png")

if __name__ == "__main__":
    main()

