#   prahari/dsa/phylogenetic_tree.py

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Set
from collections import deque
import logging

logger = logging.getLogger(__name__)


@dataclass
class PhyloNode:
    '''
        Node in phylogenetic tree
    '''

    name: str
    sequence: Optional [str] = None
    mutations: List[str] = field(default_factory=list)
    children: List['PhyloNode'] = field(default_factory=list)
    parent: Optional ['PhyloNode'] = None
    distance: float = 0.0

    def add_child(self, child: 'PhyloNode'):
        '''
            Add descendant
        '''

        child.parent = self
        self.children.append(child)

    def get_lineage(self) -> List[str]:
        '''
            Trace self to root
        '''

        lineage = []
        current = self

        while current:
            lineage.append(current.name)
            current = current.parent

        return lineage[::-1]
    
    def is_leaf(self) -> bool:
        '''
            Chevk if it is a leaf, i.e, has no child
        '''

        return len(self.children) == 0
    
class PhyloTree:
    '''
        Build and analyze the tree
    '''

    @staticmethod
    def build_tree(
            sequences: Dict[str,str],
            reference: str,
            max_samples: int = 50
    ) -> PhyloNode:
        '''
            Build a simple phylogenetic tree using mutation-based distance
            This is a simplified UPGMA-like approach
        '''

        #   Limit samples for performance
        sample_ids = list(sequences.keys())[:max_samples]

        #   calc mutation profiles
        profiles = {}
        for sid in sample_ids:
            seq = sequences[sid].upper()

            muts = []

            for i, (ref_char, seq_char) in enumerate(zip(reference, seq)):
                if ref_char != seq_char:
                    muts.append(f'{i}{ref_char}->{seq_char}')

                profiles[sid] = set(muts)

        #   create root
        root = PhyloNode(name='REFERENCE')

        #   Simple clustering: group by shared mutations
        #   distance matrix + UPGMA not used -> KEEPING FOR LATER

        #   Group samples by mutation count similarity
        grouped = {}

        for sid, muts in profiles.items():
                #   mut. count as simplified distance metric
                #   Jaccard similary in next version

                key = len(muts) // 5 * 5

                if key not in grouped:
                    grouped[key] = []
                    
                grouped[key].append(sid)

        #   build tree
        for group_key, samples in grouped.items():
            #   internal node for each group
            g_node = PhyloNode(
                name=f'CLUSTER_{group_key}',
                distance = group_key * 0.1    #     Simplified dist
            )

            root.add_child(g_node)

            #   add samples as leaves
            for sid in samples:
                leaf = PhyloNode(
                    name = sid,
                    sequence = sequences[sid],
                    mutations = list(profiles[sid]),
                    distance = 0.5  #   leaf dist
                )

                g_node.add_child(leaf)    


        logger.info(f'Built tree with {len(root.children)} clusters')
        return root
    
    @staticmethod
    def find_expanding_clades(
        root: PhyloNode,
        time_window_days: int = 90
    ) -> List[Dict]:
        '''
            BFS traversal for finding clades with many recent samples

            Returns:
                List of dicts with clade info
        '''

        expanding = []
        queue = deque([root])

        while queue:
            node = queue.popleft()

            #   cnt samples in subtree
            total_samples = PhyloTree.count_samples(node)

            #   simple logic:   > 3 samples in cluster == expanding
            if total_samples > 3 and not node.is_leaf():
                expanding.append(
                    {
                        'clade'             : node.name,
                        'size'                : total_samples,
                        'is_leaf'           : node.is_leaf(),
                        'expansion_score'   : total_samples * 0.5   #   Placeholder
                    }
                )

            #   add children to queue
            queue.extend(node.children)

        return sorted(expanding, key=lambda x: x['expansion_score'], reverse=True)

    @staticmethod
    def count_samples(node: PhyloNode) -> int:
        '''
            Count leaf nodes in subtree
        '''

        if node.is_leaf():
            return 1
        
        return sum(PhyloTree.count_samples(child) for child in node.children)

    @staticmethod
    def find_mrca(node1: PhyloNode, node2: PhyloNode) -> Optional [str]:
        '''
            Find most recent common ancestor of 2 nodes

            Returns:
                name of MRCA node, none if not found
        '''

        #   Get lineages
        lineage1 = set(node1.get_lineage())

        #   Traverse node2 till a common ancestor

        current = node2
        while current:
            if current.name in lineage1:
                return current.name
            
            current = current.parent

        return None
