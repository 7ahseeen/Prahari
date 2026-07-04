#   prahari/dsa/mutation_graph.py

import networkx as nx
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

class MutationGraph:
    '''
        nodes = samples, edges = shared mutations
    '''

    def __init__(self):
        self.graph = nx.Graph()
        self.mutation_to_samples = defaultdict(list)    #   fast lookup

    def add_sample(self, sample_id: str, mutations: List):
        '''
            add sample with its mutations

            Args:
                sample_id: Unique sample identifier
                mutations: List of Mutation objects
        '''

        mutation_keys = []

        for mut in mutations:
            key = f'{mut.position}{mut.ref_base} -> {mut.alt_base}'

            mutation_keys.append(key)
            self.mutation_to_samples[key].append(sample_id)

        #   Store mutations as node attribute
        self.graph.add_node(sample_id, mutations= set(mutation_keys), label = sample_id)