from setuptools import setup, find_packages

setup(
    name="genmark",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        'newspaper3k>=0.2.8',
        'beautifulsoup4>=4.12.2',
        'pdfminer.six>=20221105',
        'python-docx>=0.8.11',
        'PyMuPDF>=1.22.5',
        'spacy>=3.6.1',
        'keybert>=0.7.0',
        'transformers>=4.33.3',
        'sentence-transformers>=2.2.2',
        'openai>=0.28.0',
        'python-magic>=0.4.27',
        'click>=8.1.3'  # For CLI
    ],
    entry_points={
        'console_scripts': [
            'genmark=genmark.cli:main',
        ],
    },
    python_requires='>=3.8',
)