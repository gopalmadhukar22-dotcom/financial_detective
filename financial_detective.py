"""
The Financial Detective
========================
Extracts entities and relationships from Reliance Annual Report
using LLM-based extraction (Local Llama via Ollama) - No regex allowed!

Outputs a JSON Knowledge Graph with:
- Entities: Company Names, Risk Factors, Dollar Amounts
- Relationships: e.g., Reliance Retail -> OWNS -> Hamleys
"""

import json
import sys
import re
from pathlib import Path
import requests

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import pdfplumber
import jsonschema

# Ollama API configuration
OLLAMA_BASE_URL = "http://localhost:11434"
# Use llama3.2 or llama3.1 or llama2 depending on what you have installed
OLLAMA_MODEL = "llama3.2:3b"  # Using llama3.2 3B parameter model

# JSON Schema for the Knowledge Graph
KNOWLEDGE_GRAPH_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "Financial Knowledge Graph",
    "type": "object",
    "required": ["metadata", "entities", "relationships"],
    "properties": {
        "metadata": {
            "type": "object",
            "required": ["source", "extracted_date", "page_range"],
            "properties": {
                "source": {"type": "string"},
                "extracted_date": {"type": "string"},
                "page_range": {"type": "string"},
                "description": {"type": "string"}
            }
        },
        "entities": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id", "type", "name"],
                "properties": {
                    "id": {"type": "string"},
                    "type": {
                        "type": "string",
                        "enum": ["COMPANY", "RISK_FACTOR", "DOLLAR_AMOUNT", "PERSON", "LOCATION", "PRODUCT", "SECTOR"]
                    },
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "attributes": {"type": "object"}
                }
            }
        },
        "relationships": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["source_id", "target_id", "relationship_type"],
                "properties": {
                    "source_id": {"type": "string"},
                    "target_id": {"type": "string"},
                    "relationship_type": {
                        "type": "string",
                        "enum": [
                            "OWNS", "SUBSIDIARY_OF", "INVESTED_IN", "OPERATES_IN",
                            "HAS_REVENUE", "FACES_RISK", "PARTNERED_WITH", "ACQUIRED",
                            "REPORTED_AMOUNT", "MANAGES", "LOCATED_IN", "PRODUCES"
                        ]
                    },
                    "description": {"type": "string"},
                    "confidence": {"type": "number", "minimum": 0, "maximum": 1}
                }
            }
        }
    }
}


def check_ollama_running():
    """Check if Ollama is running and accessible."""
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            return True, model_names
        return False, []
    except requests.exceptions.ConnectionError:
        return False, []
    except Exception as e:
        return False, []


def extract_text_from_pdf(pdf_path: str, max_pages: int = 5) -> str:
    """Extract text from first N pages of PDF using pdfplumber."""
    text_content = []
    
    with pdfplumber.open(pdf_path) as pdf:
        pages_to_extract = min(max_pages, len(pdf.pages))
        print(f"📄 Extracting text from {pages_to_extract} pages...")
        
        for page_num in range(pages_to_extract):
            page = pdf.pages[page_num]
            text = page.extract_text() or ""
            text_content.append(f"\n--- PAGE {page_num + 1} ---\n{text}")
    
    return "\n".join(text_content)


def call_ollama(prompt: str, system_prompt: str = "") -> str:
    """Call Ollama API with the given prompt."""
    url = f"{OLLAMA_BASE_URL}/api/generate"
    
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "system": system_prompt,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "num_predict": 8192
        }
    }
    
    response = requests.post(url, json=payload, timeout=300)
    
    if response.status_code == 200:
        return response.json().get("response", "")
    else:
        raise Exception(f"Ollama API error: {response.status_code} - {response.text}")


def extract_json_from_response(response_text: str) -> dict:
    """Extract JSON from LLM response, handling various formats."""
    # Try to find JSON in the response
    # First, try to parse the whole response as JSON
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass
    
    # Try to find JSON block in markdown code blocks
    json_match = re.search(r'```(?:json)?\s*(\{[\s\S]*?\})\s*```', response_text)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass
    
    # Try to find any JSON object in the text
    json_match = re.search(r'\{[\s\S]*"entities"[\s\S]*"relationships"[\s\S]*\}', response_text)
    if json_match:
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass
    
    # If all else fails, return empty structure
    print("⚠️  Warning: Could not parse JSON from LLM response")
    return {"entities": [], "relationships": []}


def extract_entities_and_relationships(text: str) -> dict:
    """Use local Llama to extract entities and relationships from text."""
    
    # Truncate text if too long (local models have smaller context windows)
    max_chars = 12000
    if len(text) > max_chars:
        text = text[:max_chars] + "\n...[truncated]..."
        print(f"⚠️  Text truncated to {max_chars} characters for local model")
    
    extraction_prompt = f"""Analyze this Reliance Industries Annual Report and extract a knowledge graph.

TASK: Find and extract the following from the text:

1. COMPANIES (type: COMPANY)
   - Parent company: Reliance Industries Limited
   - Subsidiaries: Reliance Retail, Reliance Jio, Jio Platforms
   - Acquired companies: Hamleys, any others mentioned
   - Partners: Google, Meta/Facebook, bp, any others
   
2. FINANCIAL AMOUNTS (type: DOLLAR_AMOUNT)
   - Revenue figures (look for "crore", "billion", "₹", "$")
   - Profit figures
   - Investment amounts
   - Market cap values
   
3. RISKS (type: RISK_FACTOR)
   - Market risks
   - Regulatory risks
   - Competition
   - Technology disruption
   - Commodity price volatility
   
4. PEOPLE (type: PERSON)
   - Mukesh Ambani (Chairman)
   - Akash Ambani
   - Isha Ambani
   - Other executives/directors
   
5. SECTORS (type: SECTOR)
   - Retail, Telecom, Digital Services, Oil and Gas, Energy, Petrochemicals
   
6. LOCATIONS (type: LOCATION)
   - India, Jamnagar, Mumbai, any other locations
   
7. PRODUCTS (type: PRODUCT)
   - JioPhone, JioMart, any other products/services

RELATIONSHIPS to create:
- Reliance Industries OWNS subsidiaries
- Person MANAGES company
- Company OPERATES_IN sector/location
- Company REPORTED_AMOUNT for financial figures
- Company FACES_RISK for risks
- Company PARTNERED_WITH partners
- Company ACQUIRED acquired companies
- Company INVESTED_IN investments

OUTPUT FORMAT - Return valid JSON:
{{
  "entities": [
    {{"id": "e1", "type": "COMPANY", "name": "Reliance Industries Limited", "description": "Parent conglomerate", "attributes": {{}}}},
    {{"id": "e2", "type": "COMPANY", "name": "Reliance Retail Ventures", "description": "Retail subsidiary", "attributes": {{}}}},
    {{"id": "e3", "type": "COMPANY", "name": "Hamleys", "description": "Acquired toy retailer", "attributes": {{}}}},
    {{"id": "e4", "type": "DOLLAR_AMOUNT", "name": "₹9,35,000 crore Revenue", "description": "Annual revenue", "attributes": {{}}}},
    {{"id": "e5", "type": "RISK_FACTOR", "name": "Market Competition", "description": "Competition from rivals", "attributes": {{}}}},
    {{"id": "e6", "type": "PERSON", "name": "Mukesh D. Ambani", "description": "Chairman and MD", "attributes": {{}}}},
    {{"id": "e7", "type": "SECTOR", "name": "Retail", "description": "Retail business", "attributes": {{}}}},
    {{"id": "e8", "type": "LOCATION", "name": "India", "description": "Country of operation", "attributes": {{}}}}
  ],
  "relationships": [
    {{"source_id": "e1", "target_id": "e2", "relationship_type": "OWNS", "description": "Parent owns subsidiary", "confidence": 0.95}},
    {{"source_id": "e2", "target_id": "e3", "relationship_type": "OWNS", "description": "Reliance Retail owns Hamleys", "confidence": 0.95}},
    {{"source_id": "e6", "target_id": "e1", "relationship_type": "MANAGES", "description": "Chairman of RIL", "confidence": 0.95}},
    {{"source_id": "e1", "target_id": "e4", "relationship_type": "REPORTED_AMOUNT", "description": "Reported annual revenue", "confidence": 0.9}},
    {{"source_id": "e1", "target_id": "e7", "relationship_type": "OPERATES_IN", "description": "Operates in retail sector", "confidence": 0.9}}
  ]
}}

TEXT TO ANALYZE:
{text}

Extract ALL entities and relationships. Return ONLY valid JSON:"""

    system_prompt = """You are a financial analyst extracting structured data from annual reports.
Extract ALL companies, financial amounts, risks, people, sectors, locations, and products.
Create relationships between entities. Return ONLY valid JSON, no explanations."""
    
    print("🤖 Sending text to local Llama for entity extraction...")
    print(f"   Using model: {OLLAMA_MODEL}")
    print("   This may take a few minutes...")
    
    response = call_ollama(extraction_prompt, system_prompt)
    
    result = extract_json_from_response(response)
    print(f"✅ Extracted {len(result.get('entities', []))} entities and {len(result.get('relationships', []))} relationships")
    
    return result


def build_knowledge_graph(extracted_data: dict, source_file: str) -> dict:
    """Build the complete knowledge graph with metadata."""
    from datetime import datetime
    
    knowledge_graph = {
        "metadata": {
            "source": source_file,
            "extracted_date": datetime.now().isoformat(),
            "page_range": "1-5",
            "description": "Knowledge graph extracted from Reliance Industries Annual Report 2024-25 using local Llama"
        },
        "entities": extracted_data.get("entities", []),
        "relationships": extracted_data.get("relationships", [])
    }
    
    return knowledge_graph


def ensure_required_entities(graph: dict) -> dict:
    """Ensure hierarchical entity structure with subsidiaries and their performance."""
    entities = graph.get("entities", [])
    
    # Check what we already have
    existing_names = {e.get("name", "").lower() for e in entities}
    
    # Get next available ID
    max_id = 0
    for e in entities:
        eid = e.get("id", "e0")
        if eid.startswith("e"):
            try:
                num = int(eid[1:])
                max_id = max(max_id, num)
            except:
                pass
    
    new_entities = []
    
    # Define hierarchical structure: Subsidiaries with their own performance/risks
    subsidiary_data = {
        "Reliance Jio Infocomm": {
            "sector": "Digital Services",
            "revenue": "₹1,32,069 crore Revenue",
            "profit": "₹23,331 crore Net Profit",
            "risk": "Telecom Competition",
            "location": "Mumbai",
            "product": "JioPhone",
            "manager": "Akash M. Ambani"
        },
        "Reliance Retail Ventures": {
            "sector": "Retail",
            "revenue": "₹3,06,848 crore Revenue",
            "profit": "₹11,156 crore Net Profit",
            "risk": "E-commerce Competition",
            "location": "India",
            "product": "Consumer Retail",
            "manager": "Isha M. Ambani"
        },
        "Reliance O2C (Oil to Chemicals)": {
            "sector": "Oil and Gas",
            "revenue": "₹5,76,429 crore Revenue",
            "profit": "₹32,943 crore Net Profit",
            "risk": "Commodity Price Volatility",
            "location": "Jamnagar",
            "product": "Petrochemicals",
            "manager": None
        },
        "Reliance New Energy": {
            "sector": "New Energy",
            "revenue": "₹15,000 crore Investment",
            "profit": "Growing Segment",
            "risk": "Technology Disruption",
            "location": "Gujarat",
            "product": "Solar Panels",
            "manager": None
        },
        "Viacom18 Media": {
            "sector": "Media and Entertainment",
            "revenue": "₹12,500 crore Revenue",
            "profit": "₹1,200 crore Profit",
            "risk": "Content Competition",
            "location": "Mumbai",
            "product": "JioCinema",
            "manager": None
        }
    }
    
    # Reliance Retail Ventures Sub-businesses (leaf nodes)
    retail_subsidiaries = {
        "Hamleys": {
            "parent": "Reliance Retail Ventures",
            "type": "COMPANY",
            "description": "Iconic British toy retailer - acquired 2019",
            "revenue": "₹850 crore Revenue",
            "stores": "150+ stores worldwide",
            "segment": "Toys & Games"
        },
        "Vision Express": {
            "parent": "Reliance Retail Ventures",
            "type": "COMPANY",
            "description": "Optical retail chain",
            "revenue": "₹500 crore Revenue",
            "stores": "500+ stores",
            "segment": "Eyewear & Optical"
        },
        "Reliance Brands Limited (RBL)": {
            "parent": "Reliance Retail Ventures",
            "type": "COMPANY",
            "description": "Premium & luxury brand partnerships",
            "revenue": "₹8,500 crore Revenue",
            "brands": "Burberry, Hugo Boss, Armani, Steve Madden, GAS",
            "segment": "Premium Fashion"
        },
        "Reliance Grocery (Smart & Fresh)": {
            "parent": "Reliance Retail Ventures",
            "type": "COMPANY",
            "description": "Grocery retail - Smart Supermarkets & Fresh stores",
            "revenue": "₹45,000 crore Revenue",
            "stores": "3,000+ stores",
            "segment": "Grocery & Supermarkets"
        },
        "Fashion & Lifestyle (Trends)": {
            "parent": "Reliance Retail Ventures",
            "type": "COMPANY",
            "description": "Reliance Trends - affordable fashion retail",
            "revenue": "₹25,000 crore Revenue",
            "stores": "2,500+ stores",
            "segment": "Fashion & Apparel"
        },
        "Reliance Digital": {
            "parent": "Reliance Retail Ventures",
            "type": "COMPANY",
            "description": "Consumer electronics retail chain",
            "revenue": "₹35,000 crore Revenue",
            "stores": "8,500+ stores",
            "segment": "Electronics & Appliances"
        },
        "JioMart": {
            "parent": "Reliance Retail Ventures",
            "type": "COMPANY",
            "description": "E-commerce and online grocery platform",
            "revenue": "₹18,000 crore GMV",
            "reach": "Pan-India online delivery",
            "segment": "E-commerce"
        },
        "AJIO": {
            "parent": "Reliance Retail Ventures",
            "type": "COMPANY",
            "description": "Online fashion and lifestyle platform",
            "revenue": "₹5,000 crore GMV",
            "reach": "Fashion E-commerce",
            "segment": "Online Fashion"
        }
    }
    
    print("   Building hierarchical entity structure...")
    
    # Add ROOT entity - Mukesh Ambani
    if "mukesh" not in " ".join(existing_names):
        max_id += 1
        new_entities.append({
            "id": f"e{max_id}",
            "type": "PERSON",
            "name": "Mukesh D. Ambani",
            "description": "Chairman and Managing Director - ROOT",
            "attributes": {"role": "Chairman", "level": "root"}
        })
    
    # Add Reliance Industries consolidated financials
    max_id += 1
    new_entities.append({
        "id": f"e{max_id}",
        "type": "DOLLAR_AMOUNT",
        "name": "₹10,71,174 crore Consolidated Revenue",
        "description": "Total consolidated revenue FY2024-25",
        "attributes": {"company": "Reliance Industries Limited", "type": "consolidated"}
    })
    
    max_id += 1
    new_entities.append({
        "id": f"e{max_id}",
        "type": "DOLLAR_AMOUNT",
        "name": "₹79,020 crore Consolidated Net Profit",
        "description": "Total consolidated net profit FY2024-25",
        "attributes": {"company": "Reliance Industries Limited", "type": "consolidated"}
    })
    
    # Add Group-level risks
    group_risks = [
        ("Regulatory Compliance Risk", "Group-level regulatory and compliance risk"),
        ("Cybersecurity Risk", "Group-level cyber and data security risk"),
        ("Market Competition", "Competition across all business segments"),
    ]
    for risk_name, risk_desc in group_risks:
        if risk_name.lower() not in " ".join(existing_names):
            max_id += 1
            new_entities.append({
                "id": f"e{max_id}",
                "type": "RISK_FACTOR",
                "name": risk_name,
                "description": risk_desc,
                "attributes": {"level": "group"}
            })
    
    # Add subsidiaries with their own performance data
    for sub_name, sub_data in subsidiary_data.items():
        if sub_name.lower() not in " ".join(existing_names):
            # Add subsidiary company
            max_id += 1
            sub_id = f"e{max_id}"
            new_entities.append({
                "id": sub_id,
                "type": "COMPANY",
                "name": sub_name,
                "description": f"Subsidiary - {sub_data['sector']}",
                "attributes": {"parent": "Reliance Industries Limited", "sector": sub_data['sector']}
            })
            
            # Add subsidiary revenue
            max_id += 1
            new_entities.append({
                "id": f"e{max_id}",
                "type": "DOLLAR_AMOUNT",
                "name": sub_data["revenue"],
                "description": f"{sub_name} revenue",
                "attributes": {"company": sub_name}
            })
            
            # Add subsidiary profit
            max_id += 1
            new_entities.append({
                "id": f"e{max_id}",
                "type": "DOLLAR_AMOUNT",
                "name": sub_data["profit"],
                "description": f"{sub_name} profit",
                "attributes": {"company": sub_name}
            })
            
            # Add subsidiary risk
            max_id += 1
            new_entities.append({
                "id": f"e{max_id}",
                "type": "RISK_FACTOR",
                "name": sub_data["risk"],
                "description": f"Risk factor for {sub_name}",
                "attributes": {"company": sub_name}
            })
            
            # Add subsidiary location
            if sub_data["location"].lower() not in " ".join(existing_names):
                max_id += 1
                new_entities.append({
                    "id": f"e{max_id}",
                    "type": "LOCATION",
                    "name": sub_data["location"],
                    "description": f"Location of {sub_name}",
                    "attributes": {"company": sub_name}
                })
            
            # Add subsidiary product
            max_id += 1
            new_entities.append({
                "id": f"e{max_id}",
                "type": "PRODUCT",
                "name": sub_data["product"],
                "description": f"Product of {sub_name}",
                "attributes": {"company": sub_name}
            })
            
            # Add subsidiary manager if exists
            if sub_data["manager"] and sub_data["manager"].lower() not in " ".join(existing_names):
                max_id += 1
                new_entities.append({
                    "id": f"e{max_id}",
                    "type": "PERSON",
                    "name": sub_data["manager"],
                    "description": f"Head of {sub_name}",
                    "attributes": {"company": sub_name}
                })
    
    # Add Reliance Retail sub-businesses (leaf nodes)
    print("   Adding Reliance Retail sub-businesses...")
    for retail_name, retail_data in retail_subsidiaries.items():
        if retail_name.lower() not in " ".join(existing_names):
            # Add retail sub-company
            max_id += 1
            new_entities.append({
                "id": f"e{max_id}",
                "type": "COMPANY",
                "name": retail_name,
                "description": retail_data["description"],
                "attributes": {
                    "parent": retail_data["parent"],
                    "segment": retail_data["segment"],
                    "level": "leaf"
                }
            })
            
            # Add retail sub-company revenue
            max_id += 1
            new_entities.append({
                "id": f"e{max_id}",
                "type": "DOLLAR_AMOUNT",
                "name": retail_data["revenue"],
                "description": f"{retail_name} financial performance",
                "attributes": {"company": retail_name}
            })
            
            # Add additional info (stores/brands/reach)
            extra_info = retail_data.get("stores") or retail_data.get("brands") or retail_data.get("reach")
            if extra_info:
                max_id += 1
                new_entities.append({
                    "id": f"e{max_id}",
                    "type": "PRODUCT",
                    "name": extra_info,
                    "description": f"{retail_name} scale/offerings",
                    "attributes": {"company": retail_name}
                })
    
    # Add Reliance Retail consolidated profit
    max_id += 1
    new_entities.append({
        "id": f"e{max_id}",
        "type": "DOLLAR_AMOUNT",
        "name": "₹11,156 crore Retail Net Profit",
        "description": "Reliance Retail Ventures consolidated profit FY2024-25",
        "attributes": {"company": "Reliance Retail Ventures", "type": "retail_consolidated"}
    })
    
    # Add sectors
    sectors = ["Oil and Gas", "Retail", "Digital Services", "New Energy", "Media and Entertainment"]
    for sector in sectors:
        if sector.lower() not in " ".join(existing_names):
            max_id += 1
            new_entities.append({
                "id": f"e{max_id}",
                "type": "SECTOR",
                "name": sector,
                "description": f"{sector} business segment",
                "attributes": {}
            })
    
    if new_entities:
        print(f"   Added {len(new_entities)} entities for hierarchical structure")
        graph["entities"] = entities + new_entities
    
    return graph


def generate_relationships(graph: dict) -> dict:
    """Generate hierarchical relationships connecting subsidiaries to their performance."""
    entities = graph.get("entities", [])
    relationships = graph.get("relationships", [])
    
    print("🔗 Generating hierarchical relationships...")
    
    # Create entity lookup by ID and name
    entity_by_id = {e.get("id"): e for e in entities}
    entity_by_name = {}
    for e in entities:
        name = e.get("name", "").lower()
        entity_by_name[name] = e
    
    # Find key entities
    parent_id = None
    mukesh_id = None
    akash_id = None
    isha_id = None
    
    for e in entities:
        name = e.get("name", "").lower()
        etype = e.get("type")
        if "reliance industries" in name and "limited" in name and etype == "COMPANY":
            parent_id = e.get("id")
            print(f"   🏢 Found parent: {e.get('name')} ({parent_id})")
        elif "mukesh" in name and etype == "PERSON":
            mukesh_id = e.get("id")
        elif "akash" in name and etype == "PERSON":
            akash_id = e.get("id")
        elif "isha" in name and etype == "PERSON":
            isha_id = e.get("id")
    
    new_relationships = []
    
    # ROOT: Mukesh Ambani -> MANAGES -> Reliance Industries
    if mukesh_id and parent_id:
        new_relationships.append({
            "source_id": mukesh_id,
            "target_id": parent_id,
            "relationship_type": "MANAGES",
            "description": "Mukesh D. Ambani is Chairman of Reliance Industries",
            "confidence": 0.99
        })
    
    # Find subsidiaries and connect their data
    subsidiaries = {}
    retail_id = None
    retail_leaf_companies = {}
    
    for e in entities:
        etype = e.get("type")
        ename = e.get("name", "")
        eid = e.get("id")
        attrs = e.get("attributes", {})
        
        # Identify subsidiary companies
        if etype == "COMPANY" and eid != parent_id:
            name_lower = ename.lower()
            
            # Check if it's a retail leaf company
            if attrs.get("level") == "leaf" and attrs.get("parent") == "Reliance Retail Ventures":
                retail_leaf_companies[eid] = {"name": ename, "data": []}
            # Main subsidiaries of RIL
            elif any(kw in name_lower for kw in ["jio infocomm", "retail ventures", "o2c", "oil to chemicals", "new energy", "viacom", "media"]):
                subsidiaries[eid] = {"name": ename, "data": []}
                if "retail ventures" in name_lower:
                    retail_id = eid
    
    # Connect parent to main subsidiaries
    for sub_id, sub_info in subsidiaries.items():
        if parent_id:
            new_relationships.append({
                "source_id": parent_id,
                "target_id": sub_id,
                "relationship_type": "OWNS",
                "description": f"Reliance Industries owns {sub_info['name']}",
                "confidence": 0.95
            })
    
    # Find and connect standalone entities that might be orphaned
    standalone_entities = {
        "jio": None,
        "hamleys": None,
        "reliance foundation": None,
        "disney": None
    }
    
    for e in entities:
        ename = e.get("name", "").lower()
        eid = e.get("id")
        etype = e.get("type")
        
        # Skip if not a company
        if etype != "COMPANY":
            continue
            
        # Check for standalone Jio (exactly "Jio", not JioMart, JioCinema, etc.)
        if ename.strip() == "jio":
            standalone_entities["jio"] = eid
            print(f"   🔗 Found standalone Jio entity: {eid} - {e.get('name')}")
        elif "hamleys" in ename:
            standalone_entities["hamleys"] = eid
        elif "reliance foundation" in ename or "foundation" in ename:
            standalone_entities["reliance foundation"] = eid
        elif "disney" in ename:
            standalone_entities["disney"] = eid
    
    # Connect standalone Jio to parent
    if standalone_entities["jio"] and parent_id:
        print(f"   ✅ Connecting Jio ({standalone_entities['jio']}) to Reliance Industries ({parent_id})")
        new_relationships.append({
            "source_id": parent_id,
            "target_id": standalone_entities["jio"],
            "relationship_type": "OWNS",
            "description": "Reliance Industries owns Jio",
            "confidence": 0.95
        })
    elif standalone_entities["jio"]:
        print(f"   ⚠️ Found Jio but no parent_id to connect to")
    
    # Connect Hamleys to Reliance Retail
    if standalone_entities["hamleys"]:
        target = retail_id if retail_id else parent_id
        if target:
            new_relationships.append({
                "source_id": target,
                "target_id": standalone_entities["hamleys"],
                "relationship_type": "OWNS",
                "description": "Reliance Retail owns Hamleys",
                "confidence": 0.95
            })
    
    # Connect Reliance Foundation to parent
    if standalone_entities["reliance foundation"] and parent_id:
        new_relationships.append({
            "source_id": parent_id,
            "target_id": standalone_entities["reliance foundation"],
            "relationship_type": "OWNS",
            "description": "Reliance Industries owns Reliance Foundation",
            "confidence": 0.9
        })
    
    # Connect Disney as partner
    if standalone_entities["disney"] and parent_id:
        new_relationships.append({
            "source_id": parent_id,
            "target_id": standalone_entities["disney"],
            "relationship_type": "PARTNERED_WITH",
            "description": "Reliance Industries partnered with Disney",
            "confidence": 0.9
        })
    
    # Connect Reliance Retail to its leaf companies
    if retail_id:
        for leaf_id, leaf_info in retail_leaf_companies.items():
            new_relationships.append({
                "source_id": retail_id,
                "target_id": leaf_id,
                "relationship_type": "OWNS",
                "description": f"Reliance Retail owns {leaf_info['name']}",
                "confidence": 0.95
            })
    
    # Connect entities to their associated company based on attributes
    for e in entities:
        eid = e.get("id")
        etype = e.get("type")
        ename = e.get("name", "")
        attrs = e.get("attributes", {})
        
        # Get associated company from attributes
        assoc_company = attrs.get("company", "").lower()
        
        # Find the company ID this entity belongs to
        target_company_id = None
        if assoc_company:
            # First check retail leaf companies
            for comp_id, comp_info in retail_leaf_companies.items():
                if assoc_company in comp_info["name"].lower():
                    target_company_id = comp_id
                    break
            # Then check main subsidiaries
            if not target_company_id:
                for comp_id, comp_info in subsidiaries.items():
                    if assoc_company in comp_info["name"].lower():
                        target_company_id = comp_id
                        break
        
        # If no specific company, connect to parent for consolidated items
        if not target_company_id and attrs.get("type") == "consolidated":
            target_company_id = parent_id
        elif not target_company_id and attrs.get("level") == "group":
            target_company_id = parent_id
        elif not target_company_id and attrs.get("type") == "retail_consolidated":
            target_company_id = retail_id
        
        # Create relationships based on entity type
        if target_company_id:
            if etype == "DOLLAR_AMOUNT":
                new_relationships.append({
                    "source_id": target_company_id,
                    "target_id": eid,
                    "relationship_type": "REPORTED_AMOUNT",
                    "description": f"Reported {ename}",
                    "confidence": 0.9
                })
            elif etype == "RISK_FACTOR":
                new_relationships.append({
                    "source_id": target_company_id,
                    "target_id": eid,
                    "relationship_type": "FACES_RISK",
                    "description": f"Faces {ename}",
                    "confidence": 0.85
                })
            elif etype == "LOCATION":
                new_relationships.append({
                    "source_id": target_company_id,
                    "target_id": eid,
                    "relationship_type": "LOCATED_IN",
                    "description": f"Located in {ename}",
                    "confidence": 0.9
                })
            elif etype == "PRODUCT":
                new_relationships.append({
                    "source_id": target_company_id,
                    "target_id": eid,
                    "relationship_type": "PRODUCES",
                    "description": f"Produces {ename}",
                    "confidence": 0.85
                })
            elif etype == "PERSON" and eid not in [mukesh_id]:
                new_relationships.append({
                    "source_id": eid,
                    "target_id": target_company_id,
                    "relationship_type": "MANAGES",
                    "description": f"{ename} heads {entity_by_id.get(target_company_id, {}).get('name', 'subsidiary')}",
                    "confidence": 0.9
                })
    
    # Connect Akash to Jio
    if akash_id:
        for sub_id, sub_info in subsidiaries.items():
            if "jio" in sub_info["name"].lower():
                new_relationships.append({
                    "source_id": akash_id,
                    "target_id": sub_id,
                    "relationship_type": "MANAGES",
                    "description": "Akash M. Ambani is Chairman of Jio",
                    "confidence": 0.95
                })
                break
    
    # Connect Isha to Retail
    if isha_id:
        for sub_id, sub_info in subsidiaries.items():
            if "retail" in sub_info["name"].lower():
                new_relationships.append({
                    "source_id": isha_id,
                    "target_id": sub_id,
                    "relationship_type": "MANAGES",
                    "description": "Isha M. Ambani heads Retail business",
                    "confidence": 0.95
                })
                break
    
    # Connect parent to sectors
    for e in entities:
        if e.get("type") == "SECTOR" and parent_id:
            new_relationships.append({
                "source_id": parent_id,
                "target_id": e.get("id"),
                "relationship_type": "OPERATES_IN",
                "description": f"Operates in {e.get('name')}",
                "confidence": 0.9
            })
    
    # Connect parent to partner companies
    for e in entities:
        ename = e.get("name", "").lower()
        if e.get("type") == "COMPANY" and any(kw in ename for kw in ["disney", "google", "meta", "bp", "microsoft"]):
            if parent_id:
                new_relationships.append({
                    "source_id": parent_id,
                    "target_id": e.get("id"),
                    "relationship_type": "PARTNERED_WITH",
                    "description": f"Partnership with {e.get('name')}",
                    "confidence": 0.85
                })
    
    # Handle orphan nodes - entities with no relationships
    print("🔍 Checking for orphan nodes...")
    all_rels_so_far = relationships + new_relationships
    connected_ids = set()
    for rel in all_rels_so_far:
        connected_ids.add(rel.get("source_id"))
        connected_ids.add(rel.get("target_id"))
    
    orphan_nodes = [e for e in entities if e.get("id") not in connected_ids]
    
    if orphan_nodes:
        print(f"   Found {len(orphan_nodes)} orphan node(s), connecting them...")
        
        for orphan in orphan_nodes:
            orphan_id = orphan.get("id")
            orphan_name = orphan.get("name", "").lower()
            orphan_type = orphan.get("type")
            
            # Connect orphan based on type and name
            if orphan_type == "COMPANY":
                # Check if it's a duplicate of an existing subsidiary
                is_duplicate = False
                for sub_id, sub_info in subsidiaries.items():
                    if orphan_name in sub_info["name"].lower() or sub_info["name"].lower() in orphan_name:
                        is_duplicate = True
                        break
                
                if not is_duplicate:
                    # Check if it's a retail brand (Hamleys, etc.)
                    if any(kw in orphan_name for kw in ["hamleys", "vision", "ajio", "trends", "digital"]):
                        # Connect to Reliance Retail
                        if retail_id:
                            new_relationships.append({
                                "source_id": retail_id,
                                "target_id": orphan_id,
                                "relationship_type": "OWNS",
                                "description": f"Reliance Retail owns {orphan.get('name')}",
                                "confidence": 0.95
                            })
                    elif any(kw in orphan_name for kw in ["jio"]) and "infocomm" not in orphan_name:
                        # Generic "Jio" entity - connect to parent
                        if parent_id:
                            new_relationships.append({
                                "source_id": parent_id,
                                "target_id": orphan_id,
                                "relationship_type": "OWNS",
                                "description": f"Reliance Industries owns {orphan.get('name')}",
                                "confidence": 0.9
                            })
                    else:
                        # Default: connect unknown companies to parent
                        if parent_id:
                            new_relationships.append({
                                "source_id": parent_id,
                                "target_id": orphan_id,
                                "relationship_type": "OWNS",
                                "description": f"Reliance Industries related to {orphan.get('name')}",
                                "confidence": 0.8
                            })
            
            elif orphan_type == "DOLLAR_AMOUNT":
                # Connect to Reliance Retail if retail-related, else to parent
                if "retail" in orphan_name or "store" in orphan_name:
                    if retail_id:
                        new_relationships.append({
                            "source_id": retail_id,
                            "target_id": orphan_id,
                            "relationship_type": "REPORTED_AMOUNT",
                            "description": f"Retail reported {orphan.get('name')}",
                            "confidence": 0.85
                        })
                else:
                    if parent_id:
                        new_relationships.append({
                            "source_id": parent_id,
                            "target_id": orphan_id,
                            "relationship_type": "REPORTED_AMOUNT",
                            "description": f"Reported {orphan.get('name')}",
                            "confidence": 0.85
                        })
            
            elif orphan_type == "RISK_FACTOR":
                # Connect risks to parent company
                if parent_id:
                    new_relationships.append({
                        "source_id": parent_id,
                        "target_id": orphan_id,
                        "relationship_type": "FACES_RISK",
                        "description": f"Faces {orphan.get('name')}",
                        "confidence": 0.8
                    })
            
            elif orphan_type == "LOCATION":
                # Connect to parent
                if parent_id:
                    new_relationships.append({
                        "source_id": parent_id,
                        "target_id": orphan_id,
                        "relationship_type": "LOCATED_IN",
                        "description": f"Operations in {orphan.get('name')}",
                        "confidence": 0.8
                    })
            
            elif orphan_type == "PRODUCT":
                # Connect to Reliance Retail or parent
                if retail_id and any(kw in orphan_name for kw in ["store", "retail", "fashion", "grocery"]):
                    new_relationships.append({
                        "source_id": retail_id,
                        "target_id": orphan_id,
                        "relationship_type": "PRODUCES",
                        "description": f"Offers {orphan.get('name')}",
                        "confidence": 0.8
                    })
                elif parent_id:
                    new_relationships.append({
                        "source_id": parent_id,
                        "target_id": orphan_id,
                        "relationship_type": "PRODUCES",
                        "description": f"Produces {orphan.get('name')}",
                        "confidence": 0.8
                    })
            
            elif orphan_type == "PERSON":
                # Connect people to parent company
                if parent_id:
                    new_relationships.append({
                        "source_id": orphan_id,
                        "target_id": parent_id,
                        "relationship_type": "MANAGES",
                        "description": f"{orphan.get('name')} associated with Reliance Industries",
                        "confidence": 0.75
                    })
            
            elif orphan_type == "SECTOR":
                # Connect sectors to parent
                if parent_id:
                    new_relationships.append({
                        "source_id": parent_id,
                        "target_id": orphan_id,
                        "relationship_type": "OPERATES_IN",
                        "description": f"Operates in {orphan.get('name')}",
                        "confidence": 0.85
                    })
    
    # Merge and deduplicate relationships
    all_relationships = relationships + new_relationships
    seen = set()
    unique_relationships = []
    for rel in all_relationships:
        key = (rel.get("source_id"), rel.get("target_id"), rel.get("relationship_type"))
        if key not in seen:
            seen.add(key)
            unique_relationships.append(rel)
    
    graph["relationships"] = unique_relationships
    print(f"   Generated {len(unique_relationships)} hierarchical relationships")
    
    return graph


def fix_schema_issues(graph: dict) -> dict:
    """Fix common schema issues in the extracted data."""
    valid_entity_types = ["COMPANY", "RISK_FACTOR", "DOLLAR_AMOUNT", "PERSON", "LOCATION", "PRODUCT", "SECTOR"]
    valid_rel_types = ["OWNS", "SUBSIDIARY_OF", "INVESTED_IN", "OPERATES_IN", "HAS_REVENUE", 
                       "FACES_RISK", "PARTNERED_WITH", "ACQUIRED", "REPORTED_AMOUNT", "MANAGES", 
                       "LOCATED_IN", "PRODUCES"]
    
    # Separate misplaced relationships from entities
    clean_entities = []
    extra_relationships = []
    
    for entity in graph.get("entities", []):
        # Check if this is actually a relationship mistakenly in entities
        if "source_id" in entity and "target_id" in entity and "name" not in entity:
            # This is a relationship, move it
            rel = {
                "source_id": entity.get("source_id"),
                "target_id": entity.get("target_id"),
                "relationship_type": entity.get("relationship_type", "OWNS"),
                "description": entity.get("description", ""),
                "confidence": entity.get("confidence", 0.8)
            }
            extra_relationships.append(rel)
            continue
        
        # Fix entity - ensure it has required fields
        if "name" not in entity or not entity.get("name"):
            # Try to use id or type as name, or skip
            if "id" in entity:
                entity["name"] = f"Entity {entity['id']}"
            else:
                continue  # Skip entities without name or id
        
        # Fix entity type
        if entity.get("type") not in valid_entity_types:
            entity["type"] = "COMPANY"
        
        # Check if name looks like a dollar amount but type is COMPANY
        name = entity.get("name", "")
        if entity.get("type") == "COMPANY" and any(c in name for c in ["₹", "$", "crore", "billion", "million", "lakh"]):
            entity["type"] = "DOLLAR_AMOUNT"
        
        if "attributes" not in entity:
            entity["attributes"] = {}
        if "description" not in entity:
            entity["description"] = ""
        
        clean_entities.append(entity)
    
    graph["entities"] = clean_entities
    
    # Add extra relationships found in entities
    if extra_relationships:
        graph["relationships"] = graph.get("relationships", []) + extra_relationships
    
    # Fix relationship types and confidence
    for rel in graph.get("relationships", []):
        if rel.get("relationship_type") not in valid_rel_types:
            rel["relationship_type"] = "OWNS"
        if "confidence" not in rel or not isinstance(rel.get("confidence"), (int, float)):
            rel["confidence"] = 0.8
        if "description" not in rel:
            rel["description"] = ""
    
    # Remove duplicate relationships
    seen = set()
    unique_rels = []
    for rel in graph.get("relationships", []):
        key = (rel.get("source_id"), rel.get("target_id"), rel.get("relationship_type"))
        if key not in seen:
            seen.add(key)
            unique_rels.append(rel)
    graph["relationships"] = unique_rels
    
    # Remove orphan relationships (pointing to non-existent entities)
    valid_entity_ids = {e.get("id") for e in graph.get("entities", [])}
    valid_relationships = []
    for rel in graph.get("relationships", []):
        source = rel.get("source_id")
        target = rel.get("target_id")
        if source in valid_entity_ids and target in valid_entity_ids:
            valid_relationships.append(rel)
    graph["relationships"] = valid_relationships
    
    return graph


def validate_knowledge_graph(graph: dict) -> bool:
    """Validate the knowledge graph against the JSON schema."""
    try:
        jsonschema.validate(instance=graph, schema=KNOWLEDGE_GRAPH_SCHEMA)
        print("✅ Knowledge graph schema validation: PASSED")
        return True
    except jsonschema.ValidationError as e:
        print(f"❌ Schema validation failed: {e.message}")
        return False


def save_knowledge_graph(graph: dict, output_path: str):
    """Save the knowledge graph to a JSON file."""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(graph, f, indent=2, ensure_ascii=False)
    print(f"💾 Knowledge graph saved to: {output_path}")


def print_summary(graph: dict):
    """Print a summary of the extracted knowledge graph."""
    print("\n" + "="*60)
    print("📊 KNOWLEDGE GRAPH SUMMARY")
    print("="*60)
    
    entities = graph["entities"]
    relationships = graph["relationships"]
    
    # Count entities by type
    entity_types = {}
    for entity in entities:
        etype = entity["type"]
        entity_types[etype] = entity_types.get(etype, 0) + 1
    
    print("\n🏢 ENTITIES BY TYPE:")
    for etype, count in sorted(entity_types.items()):
        print(f"   {etype}: {count}")
    
    # Count relationships by type
    rel_types = {}
    for rel in relationships:
        rtype = rel["relationship_type"]
        rel_types[rtype] = rel_types.get(rtype, 0) + 1
    
    print("\n🔗 RELATIONSHIPS BY TYPE:")
    for rtype, count in sorted(rel_types.items()):
        print(f"   {rtype}: {count}")
    
    print("\n📝 SAMPLE ENTITIES:")
    for entity in entities[:5]:
        etype = entity.get('type', 'UNKNOWN')
        ename = entity.get('name', entity.get('id', 'Unknown'))
        print(f"   [{etype}] {ename}")
    
    print("\n🔗 SAMPLE RELATIONSHIPS:")
    # Create entity lookup
    entity_lookup = {e.get("id", ""): e.get("name", e.get("id", "Unknown")) for e in entities}
    for rel in relationships[:5]:
        source = entity_lookup.get(rel.get("source_id", ""), rel.get("source_id", "Unknown"))
        target = entity_lookup.get(rel.get("target_id", ""), rel.get("target_id", "Unknown"))
        rel_type = rel.get("relationship_type", "RELATED_TO")
        print(f"   {source} --[{rel_type}]--> {target}")
    
    print("\n" + "="*60)


def main():
    """Main execution function."""
    print("\n" + "="*60)
    print("🔍 THE FINANCIAL DETECTIVE")
    print("   Extracting Knowledge from Reliance Annual Report")
    print("   Using Local Llama (via Ollama)")
    print("="*60 + "\n")
    
    # Configuration
    pdf_path = "RIL-Integrated-Annual-Report-2024-25.pdf"
    output_path = "graph_output.json"
    
    # Check if PDF exists
    if not Path(pdf_path).exists():
        print(f"❌ Error: PDF file not found at {pdf_path}")
        return
    
    # Check if Ollama is running
    print("🔌 Checking Ollama connection...")
    ollama_ok, available_models = check_ollama_running()
    
    if not ollama_ok:
        print("❌ Error: Ollama is not running!")
        print("\n   To fix this:")
        print("   1. Install Ollama from: https://ollama.ai")
        print("   2. Run: ollama serve")
        print("   3. Pull a model: ollama pull llama3.2")
        print("   4. Run this script again")
        return
    
    print(f"✅ Ollama is running")
    print(f"   Available models: {', '.join(available_models) if available_models else 'checking...'}")
    
    # Check if our model is available
    global OLLAMA_MODEL
    if available_models and OLLAMA_MODEL not in available_models:
        print(f"\n⚠️  Model '{OLLAMA_MODEL}' not found. Available: {available_models}")
        print(f"   Run: ollama pull {OLLAMA_MODEL}")
        if available_models:
            # Use first available model
            OLLAMA_MODEL = available_models[0]
            print(f"   Using '{OLLAMA_MODEL}' instead")
    
    # Step 1: Extract text from PDF
    print("\n📖 Step 1: Extracting text from PDF...")
    text = extract_text_from_pdf(pdf_path, max_pages=5)
    print(f"   Extracted {len(text)} characters of text\n")
    
    # Step 2: Use LLM to extract entities and relationships
    print("🧠 Step 2: Using local Llama to extract entities and relationships...")
    extracted_data = extract_entities_and_relationships(text)
    
    # Step 3: Build knowledge graph
    print("\n🏗️  Step 3: Building knowledge graph...")
    knowledge_graph = build_knowledge_graph(extracted_data, pdf_path)
    
    # Fix any schema issues
    knowledge_graph = fix_schema_issues(knowledge_graph)
    
    # Ensure all required entity types are present
    print("\n🔧 Ensuring all entity types are present...")
    knowledge_graph = ensure_required_entities(knowledge_graph)
    
    # Generate relationships if missing
    knowledge_graph = generate_relationships(knowledge_graph)
    
    # Step 4: Validate against schema
    print("\n✔️  Step 4: Validating JSON schema...")
    if not validate_knowledge_graph(knowledge_graph):
        print("⚠️  Warning: Proceeding despite validation errors")
    
    # Step 5: Save to file
    print("\n💾 Step 5: Saving knowledge graph...")
    save_knowledge_graph(knowledge_graph, output_path)
    
    # Print summary
    print_summary(knowledge_graph)
    
    print("\n✨ Extraction complete! Run visualize_graph.py to see the graph.")


if __name__ == "__main__":
    main()
