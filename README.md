# 🔍 The Financial Detective

A Python project that extracts entities and relationships from the Reliance Industries Annual Report using **local Llama** (via Ollama) - no API key required!

## Features

- **No Regex**: Uses local Llama for intelligent entity and relationship extraction
- **No API Key Required**: Runs entirely locally with Ollama
- **Structured Output**: Valid JSON Knowledge Graph with schema validation
- **Multiple Visualizations**: 
  - Static PNG image (NetworkX + Matplotlib)
  - Interactive HTML (PyVis)
  - Mermaid chart (Markdown)

## Prerequisites

### 1. Install Ollama

Download and install Ollama from: https://ollama.ai

### 2. Pull a Llama Model

```bash
# Recommended models (choose one):
ollama pull llama3.2        # Best for this task (3B parameters)
ollama pull llama3.1        # Larger, more capable
ollama pull llama2          # Older but stable
```

### 3. Start Ollama

```bash
ollama serve
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Step 1: Ensure Ollama is Running

```bash
ollama serve
```

### Step 2: Run the Extraction Script

```bash
python financial_detective.py
```

This will:
1. Extract text from the first 5 pages of the PDF
2. Use local Llama to extract entities and relationships
3. Validate the JSON against the schema
4. Save to `graph_output.json`

### Step 3: Generate Visualizations

```bash
python visualize_graph.py
```

This creates:
- `knowledge_graph.png` - Static image
- `knowledge_graph.html` - Interactive graph (open in browser)
- `knowledge_graph.md` - Mermaid chart

## Entity Types Extracted

| Type | Description | Color |
|------|-------------|-------|
| COMPANY | Company names, subsidiaries, partners | 🔴 Coral Red |
| RISK_FACTOR | Business risks, challenges, threats | 🟡 Yellow |
| DOLLAR_AMOUNT | Financial figures, revenues, investments | 🔵 Teal |
| PERSON | Executives, board members | 🟢 Mint |
| LOCATION | Countries, cities, regions | 🌿 Light Green |
| PRODUCT | Products, services, brands | 🟣 Plum |
| SECTOR | Industry sectors, business verticals | 🔷 Sky Blue |

## Relationship Types

- `OWNS` - Company A owns Company B
- `SUBSIDIARY_OF` - Company A is subsidiary of Company B
- `INVESTED_IN` - Company invested amount in something
- `OPERATES_IN` - Company operates in location/sector
- `HAS_REVENUE` - Company has specific revenue amount
- `FACES_RISK` - Company faces specific risk
- `PARTNERED_WITH` - Partnership between companies
- `ACQUIRED` - Company acquired another company
- `REPORTED_AMOUNT` - Entity reported/achieved amount
- `MANAGES` - Person manages company
- `LOCATED_IN` - Company/entity located in place
- `PRODUCES` - Company produces product

## Output Files

| File | Description |
|------|-------------|
| `graph_output.json` | The extracted knowledge graph in JSON format |
| `knowledge_graph.png` | Static visualization of the graph |
| `knowledge_graph.html` | Interactive HTML visualization |
| `knowledge_graph.md` | Mermaid chart in Markdown format |

## Configuration

To change the Ollama model, edit `financial_detective.py`:

```python
OLLAMA_MODEL = "llama3.2"  # Change to your preferred model
```

## Troubleshooting

### Ollama not running
```bash
# Start Ollama service
ollama serve
```

### Model not found
```bash
# Pull the model
ollama pull llama3.2
```

### Slow extraction
- Local LLMs can take 2-5 minutes depending on your hardware
- Consider using a smaller model like `llama3.2` (3B parameters)
- GPU acceleration significantly improves speed

## Requirements

- Python 3.8+
- Ollama installed and running
- A Llama model pulled (llama3.2 recommended)
- Dependencies in `requirements.txt`

## License

MIT License
