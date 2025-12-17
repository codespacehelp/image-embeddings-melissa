// Check if dependencies are loaded
if (typeof UMAP === 'undefined') console.error("UMAP not loaded");
if (typeof d3 === 'undefined') console.error("d3 not loaded");

async function visualize() {
  try {
    // 1. Load the embeddings
    const response = await fetch('embeddings.json');
    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
    const data = await response.json();
    
    console.log(`Loaded ${data.length} embeddings`);

    // 2. Run UMAP
    // We only need the 'embed' vector for UMAP
    const vectors = data.map(d => d.embed);
    
    const umap = new UMAP({
      nNeighbors: 15,
      minDist: 0.1,
      nComponents: 2, // 2D projection
      random: Math.random // Deterministic-ish if seeded, but Math.random is fine
    });

    console.log("Running UMAP...");
    const embedding = umap.fit(vectors);
    console.log("UMAP finished");

    // 3. Setup SVG
    const width = window.innerWidth;
    const height = window.innerHeight;

    // Clear any existing content
    document.body.innerHTML = '';
    document.body.style.margin = '0';
    document.body.style.overflow = 'hidden';
    document.body.style.backgroundColor = '#111';

    const svg = d3.select("body")
      .append("svg")
      .attr("width", width)
      .attr("height", height)
      .attr("viewBox", [0, 0, width, height]);

    // 4. Create scales to map UMAP output to screen coordinates
    const xExtent = d3.extent(embedding, d => d[0]);
    const yExtent = d3.extent(embedding, d => d[1]);

    // Add some padding so images aren't on the edge
    const padding = 100;
    
    const xScale = d3.scaleLinear()
      .domain(xExtent)
      .range([padding, width - padding]);

    const yScale = d3.scaleLinear()
      .domain(yExtent)
      .range([padding, height - padding]);

    // 5. Render images
    const g = svg.append("g");

    // "Scaled waaaay down"
    const scaleFactor = 0.05; 

    g.selectAll("image")
      .data(data)
      .enter()
      .append("image")
      .attr("x", (d, i) => xScale(embedding[i][0]) - (d.width * scaleFactor) / 2)
      .attr("y", (d, i) => yScale(embedding[i][1]) - (d.height * scaleFactor) / 2)
      .attr("width", d => d.width * scaleFactor)
      .attr("height", d => d.height * scaleFactor)
      .attr("href", d => `images/${d.filename}`)
      .style("cursor", "pointer")
      .append("title") // Simple tooltip
      .text(d => d.title || d.filename);

    // 6. Add Zoom/Pan capabilities
    const zoom = d3.zoom()
      .scaleExtent([0.1, 20]) // Allow zooming out a bit and zooming in a lot
      .on("zoom", (event) => {
        g.attr("transform", event.transform);
      });

    svg.call(zoom);

  } catch (err) {
    console.error(err);
    document.body.innerHTML = `<div style="color: white; padding: 20px;">Error: ${err.message}</div>`;
  }
}

visualize();
