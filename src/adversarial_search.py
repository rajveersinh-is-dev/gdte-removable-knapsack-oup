"""
Adversarial search engine using a Genetic Algorithm to discover counterexamples
that maximize the competitive ratio, attempting to break the theoretical R <= phi bound.
"""

import numpy as np
from typing import List, Tuple
from src.models import Item, solve_fractional_knapsack_opt
from src.gdte import GuardedDualThresholdEviction


class AdversarialSearch:
    def __init__(self, population_size: int = 50, n_items: int = 15, max_generations: int = 50):
        self.population_size = population_size
        self.n_items = n_items
        self.max_generations = max_generations
        self.capacity = 1.0
        self.mutation_rate = 0.2

    def _generate_random_individual(self) -> List[Item]:
        items = []
        for i in range(1, self.n_items + 1):
            w = np.random.uniform(0.01, 0.4)
            # rho in [0.5, 5.0]
            rho = np.random.uniform(0.5, 5.0)
            items.append(Item(i, w, rho * w))
        return items

    def _fitness(self, individual: List[Item]) -> float:
        """
        Fitness is the Competitive Ratio. Higher is more adversarial.
        """
        opt_val, _, _ = solve_fractional_knapsack_opt(individual, self.capacity)

        # Test with a completely wrong prediction (adversarial condition)
        # to see if CR exceeds the theoretical mu(gamma) limit.
        gdte = GuardedDualThresholdEviction(capacity=self.capacity, predicted_theta=100.0, gamma=0.0)
        st = gdte.process_sequence(individual)

        # Avoid division by zero
        return opt_val / max(1e-9, st.net_value)

    def _mutate(self, individual: List[Item]) -> List[Item]:
        mutated = []
        for it in individual:
            if np.random.rand() < self.mutation_rate:
                # Mutate weight slightly
                w = np.clip(it.weight * np.random.normal(1.0, 0.2), 0.01, 1.0)
                # Mutate density slightly
                rho = (it.value / it.weight) * np.random.normal(1.0, 0.2)
                mutated.append(Item(it.item_id, float(w), float(rho * w)))
            else:
                mutated.append(Item(it.item_id, float(it.weight), float(it.value)))

        # Occasionally shuffle order
        if np.random.rand() < 0.3:
            np.random.shuffle(mutated)

        return mutated

    def _crossover(self, p1: List[Item], p2: List[Item]) -> List[Item]:
        split = np.random.randint(1, self.n_items)
        child = p1[:split] + p2[split:]
        # Fix IDs
        return [Item(i+1, child[i].weight, child[i].value) for i in range(self.n_items)]

    def run(self) -> Tuple[float, List[Item]]:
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
