# prahari/cli/main.py

import typer
from pathlib import Path
from typing import Optional
import logging
import json
import yaml
from Bio import SeqIO

from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

#   Customs
from ..core.mutation_analyzer import MutationAnalyzer
from ..dsa.phylogenetic_tree import PhyloTree
from ..dsa.mutation_graph import MutationGraph


app = typer.Typer(
    name='Prahari',
    help='Genomic Surveillance for Dengue',
    add_completion=False
)

console = Console()
logger = logging.getLogger(__name__)

@app.command()
def analyze(
    data_dir    :   Path = typer.Argument(..., help='Directory with FASTA files'),
    reference   :   Path = typer.Option(..., help='[bold green] Prahari - Reference genome FASTA file'),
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

    console.print('[bold green] Prahari - Genomic Surveillance Tool [/bold green]')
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

        #   Check if data_dir exists and is a directory
        data_path = Path(data_dir)
        if not data_path.exists():
            console.print(f'[red]Error: Directory {data_dir} does not exist![/red]')
            raise typer.Exit(1)
        
        #   Recursively find all .fasta and .fa files
        fasta_files = list(data_path.rglob('*.fasta')) + list(data_path.rglob('*.fa'))
        
        if not fasta_files:
            console.print(f'[red]Error: No .fasta or .fa files found in {data_dir}![/red]')
            console.print(f'[yellow]Searching in: {data_path.absolute()}[/yellow]')
            raise typer.Exit(1)
        
        console.print(f'[cyan]Found {len(fasta_files)} FASTA files[/cyan]')
    
        for fasta_path in fasta_files:
            for record in SeqIO.parse(fasta_path, 'fasta'):
                if len(sequences) >= max_samples:
                    break
                sequences[record.id] = str(record.seq)
            if len(sequences) >= max_samples:
                break

        progress.update(task, completed=True)

    console.print(f'Loaded {len(sequences)} sequences', style='green')


    #2  Analyze mutations
    with Progress(console=console) as progress:
        task = progress.add_task('Analyzing mutations...', total=len(sequences))

        analyzer = MutationAnalyzer(str(reference), str(annotation) if annotation else None)
        results = analyzer.analyze_batch(sequences)
        frequencies = analyzer.get_mutation_frequencies(results)

        progress.update(task, completed=len(sequences))

    console.print(f'Found\t: {len(frequencies)} unique mutations', style='green')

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

    console.print(f'Found\t: {len(clades)} potential clades', style='green')

    #4  Build mutation graph
    with Progress(console=console) as progress:
        task = progress.add_task('Building mutation graph...', total=None)

        graph = MutationGraph()

        for sample_id, mutations in results.items():
            graph.add_sample(sample_id, mutations)
        graph.build_edges(threshold=2)

        hubs = graph.find_hubs(top_n=5)
        communities = graph.find_communities()
        stats = graph.get_statistics()

        progress.update(task, completed=True)

    console.print(f'Built graph with {stats["nodes"]} nodes, {stats["edges"]} edges', style='green')

    #5  Generate reports
    output_path = Path(output)
    output_path.mkdir(parents=True, exist_ok=True)

    # save mutation freq
    with open(output_path / 'frequenceis.json', 'w') as f:
        json.dump(frequencies, f, indent=2)

    # sae graph stats
    with open(output_path / 'graph_stats.json', 'w') as f:
        json.dump(stats, f, indent=2)

    # save hub info
    with open(output_path / 'hubs.json', 'w') as f:
        json.dump(hubs, f, indent=2)

    # visualize graph
    MutationGraph.visualize_graph(graph, str(output_path / 'mutations_network.png'))

    #6  Display summary
    console.print('\n[bold]MUTATION SUMMARY[/bold]')

    table = Table(show_header=True, header_style='bold magenta')
    table.add_column('Position', style='cyan')
    table.add_column('Mutation', style='yellow')
    table.add_column('Frequency', style='green')

    for i, (mut, freq) in list(enumerate(frequencies.items()))[:10]:
        table.add_row(
            mut.split('->')[0],
            mut,
            f'{freq} / {len(sequences)} ({freq / len(sequences) * 100 :.1f}%)'
        )

    console.print(table)

    #7  DSA Analysis summary
    console.print('\n[bold] DNA ANALYSIS RESULTS[/bold]')
    console.print(f'[cyan]Tree Analysis:[/cyan] {len(clades)} clades detected')
    console.print(f'[cyan]Graph Analysis:[/cyan] {stats["nodes"]} nodes, {stats["edges"]} edges.')
    console.print(f'[cyan]Community Detection:[/cyan] {len(communities)} communities found.')

    if hubs:
        console.print('\n[bold yellow] Top Mutation Hubs:[/bold yellow]')

        for hub in hubs:
            console.print(f'{hub["sample"]} : {hub["degree"]} connections')

    console.print(f'\n[bold green] Analysis complete! [/bold green]')
    console.print(f'Reports saved to: {output_path}')

@app.command()
def version():
    '''
        Show version info
    '''

    console.print('[bold] Prahari v0.1.0[/bold]')
    console.print('Genomic Surveillance for Dengue and Zika')

def main():
    app()

if __name__ == "__main__":
    main()