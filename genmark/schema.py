import json
from datetime import datetime

def generate_json_ld(metadata: dict) -> str:
    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": metadata.get("title", ""),
        "datePublished": datetime.now().isoformat(),
        "keywords": metadata.get("tags", []),
        "articleSection": metadata.get("category", "General"),
        "wordCount": len(metadata.get("content", "").split()),
        "publisher": {
            "@type": "Organization",
            "name": "Genmark AI"
        }
    }
    
    return json.dumps(schema, indent=2)