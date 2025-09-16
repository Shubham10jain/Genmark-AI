from newspaper import Article
import pdfminer.high_level
import docx
import os
from bs4 import BeautifulSoup
import requests
from typing import Tuple
import mimetypes


def extract_content(source: str, is_url: bool = True) -> Tuple[str, str]:
    """Extract content from either a URL or file path."""
    if is_url:
        return extract_from_url(source)
    else:
        return extract_from_file(source)

def extract_from_url(url: str) -> Tuple[str, str]:
    try:
        article = Article(url)
        article.download()
        article.parse()
        return article.text, article.title
    except Exception as e:
        # Fallback to BeautifulSoup if newspaper3k fails
        try:
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            title = soup.title.string if soup.title else "Untitled"
            
            for element in soup(['script', 'style', 'nav', 'footer']):
                element.decompose()
            
            text = ' '.join(soup.stripped_strings)
            return text, title
        except Exception as e:
            raise Exception(f"Failed to extract content from URL: {str(e)}")

def extract_from_file(filepath: str) -> Tuple[str, str]:
    """Extract content from file using extension-based detection"""
    # Get file extension
    ext = os.path.splitext(filepath)[1].lower()
    
    # Map extensions to handlers
    if ext == '.pdf':
        return extract_from_pdf(filepath)
    elif ext == '.txt':
        return extract_from_txt(filepath)
    elif ext == '.docx':
        return extract_from_docx(filepath)
    else:
        # Try mimetypes as fallback
        file_type = mimetypes.guess_type(filepath)[0]
        if file_type == 'application/pdf':
            return extract_from_pdf(filepath)
        elif file_type == 'text/plain':
            return extract_from_txt(filepath)
        elif file_type in ('application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                         'application/msword'):
            return extract_from_docx(filepath)
        else:
            raise ValueError(f"Unsupported file type: {ext or file_type}")

def extract_from_pdf(filepath: str) -> Tuple[str, str]:
    try:
        text = pdfminer.high_level.extract_text(filepath)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        title = lines[0] if lines else "Untitled"
        return text, title
    except Exception as e:
        raise Exception(f"Failed to extract PDF content: {str(e)}")

def extract_from_txt(filepath: str) -> Tuple[str, str]:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        title = lines[0] if lines else "Untitled"
        return text, title
    except Exception as e:
        raise Exception(f"Failed to extract text file content: {str(e)}")

def extract_from_docx(filepath: str) -> Tuple[str, str]:
    try:
        doc = docx.Document(filepath)
        text = '\n'.join([para.text for para in doc.paragraphs if para.text])
        title = next((para.text for para in doc.paragraphs if para.text), "Untitled")
        return text, title
    except Exception as e:
        raise Exception(f"Failed to extract DOCX content: {str(e)}")