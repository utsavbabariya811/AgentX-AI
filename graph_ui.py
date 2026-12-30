
import os
import networkx as nx

from flask import Flask, render_template, jsonify
from pyvis.network import Network


# ==========================================
# AGENTX CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

os.makedirs(STATIC_DIR, exist_ok=True)

app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR
)


# ==========================================
# BUILD KNOWLEDGE GRAPH
# ==========================================

def build_graph():

    G = nx.Graph()

    nodes = [
        ("Artificial Intelligence", "Technology"),
        ("Machine Learning", "Technology"),
        ("Deep Learning", "Technology"),
        ("Neural Networks", "Concept"),
        ("Python", "Technology"),
        ("Research", "Concept"),
        ("Knowledge Graph", "Concept"),
        ("Data Science", "Field"),
        ("Natural Language Processing", "Technology"),
        ("Computer Vision", "Technology"),
        ("Generative AI", "Technology"),
        ("Large Language Models", "Technology"),
        ("Agentic AI", "Technology"),
        ("RAG", "Concept"),
        ("Vector Database", "Technology"),
        ("Automation", "Concept"),
    ]

    for name, category in nodes:
        G.add_node(name, category=category)

    edges = [
        ("Artificial Intelligence", "Machine Learning"),
        ("Machine Learning", "Deep Learning"),
        ("Deep Learning", "Neural Networks"),
        ("Python", "Machine Learning"),
        ("Research", "Knowledge Graph"),
        ("Knowledge Graph", "Artificial Intelligence"),
        ("Data Science", "Machine Learning"),
        ("Artificial Intelligence", "Natural Language Processing"),
        ("Artificial Intelligence", "Computer Vision"),
        ("Artificial Intelligence", "Generative AI"),
        ("Generative AI", "Large Language Models"),
        ("Large Language Models", "RAG"),
        ("RAG", "Vector Database"),
        ("Agentic AI", "Large Language Models"),
        ("Agentic AI", "Automation"),
        ("Knowledge Graph", "RAG"),
    ]

    G.add_edges_from(edges)

    return G


# ==========================================
# GENERATE INTERACTIVE GRAPH
# ==========================================

def generate_graph():

    G = build_graph()

    net = Network(
        height="650px",
        width="100%",
        bgcolor="#090914",
        font_color="#ffffff",
        directed=False,
        cdn_resources="in_line"
    )

    net.barnes_hut(
        gravity=-30000,
        central_gravity=0.25,
        spring_length=180,
        spring_strength=0.04
    )

    colors = {
        "Technology": "#8B5CF6",
        "Concept": "#06B6D4",
        "Field": "#F59E0B"
    }

    # Add nodes

    for node, data in G.nodes(data=True):

        category = data.get("category", "Concept")

        net.add_node(
            node,
            label=node,
            title=f"{node} | {category}",
            color=colors.get(category, "#8B5CF6"),
            size=25,
            font={
                "color": "#FFFFFF",
                "size": 16
            }
        )

    # Add connections

    for source, target in G.edges():

        net.add_edge(
            source,
            target,
            color="#5141A5",
            width=2
        )

    # Save graph using UTF-8 encoding

    graph_path = os.path.join(
        STATIC_DIR,
        "knowledge_network.html"
    )

    graph_html = net.generate_html()

    with open(
        graph_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(graph_html)

    return G


# ==========================================
# GRAPH STATISTICS
# ==========================================

def get_graph_stats(G):

    return {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "categories": len(
            set(
                data.get("category")
                for _, data in G.nodes(data=True)
            )
        )
    }


# ==========================================
# KNOWLEDGE GRAPH DASHBOARD
# ==========================================

@app.route("/")
def dashboard():

    G = generate_graph()

    stats = get_graph_stats(G)

    return render_template(
        "knowledge_graph.html",
        stats=stats
    )


# ==========================================
# AI RESEARCH PAGE
# ==========================================

@app.route("/research")
def research():

    return render_template("research.html")


# ==========================================
# INTELLIGENCE PAGE
# ==========================================

@app.route("/intelligence")
def intelligence():

    return render_template("intelligence.html")


# ==========================================
# GRAPH DATA API
# ==========================================

@app.route("/graph-data")
def graph_data():

    G = build_graph()

    return jsonify({

        "nodes": [
            {
                "id": node,
                "category": data.get("category", "Concept")
            }
            for node, data in G.nodes(data=True)
        ],

        "edges": [
            {
                "from": source,
                "to": target
            }
            for source, target in G.edges()
        ]

    })


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/health")
def health():

    return jsonify({
        "status": "online",
        "application": "AgentX Neural Nexus",
        "message": "All systems operational"
    })


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    print("=" * 45)
    print("       AGENTX NEURAL NEXUS")
    print("=" * 45)

    print("Knowledge Graph : http://127.0.0.1:5001/")
    print("AI Research     : http://127.0.0.1:5001/research")
    print("Intelligence    : http://127.0.0.1:5001/intelligence")
    print("Health          : http://127.0.0.1:5001/health")

    print("=" * 45)

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=True
    )
