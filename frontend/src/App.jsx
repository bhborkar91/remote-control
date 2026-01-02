import { useState, useEffect } from 'react';
import './App.css';
import FormRenderer from './components/FormRenderer';

const API_BASE_URL = 'http://localhost:5000';

function App() {
  const [formData, setFormData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadApp('root');
  }, []);

  const loadApp = async (appName) => {
    try {
      setLoading(true);
      setError(null);
      const response = await fetch(`${API_BASE_URL}/apps/${appName}`, {
        credentials: 'include'
      });
      
      if (!response.ok) {
        throw new Error('Failed to load app');
      }
      
      const data = await response.json();
      setFormData(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleAction = async (action, method, fieldValues) => {
    try {
      setLoading(true);
      setError(null);
      
      const options = {
        method: method.toUpperCase(),
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json'
        }
      };
      
      if (method.toLowerCase() === 'post') {
        options.body = JSON.stringify(fieldValues);
      }
      
      const response = await fetch(`${API_BASE_URL}/apps/${action}`, options);
      
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || 'Action failed');
      }
      
      const data = await response.json();
      setFormData(data);
    } catch (err) {
      setError(err.message);
      setLoading(false);
      return;
    } finally {
      setLoading(false);
    }
  };

  if (loading && !formData) {
    return <div className="container"><div className="loading">Loading...</div></div>;
  }

  return (
    <div className="container">
      <h1>Remote Control</h1>
      {error && <div className="error">Error: {error}</div>}
      {formData && (
        <FormRenderer 
          data={formData} 
          onAction={handleAction}
          loading={loading}
        />
      )}
    </div>
  );
}

export default App;
