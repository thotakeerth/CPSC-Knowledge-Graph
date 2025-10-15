import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Graph data endpoints
export const fetchGraphData = async (maxNodes = 500) => {
  try {
    const response = await api.get(`/api/graph/visualization?max_nodes=${maxNodes}`);
    return response.data;
  } catch (error) {
    console.error('Error fetching graph data:', error);
    throw error;
  }
};

export const fetchStats = async () => {
  try {
    const response = await api.get('/api/graph/stats');
    return response.data;
  } catch (error) {
    console.error('Error fetching stats:', error);
    throw error;
  }
};

export const fetchNodes = async (entityType = null, limit = 100) => {
  try {
    const params = { limit };
    if (entityType) params.entity_type = entityType;

    const response = await api.get('/api/graph/nodes', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching nodes:', error);
    throw error;
  }
};

export const fetchEdges = async (relationType = null, limit = 100) => {
  try {
    const params = { limit };
    if (relationType) params.relation_type = relationType;

    const response = await api.get('/api/graph/edges', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching edges:', error);
    throw error;
  }
};

// Search endpoints
export const searchEntities = async (query, entityType = null, limit = 20) => {
  try {
    const response = await api.post('/api/graph/search', {
      query,
      entity_type: entityType,
      limit,
    });
    return response.data;
  } catch (error) {
    console.error('Error searching entities:', error);
    throw error;
  }
};

// Entity details endpoints
export const fetchEntityDetails = async (entityId) => {
  try {
    const response = await api.get(`/api/graph/entity/${entityId}`);
    return response.data;
  } catch (error) {
    console.error('Error fetching entity details:', error);
    throw error;
  }
};

export const fetchNeighbors = async (entityId, limit = 10) => {
  try {
    const response = await api.get(`/api/graph/neighbors/${entityId}?limit=${limit}`);
    return response.data;
  } catch (error) {
    console.error('Error fetching neighbors:', error);
    throw error;
  }
};

// Graph building
export const buildGraph = async (dbPath, limit = null, useLlm = false) => {
  try {
    const response = await api.post('/api/graph/build', {
      db_path: dbPath,
      limit,
      use_llm: useLlm,
    });
    return response.data;
  } catch (error) {
    console.error('Error building graph:', error);
    throw error;
  }
};

// Metadata endpoints
export const fetchEntityTypes = async () => {
  try {
    const response = await api.get('/api/entity-types');
    return response.data;
  } catch (error) {
    console.error('Error fetching entity types:', error);
    throw error;
  }
};

export const fetchRelationTypes = async () => {
  try {
    const response = await api.get('/api/relation-types');
    return response.data;
  } catch (error) {
    console.error('Error fetching relation types:', error);
    throw error;
  }
};

// Health check
export const healthCheck = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    console.error('Health check failed:', error);
    throw error;
  }
};

export default api;
