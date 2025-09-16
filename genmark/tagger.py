import spacy
from keybert import KeyBERT
from typing import List, Dict
import openai
import os
import re

nlp = spacy.load("en_core_web_sm")
kw_model = KeyBERT()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

def generate_metadata(content: str, title: str, use_openai: bool = False) -> Dict:
    metadata = {
        "source": "cli-input",
        "title": title,
        "content": content,
        "tags": [],
        "entities": [],
        "category": "General",
        "tone": "Informative",
        "length": classify_length(content)
    }
    
    # Extract entities
    doc = nlp(content)
    entities = set()
    for ent in doc.ents:
        if ent.label_ in ["ORG", "PRODUCT", "PERSON"] and len(ent.text) > 2:
            entities.add(ent.text.strip())
    metadata["entities"] = list(entities)[:15]
    
    # Extract keywords
    keywords = kw_model.extract_keywords(
        content, 
        keyphrase_ngram_range=(1, 2), 
        stop_words='english',
        top_n=10
    )
    metadata["tags"] = [kw[0] for kw in keywords if kw[1] > 0.2][:10]
    
    # Classify content
    metadata["category"] = classify_category(content, metadata["tags"])
    metadata["tone"] = classify_tone(content)
    
    # OpenAI enhancement
    if use_openai and OPENAI_API_KEY:
        metadata = enhance_with_openai(metadata, content)
    
    return metadata

def classify_length(content: str) -> str:
    word_count = len(re.findall(r'\w+', content))
    if word_count < 500:
        return "Short"
    elif word_count < 2000:
        return "Medium"
    else:
        return "Long"

def classify_category(content: str, tags: List[str]) -> str:
    categories = {
        "Technology": ["tech", "software", "computer", "ai", "machine learning"],
        "Business": ["business", "finance", "market", "economy", "startup"],
        "Science": ["science", "research", "physics", "biology", "chemistry"],
        "Health": ["health", "medical", "medicine", "hospital", "doctor"],
        "Politics": ["politics", "government", "election", "law", "policy"],
        "Sports": ["sports", "game", "team", "player", "match"],
        "Entertainment": ["movie", "music", "show", "celebrity", "entertainment"]
    }
    
    for category, keywords in categories.items():
        if any(keyword in tag.lower() for tag in tags for keyword in keywords):
            return category
    
    content_lower = content.lower()
    for category, keywords in categories.items():
        if any(keyword in content_lower for keyword in keywords):
            return category
    
    return "General"

def classify_tone(content: str) -> str:
    tones = {
        "Informative": ["according to", "research shows", "studies indicate"],
        "Opinionated": ["i believe", "in my opinion", "we should", "must"],
        "Promotional": ["buy now", "limited time", "special offer", "discount"],
        "Exploratory": ["could", "might", "potential", "possibility", "future"],
        "Technical": ["algorithm", "implementation", "architecture", "protocol"]
    }
    
    content_lower = content.lower()
    for tone, markers in tones.items():
        if any(marker in content_lower for marker in markers):
            return tone
    
    return "Informative"

def enhance_with_openai(metadata: Dict, content: str) -> Dict:
    try:
        # Enhance tags
        prompt = f"""Analyze this content and suggest 5-10 relevant tags. 
        Current tags: {', '.join(metadata['tags'])}
        Content: {content[:2000]}..."""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": "You suggest relevant tags for content."},
                      {"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=0.3
        )
        enhanced_tags = response.choices[0].message.content.split(", ")
        metadata["tags"] = list(set(metadata["tags"] + enhanced_tags))[:10]
        
        # Enhance category
        prompt = f"""What is the most appropriate category for this content? 
        Current category: {metadata['category']}
        Content: {content[:2000]}...
        Choose from: Technology, Business, Science, Health, Politics, Sports, Entertainment, General"""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": "You classify content into categories."},
                      {"role": "user", "content": prompt}],
            max_tokens=50,
            temperature=0.1
        )
        enhanced_category = response.choices[0].message.content.strip()
        if enhanced_category in ["Technology", "Business", "Science", "Health", "Politics", "Sports", "Entertainment", "General"]:
            metadata["category"] = enhanced_category
        
        # Enhance tone
        prompt = f"""Analyze the tone of this content:
        Current tone: {metadata['tone']}
        Content: {content[:2000]}...
        Suggest one of: Informative, Opinionated, Promotional, Exploratory, Technical"""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": "You analyze content tone."},
                      {"role": "user", "content": prompt}],
            max_tokens=50,
            temperature=0.1
        )
        enhanced_tone = response.choices[0].message.content.strip()
        if enhanced_tone in ["Informative", "Opinionated", "Promotional", "Exploratory", "Technical"]:
            metadata["tone"] = enhanced_tone
            
    except Exception as e:
        print(f"OpenAI enhancement failed: {str(e)}")
    
    return metadata