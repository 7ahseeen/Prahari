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

        logger.info(f'Added sample {sample_id} with {len(mutation_keys)} mutations')
        
        if len(mutation_keys) > 0:
            logger.debug(f'  Mutations: {mutation_keys[:5]}...')


    def build_edges(self, threshold: int = 2):
        '''
            Connect samples if they share >= threshold mutations

            - Creates edges in the graph
        '''
        

        nodes = list(self.graph.nodes(data=True))

        logger.info(f'Building edges for {len(nodes)} nodes with threshold {threshold}')
                    
        if len(nodes) < 2:
            logger.warning('Not enough nodes to build edges')
            return

        for i in range(len(nodes)):
            id1, data1 = nodes[i]
            muts1 = data1.get('mutations', set())

            for j in range(i+1, len(nodes)):
                id2, data2 = nodes[j]
                muts2 = data2.get('mutations', set())

                #   Find shared mutations

                shared = muts1.intersection(muts2)
                shared_count = len(shared)

                if shared_count >= threshold:
                    self.graph.add_edge(
                        id1, id2, weight=shared_count, shared_mutations=list(shared)
                    )

        logger.info(f'Build graph with {self.graph.number_of_nodes()} nodes,'
                    f'{self.graph.number_of_edges()} edges')
            

    def get_centrality(self) -> Dict[str, float]:
        '''
            Calc degree centrality for all nodes

            Higher centralit = more connected = potential hub
        '''

        return nx.degree_centrality(self.graph)
        
    def find_hubs(self, top_n: int = 5) -> List[Dict]:
        '''
            Find top N hub nodes (highest degree centrality)

            Returns:
                List of dicts with sample_id and centrality score 
        '''

        centrality = self.get_centrality()
        sorted_nodes = sorted(centrality.items(), key= lambda x: x[1], reverse=True)

        hubs = []

        for sample_id, score in sorted_nodes[:top_n]:
            hubs.append(
                {
                    'sample'        : sample_id,
                    'centrality'    : score,
                    'connections'   : list(self.graph.neighbors(sample_id)),
                    'degree'        : self.graph.degree(sample_id)
                }   
            )

        return hubs
    
    
    
    def find_communities(self) -> Dict[int, List[str]]:
        '''
            Louvain algoritm to find communities (clusters)
        
            Returns:
                Dict[community-id, list-of_samples]
        '''

        try:
            import community as community_louvain
            
            partition = community_louvain.best_partition(self.graph)

            communities = defaultdict(list)

            for sample_id, comm_id in partition.items():
                communities[comm_id].append(sample_id)

            return dict(communities)
        
        except ImportError:
            logger.warning('Python-louvain not installed. Using connected components.')

            #   Fallback to connected components

            communities = {}

            for i, component in enumerate(nx.connected_components(self.graph)):
                communities[i] = list(component)

            return communities
        
    def shortest_path(self, source: str, target: str) -> Optional[List[str]]:
        '''
            Find shortest path using Dijkstra's algo

            Returns:
                List of nodes in path; none if exitsts
        '''

        try:
            path = nx.shortest_path(
                self.graph,
                source=source,
                target=target,
                weight='weight'
            )

            return path
        
        except (nx.NetworkXNoPath, nx.NodeNotFound, nx.NetworkXError):
            return None

    def get_statistics(self) -> Dict:
        '''
            Get graph stats
        '''
        # Calculate average clustering safely
        try:
            avg_clustering = nx.average_clustering(self.graph)
        except ZeroDivisionError:
            avg_clustering = 0.0
        
        return {
            'nodes': self.graph.number_of_nodes(),
            'edges': self.graph.number_of_edges(),
            'density': nx.density(self.graph),
            'components': nx.number_connected_components(self.graph),
            'avg_clustering': avg_clustering
        }

    @staticmethod
    def visualize_graph(mutation_graph: 'MutationGraph', output_path: str = 'graph.png'):
        '''
            Simple visualization using matplotlib
        '''

        import matplotlib
        from matplotlib import pyplot as plt

        G = mutation_graph.graph
        plt.figure(figsize=(12,8))

        pos = nx.spring_layout(G, k=2, iterations=50)
        nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=500, font_size=8, font_weight='bold')

        plt.title('Mutation Sharing Network')
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
