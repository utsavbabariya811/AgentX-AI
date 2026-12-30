
function getGraphFrame() {
    return document.getElementById("graphFrame");
}

function getNetwork() {
    const frame = getGraphFrame();

    try {
        return frame.contentWindow.network;
    } catch (error) {
        return null;
    }
}

function resetGraph() {
    const network = getNetwork();

    if (network) {
        network.fit({
            animation: {
                duration: 800,
                easingFunction: "easeInOutQuad"
            }
        });
    }
}

function searchNodes() {
    const query = document
        .getElementById("searchInput")
        .value
        .trim()
        .toLowerCase();

    const network = getNetwork();

    if (!network) return;

    const frame = getGraphFrame();

    const nodes = frame.contentWindow.nodes;

    if (!nodes) return;

    const ids = nodes.getIds();

    const matches = ids.filter(id => {
        const node = nodes.get(id);
        return String(node.label || id)
            .toLowerCase()
            .includes(query);
    });

    const updates = ids.map(id => {
        const matched = matches.includes(id);

        return {
            id,
            opacity: !query || matched ? 1 : 0.12,
            font: {
                color: !query || matched ? "#FFFFFF" : "#55516B"
            }
        };
    });

    nodes.update(updates);

    if (matches.length && query) {
        network.focus(matches[0], {
            scale: 1.2,
            animation: true
        });
    }
}

window.addEventListener("load", () => {
    const frame = getGraphFrame();

    frame.addEventListener("load", () => {
        const network = getNetwork();

        if (!network) return;

        network.on("click", params => {
            const selected = params.nodes[0];

            if (!selected) return;

            const node = frame.contentWindow.nodes.get(selected);

            document.getElementById("selectedNode").textContent =
                node.label || selected;

            document.getElementById("selectedCategory").textContent =
                node.title || "Knowledge entity";
        });
    });
});
