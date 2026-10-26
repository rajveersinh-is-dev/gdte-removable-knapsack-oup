"""
Advanced exact adversarial search engine for vector knapsacks.

Implements completely exact search methodologies to discover worst-case multi-dimensional
inputs for Vector GDTE. Avoids all float64 inaccuracies by wrapping mutations and
evaluations in rational operations (fractions.Fraction).
"""

import copy
import random
from fractions import Fraction
from typing import List, Tuple

from src.vector_exact_models import ExactVectorItem, solve_exact_fractional_vector_knapsack_opt
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction


class ExactVectorAdversarialSearch:
    def __init__(self, population_size: int = 20, n_items: int = 10, max_generations: int = 30, n_dims: int = 2):
        self.population_size = population_size
        self.n_items = n_items
        self.max_generations = max_generations
        self.n_dims = n_dims
        self.capacities = [Fraction(1) for _ in range(n_dims)]

        # Hyperparameters for differential evolution
        self.cr = Fraction(9, 10)  # Crossover probability
        self.f = Fraction(8, 10)   # Differential weight

        random.seed(42) # Deterministic exact search

    def _random_fraction(self, min_val: float, max_val: float, denom: int = 1000) -> Fraction:
        # Generate a rational number between min_val and max_val
        val = random.uniform(min_val, max_val)
        return Fraction(int(val * denom), denom)

    def _generate_random_individual(self) -> List[ExactVectorItem]:
        items = []
        for i in range(1, self.n_items + 1):
            weights = [self._random_fraction(0.01, 0.5) for _ in range(self.n_dims)]
            # Density between 0.1 and 10.0
            density = self._random_fraction(0.1, 10.0)
            avg_weight = sum(weights, start=Fraction(0)) / Fraction(self.n_dims)
            value = density * avg_weight
            if value <= Fraction(0):
                value = Fraction(1, 1000)
            items.append(ExactVectorItem(i, weights, value))
        return items

    def _fitness(self, individual: List[ExactVectorItem]) -> Fraction:
        """
        Fitness is the Competitive Ratio. Maximize it.
        We stress Exact Vector GDTE by providing completely inaccurate dual prices.
        """
        opt_val, true_duals, _ = solve_exact_fractional_vector_knapsack_opt(individual, self.capacities)

        if opt_val <= Fraction(0):
            return Fraction(0)

        # Hostile prediction: adversarial duals are much higher than true duals
        pred_duals = [d * Fraction(50) + Fraction(2) for d in true_duals]

        gdte = ExactVectorGuardedDualThresholdEviction(
            capacities=self.capacities,
            predicted_dual_prices=pred_duals,
            gamma=Fraction(0) # Evaluate pure worst-case CR without penalty mitigation
        )
        st = gdte.process_sequence(individual)

        net_val = st.net_value
        if net_val <= Fraction(0):
            return Fraction(10**6) # Extremely high CR if algorithm gets zero value

        return opt_val / net_val

    def _to_vector(self, ind: List[ExactVectorItem]) -> List[Fraction]:
        # Flatten individual into a vector [w1_1, w1_2... v1, w2_1... v2...]
        vec = []
        for it in ind:
            vec.extend(it.weights)
            vec.append(it.value)
        return vec

    def _from_vector(self, vec: List[Fraction]) -> List[ExactVectorItem]:
        ind = []
        chunk_size = self.n_dims + 1
        for i in range(self.n_items):
            chunk = vec[i*chunk_size:(i+1)*chunk_size]
            weights = []
            for w in chunk[:self.n_dims]:
                # Clip weights between 0.001 and 1.0
                clipped = max(Fraction(1, 1000), min(w, Fraction(1)))
                weights.append(clipped)

            val = max(Fraction(1, 1000), chunk[-1])
            ind.append(ExactVectorItem(i+1, weights, val))
        return ind

    def run_differential_evolution(self) -> Tuple[Fraction, List[ExactVectorItem]]:
        """
        Runs a Differential Evolution optimization using exact rational math.
        """
        population = [self._generate_random_individual() for _ in range(self.population_size)]
        fitnesses = [self._fitness(ind) for ind in population]

        best_idx = 0
        best_cr = fitnesses[0]
        for i, fit in enumerate(fitnesses):
            if fit > best_cr:
                best_cr = fit
                best_idx = i

        best_seq = copy.deepcopy(population[best_idx])

        for gen in range(self.max_generations):
            for i in range(self.population_size):
                # Select 3 distinct individuals other than i
                candidates = list(range(self.population_size))
                candidates.remove(i)
                a, b, c = random.sample(candidates, 3)

                v_x = self._to_vector(population[i])
                v_a = self._to_vector(population[a])
                v_b = self._to_vector(population[b])
                v_c = self._to_vector(population[c])

                # Mutation & Crossover
                v_trial = []
                for j in range(len(v_x)):
                    # Crossover
                    if random.random() < float(self.cr):
                        # Mutation
                        mutated = v_a[j] + self.f * (v_b[j] - v_c[j])
                        v_trial.append(mutated)
                    else:
                        v_trial.append(v_x[j])

                # Evaluate trial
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
