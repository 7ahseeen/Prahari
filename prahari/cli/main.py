# prahari/cli/main.py

import typer
from pathlib import Path
from typing import Optional
import logging
import json
import yaml

from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

#   Customs
from ..core.mutation_analyzer import MutationAnalyzer
from ..dsa.phylogenetic_tree import PhyloTree
from ..dsa.mutation_graph import MutationGraph, visualize_graph


app = typer.Typer(
    name='Prahari',
    help='Genomic Surveillance for Dengue',
    add_completion=False
)

console = Console
logger = logging.getLogger(__name__)

@app.command()
def analyze(
    data_dir    :   Path = typer.Argument(..., help='Directory with FASTA files'),
    reference   :   Path = typer.Option(..., 'Reference genome FASTA file'),
    annotation  :   Optional[Path] = typer.Option(None, help='GFF annotation file'),
    pathogen    :   str = typer.Option('dengue', help='Pathogen type: Dengue | Zika' ),
    max_samples :   int =  typer.Option(50, help='max samples to process'),
    output      :   Path = typer.Option('reports', help='Output directory')
):
    '''
        Analyze viral seq and detect mutations

        Example:
            prahari analyze data/ --reference ref.fasta
    '''

    console.print('[bold green Prahari - Genomic Surveillance Tool [/bold green]')
    console.print(f'Pathogen\t: {pathogen}', style='cyan')
    console.print(f'Data directory\t: {data_dir}', style='cyan')

    #1   L0ad seq
    with Progress(
        SpinnerColumn(),
        TextColumn('[progress.description]{task.description}'),
        console=console
    ) as progress:
        task = progress.add_task('Loading sequences...', total=None)

        sequences = {}
        for fasta_path in Path(data_dir).glob('*.fasta'):
            for record in SeqIO.parse(fasta_path, 'fasta'):
                if len(sequences) == max_samples:
                    break

                sequences[record.id] = str(record.seq)

        progress.update(task, completed=True)

    console.print(f'Loaded {len(sequences)} sequences', style='green')


    #2  Analyze mutations
    with Progress(console=console) as progress:
        task = progress.add_task('Analyzing mutations...', total=len(sequences))

        analyzer = MutationAnalyzer(str(reference), str(annotation) if annotation else None)
        results = analyzer.analyze_batch(sequences)
        frequenceis = analyzer.get_mutation_frequencies(results)

        progress.update(task, completed=len(sequences))

    console.print(f'Found\t: {len(frequenceis)} unique mutations', style='green')

    #3  Build Phylo tree
    with Progress(console=console) as progress:
        task = progress.add_task('Building phylogenetic tree...', total=None)
        root = PhyloTree.build_tree(
            sequences,
            analyzer.reference,
            max_samples=max_samples
        )

        clades = PhyloTree.find_expanding_clades(root)
        progress.update(task, completed=True)

    console.print(f'Found\t: {lenI(clades)} potential clades', style='green')

    #4  Build mutation graph
    with Progress(console=console) as progress:
        task = progress.add_task('Building mutation graph...', total=None)

        graph = MutationGraph()

        for sample_idk, mutations in results.items():
            graph.add_sample(sample_id, mutations)
        graph.build_edges(threshold=2)

        hubs = graph.find_hubs(top_n=5)
        communities = graph.find_communities()
        stats = graph.get_statistics()

        progress.update(task, completed=True)

    console.print(f'Built graph with {stats["nodes"]} nodes, {stats["edges"]} edges', style='green')

    