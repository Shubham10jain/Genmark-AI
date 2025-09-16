Genmark Inc. Confidential


Setup and Run Instructions

   Setup Instructions
   Step 1(Create and activate a virtual environment): 
      python -m venv venv
      source venv/bin/activate 

   Step 2(Install dependencies): 
      pip3 install -r requirements.txt
      pip3 install tf-keras
      python -m spacy download en_core_web_sm

   Step 3(Install the package in development mode):
      pip install -e .

   Run Instructions
   genmark <input_source>

      1. Analyze a webpage:
         Example -> genmark https://en.wikipedia.org/wiki/Artificial_intelligence

      2. Analyze a document and save output:
         Example -> genmark document.pdf -o output.json

      3. Use OpenAI enhancement (requires API key):
         Example ->
            export OPENAI_API_KEY='your-api-key'
            genmark input.txt --use-openai

Libraries Used:
   newspaper3k
   beautifulsoup4
   pdfminer.six
   python-docx
   PyMuPDF
   spacy
   keybert
   transformers
   sentence-transformers
   openai
   click


What I'd improve with more time
   Better handling of complex web pages
   Support for more document formats
   Caching of results
   Authentication for API usage
   Docker containerization