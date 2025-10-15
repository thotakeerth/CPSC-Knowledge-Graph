import React, { useState, useEffect } from 'react';
import {
  ThemeProvider,
  createTheme,
  CssBaseline,
  Box,
  AppBar,
  Toolbar,
  Typography,
  Container,
  Grid,
  Paper,
  CircularProgress,
  Alert
} from '@mui/material';
import GraphVisualization from './components/GraphVisualization';
import GraphStats from './components/GraphStats';
import SearchPanel from './components/SearchPanel';
import EntityDetails from './components/EntityDetails';
import { fetchGraphData, fetchStats } from './services/api';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#f5f5f5',
    },
  },
});

function App() {
  const [graphData, setGraphData] = useState(null);
  const [stats, setStats] = useState(null);
  const [selectedEntity, setSelectedEntity] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    setError(null);

    try {
      // Load graph data and stats in parallel
      const [graphResponse, statsResponse] = await Promise.all([
        fetchGraphData(500),
        fetchStats()
      ]);

      setGraphData(graphResponse);
      setStats(statsResponse);
    } catch (err) {
      setError(err.message || 'Failed to load data');
      console.error('Error loading data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleNodeClick = (node) => {
    setSelectedEntity(node);
  };

  const handleSearch = (results) => {
    if (results && results.length > 0) {
      setSelectedEntity(results[0]);
    }
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ flexGrow: 1, minHeight: '100vh', backgroundColor: 'background.default' }}>
        {/* Header */}
        <AppBar position="static" elevation={2}>
          <Toolbar>
            <Typography variant="h5" component="div" sx={{ flexGrow: 1, fontWeight: 'bold' }}>
              🕸️ CPSC Knowledge Graph Dashboard
            </Typography>
            <Typography variant="subtitle1" color="inherit">
              Powered by Azure GPT-5
            </Typography>
          </Toolbar>
        </AppBar>

        <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
          {error && (
            <Alert severity="error" sx={{ mb: 3 }}>
              {error}
            </Alert>
          )}

          {loading ? (
            <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
              <CircularProgress size={60} />
            </Box>
          ) : (
            <Grid container spacing={3}>
              {/* Statistics Panel */}
              <Grid item xs={12}>
                <Paper elevation={3} sx={{ p: 3 }}>
                  {stats && <GraphStats stats={stats} />}
                </Paper>
              </Grid>

              {/* Search Panel */}
              <Grid item xs={12} md={4}>
                <Paper elevation={3} sx={{ p: 3, height: '100%' }}>
                  <SearchPanel onSearch={handleSearch} />
                </Paper>
              </Grid>

              {/* Entity Details */}
              <Grid item xs={12} md={8}>
                <Paper elevation={3} sx={{ p: 3, height: '100%' }}>
                  {selectedEntity ? (
                    <EntityDetails entity={selectedEntity} />
                  ) : (
                    <Box display="flex" justifyContent="center" alignItems="center" minHeight="200px">
                      <Typography variant="body1" color="text.secondary">
                        Click on a node in the graph or search for an entity to view details
                      </Typography>
                    </Box>
                  )}
                </Paper>
              </Grid>

              {/* Graph Visualization */}
              <Grid item xs={12}>
                <Paper elevation={3} sx={{ p: 3 }}>
                  <Typography variant="h6" gutterBottom>
                    Interactive Graph Visualization
                  </Typography>
                  {graphData && (
                    <GraphVisualization
                      data={graphData}
                      onNodeClick={handleNodeClick}
                      height={700}
                    />
                  )}
                </Paper>
              </Grid>
            </Grid>
          )}
        </Container>

        {/* Footer */}
        <Box component="footer" sx={{ bgcolor: 'grey.200', py: 3, mt: 'auto' }}>
          <Container maxWidth="lg">
            <Typography variant="body2" color="text.secondary" align="center">
              Consumer Product Safety Commission Regulation Knowledge Graph
              <br />
              Generated with LLM-powered semantic extraction | Azure OpenAI GPT-5
            </Typography>
          </Container>
        </Box>
      </Box>
    </ThemeProvider>
  );
}

export default App;
