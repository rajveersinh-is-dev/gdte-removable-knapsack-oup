"""
Advanced Adversarial Search for Vector Knapsack.
Uses a hybrid Genetic Algorithm with Simulated Annealing to discover adversarial counterexamples.
"""
import numpy as np
import math
from typing import List, Tuple
from src.vector_models import VectorItem, solve_fractional_vector_knapsack_opt
from src.vector_gdte import VectorGuardedDualThresholdEviction

class AdvancedAdversarialSearch:
    def __init__(self, population_size: int = 100, n_items: int = 20, max_generations: int = 100, n_dims: int = 2):
        self.population_size = population_size
        self.n_items = n_items
        self.max_generations = max_generations
        self.n_dims = n_dims
        self.capacities = np.ones(n_dims)
        self.initial_temp = 10.0
        self.cooling_rate = 0.95

    def _generate_random_individual(self) -> List[VectorItem]:
        items = []
        for i in range(1, self.n_items + 1):
            weights = np.random.uniform(0.01, 0.5, size=self.n_dims)
            density = np.random.uniform(0.5, 10.0)
            value = density * np.mean(weights)
            items.append(VectorItem(i, weights, float(value)))
        return items

    def _fitness(self, individual: List[VectorItem]) -> float:
        """
        Fitness is the Competitive Ratio (opt / algo). Higher is more adversarial.
        """
        opt_val, true_duals, _ = solve_fractional_vector_knapsack_opt(individual, self.capacities)
        if opt_val <= 0:
            return 0.0

        # Adversarial prediction: massively overestimate duals to trigger suboptimal core/fallback logic
        pred_duals = true_duals * 200.0 + 10.0

        gdte = VectorGuardedDualThresholdEviction(capacities=self.capacities, predicted_dual_prices=pred_duals, gamma=0.0)
        st = gdte.process_sequence(individual)

        # Avoid division by zero
        if st.net_value <= 0:
            # If algorithm got 0 value, this is extremely adversarial, assuming opt > 0
            return float('inf') if opt_val > 0 else 0.0

        return opt_val / st.net_value

    def _mutate(self, individual: List[VectorItem], temperature: float) -> List[VectorItem]:
        mutated = []
        mutation_rate = max(0.05, temperature / self.initial_temp) # higher temp = higher mutation
        for it in individual:
            if np.random.rand() < mutation_rate:
                # Mutate weights slightly or significantly based on temperature
                noise = np.random.normal(1.0, 0.1 + 0.5 * (temperature / self.initial_temp), size=self.n_dims)
                w = np.clip(it.weights * noise, 0.01, 1.0)
                # Mutate value slightly
                v = it.value * np.random.normal(1.0, 0.2)
                mutated.append(VectorItem(it.item_id, w, float(v)))
            else:
                mutated.append(VectorItem(it.item_id, it.weights.copy(), float(it.value)))

        if np.random.rand() < mutation_rate:
            np.random.shuffle(mutated)

        return mutated

    def _crossover(self, p1: List[VectorItem], p2: List[VectorItem]) -> List[VectorItem]:
        split = np.random.randint(1, self.n_items)
        child = p1[:split] + p2[split:]
        return [VectorItem(i+1, child[i].weights.copy(), child[i].value) for i in range(self.n_items)]

    def run(self) -> Tuple[float, List[VectorItem]]:
        population = [self._generate_random_individual() for _ in range(self.population_size)]
        best_overall_cr = 0.0
        best_overall_seq = None

        temperature = self.initial_temp

        for gen in range(self.max_generations):
            fitnesses = [self._fitness(ind) for ind in population]

            max_fit = max(fitnesses)
            if max_fit > best_overall_cr:
                best_overall_cr = max_fit
                best_overall_seq = population[np.argmax(fitnesses)]

            sorted_indices = np.argsort(fitnesses)[::-1]
            elites = [population[i] for i in sorted_indices[:self.population_size // 4]]
            next_gen = list(elites)

            while len(next_gen) < self.population_size:
                # Tournament
                t1, t2 = np.random.choice(self.population_size, 2, replace=False)
                p1 = population[t1] if fitnesses[t1] > fitnesses[t2] else population[t2]

                t3, t4 = np.random.choice(self.population_size, 2, replace=False)
                p2 = population[t3] if fitnesses[t3] > fitnesses[t4] else population[t4]

                child = self._crossover(p1, p2)
                child = self._mutate(child, temperature)

                # Simulated Annealing acceptance criteria for some diversity
                child_fitness = self._fitness(child)
                # Compare to a random parent
                parent_fitness = fitnesses[t1]
                if child_fitness >= parent_fitness:
                    next_gen.append(child)
                else:
                    delta = parent_fitness - child_fitness
                    # Probability of accepting worse solution
                    prob = math.exp(-delta / max(1e-9, temperature))
                    if np.random.rand() < prob:
                        next_gen.append(child)
                    else:
                        next_gen.append(p1 if np.random.rand() < 0.5 else p2)

            population = next_gen
            temperature *= self.cooling_rate

        return best_overall_cr, best_overall_seq
