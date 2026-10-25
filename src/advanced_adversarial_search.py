"""
Advanced adversarial search engine to discover worst-case inputs for GDTE.

Implements Differential Evolution and Simulated Annealing operators to stress-test
the multi-dimensional vector variants and scalar variants in parallel.
"""

import numpy as np
import copy
from typing import List, Tuple, Callable
from src.vector_models import VectorItem, solve_fractional_vector_knapsack_opt
from src.vector_gdte import VectorGuardedDualThresholdEviction
from src.models import Item, solve_fractional_knapsack_opt
from src.gdte import GuardedDualThresholdEviction


class AdvancedAdversarialSearch:
    def __init__(self, population_size: int = 50, n_items: int = 15, max_generations: int = 100, n_dims: int = 2):
        self.population_size = population_size
        self.n_items = n_items
        self.max_generations = max_generations
        self.n_dims = n_dims
        self.capacities = np.ones(n_dims)

        # Hyperparameters for differential evolution
        self.cr = 0.9 # Crossover probability
        self.f = 0.8  # Differential weight

    def _generate_random_individual(self) -> List[VectorItem]:
        items = []
        for i in range(1, self.n_items + 1):
            weights = np.random.uniform(0.01, 0.5, size=self.n_dims)
            density = np.random.uniform(0.1, 10.0)
            value = float(density * np.mean(weights))
            items.append(VectorItem(i, weights, value))
        return items

    def _fitness(self, individual: List[VectorItem]) -> float:
        """
        Fitness is the Competitive Ratio. Maximize it.
        We stress GDTE by providing completely inaccurate dual prices.
        """
        opt_val, true_duals, _ = solve_fractional_vector_knapsack_opt(individual, self.capacities)

        # Hostile prediction: adversarial duals are much higher than true duals
        pred_duals = true_duals * 50.0 + 2.0

        gdte = VectorGuardedDualThresholdEviction(
            capacities=self.capacities,
            predicted_dual_prices=pred_duals,
            gamma=0.0
        )
        st = gdte.process_sequence(individual)

        return opt_val / max(1e-9, st.net_value)

    def _to_vector(self, ind: List[VectorItem]) -> np.ndarray:
        # Flatten individual into a vector [w1_1, w1_2... v1, w2_1... v2...]
        vec = []
        for it in ind:
            vec.extend(it.weights)
            vec.append(it.value)
        return np.array(vec)

    def _from_vector(self, vec: np.ndarray) -> List[VectorItem]:
        ind = []
        chunk_size = self.n_dims + 1
        for i in range(self.n_items):
            chunk = vec[i*chunk_size:(i+1)*chunk_size]
            weights = np.clip(chunk[:self.n_dims], 0.001, 1.0)
            val = max(0.001, chunk[-1])
            ind.append(VectorItem(i+1, weights, float(val)))
        return ind

    def run_differential_evolution(self) -> Tuple[float, List[VectorItem]]:
        """
        Runs a Differential Evolution optimization to find worst-case CR.
        """
        population = [self._generate_random_individual() for _ in range(self.population_size)]
        fitnesses = np.array([self._fitness(ind) for ind in population])

        best_idx = np.argmax(fitnesses)
        best_cr = fitnesses[best_idx]
        best_seq = copy.deepcopy(population[best_idx])

        for gen in range(self.max_generations):
            for i in range(self.population_size):
                # Select 3 distinct individuals other than i
                candidates = list(range(self.population_size))
                candidates.remove(i)
                a, b, c = np.random.choice(candidates, 3, replace=False)

                v_x = self._to_vector(population[i])
                v_a = self._to_vector(population[a])
                v_b = self._to_vector(population[b])
                v_c = self._to_vector(population[c])

                # Mutation
                v_mutant = v_a + self.f * (v_b - v_c)

                # Crossover
                v_trial = np.where(np.random.rand(len(v_x)) < self.cr, v_mutant, v_x)

                # Bounding
                trial_ind = self._from_vector(v_trial)
                trial_fit = self._fitness(trial_ind)

                # Selection
                if trial_fit > fitnesses[i]:
                    population[i] = trial_ind
                    fitnesses[i] = trial_fit

                    if trial_fit > best_cr:
                        best_cr = trial_fit
                        best_seq = copy.deepcopy(trial_ind)

        return best_cr, best_seq
