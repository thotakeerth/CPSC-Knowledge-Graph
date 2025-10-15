import React, { useEffect, useRef, useState } from 'react';
import * as d3 from 'd3';
import { Box, ToggleButtonGroup, ToggleButton, Typography, Chip } from '@mui/material';

const GraphVisualization = ({ data, onNodeClick, height = 600 }) => {
  const svgRef = useRef(null);
  const [colorBy, setColorBy] = useState('type');

  useEffect(() => {
    if (!data || !data.nodes || !data.links) return;

    drawGraph();
  }, [data, colorBy]);

  const getNodeColor = (node) => {
    if (colorBy === 'type') {
      const colorMap = {
        'regulation': '#1976d2',
        'section': '#388e3c',
        'requirement': '#f57c00',
        'product': '#7b1fa2',
        'hazard': '#c62828',
        'standard': '#0097a7',
        'organization': '#5d4037',
        'concept': '#455a64'
      };
      return colorMap[node.type] || '#9e9e9e';
    } else if (colorBy === 'degree') {
      const scale = d3.scaleSequential(d3.interpolateViridis)
        .domain([0, d3.max(data.nodes, d => d.degree)]);
      return scale(node.degree);
    }
    return '#1976d2';
  };

  const getNodeSize = (node) => {
    return Math.sqrt(node.degree + 1) * 5 + 3;
  };

  const drawGraph = () => {
    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    const width = svgRef.current.clientWidth;
    const height = svgRef.current.clientHeight;

    // Create container with zoom
    const g = svg.append('g');

    const zoom = d3.zoom()
      .scaleExtent([0.1, 10])
      .on('zoom', (event) => {
        g.attr('transform', event.transform);
      });

    svg.call(zoom);

    // Create arrow marker for directed edges
    svg.append('defs').append('marker')
      .attr('id', 'arrowhead')
      .attr('viewBox', '-0 -5 10 10')
      .attr('refX', 20)
      .attr('refY', 0)
      .attr('orient', 'auto')
      .attr('markerWidth', 6)
      .attr('markerHeight', 6)
      .append('svg:path')
      .attr('d', 'M 0,-5 L 10 ,0 L 0,5')
      .attr('fill', '#999');

    // Create force simulation
    const simulation = d3.forceSimulation(data.nodes)
      .force('link', d3.forceLink(data.links)
        .id(d => d.id)
        .distance(d => 100 / (d.weight || 1))
      )
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(d => getNodeSize(d) + 5));

    // Draw links
    const link = g.append('g')
      .attr('class', 'links')
      .selectAll('line')
      .data(data.links)
      .enter().append('line')
      .attr('stroke', '#999')
      .attr('stroke-opacity', d => d.confidence || 0.6)
      .attr('stroke-width', d => Math.sqrt(d.weight) * 2)
      .attr('marker-end', 'url(#arrowhead)');

    // Draw nodes
    const node = g.append('g')
      .attr('class', 'nodes')
      .selectAll('circle')
      .data(data.nodes)
      .enter().append('circle')
      .attr('r', d => getNodeSize(d))
      .attr('fill', d => getNodeColor(d))
      .attr('stroke', '#fff')
      .attr('stroke-width', 2)
      .style('cursor', 'pointer')
      .call(d3.drag()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended));

    // Add node labels
    const labels = g.append('g')
      .attr('class', 'labels')
      .selectAll('text')
      .data(data.nodes)
      .enter().append('text')
      .text(d => d.name.length > 20 ? d.name.substring(0, 20) + '...' : d.name)
      .attr('font-size', 10)
      .attr('dx', 12)
      .attr('dy', 4)
      .style('pointer-events', 'none');

    // Add tooltips
    node.append('title')
      .text(d => `${d.name}\nType: ${d.type}\nDegree: ${d.degree}`);

    // Click handler
    node.on('click', (event, d) => {
      event.stopPropagation();
      if (onNodeClick) {
        onNodeClick(d);
      }
      // Highlight selected node
      node.attr('stroke', n => n.id === d.id ? '#ff9800' : '#fff')
        .attr('stroke-width', n => n.id === d.id ? 4 : 2);
    });

    // Hover effects
    node.on('mouseenter', function(event, d) {
      d3.select(this)
        .transition()
        .duration(200)
        .attr('r', getNodeSize(d) * 1.5);

      // Highlight connected edges
      link.attr('stroke-opacity', l =>
        (l.source.id === d.id || l.target.id === d.id) ? 1 : 0.1
      );
    }).on('mouseleave', function(event, d) {
      d3.select(this)
        .transition()
        .duration(200)
        .attr('r', getNodeSize(d));

      // Reset edge opacity
      link.attr('stroke-opacity', d => d.confidence || 0.6);
    });

    // Update positions on tick
    simulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node
        .attr('cx', d => d.x)
        .attr('cy', d => d.y);

      labels
        .attr('x', d => d.x)
        .attr('y', d => d.y);
    });

    // Drag functions
    function dragstarted(event, d) {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      d.fx = d.x;
      d.fy = d.y;
    }

    function dragged(event, d) {
      d.fx = event.x;
      d.fy = event.y;
    }

    function dragended(event, d) {
      if (!event.active) simulation.alphaTarget(0);
      d.fx = null;
      d.fy = null;
    }
  };

  const entityTypes = [
    { type: 'regulation', color: '#1976d2', label: 'Regulation' },
    { type: 'section', color: '#388e3c', label: 'Section' },
    { type: 'requirement', color: '#f57c00', label: 'Requirement' },
    { type: 'product', color: '#7b1fa2', label: 'Product' },
    { type: 'hazard', color: '#c62828', label: 'Hazard' },
    { type: 'standard', color: '#0097a7', label: 'Standard' },
  ];

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Box>
          <Typography variant="body2" color="text.secondary" gutterBottom>
            Color By:
          </Typography>
          <ToggleButtonGroup
            value={colorBy}
            exclusive
            onChange={(e, value) => value && setColorBy(value)}
            size="small"
          >
            <ToggleButton value="type">Entity Type</ToggleButton>
            <ToggleButton value="degree">Degree</ToggleButton>
          </ToggleButtonGroup>
        </Box>

        <Box display="flex" gap={1} flexWrap="wrap">
          {entityTypes.map(({ type, color, label }) => (
            <Chip
              key={type}
              label={label}
              size="small"
              sx={{
                backgroundColor: color,
                color: 'white',
                fontWeight: 'medium'
              }}
            />
          ))}
        </Box>
      </Box>

      <Box
        sx={{
          border: '1px solid #e0e0e0',
          borderRadius: 1,
          overflow: 'hidden',
          backgroundColor: '#fafafa'
        }}
      >
        <svg
          ref={svgRef}
          width="100%"
          height={height}
          style={{ display: 'block' }}
        />
      </Box>

      <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
        💡 Tip: Click and drag nodes to explore. Scroll to zoom. Click nodes to view details.
      </Typography>
    </Box>
  );
};

export default GraphVisualization;
