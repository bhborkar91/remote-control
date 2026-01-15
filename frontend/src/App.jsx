import { useState, useEffect } from 'react';
import './App.css';
import FormRenderer from './components/FormRenderer';
import Login from './components/Login';
import QRCodeModal from './components/QRCodeModal';
import { API_BASE_URL } from './config';

function App() {
  const [formData, setFormData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [authToken, setAuthToken] = useState(null);
  const [currentApp, setCurrentApp] = useState('root');
  const [showQRModal, setShowQRModal] = useState(false);

  useEffect(() => {
    // Check if token exists in localStorage
    const token = localStorage.getItem('auth_token');
    if (token) {
      setAuthToken(token);
      loadApp('root');
    } else {
      setLoading(false);
    }
  }, []);

  const handleLogin = (token) => {
    setAuthToken(token);
    loadApp('root');
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    setAuthToken(null);
    setFormData(null);
  };

  const handleShowQRCode = () => {
    setShowQRModal(true);
  };

  const handleCloseQRModal = () => {
    setShowQRModal(false);
  };

  const loadApp = async (appName) => {
    try {
      setLoading(true);
      setError(null);
      setCurrentApp(appName);
      const response = await fetch(`${API_BASE_URL}/apps/${appName}`, {
        headers: {
          'Authorization': `Bearer ${authToken || localStorage.getItem('auth_token')}`
        }
      });
      
      if (!response.ok) {
        if (response.status === 401) {
          handleLogout();
          throw new Error('Session expired. Please login again.');
        }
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
  const refreshCurrentApp = () => {
    if (currentApp) {
      console.log(`Refreshing current app: ${currentApp}`);
      loadApp(currentApp);
    }
  };
  const handleAction = async (action, method, fieldValues) => {
    try {
      setLoading(true);
      setError(null);
      
      const options = {
        method: method.toUpperCase(),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        }
      };
      
      if (method.toLowerCase() === 'post') {
        options.body = JSON.stringify(fieldValues);
      }
      
      const response = await fetch(`${API_BASE_URL}/apps/${action}`, options);
      
      if (!response.ok) {
        if (response.status === 401) {
          handleLogout();
          throw new Error('Session expired. Please login again.');
        }
        const errorText = await response.text();
        throw new Error(errorText || 'Action failed');
      }
      
      const data = await response.json();
      setFormData(data);
      setCurrentApp(action); // Update current app when action succeeds
    } catch (err) {
      setError(err.message);
      setLoading(false);
      return;
    } finally {
      setLoading(false);
    }
  };

  // Show login page if not authenticated
  if (!authToken) {
    return <Login onLogin={handleLogin} />;
  }

  if (loading && !formData) {
    return (
      <div className="container">
        <div className="app-content">
          <div className="loading">Loading...</div>
        </div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="app-content">
        <div className="header">
          <h1>Remote Control</h1>
          <div className="header-buttons">
            <button className="qr-button" onClick={handleShowQRCode}>
              <span className="qr-icon">⊡</span> QR Code
            </button>
            <button className="logout-button" onClick={handleLogout}>Logout</button>
          </div>
        </div>
        {error && <div className="error">Error: {error}</div>}
        {formData && (
          <FormRenderer 
            data={formData} 
            onAction={handleAction}
            loading={loading}
            onRefresh={refreshCurrentApp}
          />
        )}
      </div>
      {showQRModal && (
        <QRCodeModal 
          url={window.location.href} 
          onClose={handleCloseQRModal} 
        />
      )}
    </div>
  );
}

export default App;
