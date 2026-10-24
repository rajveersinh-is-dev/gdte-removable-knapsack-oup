"""
Adversarial search engine using a Genetic Algorithm to discover counterexamples
for multi-dimensional Vector GDTE.
"""

import numpy as np
from typing import List, Tuple
from src.vector_models import VectorItem, solve_fractional_vector_knapsack_opt
from src.vector_gdte import VectorGuardedDualThresholdEviction


class VectorAdversarialSearch:
    def __init__(self, population_size: int = 50, n_items: int = 15, max_generations: int = 50, n_dims: int = 2):
        self.population_size = population_size
        self.n_items = n_items
        self.max_generations = max_generations
        self.n_dims = n_dims
        self.capacities = np.ones(n_dims)
        self.mutation_rate = 0.2

    def _generate_random_individual(self) -> List[VectorItem]:
        items = []
        for i in range(1, self.n_items + 1):
            weights = np.random.uniform(0.01, 0.4, size=self.n_dims)
            # density in [0.5, 5.0]
            density = np.random.uniform(0.5, 5.0)
            value = density * np.mean(weights)
            items.append(VectorItem(i, weights, value))
        return items

    def _fitness(self, individual: List[VectorItem]) -> float:
        """
        Fitness is the Competitive Ratio. Higher is more adversarial.
        """
        opt_val, true_duals, _ = solve_fractional_vector_knapsack_opt(individual, self.capacities)

        # Adversarial prediction: massively overestimate duals
        pred_duals = true_duals * 100.0 + 1.0

        gdte = VectorGuardedDualThresholdEviction(capacities=self.capacities, predicted_dual_prices=pred_duals, gamma=0.0)
        st = gdte.process_sequence(individual)

        return opt_val / max(1e-9, st.net_value)

    def _mutate(self, individual: List[VectorItem]) -> List[VectorItem]:
        mutated = []
        for it in individual:
            if np.random.rand() < self.mutation_rate:
                # Mutate weights slightly
                w = np.clip(it.weights * np.random.normal(1.0, 0.2, size=self.n_dims), 0.01, 1.0)
                # Mutate value slightly
                v = it.value * np.random.normal(1.0, 0.2)
                mutated.append(VectorItem(it.item_id, w, float(v)))
            else:
                mutated.append(VectorItem(it.item_id, it.weights.copy(), float(it.value)))

        # Occasionally shuffle order
        if np.random.rand() < 0.3:
            np.random.shuffle(mutated)

        return mutated

    def _crossover(self, p1: List[VectorItem], p2: List[VectorItem]) -> List[VectorItem]:
        split = np.random.randint(1, self.n_items)
        child = p1[:split] + p2[split:]
        # Fix IDs
        return [VectorItem(i+1, child[i].weights.copy(), child[i].value) for i in range(self.n_items)]

    def run(self) -> Tuple[float, List[VectorItem]]:
        """
        Executes the genetic algorithm.
        Returns:
            best_cr: The maximum competitive ratio found.
            best_sequence: The item sequence that produced it.
        """
        population = [self._generate_random_individual() for _ in range(self.population_size)]

        best_overall_cr = 0.0
        best_overall_seq = None

        for gen in range(self.max_generations):
            fitnesses = [self._fitness(ind) for ind in population]

            max_fit = max(fitnesses)
            if max_fit > best_overall_cr:
                best_overall_cr = max_fit
                best_overall_seq = population[np.argmax(fitnesses)]

            # Selection
            sorted_indices = np.argsort(fitnesses)[::-1]
            elites = [population[i] for i in sorted_indices[:self.population_size // 4]]

            # Next generation
            next_gen = list(elites)

            while len(next_gen) < self.population_size:
                # Tournament selection
                t1 = population[np.random.choice(self.population_size)]
                t2 = population[np.random.choice(self.population_size)]
                p1 = t1 if self._fitness(t1) > self._fitness(t2) else t2

                t3 = population[np.random.choice(self.population_size)]
                t4 = population[np.random.choice(self.population_size)]
                p2 = t3 if self._fitness(t3) > self._fitness(t4) else t4

                child = self._crossover(p1, p2)
                child = self._mutate(child)
                next_gen.append(child)

            population = next_gen

        return best_overall_cr, best_overall_seq
