# prahari/core/mutation_analyzer.py

from Bio import SeqIO
from Bio.Seq import Seq
from dataclasses import dataclass
from typing import List, Dict, Tuple
import logging



logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Mutation:
    '''
        For Single mutation
    '''

    position: int
    ref_base: str
    alt_base: str
    gene: str = "intergenic"

    is_synonym: bool = False

    def __str__(self):
        return f"{self.position}{self.ref_base} -> {self.alt_base}({self.gene})"
    

class MutationAnalyzer:
    '''
        Mut detection portion
    '''

    def __init__(self, reference_path: str, annotation_path: str = None):
        self.reference = self.load_reference(reference_path)
        self.annotation = self.load_annotation(annotation_path) if annotation_path else  {}
        logger.info(f'Loaded ref: {len(self.reference)} bases')

    def load_reference(self, path: str) -> Dict:
        '''
            Load ref from FASTA
        '''

        for rec in SeqIO.parse(path, 'fasta'):
            return str(record.seq).upper()
        
        raise ValueError(f'No sequences found in {path}')
    
    def load_annotation(self, path: str) -> Dict:
        '''
            Load GFF annotation
        '''

        #   dummy data
        if 'dengue' in path.lower():
            return {
                'C'     :   (0, 400),
                'prM'   :   (401, 750),
                'E'     :   (751, 2000),
                'NS1'   :   (2001, 3500),
                'NS2A'  :   (3501, 4200),
                'NS2B'  :   (4201, 4600),
                'NS3'   :   (4601, 6800),
                'NS4A'  :   (6801, 7500),
                'NS4B'  :   (7501, 8000),
                'NS5'   :   (8001, 11000)
            }
        
        return {}
    
    def get_gene_at_position(self, position: int) -> str:
        '''
            Map position to gene using annotation
        '''

        for gene, (start, end) in self.annotation.items():
            if start <= position <= end:
                return gene
            
        return 'intergenic'
    
    def analyze_sample(self, sample_seq: str, sample_id: str) -> Tuple[str, List[Mutation]]:
        '''
            Compare sample against reference and return mutations

            Returns:
                sample_id
                Mutations
        '''
        
        sample_seq = sample_seq.upper()
        mutations = []

        #   Lengths should match

        min_len =min(len(self.reference), len(sample_seq))

        for i in range(min_len):
            if sample_seq != self.reference[i]:
                gene = self.get_gene_at_position(i)
                mutation = Mutation(
                    position=i,
                    ref_base=self.reference[i],
                    alt_base=sample_seq[i],
                    gene=gene
                )

                mutations.append(mutation)

        logger.info(f'Found {len(mutations)} mutations in {sample_id}')
        return sample_id, mutations
    
    def analyze_batch(self, sequences: Dict[str, str]) -> Dict[str, List[Mutation]]:
        '''
            Analyze multiple samples

            Args:
                sequences:  Dict[sample_id, sequence_string]

            Returns:
                Dict[sample_id, List[Mutation]]
        '''

        results = {}

        for sample_id, seq in sequences.items():
            _, mutations = self.analyze_sample(seq, sample_id)
            results[sample_id] = mutations
        
        return results
    
    def get_mutation_frequencies(self, results: Dict[str, List[Mutation]]) -> Dict[str, int]:
        '''
            Calc mutation freq across all samples

            Returns:
                Dict[mutation_key, count]
        '''
    
        freq = {}
    
        for mutations in results.values():
            for mut in mutations:
                key = f'{mut.position}{mut.ref_base} -> {mut.alt_base}'
                freq[key] = freq.get(key, 0) + 1

        return dict(sorted(freq.items(), key=lambda x : x[1], reverse=True))

#   Debug
if __name__ == '__main__':
    #   dummy
    ref = "ATCGATCGATCG" * 100
    sample = "ATCGATCGATCG" * 99 + "AAAA"  # Some mutations

    analyzer = MutationAnalyzer('dummy.fasta')