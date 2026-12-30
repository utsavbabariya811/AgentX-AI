import networkx as nx
from pyvis.network import Network
import os


def generate_knowledge_graph(concepts, relationships, output_path="knowledge_graph.html"):
    graph = nx.DiGraph()

    for concept in concepts:
        graph.add_node(
            concept["id"],
            label=concept["name"],
            description=concept.get("description", "")
        )

    for relationship in relationships:
        graph.add_edge(
            relationship["source"],
            relationship["target"],
            label=relationship["label"]
        )

    network = Network(
        height="650px",
        width="100%",
        directed=True,
        bgcolor="#080d1b",
        font_color="#ffffff"
    )

    network.from_nx(graph)

    network.set_options("""
    {
      "nodes": {
        "shape": "dot",
        "size": 22,
        "font": {
          "size": 16,
          "color": "#ffffff"
        },
        "borderWidth": 2
      },
      "edges": {
        "arrows": {
          "to": {
            "enabled": true
          }
        },
        "color": {
          "color": "#64748b",
          "highlight": "#38bdf8"
        },
        "smooth": true
      },
      "physics": {
        "enabled": true,
        "barnesHut": {
          "gravitationalConstant": -2500,
          "springLength": 150
        }
      }
    }
    """)

    network.write_html(output_path)

    return output_path


# Sample graph for testing
if __name__ == "__main__":

    concepts = [
        {
            "id": "AI",
            "name": "Artificial Intelligence",
            "description": "Technology that enables machines to perform intelligent tasks."
        },
        {
            "id": "ML",
            "name": "Machine Learning",
            "description": "A subset of AI that learns from data."
        },
        {
            "id": "DL",
            "name": "Deep Learning",
            "description": "A subset of machine learning using neural networks."
        },
        {
            "id": "NLP",
            "name": "Natural Language Processing",
            "description": "Technology for understanding human language."
        }
    ]

    relationships = [
        {"source": "AI", "target": "ML", "label": "includes"},
        {"source": "ML", "target": "DL", "label": "includes"},
        {"source": "AI", "target": "NLP", "label": "includes"}
    ]

    generate_knowledge_graph(concepts, relationships)

    print("Knowledge Graph generated successfully!")