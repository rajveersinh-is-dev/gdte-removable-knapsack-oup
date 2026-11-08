"""
Parallel Exhaustive Search Subsystem for exact bounds generation.

Utilizes Python multiprocessing to horizontally scale execution of permutations
for larger dimensional spaces (e.g. N >= 4).
"""

from fractions import Fraction
from typing import List, Tuple
import multiprocessing
from multiprocessing import cpu_count
from src.vector_exhaustive_search import VectorExhaustiveSearch
from src.vector_exact_models import ExactVectorItem, solve_exact_fractional_vector_knapsack_opt
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction

def _evaluate_sequence_chunk(args) -> Tuple[Fraction, List[ExactVectorItem]]:
    sequences, capacities, gamma = args
    worst_cr = Fraction(0)
    worst_sequence = []

    for sequence in sequences:
        opt_val, true_duals, _ = solve_exact_fractional_vector_knapsack_opt(sequence, capacities)

        if opt_val == Fraction(0):
            continue

        pred_duals = [d * Fraction(100) + Fraction(1) for d in true_duals]
        gdte = ExactVectorGuardedDualThresholdEviction(capacities, pred_duals, gamma=gamma)
        state = gdte.process_sequence(sequence)

        alg_val = state.net_value
        if alg_val <= Fraction(0):
            alg_val = Fraction(1, 10**6)

        cr = opt_val / alg_val
        if cr > worst_cr:
            worst_cr = cr
            worst_sequence = sequence

    return worst_cr, worst_sequence


class ParallelVectorExhaustiveSearch(VectorExhaustiveSearch):

    def __init__(self, n_dims: int, capacities: List[Fraction], num_processes: int = None):
        super().__init__(n_dims, capacities)
        self.num_processes = num_processes or cpu_count()

    def find_worst_case_cr_parallel(self, max_items: int = 3, gamma: Fraction = Fraction(0)) -> Tuple[Fraction, List[ExactVectorItem]]:
        """
        Parallelized version of worst-case CR finding. Chunk sequences and map to processes.
        """
        all_sequences = list(self.generate_all_states(max_items))

        if not all_sequences:
            return Fraction(0), []

        chunk_size = max(1, len(all_sequences) // (self.num_processes * 4))
        chunks = [all_sequences[i:i + chunk_size] for i in range(0, len(all_sequences), chunk_size)]

        args = [(chunk, self.capacities, gamma) for chunk in chunks]

        worst_cr = Fraction(0)
        worst_sequence = []

        with multiprocessing.get_context('spawn').Pool(processes=self.num_processes) as pool:
            results = pool.map(_evaluate_sequence_chunk, args)

            for cr, seq in results:
                if cr > worst_cr:
                    worst_cr = cr
                    worst_sequence = seq

        return worst_cr, worst_sequence
