"""
Detyra 4: Defuzzification në Sistemet Inteligjente
Modul për defuzzification të sistemit të detektimit të dorës
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from scipy.integrate import quad
import math


class Defuzzification:
    """
    Klasa për defuzzification në sistemin e detektimit të dorës
    """
    
    def __init__(self):
        # 1. VARIABLI  DALJES (OUTPUT VARIABLE)
        self.output_variable = {
            'name': 'Intensiteti_Veprimit',
            'min': 0,
            'max': 100,
            'unit': 'Njesi_Intensiteti',
            'description': 'Intensiteti i veprimit të vizatimit/fshirjes bazuar në pozicionin e dorës'
        }
        
        # 2. FUZZY SETS PËR OUTPUT VARIABLE
        # 4 terma linguistikë: Shumë_I_Ulet, I_Ulet, Mesatar, I_Larte, Shumë_I_Larte
        self.fuzzy_sets = {
            'Shumë_I_Ulet': {
                'shape': 'trapezoid',
                'bounds': [0, 0, 15, 25],  # [a, b, c, d] për trapezoid
                'mu_1_zone': [0, 15],  # Zona ku μ = 1
                'mu_0_zones': [(25, 100)]  # Zonat ku μ = 0
            },
            'I_Ulet': {
                'shape': 'triangle',
                'bounds': [15, 30, 45],  # [a, b, c] për trekëndësh
                'mu_1_zone': [30],  # Pika ku μ = 1
                'mu_0_zones': [(0, 15), (45, 100)]
            },
            'Mesatar': {
                'shape': 'triangle',
                'bounds': [40, 50, 60],
                'mu_1_zone': [50],
                'mu_0_zones': [(0, 40), (60, 100)]
            },
            'I_Larte': {
                'shape': 'triangle',
                'bounds': [55, 70, 85],
                'mu_1_zone': [70],
                'mu_0_zones': [(0, 55), (85, 100)]
            },
            'Shumë_I_Larte': {
                'shape': 'trapezoid',
                'bounds': [75, 85, 100, 100],
                'mu_1_zone': [85, 100],
                'mu_0_zones': [(0, 75)]
            }
        }

        # 3. VARIABLAT HYRËSE (INPUT VARIABLES)
        self.input_variables = {
            'HandSize': {
                'min': 0, 'max': 100, 'unit': '%',
                'sets': {
                    'Small': {'shape': 'trapezoid', 'bounds': [0, 0, 20, 40]},
                    'Medium': {'shape': 'triangle', 'bounds': [30, 50, 70]},
                    'Large': {'shape': 'trapezoid', 'bounds': [60, 80, 100, 100]}
                }
            },
            'HandSpeed': {
                'min': 0, 'max': 100, 'unit': 'px/frame', # Normalized speed 0-100
                'sets': {
                    'Slow': {'shape': 'trapezoid', 'bounds': [0, 0, 10, 30]},
                    'Normal': {'shape': 'triangle', 'bounds': [20, 50, 80]},
                    'Fast': {'shape': 'trapezoid', 'bounds': [70, 90, 100, 100]}
                }
            }
        }

        
    def membership_function(self, x, fuzzy_set_name):
        """
        Llogarit vlerën e membership function për një fuzzy set
        """
        fs = self.fuzzy_sets[fuzzy_set_name]
        bounds = fs['bounds']
        shape = fs['shape']
        
        if shape == 'triangle':
            a, b, c = bounds
            if x <= a or x >= c:
                return 0.0
            elif a < x <= b:
                return (x - a) / (b - a)
            else:  # b < x < c
                return (c - x) / (c - b)
        
        elif shape == 'trapezoid':
            a, b, c, d = bounds
            if x <= a or x >= d:
                return 0.0
            elif a < x < b:
                return (x - a) / (b - a)
            elif b <= x <= c:
                return 1.0
            else:  # c < x < d
                return (d - x) / (d - c)
        
        return 0.0

    def get_membership(self, x, set_shape, set_bounds):
        """Helper to calculate mu for any set definition"""
        if set_shape == 'triangle':
            a, b, c = set_bounds
            if x <= a or x >= c: return 0.0
            if a < x <= b: return (x - a) / (b - a)
            if b < x < c: return (c - x) / (c - b)
        elif set_shape == 'trapezoid':
            a, b, c, d = set_bounds
            if x <= a or x >= d: return 0.0
            if a < x < b: return (x - a) / (b - a)
            if b <= x <= c: return 1.0
            if c < x < d: return (d - x) / (d - c)
        return 0.0

    def fuzzify(self, inputs):
        """
        Calculates membership values for all input variables.
        inputs: {'HandSize': val, 'HandSpeed': val}
        Returns: {'HandSize': {'Small': 0.8, ...}, 'HandSpeed': {...}}
        """
        fuzzified = {}
        for var_name, value in inputs.items():
            if var_name in self.input_variables:
                var_sets = self.input_variables[var_name]['sets']
                fuzzified[var_name] = {}
                for set_name, set_props in var_sets.items():
                    mu = self.get_membership(value, set_props['shape'], set_props['bounds'])
                    fuzzified[var_name][set_name] = mu
        return fuzzified

    def inference(self, inputs):
        """
        Procesi i inferencës sipas Detyrës 5.
        Zbaton 6 rregulla fuzzy hardcoded.
        """
        # 1. Fuzzification
        fuzzy_inputs = self.fuzzify(inputs)
        size = fuzzy_inputs['HandSize']
        speed = fuzzy_inputs['HandSpeed']
        
        # Rule Base & Activation
        # Output terms match self.fuzzy_sets keys: Shumë_I_Ulet, I_Ulet, Mesatar, I_Larte, Shumë_I_Larte
        # Mapping simplified constraints to these existing output sets:
        # Weak -> I_Ulet
        # Moderate -> Mesatar
        # Strong -> I_Larte
        
        rules = []

        # Rregulla 1: IF Size=Large AND Speed=Slow THEN Output=Shumë_I_Larte (Very strong line)
        r1_fire = min(size['Large'], speed['Slow'])
        rules.append({'set_name': 'Shumë_I_Larte', 'membership_value': r1_fire})

        # Rregulla 2: IF Size=Large AND Speed=Fast THEN Output=Mesatar (Fast movement lightens stroke)
        r2_fire = min(size['Large'], speed['Fast'])
        rules.append({'set_name': 'Mesatar', 'membership_value': r2_fire})

        # Rregulla 3: IF Size=Medium AND Speed=Normal THEN Output=Mesatar
        r3_fire = min(size['Medium'], speed['Normal'])
        rules.append({'set_name': 'Mesatar', 'membership_value': r3_fire})

        # Rregulla 4: IF Size=Small AND Speed=Slow THEN Output=I_Ulet (Small/Far but slow)
        r4_fire = min(size['Small'], speed['Slow'])
        rules.append({'set_name': 'I_Ulet', 'membership_value': r4_fire})
        
        # Rregulla 5: IF Size=Small AND Speed=Fast THEN Output=Shumë_I_Ulet (Very faint)
        r5_fire = min(size['Small'], speed['Fast'])
        rules.append({'set_name': 'Shumë_I_Ulet', 'membership_value': r5_fire})

        # Rregulla 6: IF Speed=Normal THEN Output=I_Ulet (Conservative default just for demo) -> Let's make it smarter
        # Rregulla 6: IF Size=Large AND Speed=Normal THEN Output=I_Larte
        r6_fire = min(size['Large'], speed['Normal'])
        rules.append({'set_name': 'I_Larte', 'membership_value': r6_fire})
        
        return rules

    
    def aggregate_fuzzy_output(self, x, fuzzy_results):
        """
        Agregon rezultatet fuzzy nga rregullat e ndryshme
        Përdor MAX operator për OR dhe MIN për AND
        """
        aggregated = []
        for result in fuzzy_results:
            # result është një dict me 'set_name' dhe 'membership_value'
            membership = self.membership_function(x, result['set_name'])
            # Përdorim MIN për të marrë minimumin midis membership dhe vlerës së rregullit
            aggregated.append(min(membership, result['membership_value']))
        
        # Përdorim MAX për të marrë maksimumin (union)
        return max(aggregated) if aggregated else 0.0
    
    def centroid(self, fuzzy_results, resolution=1000):
        """
        3. METODA E DEFUZZIFICATION: CENTROID
        Formula: x* = (∫ x * μ(x) dx) / (∫ μ(x) dx)
        Arsyetimi: Centroid është metoda më e përdorur sepse jep rezultat të qëndrueshëm
        dhe merr parasysh të gjithë formën e fuzzy set-it.
        """
        x_values = np.linspace(self.output_variable['min'], 
                              self.output_variable['max'], 
                              resolution)
        
        mu_values = [self.aggregate_fuzzy_output(x, fuzzy_results) 
                     for x in x_values]
        
        # Llogaritim numerator dhe denominator
        numerator = sum(x * mu for x, mu in zip(x_values, mu_values))
        denominator = sum(mu_values)
        
        if denominator == 0:
            return self.output_variable['min'] + (self.output_variable['max'] - self.output_variable['min']) / 2
        
        return numerator / denominator
    
    def bisector(self, fuzzy_results, resolution=1000):
        """
        METODA: BISECTOR
        Formula: Gjen pikën ku zona nën kurbë ndahet në dy pjesë të barabarta
        Arsyetimi: Jep rezultat që ndan zonën fuzzy në dy pjesë të barabarta.
        """
        x_values = np.linspace(self.output_variable['min'], 
                              self.output_variable['max'], 
                              resolution)
        
        mu_values = [self.aggregate_fuzzy_output(x, fuzzy_results) 
                     for x in x_values]
        
        # Llogaritim sipërfaqen totale
        total_area = sum(mu_values)
        half_area = total_area / 2
        
        # Gjejmë pikën ku sipërfaqja akumuluar është gjysma
        accumulated = 0
        for i, mu in enumerate(mu_values):
            accumulated += mu
            if accumulated >= half_area:
                return x_values[i]
        
        return x_values[len(x_values) // 2]
    
    def mom(self, fuzzy_results, resolution=1000):
        """
        METODA: MOM (Mean Of Maximum)
        Formula: Mesatarja e pikave ku μ(x) është maksimale
        Arsyetimi: Përdoret kur duam të fokusohemi në vlerat me besim maksimal.
        """
        x_values = np.linspace(self.output_variable['min'], 
                              self.output_variable['max'], 
                              resolution)
        
        mu_values = [self.aggregate_fuzzy_output(x, fuzzy_results) 
                     for x in x_values]
        
        max_mu = max(mu_values)
        if max_mu == 0:
            return self.output_variable['min'] + (self.output_variable['max'] - self.output_variable['min']) / 2
        
        # Gjejmë të gjitha pikat me membership maksimal
        max_points = [x for x, mu in zip(x_values, mu_values) if mu == max_mu]
        
        return sum(max_points) / len(max_points)
    
    def som(self, fuzzy_results, resolution=1000):
        """
        METODA: SOM (Smallest Of Maximum)
        Formula: Pika më e vogël ku μ(x) është maksimale
        Arsyetimi: Përdoret kur preferojmë vlerën më konservatore.
        """
        x_values = np.linspace(self.output_variable['min'], 
                              self.output_variable['max'], 
                              resolution)
        
        mu_values = [self.aggregate_fuzzy_output(x, fuzzy_results) 
                     for x in x_values]
        
        max_mu = max(mu_values)
        if max_mu == 0:
            return self.output_variable['min']
        
        # Gjejmë pikën më të vogël me membership maksimal
        for x, mu in zip(x_values, mu_values):
            if mu == max_mu:
                return x
        
        return self.output_variable['min']
    
    def lom(self, fuzzy_results, resolution=1000):
        """
        METODA: LOM (Largest Of Maximum)
        Formula: Pika më e madhe ku μ(x) është maksimale
        Arsyetimi: Përdoret kur preferojmë vlerën më optimiste.
        """
        x_values = np.linspace(self.output_variable['min'], 
                              self.output_variable['max'], 
                              resolution)
        
        mu_values = [self.aggregate_fuzzy_output(x, fuzzy_results) 
                     for x in x_values]
        
        max_mu = max(mu_values)
        if max_mu == 0:
            return self.output_variable['max']
        
        # Gjejmë pikën më të madhe me membership maksimal
        for x, mu in zip(reversed(x_values), reversed(mu_values)):
            if mu == max_mu:
                return x
        
        return self.output_variable['max']
    
    def plot_fuzzy_sets(self):
        """
        Paraqet fuzzy sets për output variable
        """
        x = np.linspace(self.output_variable['min'], 
                       self.output_variable['max'], 
                       1000)
        
        plt.figure(figsize=(12, 6))
        
        colors = ['blue', 'green', 'orange', 'red', 'purple']
        for i, (name, fs) in enumerate(self.fuzzy_sets.items()):
            mu = [self.membership_function(x_val, name) for x_val in x]
            plt.plot(x, mu, label=name, linewidth=2, color=colors[i % len(colors)])
        
        plt.xlabel(f"{self.output_variable['name']} ({self.output_variable['unit']})", 
                  fontsize=12, fontweight='bold')
        plt.ylabel('Membership Value (μ)', fontsize=12, fontweight='bold')
        plt.title('Fuzzy Sets për Variablin e Daljes', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.legend(loc='best')
        plt.xlim(self.output_variable['min'], self.output_variable['max'])
        plt.ylim(0, 1.1)
        plt.tight_layout()
        plt.savefig('Fuzzy_Sets_Output.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_defuzzification(self, fuzzy_results, method='centroid', 
                            show_calculation=True):
        """
        5. PARAQITJA GRAFike E DEFUZZIFICATION
        """
        x = np.linspace(self.output_variable['min'], 
                       self.output_variable['max'], 
                       1000)
        
        # Llogaritim aggregated membership
        mu_aggregated = [self.aggregate_fuzzy_output(x_val, fuzzy_results) 
                        for x_val in x]
        
        # Llogaritim crisp value bazuar në metodën e zgjedhur
        methods = {
            'centroid': self.centroid,
            'bisector': self.bisector,
            'mom': self.mom,
            'som': self.som,
            'lom': self.lom
        }
        
        crisp_value = methods[method](fuzzy_results)
        
        # Krijimi i grafikut
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Vizatojmë aggregated fuzzy output
        ax.fill_between(x, 0, mu_aggregated, alpha=0.3, color='lightblue', 
                       label='Aggregated Fuzzy Output')
        ax.plot(x, mu_aggregated, 'b-', linewidth=2, label='Membership Function')
        
        # Vizatojmë crisp value
        ax.axvline(x=crisp_value, color='red', linestyle='--', linewidth=3, 
                  label=f'Crisp Value ({method.upper()}): {crisp_value:.2f}')
        
        # Vizatojmë fuzzy sets individual
        colors = ['blue', 'green', 'orange', 'red', 'purple']
        for i, (name, fs) in enumerate(self.fuzzy_sets.items()):
            mu = [self.membership_function(x_val, name) for x_val in x]
            # Zbritim pak për qartësi
            ax.plot(x, [m * 0.7 for m in mu], '--', alpha=0.5, 
                   color=colors[i % len(colors)], linewidth=1)
        
        # Shtojmë informacion për fuzzy results
        if show_calculation:
            info_text = "Fuzzy Results nga Rregullat:\n"
            for result in fuzzy_results:
                info_text += f"  {result['set_name']}: μ = {result['membership_value']:.3f}\n"
            info_text += f"\nMetoda: {method.upper()}\n"
            info_text += f"Rezultati Crisp: {crisp_value:.2f} {self.output_variable['unit']}"
            
            ax.text(0.02, 0.98, info_text, transform=ax.transAxes, 
                   fontsize=10, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        ax.set_xlabel(f"{self.output_variable['name']} ({self.output_variable['unit']})", 
                     fontsize=12, fontweight='bold')
        ax.set_ylabel('Membership Value (μ)', fontsize=12, fontweight='bold')
        ax.set_title(f'Defuzzification - Metoda: {method.upper()}', 
                    fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(loc='best')
        ax.set_xlim(self.output_variable['min'], self.output_variable['max'])
        ax.set_ylim(0, 1.1)
        
        plt.tight_layout()
        plt.savefig(f'Defuzzification_{method.upper()}.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return crisp_value
    
    def detailed_calculation_example(self):
        """
        4. PROCESI I LLLOGARITJES - SHEMBULL I DETAJUAR
        """
        print("=" * 80)
        print("SHEMBULL I DETAJUAR I DEFUZZIFICATION")
        print("=" * 80)
        
        # Shembull: Rezultatet fuzzy nga rregullat
        # Supozojmë që kemi 3 rregulla që aktivizohen:
        fuzzy_results = [
            {'set_name': 'I_Ulet', 'membership_value': 0.6},
            {'set_name': 'Mesatar', 'membership_value': 0.8},
            {'set_name': 'I_Larte', 'membership_value': 0.4}
        ]
        
        print("\n1. REZULTATET FUZZY NGA RREGULLAT:")
        print("-" * 80)
        for i, result in enumerate(fuzzy_results, 1):
            print(f"Rregull {i}: {result['set_name']} me membership value = {result['membership_value']}")
        
        print("\n2. AGGREGIMI I REZULTATEVE:")
        print("-" * 80)
        print("Për çdo pikë x, marrim maksimumin e minimumave:")
        print("μ_aggregated(x) = MAX(MIN(μ_I_Ulet(x), 0.6), MIN(μ_Mesatar(x), 0.8), MIN(μ_I_Larte(x), 0.4))")
        
        # Llogaritim disa pika për demonstrim
        print("\n3. LLLOGARITJET MATEMATIKORE (disa pika):")
        print("-" * 80)
        test_points = [20, 30, 40, 50, 60, 70, 80]
        print(f"{'x':<10} {'μ_I_Ulet':<15} {'μ_Mesatar':<15} {'μ_I_Larte':<15} {'μ_aggregated':<15}")
        print("-" * 80)
        
        for x in test_points:
            mu_low = min(self.membership_function(x, 'I_Ulet'), 0.6)
            mu_med = min(self.membership_function(x, 'Mesatar'), 0.8)
            mu_high = min(self.membership_function(x, 'I_Larte'), 0.4)
            mu_agg = max(mu_low, mu_med, mu_high)
            
            print(f"{x:<10.1f} {mu_low:<15.3f} {mu_med:<15.3f} {mu_high:<15.3f} {mu_agg:<15.3f}")
        
        print("\n4. METODAT E DEFUZZIFICATION:")
        print("-" * 80)
        
        methods = {
            'Centroid': self.centroid,
            'Bisector': self.bisector,
            'MOM': self.mom,
            'SOM': self.som,
            'LOM': self.lom
        }
        
        results = {}
        for method_name, method_func in methods.items():
            crisp = method_func(fuzzy_results)
            results[method_name] = crisp
            print(f"{method_name}: {crisp:.4f} {self.output_variable['unit']}")
        
        print("\n5. FORMULA PËR CENTROID (Metoda e zgjedhur):")
        print("-" * 80)
        print("x* = (∫ x * μ(x) dx) / (∫ μ(x) dx)")
        print(f"\nRezultati: x* = {results['Centroid']:.4f} {self.output_variable['unit']}")
        
        # Krijimi i grafikut
        print("\n6. GRAFIKU I DEFUZZIFICATION:")
        print("-" * 80)
        print("Duke krijuar grafikun...")
        
        self.plot_defuzzification(fuzzy_results, method='centroid', 
                                 show_calculation=True)
        
        return fuzzy_results, results


def main():
    """
    Funksioni kryesor për demonstrim
    """
    defuzz = Defuzzification()
    
    # Paraqitja e fuzzy sets
    print("\nParaqitja e Fuzzy Sets për Output Variable:")
    defuzz.plot_fuzzy_sets()
    
    # Shembull i detajuar
    fuzzy_results, crisp_results = defuzz.detailed_calculation_example()
    
    # Krahasimi i metodave të ndryshme
    print("\n" + "=" * 80)
    print("KRAHASIMI I METODAVE TË DEFUZZIFICATION")
    print("=" * 80)
    
    methods = ['centroid', 'bisector', 'mom', 'som', 'lom']
    for method in methods:
        crisp = defuzz.plot_defuzzification(fuzzy_results, method=method, 
                                           show_calculation=False)
        print(f"{method.upper()}: {crisp:.4f}")


if __name__ == "__main__":
    main()

