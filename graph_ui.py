
from flask import Flask, render_template, jsonify
import networkx as nx
from pyvis.network import Network
import os

app = Flask(__name__)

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
    ]

    G.add_edges_from(edges)
    return G


def generate_graph():
    G = build_graph()

    net = Network(
        height="650px",
        width="100%",
        bgcolor="#090914",
        font_color="#ffffff",
        directed=False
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

    for node, data in G.nodes(data=True):
        category = data.get("category", "Concept")

        net.add_node(
            node,
            label=node,
            title=f"{node} | {category}",
            color=colors.get(category, "#8B5CF6"),
            size=25,
            font={"color": "#FFFFFF", "size": 16}
        )

    for source, target in G.edges():
        net.add_edge(
            source,
            target,
            color="#5141A5",
            width=2
        )

    os.makedirs("static", exist_ok=True)

    net.save_graph("static/knowledge_network.html")

    return G


@app.route("/")
def dashboard():
    G = generate_graph()

    stats = {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "categories": len(set(
            data.get("category") for _, data in G.nodes(data=True)
        ))
    }

    return render_template(
        "knowledge_graph.html",
        stats=stats
    )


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
            {"from": source, "to": target}
            for source, target in G.edges()
        ]
    })


if __name__ == "__main__":
    app.run(debug=True, port=5001)
