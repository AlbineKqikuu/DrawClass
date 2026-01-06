import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# 1. Input Membership Functions
# -----------------------------
x_height = np.linspace(0, 100, 200)
mu_low = np.clip((30 - x_height) / 30, 0, 1)
mu_med = np.clip((x_height - 20) / 60, 0, 1) * np.clip((80 - x_height) / 60, 0, 1)
mu_high = np.clip((x_height - 70) / 30, 0, 1)

plt.figure(figsize=(8, 4))
plt.plot(x_height, mu_low, label='E_Ulet')
plt.plot(x_height, mu_med, label='Mesatare')
plt.plot(x_height, mu_high, label='E_Larte')
plt.title('Hand Height Membership Functions')
plt.xlabel('Hand Height (%)')
plt.ylabel('Membership μ')
plt.legend()
plt.grid(True)
plt.savefig('Fuzzy_Input_Membership_Functions_Height.png')
plt.close()  # Close figure to prevent display

# -----------------------------
# 2. Rule Activation Example
# -----------------------------
rules = ['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8']
activation = [0.0, 0.0, 0.667, 0.0, 0.0, 0.0, 0.0, 0.0]  # Example activations

plt.figure(figsize=(8, 4))
plt.bar(rules, activation, color='skyblue')
plt.title('Fuzzy Rule Activation')
plt.ylabel('Activation μ')
plt.xlabel('Rules')
plt.ylim(0, 1)
plt.grid(axis='y')
plt.savefig('Fuzzy_Rule_Activation.png')
plt.close()

# -----------------------------
# 3. Aggregated Output Membership
# -----------------------------
x_output = np.linspace(0, 7, 200)

def triangular(x, a, b, c):
    return np.maximum(np.minimum((x - a) / (b - a + 1e-6), (c - x) / (c - b + 1e-6)), 0)

fuzzy_sets = {
    'Ngjyre_1': triangular(x_output, 0, 0, 1),
    'Ngjyre_2': triangular(x_output, 1, 1, 2),
    'Ngjyre_3': triangular(x_output, 2, 2, 3),
    'Ngjyre_4': triangular(x_output, 3, 3, 4),
    'Ngjyre_5': triangular(x_output, 4, 4, 5),
    'Ngjyre_6': triangular(x_output, 5, 5, 6),
    'Ngjyre_7': triangular(x_output, 6, 6, 7),
    'Ngjyre_8': triangular(x_output, 7, 7, 7),
}

# Aggregate activated fuzzy sets (only R3 activated)
aggregated = np.zeros_like(x_output)
aggregated = np.maximum(aggregated, fuzzy_sets['Ngjyre_4'] * 0.667)

plt.figure(figsize=(10, 5))
for name, mu in fuzzy_sets.items():
    plt.plot(x_output, mu, linestyle='--', label=name, alpha=0.5)

plt.fill_between(x_output, 0, aggregated, color='orange', alpha=0.5, label='Aggregated Output')

# Defuzzified value (centroid)
defuzz_value = np.sum(x_output * aggregated) / np.sum(aggregated)
plt.axvline(defuzz_value, color='red', linestyle='-', label=f'Defuzzified Value = {defuzz_value:.2f}')

plt.title('Fuzzy Aggregated Output and Output Membership Functions')
plt.xlabel('Gesture Confidence (0-7)')
plt.ylabel('Membership μ')
plt.legend()
plt.grid(True)
plt.savefig('Fuzzy_Aggregated_Output.png')
plt.close()

print("All PNG graphs created successfully!")
