import React from 'react';
import { Box, Grid, Paper, Typography, LinearProgress } from '@mui/material';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

const GraphStats = ({ stats }) => {
  const nodesByType = Object.entries(stats.nodes_by_type || {}).map(([name, value]) => ({
    name: name.charAt(0).toUpperCase() + name.slice(1),
    value
  }));

  const COLORS = [
    '#1976d2', '#388e3c', '#f57c00', '#7b1fa2',
    '#c62828', '#0097a7', '#5d4037', '#455a64'
  ];

  const StatCard = ({ title, value, subtitle, icon }) => (
    <Paper elevation={2} sx={{ p: 2, height: '100%' }}>
      <Box display="flex" alignItems="center" justifyContent="space-between">
        <Box>
          <Typography variant="h4" color="primary" fontWeight="bold">
            {typeof value === 'number' ? value.toLocaleString() : value}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {title}
          </Typography>
          {subtitle && (
            <Typography variant="caption" color="text.secondary">
              {subtitle}
            </Typography>
          )}
        </Box>
        {icon && (
          <Box sx={{ fontSize: 40 }}>
            {icon}
          </Box>
        )}
      </Box>
    </Paper>
  );

  return (
    <Box>
      <Typography variant="h5" gutterBottom fontWeight="bold">
        📊 Knowledge Graph Statistics
      </Typography>

      <Grid container spacing={3} sx={{ mt: 1 }}>
        {/* Key Metrics */}
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Nodes"
            value={stats.total_nodes}
            icon="🔵"
          />
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Edges"
            value={stats.total_edges}
            icon="🔗"
          />
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Average Degree"
            value={stats.avg_degree.toFixed(2)}
            subtitle="Connections per node"
            icon="📈"
          />
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Graph Density"
            value={(stats.density * 100).toFixed(2) + '%'}
            subtitle={`Max degree: ${stats.max_degree}`}
            icon="🕸️"
          />
        </Grid>

        {/* Entity Type Distribution */}
        <Grid item xs={12} md={6}>
          <Paper elevation={2} sx={{ p: 2, height: 400 }}>
            <Typography variant="h6" gutterBottom>
              Entity Type Distribution
            </Typography>
            <ResponsiveContainer width="100%" height="90%">
              <PieChart>
                <Pie
                  data={nodesByType}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} (${(percent * 100).toFixed(0)}%)`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {nodesByType.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Entity Type Breakdown */}
        <Grid item xs={12} md={6}>
          <Paper elevation={2} sx={{ p: 2, height: 400, overflow: 'auto' }}>
            <Typography variant="h6" gutterBottom>
              Detailed Entity Breakdown
            </Typography>
            <Box sx={{ mt: 2 }}>
              {nodesByType.map((item, index) => {
                const percentage = (item.value / stats.total_nodes) * 100;
                return (
                  <Box key={item.name} sx={{ mb: 2 }}>
                    <Box display="flex" justifyContent="space-between" mb={0.5}>
                      <Typography variant="body2" fontWeight="medium">
                        {item.name}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {item.value} ({percentage.toFixed(1)}%)
                      </Typography>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={percentage}
                      sx={{
                        height: 8,
                        borderRadius: 1,
                        backgroundColor: '#e0e0e0',
                        '& .MuiLinearProgress-bar': {
                          backgroundColor: COLORS[index % COLORS.length]
                        }
                      }}
                    />
                  </Box>
                );
              })}
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default GraphStats;
