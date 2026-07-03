#   prahari/dsa/phylogenetic_tree.py

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Set
from collections import deque
import logging

logger = logging.getLogger.__name__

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

        return len(self.children) == 
    
class PhyloTree:
    '''
        Build and analyze the tree
    '''