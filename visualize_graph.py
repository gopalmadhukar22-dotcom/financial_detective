"""
Knowledge Graph Visualizer
===========================
Creates visual representations of the extracted knowledge graph using:
1. NetworkX + Matplotlib (static image)
2. PyVis (interactive HTML)
3. Mermaid chart (markdown format)
"""

import json
import sys
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


# Color scheme for different entity types
ENTITY_COLORS = {
    "COMPANY": "#FF6B6B",       # Coral Red
    "RISK_FACTOR": "#FFE66D",   # Yellow
    "DOLLAR_AMOUNT": "#1E3A8A", # Navy Blue
    "PERSON": "#95E1D3",        # Mint
    "LOCATION": "#A8E6CF",      # Light Green
    "PRODUCT": "#DDA0DD",       # Plum
    "SECTOR": "#87CEEB"         # Sky Blue
}

# Relationship colors
RELATIONSHIP_COLORS = {
    "OWNS": "#E74C3C",
    "SUBSIDIARY_OF": "#9B59B6",
    "INVESTED_IN": "#3498DB",
    "OPERATES_IN": "#2ECC71",
    "HAS_REVENUE": "#F39C12",
    "FACES_RISK": "#E67E22",
    "PARTNERED_WITH": "#1ABC9C",
    "ACQUIRED": "#C0392B",
    "REPORTED_AMOUNT": "#16A085",
    "MANAGES": "#8E44AD",
    "LOCATED_IN": "#27AE60",
    "PRODUCES": "#D35400"
}


def load_knowledge_graph(filepath: str) -> dict:
    """Load the knowledge graph from JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def create_networkx_graph(knowledge_graph: dict) -> nx.DiGraph:
    """Create a NetworkX directed graph from the knowledge graph."""
    G = nx.DiGraph()
    
    # Add nodes (entities)
    for entity in knowledge_graph["entities"]:
        G.add_node(
            entity["id"],
            label=entity["name"][:25] + "..." if len(entity["name"]) > 25 else entity["name"],
            full_name=entity["name"],
            entity_type=entity["type"],
            color=ENTITY_COLORS.get(entity["type"], "#CCCCCC")
        )
    
    # Add edges (relationships)
    for rel in knowledge_graph["relationships"]:
        G.add_edge(
            rel["source_id"],
            rel["target_id"],
            relationship=rel["relationship_type"],
            color=RELATIONSHIP_COLORS.get(rel["relationship_type"], "#666666"),
            confidence=rel.get("confidence", 0.5)
        )
    
    return G


def visualize_with_matplotlib(G: nx.DiGraph, output_path: str = "knowledge_graph.png"):
    """Create a static visualization using matplotlib."""
    print("📊 Creating NetworkX visualization...")
    
    # Create figure with dark background for contrast
    fig, ax = plt.subplots(1, 1, figsize=(20, 16), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    
    # Use spring layout for better distribution
    pos = nx.spring_layout(G, k=3, iterations=50, seed=42)
    
    # Get node colors and labels
    node_colors = [G.nodes[node].get('color', '#CCCCCC') for node in G.nodes()]
    labels = {node: G.nodes[node].get('label', node) for node in G.nodes()}
    
    # Draw edges with different colors
    edge_colors = [G.edges[edge].get('color', '#666666') for edge in G.edges()]
    
    # Draw the graph
    nx.draw_networkx_edges(
        G, pos, ax=ax,
        edge_color=edge_colors,
        alpha=0.6,
        arrows=True,
        arrowsize=15,
        width=2,
        connectionstyle="arc3,rad=0.1"
    )
    
    nx.draw_networkx_nodes(
        G, pos, ax=ax,
        node_color=node_colors,
        node_size=2000,
        alpha=0.9
    )
    
    nx.draw_networkx_labels(
        G, pos, ax=ax,
        labels=labels,
        font_size=8,
        font_color='white',
        font_weight='bold'
    )
    
    # Add edge labels (relationship types)
    edge_labels = {(u, v): G.edges[u, v].get('relationship', '') for u, v in G.edges()}
    nx.draw_networkx_edge_labels(
        G, pos, ax=ax,
        edge_labels=edge_labels,
        font_size=6,
        font_color='#AAAAAA'
    )
    
    # Create legend for entity types
    legend_patches = [
        mpatches.Patch(color=color, label=etype)
        for etype, color in ENTITY_COLORS.items()
    ]
    ax.legend(
        handles=legend_patches,
        loc='upper left',
        fontsize=10,
        facecolor='#16213e',
        edgecolor='white',
        labelcolor='white',
        title='Entity Types',
        title_fontsize=12
    )
    
    # Title
    ax.set_title(
        '🔍 The Financial Detective\nReliance Industries Knowledge Graph',
        fontsize=18,
        color='white',
        pad=20,
        fontweight='bold'
    )
    
    ax.axis('off')
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, facecolor='#1a1a2e', edgecolor='none', bbox_inches='tight')
    plt.close()
    
    print(f"✅ Graph saved to: {output_path}")


def create_interactive_html(G: nx.DiGraph, output_path: str = "knowledge_graph.html"):
    """Create an interactive HTML visualization using PyVis."""
    print("🌐 Creating interactive HTML visualization...")
    
    try:
        from pyvis.network import Network
        
        # Create PyVis network with larger size
        net = Network(
            height="1200px",
            width="100%",
            bgcolor="#1a1a2e",
            font_color="white",
            directed=True,
            notebook=False,
            select_menu=True,
            filter_menu=True
        )
        
        # Configure physics for better layout
        net.set_options("""
        {
            "nodes": {
                "font": {
                    "size": 14,
                    "face": "arial",
                    "color": "white",
                    "strokeWidth": 2,
                    "strokeColor": "#000000"
                },
                "scaling": {
                    "min": 30,
                    "max": 60
                },
                "shadow": true
            },
            "edges": {
                "font": {
                    "size": 11,
                    "face": "arial",
                    "color": "#AAAAAA",
                    "strokeWidth": 0
                },
                "color": {
                    "inherit": false
                },
                "smooth": {
                    "enabled": true,
                    "type": "curvedCW",
                    "roundness": 0.2
                },
                "arrows": {
                    "to": {
                        "enabled": true,
                        "scaleFactor": 1.2
                    }
                },
                "shadow": true
            },
            "physics": {
                "enabled": true,
                "barnesHut": {
                    "gravitationalConstant": -8000,
                    "centralGravity": 0.3,
                    "springLength": 250,
                    "springConstant": 0.04,
                    "damping": 0.09
                },
                "minVelocity": 0.75,
                "solver": "barnesHut"
            },
            "interaction": {
                "hover": true,
                "tooltipDelay": 100,
                "hideEdgesOnDrag": false,
                "navigationButtons": true,
                "keyboard": {
                    "enabled": true
                },
                "zoomView": true,
                "dragView": true
            },
            "configure": {
                "enabled": false
            }
        }
        """)
        
        # Define node sizes based on entity type
        size_map = {
            "COMPANY": 50,
            "PERSON": 45,
            "DOLLAR_AMOUNT": 40,
            "RISK_FACTOR": 40,
            "SECTOR": 35,
            "LOCATION": 35,
            "PRODUCT": 35
        }
        
        # Add nodes with enhanced styling
        for node in G.nodes():
            node_data = G.nodes[node]
            entity_type = node_data.get('entity_type', 'Unknown')
            node_size = size_map.get(entity_type, 30)
            
            # Make root entities larger
            full_name = node_data.get('full_name', '')
            if 'reliance industries' in full_name.lower() and 'limited' in full_name.lower():
                node_size = 70
            elif 'mukesh' in full_name.lower():
                node_size = 60
            
            net.add_node(
                node,
                label=node_data.get('label', node),
                title=f"{node_data.get('full_name', node)}\nType: {entity_type}",
                color=node_data.get('color', '#CCCCCC'),
                size=node_size,
                borderWidth=3,
                borderWidthSelected=5
            )
        
        # Add edges with enhanced styling
        for source, target in G.edges():
            edge_data = G.edges[source, target]
            net.add_edge(
                source,
                target,
                title=edge_data.get('relationship', ''),
                label=edge_data.get('relationship', ''),
                color=edge_data.get('color', '#666666'),
                arrows='to',
                width=2
            )
        
        # Generate HTML and add custom CSS for scrollbars
        net.save_graph(output_path)
        
        # Add custom CSS for scrollbars and better styling
        with open(output_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Build entity ID to name mapping for JavaScript
        entity_mapping = {}
        for node in G.nodes():
            node_data = G.nodes[node]
            node_name = node_data.get('full_name', node_data.get('label', node))
            entity_mapping[node] = node_name
        
        # Replace node IDs with node names in the dropdown options
        import re
        for node in G.nodes():
            node_data = G.nodes[node]
            node_name = node_data.get('full_name', node_data.get('label', node))
            # Clean the name for HTML
            node_name_clean = node_name.replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')
            # Replace option text: <option value="e1">e1</option> -> <option value="e1">Node Name</option>
            old_option = f'<option value="{node}">{node}</option>'
            new_option = f'<option value="{node}">{node_name_clean}</option>'
            html_content = html_content.replace(old_option, new_option)
        
        # Also update the placeholder text
        html_content = html_content.replace('Select a Node by ID', 'Select a Node by Name')
        html_content = html_content.replace('placeholder="Select node..."', 'placeholder="Search by name..."')
        
        # Custom CSS for scrollbars and larger canvas
        custom_css = """
        <style>
            body {
                margin: 0;
                padding: 0;
                overflow: auto;
                background-color: #1a1a2e;
            }
            #mynetwork {
                width: 100%;
                height: 1200px;
                min-height: 100vh;
                border: 2px solid #4a4a6a;
                border-radius: 10px;
                box-shadow: 0 0 20px rgba(0,0,0,0.5);
            }
            /* Custom Scrollbar */
            ::-webkit-scrollbar {
                width: 12px;
                height: 12px;
            }
            ::-webkit-scrollbar-track {
                background: #16213e;
                border-radius: 10px;
            }
            ::-webkit-scrollbar-thumb {
                background: #4a4a6a;
                border-radius: 10px;
            }
            ::-webkit-scrollbar-thumb:hover {
                background: #6a6a8a;
            }
            /* Title */
            .graph-title {
                text-align: center;
                color: white;
                font-family: Arial, sans-serif;
                padding: 20px;
                background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                margin: 0;
                font-size: 24px;
                border-bottom: 2px solid #4a4a6a;
            }
            .graph-subtitle {
                text-align: center;
                color: #aaa;
                font-family: Arial, sans-serif;
                padding: 10px;
                font-size: 14px;
                background: #16213e;
            }
            /* Legend */
            .legend {
                position: fixed;
                top: 100px;
                right: 20px;
                background: rgba(22, 33, 62, 0.95);
                padding: 15px;
                border-radius: 10px;
                border: 1px solid #4a4a6a;
                z-index: 1000;
                font-family: Arial, sans-serif;
                color: white;
                font-size: 12px;
                max-height: 400px;
                overflow-y: auto;
            }
            .legend h4 {
                margin: 0 0 10px 0;
                border-bottom: 1px solid #4a4a6a;
                padding-bottom: 5px;
            }
            .legend-item {
                display: flex;
                align-items: center;
                margin: 5px 0;
            }
            .legend-color {
                width: 20px;
                height: 20px;
                border-radius: 50%;
                margin-right: 10px;
                border: 2px solid #fff;
            }
            /* Controls hint */
            .controls-hint {
                position: fixed;
                bottom: 20px;
                left: 20px;
                background: rgba(22, 33, 62, 0.95);
                padding: 10px 15px;
                border-radius: 8px;
                border: 1px solid #4a4a6a;
                color: #aaa;
                font-family: Arial, sans-serif;
                font-size: 11px;
                z-index: 1000;
            }
        </style>
        """
        
        # Custom title and legend HTML
        custom_html = """
        <div class="graph-title">🔍 The Financial Detective - Knowledge Graph</div>
        <div class="graph-subtitle">Reliance Industries Limited - Hierarchical Structure</div>
        <div class="legend">
            <h4>📊 Entity Types</h4>
            <div class="legend-item"><div class="legend-color" style="background:#FF6B6B"></div>Company</div>
            <div class="legend-item"><div class="legend-color" style="background:#95E1D3"></div>Person</div>
            <div class="legend-item"><div class="legend-color" style="background:#1E3A8A"></div>Dollar Amount</div>
            <div class="legend-item"><div class="legend-color" style="background:#FFE66D"></div>Risk Factor</div>
            <div class="legend-item"><div class="legend-color" style="background:#87CEEB"></div>Sector</div>
            <div class="legend-item"><div class="legend-color" style="background:#A8E6CF"></div>Location</div>
            <div class="legend-item"><div class="legend-color" style="background:#DDA0DD"></div>Product</div>
        </div>
        <div class="controls-hint">
            🖱️ Scroll to zoom | Drag to pan | Click node to select | Double-click to focus
        </div>
        """
        
        # JavaScript to replace color codes with color names in filter dropdown
        # Build entity mapping JSON for JavaScript
        import json
        entity_mapping_json = json.dumps(entity_mapping)
        
        # Entity names script (separate to avoid f-string escaping issues)
        entity_names_script = f"""
        <script>
        // Entity ID to Name mapping (for value dropdowns)
        const entityNames = {entity_mapping_json};
        </script>
        """
        
        custom_js = """
        <script>
        // Color code to name mapping
        const colorNames = {
            '#FF6B6B': '🔴 Company (Red)',
            '#ff6b6b': '🔴 Company (Red)',
            '#95E1D3': '🟢 Person (Mint)',
            '#95e1d3': '🟢 Person (Mint)',
            '#1E3A8A': '🔵 Dollar Amount (Navy Blue)',
            '#1e3a8a': '🔵 Dollar Amount (Navy Blue)',
            '#FFE66D': '🟡 Risk Factor (Yellow)',
            '#ffe66d': '🟡 Risk Factor (Yellow)',
            '#87CEEB': '🔵 Sector (Sky Blue)',
            '#87ceeb': '🔵 Sector (Sky Blue)',
            '#A8E6CF': '🟢 Location (Light Green)',
            '#a8e6cf': '🟢 Location (Light Green)',
            '#DDA0DD': '🟣 Product (Plum)',
            '#dda0dd': '🟣 Product (Plum)',
            '#E74C3C': '🔴 OWNS (Red)',
            '#e74c3c': '🔴 OWNS (Red)',
            '#16A085': '🔵 REPORTED_AMOUNT (Teal)',
            '#16a085': '🔵 REPORTED_AMOUNT (Teal)',
            '#E67E22': '🟠 FACES_RISK (Orange)',
            '#e67e22': '🟠 FACES_RISK (Orange)',
            '#2ECC71': '🟢 OPERATES_IN (Green)',
            '#2ecc71': '🟢 OPERATES_IN (Green)',
            '#1ABC9C': '🔵 PARTNERED_WITH (Turquoise)',
            '#1abc9c': '🔵 PARTNERED_WITH (Turquoise)',
            '#8E44AD': '🟣 MANAGES (Purple)',
            '#8e44ad': '🟣 MANAGES (Purple)',
            '#27AE60': '🟢 LOCATED_IN (Green)',
            '#27ae60': '🟢 LOCATED_IN (Green)',
            '#D35400': '🟠 PRODUCES (Dark Orange)',
            '#d35400': '🟠 PRODUCES (Dark Orange)',
            '#CCCCCC': '⚪ Default (Gray)',
            '#cccccc': '⚪ Default (Gray)',
            '#666666': '⚫ Edge (Dark Gray)',
            '#666666': '⚫ Edge (Dark Gray)'
        };
        
        // Function to replace color codes with names
        function replaceColorCodes() {
            // Find all dropdown options and Tom Select items
            const allOptions = document.querySelectorAll('option, .ts-dropdown-content .option, .item');
            
            allOptions.forEach(option => {
                const text = option.textContent || option.innerText;
                if (text && text.startsWith('#')) {
                    const colorName = colorNames[text] || colorNames[text.toLowerCase()];
                    if (colorName) {
                        option.textContent = colorName;
                    }
                }
            });
            
            // Also handle Tom Select's rendered items
            const tsItems = document.querySelectorAll('.ts-control .item, .ts-dropdown .option');
            tsItems.forEach(item => {
                const text = item.textContent || item.innerText;
                if (text && text.startsWith('#')) {
                    const colorName = colorNames[text] || colorNames[text.toLowerCase()];
                    if (colorName) {
                        item.textContent = colorName;
                    }
                }
            });
        }
        
        // Run on load and with interval to catch dynamically loaded content
        document.addEventListener('DOMContentLoaded', function() {
            setTimeout(replaceColorCodes, 500);
            setTimeout(replaceColorCodes, 1000);
            setTimeout(replaceColorCodes, 2000);
        });
        
        window.addEventListener('load', function() {
            setTimeout(replaceColorCodes, 500);
            setInterval(replaceColorCodes, 1000);
        });
        
        // Also run when clicking on filter dropdowns
        document.addEventListener('click', function(e) {
            setTimeout(replaceColorCodes, 100);
        });
        
        // Rename "edge" to "property" and "node" to "entity" in dropdowns
        function renameNetworkItems() {
            // Replace in all option elements
            const allOptions = document.querySelectorAll('option');
            allOptions.forEach(option => {
                const text = option.textContent || option.innerText;
                if (text === 'edge') {
                    option.textContent = 'Relationship';
                } else if (text === 'node') {
                    option.textContent = 'Entity';
                }
            });
            
            // Replace in Tom Select dropdown options
            const tsOptions = document.querySelectorAll('.ts-dropdown-content .option');
            tsOptions.forEach(option => {
                const text = option.textContent || option.innerText;
                if (text === 'edge') {
                    option.textContent = 'Relationship';
                } else if (text === 'node') {
                    option.textContent = 'Entity';
                }
            });
            
            // Replace in selected items
            const tsItems = document.querySelectorAll('.ts-control .item');
            tsItems.forEach(item => {
                const text = item.textContent || item.innerText;
                if (text === 'edge') {
                    item.textContent = 'Relationship';
                } else if (text === 'node') {
                    item.textContent = 'Entity';
                }
            });
            
            // Replace placeholder text "Select a network item"
            const placeholders = document.querySelectorAll('.ts-control input[placeholder]');
            placeholders.forEach(input => {
                if (input.placeholder === 'Select a network item') {
                    input.placeholder = 'Select Entity or Relationship';
                }
            });
            
            // Also replace in any visible text
            const wrappers = document.querySelectorAll('.ts-wrapper');
            wrappers.forEach(wrapper => {
                const placeholder = wrapper.querySelector('.ts-placeholder');
                if (placeholder && placeholder.textContent === 'Select a network item') {
                    placeholder.textContent = 'Select Entity or Relationship';
                }
            });
        }
        
        // Run network item renaming
        document.addEventListener('DOMContentLoaded', function() {
            setTimeout(renameNetworkItems, 500);
            setTimeout(renameNetworkItems, 1000);
            setTimeout(renameNetworkItems, 2000);
        });
        
        window.addEventListener('load', function() {
            setTimeout(renameNetworkItems, 500);
            setInterval(renameNetworkItems, 1000);
        });
        
        document.addEventListener('click', function(e) {
            setTimeout(renameNetworkItems, 100);
        });
        
        // Rename technical property names to business-friendly names
        const propertyNames = {
            // Entity (Node) properties
            'borderWidth': 'Emphasis Level',
            'borderWidthSelected': 'Selection Highlight',
            'color': 'Entity Type',
            'font': 'Label Format',
            'id': 'Entity ID',
            'label': 'Entity Name',
            'shape': 'Entity Category',
            'size': 'Business Scale',
            'title': 'Business Description',
            'value': 'Financial Value',
            'hidden': 'Visibility Status',
            'physics': 'Layout Behavior',
            'x': 'Horizontal Position',
            'y': 'Vertical Position',
            'fixed': 'Pinned Position',
            'mass': 'Importance Weight',
            // Relationship (Edge) properties
            'from': 'Source Company',
            'to': 'Target Company',
            'arrows': 'Direction Flow',
            'dashes': 'Connection Type',
            'width': 'Relationship Strength',
            'smooth': 'Connection Style',
            'length': 'Relationship Distance'
        };
        
        function renamePropertyNames() {
            const allOptions = document.querySelectorAll('option');
            allOptions.forEach(option => {
                const text = option.textContent || option.innerText;
                if (propertyNames[text]) {
                    option.textContent = propertyNames[text];
                }
            });
            
            // Tom Select dropdown options
            const tsOptions = document.querySelectorAll('.ts-dropdown-content .option');
            tsOptions.forEach(option => {
                const text = option.textContent || option.innerText;
                if (propertyNames[text]) {
                    option.textContent = propertyNames[text];
                }
            });
            
            // Selected items
            const tsItems = document.querySelectorAll('.ts-control .item');
            tsItems.forEach(item => {
                const text = item.textContent || item.innerText;
                if (propertyNames[text]) {
                    item.textContent = propertyNames[text];
                }
            });
            
            // Replace "Select a property..." placeholder
            const placeholders = document.querySelectorAll('.ts-control input[placeholder]');
            placeholders.forEach(input => {
                if (input.placeholder === 'Select a property...') {
                    input.placeholder = 'Select an Attribute...';
                }
            });
            
            const tsPlaceholders = document.querySelectorAll('.ts-placeholder');
            tsPlaceholders.forEach(placeholder => {
                if (placeholder.textContent === 'Select a property...') {
                    placeholder.textContent = 'Select an Attribute...';
                }
            });
        }
        
        // Run property renaming
        document.addEventListener('DOMContentLoaded', function() {
            setTimeout(renamePropertyNames, 500);
            setTimeout(renamePropertyNames, 1000);
            setTimeout(renamePropertyNames, 2000);
        });
        
        window.addEventListener('load', function() {
            setTimeout(renamePropertyNames, 500);
            setInterval(renamePropertyNames, 1000);
        });
        
        document.addEventListener('click', function(e) {
            setTimeout(renamePropertyNames, 100);
        });
        
        // Replace entity IDs (e1, e2, etc.) with entity names in value dropdowns
        function replaceEntityIds() {
            const allOptions = document.querySelectorAll('option');
            allOptions.forEach(option => {
                const text = option.textContent || option.innerText;
                // Check if text matches entity ID pattern (e followed by numbers)
                if (text && /^e\\d+$/.test(text)) {
                    const entityName = entityNames[text];
                    if (entityName) {
                        option.textContent = entityName;
                    }
                }
            });
            
            // Tom Select dropdown options
            const tsOptions = document.querySelectorAll('.ts-dropdown-content .option');
            tsOptions.forEach(option => {
                const text = option.textContent || option.innerText;
                if (text && /^e\\d+$/.test(text)) {
                    const entityName = entityNames[text];
                    if (entityName) {
                        option.textContent = entityName;
                    }
                }
            });
            
            // Selected items in Tom Select
            const tsItems = document.querySelectorAll('.ts-control .item');
            tsItems.forEach(item => {
                const text = item.textContent || item.innerText;
                if (text && /^e\\d+$/.test(text)) {
                    const entityName = entityNames[text];
                    if (entityName) {
                        item.textContent = entityName;
                    }
                }
            });
            
            // Also replace "Select value(s)..." placeholder
            const placeholders = document.querySelectorAll('.ts-control input[placeholder]');
            placeholders.forEach(input => {
                if (input.placeholder === 'Select value(s)...') {
                    input.placeholder = 'Select Entity Name(s)...';
                }
            });
            
            const tsPlaceholders = document.querySelectorAll('.ts-placeholder');
            tsPlaceholders.forEach(placeholder => {
                if (placeholder.textContent === 'Select value(s)...') {
                    placeholder.textContent = 'Select Entity Name(s)...';
                }
            });
        }
        
        // Run entity ID replacement
        document.addEventListener('DOMContentLoaded', function() {
            setTimeout(replaceEntityIds, 500);
            setTimeout(replaceEntityIds, 1000);
            setTimeout(replaceEntityIds, 2000);
        });
        
        window.addEventListener('load', function() {
            setTimeout(replaceEntityIds, 500);
            setInterval(replaceEntityIds, 1000);
        });
        
        document.addEventListener('click', function(e) {
            setTimeout(replaceEntityIds, 100);
        });
        </script>
        """
        
        # Insert custom CSS, JS and HTML
        html_content = html_content.replace('</head>', custom_css + entity_names_script + custom_js + '</head>')
        html_content = html_content.replace('<body>', '<body>' + custom_html)
        
        # Write modified HTML
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ Interactive graph saved to: {output_path}")
        
    except ImportError:
        print("⚠️  PyVis not installed. Skipping interactive HTML visualization.")


def generate_mermaid_chart(knowledge_graph: dict, output_path: str = "knowledge_graph.md"):
    """Generate a Mermaid flowchart from the knowledge graph."""
    print("📝 Generating Mermaid chart...")
    
    lines = ["# Reliance Industries Knowledge Graph", "", "```mermaid", "flowchart TD"]
    
    # Create entity ID to display name mapping
    entity_map = {}
    for entity in knowledge_graph["entities"]:
        # Clean name for Mermaid (remove special characters)
        clean_name = entity["name"].replace('"', "'").replace("(", "").replace(")", "")
        clean_name = clean_name[:30] + "..." if len(clean_name) > 30 else clean_name
        entity_map[entity["id"]] = clean_name
        
        # Add node definition with styling
        node_id = entity["id"].replace("-", "_")
        entity_type = entity["type"]
        
        # Different shapes for different types
        if entity_type == "COMPANY":
            lines.append(f"    {node_id}[{clean_name}]")
        elif entity_type == "RISK_FACTOR":
            lines.append(f"    {node_id}{{{{{clean_name}}}}}")  # Hexagon
        elif entity_type == "DOLLAR_AMOUNT":
            lines.append(f"    {node_id}[({clean_name})]")  # Stadium
        elif entity_type == "PERSON":
            lines.append(f"    {node_id}(({clean_name}))")  # Circle
        else:
            lines.append(f"    {node_id}[{clean_name}]")
    
    lines.append("")
    
    # Add relationships
    for rel in knowledge_graph["relationships"]:
        source_id = rel["source_id"].replace("-", "_")
        target_id = rel["target_id"].replace("-", "_")
        rel_type = rel["relationship_type"]
        
        lines.append(f"    {source_id} -->|{rel_type}| {target_id}")
    
    lines.append("")
    
    # Add styling
    lines.extend([
        "    %% Styling",
        "    classDef company fill:#FF6B6B,stroke:#333,stroke-width:2px,color:#fff",
        "    classDef risk fill:#FFE66D,stroke:#333,stroke-width:2px,color:#333",
        "    classDef amount fill:#4ECDC4,stroke:#333,stroke-width:2px,color:#fff",
        "    classDef person fill:#95E1D3,stroke:#333,stroke-width:2px,color:#333",
        ""
    ])
    
    # Apply styles to nodes
    companies = [e["id"].replace("-", "_") for e in knowledge_graph["entities"] if e["type"] == "COMPANY"]
    risks = [e["id"].replace("-", "_") for e in knowledge_graph["entities"] if e["type"] == "RISK_FACTOR"]
    amounts = [e["id"].replace("-", "_") for e in knowledge_graph["entities"] if e["type"] == "DOLLAR_AMOUNT"]
    persons = [e["id"].replace("-", "_") for e in knowledge_graph["entities"] if e["type"] == "PERSON"]
    
    if companies:
        lines.append(f"    class {','.join(companies)} company")
    if risks:
        lines.append(f"    class {','.join(risks)} risk")
    if amounts:
        lines.append(f"    class {','.join(amounts)} amount")
    if persons:
        lines.append(f"    class {','.join(persons)} person")
    
    lines.extend(["```", ""])
    
    # Add legend
    lines.extend([
        "## Legend",
        "",
        "| Shape | Entity Type |",
        "|-------|-------------|",
        "| Rectangle (🔴 Red) | Company |",
        "| Hexagon (🟡 Yellow) | Risk Factor |",
        "| Stadium (🔵 Navy Blue) | Dollar Amount |",
        "| Circle (🟢 Mint) | Person |",
        ""
    ])
    
    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
    
    print(f"✅ Mermaid chart saved to: {output_path}")


def print_graph_stats(G: nx.DiGraph, knowledge_graph: dict):
    """Print statistics about the graph."""
    print("\n" + "="*60)
    print("📊 GRAPH STATISTICS")
    print("="*60)
    
    print(f"\n📍 Nodes (Entities): {G.number_of_nodes()}")
    print(f"🔗 Edges (Relationships): {G.number_of_edges()}")
    
    if G.number_of_nodes() > 0:
        print(f"📈 Graph Density: {nx.density(G):.4f}")
        
        # Find most connected nodes
        in_degrees = dict(G.in_degree())
        out_degrees = dict(G.out_degree())
        total_degrees = {node: in_degrees[node] + out_degrees[node] for node in G.nodes()}
        
        most_connected = sorted(total_degrees.items(), key=lambda x: x[1], reverse=True)[:5]
        
        print("\n🌟 Most Connected Entities:")
        entity_lookup = {e["id"]: e["name"] for e in knowledge_graph["entities"]}
        for node_id, degree in most_connected:
            name = entity_lookup.get(node_id, node_id)
            print(f"   {name}: {degree} connections")
    
    print("\n" + "="*60)


def main():
    """Main visualization function."""
    print("\n" + "="*60)
    print("📊 KNOWLEDGE GRAPH VISUALIZER")
    print("="*60 + "\n")
    
    graph_file = "graph_output.json"
    
    # Check if knowledge graph exists
    if not Path(graph_file).exists():
        print(f"❌ Error: {graph_file} not found!")
        print("   Run financial_detective.py first to generate the knowledge graph.")
        return
    
    # Load the knowledge graph
    print(f"📂 Loading knowledge graph from {graph_file}...")
    knowledge_graph = load_knowledge_graph(graph_file)
    print(f"   Found {len(knowledge_graph['entities'])} entities and {len(knowledge_graph['relationships'])} relationships\n")
    
    # Create NetworkX graph
    G = create_networkx_graph(knowledge_graph)
    
    # Generate visualizations
    visualize_with_matplotlib(G, "knowledge_graph.png")
    create_interactive_html(G, "knowledge_graph.html")
    generate_mermaid_chart(knowledge_graph, "knowledge_graph.md")
    
    # Print statistics
    print_graph_stats(G, knowledge_graph)
    
    print("\n✨ Visualization complete!")
    print("   📸 Static image: knowledge_graph.png")
    print("   🌐 Interactive: knowledge_graph.html")
    print("   📝 Mermaid: knowledge_graph.md")


if __name__ == "__main__":
    main()

