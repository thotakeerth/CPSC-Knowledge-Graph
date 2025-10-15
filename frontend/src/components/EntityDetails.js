import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Chip,
  Divider,
  List,
  ListItem,
  ListItemText,
  Paper,
  CircularProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import { fetchEntityDetails, fetchNeighbors } from '../services/api';

const EntityDetails = ({ entity }) => {
  const [details, setDetails] = useState(null);
  const [neighbors, setNeighbors] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (entity && entity.id) {
      loadEntityDetails();
    }
  }, [entity]);

  const loadEntityDetails = async () => {
    setLoading(true);

    try {
      const [detailsData, neighborsData] = await Promise.all([
        fetchEntityDetails(entity.id),
        fetchNeighbors(entity.id)
      ]);

      setDetails(detailsData);
      setNeighbors(neighborsData.neighbors || []);
    } catch (err) {
      console.error('Failed to load entity details:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="200px">
        <CircularProgress />
      </Box>
    );
  }

  if (!entity) {
    return null;
  }

  const entityData = details?.entity || entity;

  return (
    <Box>
      <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
        <Typography variant="h5" fontWeight="bold">
          {entityData.name}
        </Typography>
        <Chip
          label={entityData.entity_type}
          color="primary"
          sx={{ fontWeight: 'medium' }}
        />
      </Box>

      <Typography variant="body1" color="text.secondary" paragraph>
        {entityData.description || 'No description available'}
      </Typography>

      <Divider sx={{ my: 2 }} />

      {/* Properties */}
      {entityData.properties && Object.keys(entityData.properties).length > 0 && (
        <Accordion defaultExpanded>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Typography variant="h6">📝 Properties</Typography>
          </AccordionSummary>
          <AccordionDetails>
            <List dense>
              {Object.entries(entityData.properties).map(([key, value]) => {
                // Skip large text fields
                if (typeof value === 'string' && value.length > 200) {
                  return (
                    <ListItem key={key}>
                      <ListItemText
                        primary={key.replace(/_/g, ' ').toUpperCase()}
                        secondary={
                          <Typography
                            variant="body2"
                            sx={{
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              display: '-webkit-box',
                              WebkitLineClamp: 3,
                              WebkitBoxOrient: 'vertical'
                            }}
                          >
                            {value}
                          </Typography>
                        }
                      />
                    </ListItem>
                  );
                }

                return (
                  <ListItem key={key}>
                    <ListItemText
                      primary={key.replace(/_/g, ' ').toUpperCase()}
                      secondary={typeof value === 'object' ? JSON.stringify(value) : String(value)}
                    />
                  </ListItem>
                );
              })}
            </List>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Relationships */}
      {details?.relationships && details.relationships.length > 0 && (
        <Accordion defaultExpanded>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Typography variant="h6">
              🔗 Relationships ({details.relationships.length})
            </Typography>
          </AccordionSummary>
          <AccordionDetails>
            <List dense>
              {details.relationships.map((rel, index) => (
                <ListItem key={rel.id || index}>
                  <ListItemText
                    primary={
                      <Box display="flex" alignItems="center" gap={1}>
                        <Chip label={rel.relation_type} size="small" variant="outlined" />
                        <Typography variant="body2">
                          Weight: {rel.weight.toFixed(2)} | Confidence: {rel.confidence.toFixed(2)}
                        </Typography>
                      </Box>
                    }
                    secondary={rel.context || 'No context'}
                  />
                </ListItem>
              ))}
            </List>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Neighbors */}
      {neighbors && neighbors.length > 0 && (
        <Accordion>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Typography variant="h6">
              🌐 Connected Entities ({neighbors.length})
            </Typography>
          </AccordionSummary>
          <AccordionDetails>
            <List dense>
              {neighbors.map((neighbor, index) => (
                <ListItem
                  key={neighbor.id || index}
                  sx={{
                    border: '1px solid #e0e0e0',
                    borderRadius: 1,
                    mb: 1
                  }}
                >
                  <ListItemText
                    primary={
                      <Box display="flex" alignItems="center" gap={1}>
                        <Typography variant="body1" fontWeight="medium">
                          {neighbor.name}
                        </Typography>
                        <Chip
                          label={neighbor.entity_type}
                          size="small"
                          color="secondary"
                          variant="outlined"
                        />
                      </Box>
                    }
                    secondary={neighbor.description}
                  />
                </ListItem>
              ))}
            </List>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Metadata */}
      {entityData.metadata && Object.keys(entityData.metadata).length > 0 && (
        <Accordion>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Typography variant="h6">ℹ️ Metadata</Typography>
          </AccordionSummary>
          <AccordionDetails>
            <List dense>
              {Object.entries(entityData.metadata).map(([key, value]) => (
                <ListItem key={key}>
                  <ListItemText
                    primary={key.replace(/_/g, ' ').toUpperCase()}
                    secondary={typeof value === 'object' ? JSON.stringify(value) : String(value)}
                  />
                </ListItem>
              ))}
            </List>
          </AccordionDetails>
        </Accordion>
      )}
    </Box>
  );
};

export default EntityDetails;
