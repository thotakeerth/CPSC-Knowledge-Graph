import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  List,
  ListItem,
  ListItemText,
  Typography,
  Chip,
  CircularProgress
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import { searchEntities } from '../services/api';

const SearchPanel = ({ onSearch }) => {
  const [query, setQuery] = useState('');
  const [entityType, setEntityType] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const entityTypes = [
    { value: '', label: 'All Types' },
    { value: 'regulation', label: 'Regulation' },
    { value: 'section', label: 'Section' },
    { value: 'requirement', label: 'Requirement' },
    { value: 'product', label: 'Product' },
    { value: 'hazard', label: 'Hazard' },
    { value: 'standard', label: 'Standard' },
    { value: 'organization', label: 'Organization' },
    { value: 'concept', label: 'Concept' }
  ];

  const handleSearch = async () => {
    if (!query.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const data = await searchEntities(query, entityType || null);
      setResults(data.results || []);

      if (onSearch && data.results && data.results.length > 0) {
        onSearch(data.results);
      }
    } catch (err) {
      setError(err.message || 'Search failed');
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  const handleResultClick = (result) => {
    if (onSearch) {
      onSearch([result]);
    }
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        🔍 Search Knowledge Graph
      </Typography>

      <Box sx={{ mb: 2 }}>
        <TextField
          fullWidth
          label="Search entities"
          variant="outlined"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Enter keywords..."
          sx={{ mb: 2 }}
        />

        <FormControl fullWidth sx={{ mb: 2 }}>
          <InputLabel>Entity Type</InputLabel>
          <Select
            value={entityType}
            label="Entity Type"
            onChange={(e) => setEntityType(e.target.value)}
          >
            {entityTypes.map(type => (
              <MenuItem key={type.value} value={type.value}>
                {type.label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>

        <Button
          fullWidth
          variant="contained"
          startIcon={loading ? <CircularProgress size={20} /> : <SearchIcon />}
          onClick={handleSearch}
          disabled={loading || !query.trim()}
        >
          {loading ? 'Searching...' : 'Search'}
        </Button>
      </Box>

      {error && (
        <Typography color="error" variant="body2" sx={{ mb: 2 }}>
          {error}
        </Typography>
      )}

      {results.length > 0 && (
        <Box>
          <Typography variant="subtitle2" gutterBottom>
            Found {results.length} results
          </Typography>
          <List sx={{ maxHeight: 400, overflow: 'auto' }}>
            {results.map((result, index) => (
              <ListItem
                key={result.id || index}
                button
                onClick={() => handleResultClick(result)}
                sx={{
                  border: '1px solid #e0e0e0',
                  borderRadius: 1,
                  mb: 1,
                  '&:hover': {
                    backgroundColor: '#f5f5f5'
                  }
                }}
              >
                <ListItemText
                  primary={
                    <Box display="flex" alignItems="center" gap={1}>
                      <Typography variant="body1" fontWeight="medium">
                        {result.name}
                      </Typography>
                      <Chip
                        label={result.entity_type}
                        size="small"
                        color="primary"
                        variant="outlined"
                      />
                    </Box>
                  }
                  secondary={
                    <Typography
                      variant="body2"
                      color="text.secondary"
                      sx={{
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        display: '-webkit-box',
                        WebkitLineClamp: 2,
                        WebkitBoxOrient: 'vertical'
                      }}
                    >
                      {result.description}
                    </Typography>
                  }
                />
              </ListItem>
            ))}
          </List>
        </Box>
      )}

      {!loading && results.length === 0 && query && (
        <Typography variant="body2" color="text.secondary" align="center" sx={{ mt: 2 }}>
          No results found
        </Typography>
      )}
    </Box>
  );
};

export default SearchPanel;
