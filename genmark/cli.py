import click
from pathlib import Path
from .extractor import extract_content
from .tagger import generate_metadata
from .schema import generate_json_ld
import json
import sys

@click.command()
@click.argument('input_source')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
@click.option('--format', '-f', type=click.Choice(['json', 'json-ld']), default='json', help='Output format')
@click.option('--use-openai', is_flag=True, help='Use OpenAI for enhancement')
def main(input_source, output, format, use_openai):
    """Genmark AI Metadata Tagging CLI
    INPUT_SOURCE can be either a URL or file path.
    """
    try:
        is_url = False
        if input_source.startswith(('http://', 'https://')):
            is_url = True
        elif not Path(input_source).exists():
            click.echo(f"Error: File not found - {input_source}", err=True)
            sys.exit(1)
        
        # Extract content
        content, title = extract_content(input_source, is_url)
        
        # Generate metadata
        metadata = generate_metadata(content, title, use_openai=use_openai)
        metadata['source'] = input_source
        
        # Add structured data if requested
        if format == 'json-ld':
            metadata['structured_data'] = generate_json_ld(metadata)
        
        # Prepare output
        output_data = json.dumps(metadata, indent=2)
        
        # Write to file or stdout
        if output:
            with open(output, 'w') as f:
                f.write(output_data)
            click.echo(f"Results saved to {output}")
        else:
            click.echo(output_data)
            
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)

if __name__ == '__main__':
    main()